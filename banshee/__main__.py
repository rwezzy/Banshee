import argparse
import json
from pathlib import Path
import wave

import numpy as np

from .acoustics import RATE, horizontal_bearing, synthetic_burst
from .pcm import read_frames


def replay(input_path):
    samples = read_frames(input_path)
    if samples.shape[1] != 4:
        raise ValueError("Replay expects A/B/C/D in a four-channel 16-bit 16 kHz WAV")
    return horizontal_bearing(samples / 32768.0)


def main():
    parser = argparse.ArgumentParser(description="Banshee offline engineering reference")
    subs = parser.add_subparsers(dest="action", required=True)
    demo = subs.add_parser("demo", help="generate and localize a synthetic array recording")
    demo.add_argument("--bearing", type=float, default=30)
    demo.add_argument("--out", type=Path, default=Path("runs/demo"))
    read = subs.add_parser("replay", help="estimate horizontal bearing using the nominal array")
    read.add_argument("wav", type=Path)
    audio = subs.add_parser("listen-file", help="transcribe and label a local WAV on the CPU")
    audio.add_argument("wav", type=Path)
    audio.add_argument("--channel", type=int, default=0)
    audio.add_argument("--models", type=Path, default=Path(".models"))
    args = parser.parse_args()
    try:
        if args.action == "listen-file":
            from .local_audio import analyze
            output = analyze(args.wav, args.models, args.channel)
        elif args.action == "replay":
            output = {"source": str(args.wav), "bearing_deg_image_right": replay(args.wav),
                      "range_m": None, "calibration": "nominal-horizontal"}
        else:
            samples = synthetic_burst(args.bearing)
            args.out.mkdir(parents=True, exist_ok=True)
            path = args.out / "array.wav"
            with wave.open(str(path), "wb") as wav:
                wav.setparams((4, 2, RATE, len(samples), "NONE", ""))
                wav.writeframes(np.rint(samples * 32767).astype("<i2").tobytes())
            output = {"input": "synthetic four-channel WAV", "injected_deg": args.bearing,
                      "estimated_deg_image_right": replay(path), "range_m": None, "arm": "disconnected"}
            (args.out / "event.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
        print(json.dumps(output, indent=2))
    except (OSError, ValueError, ImportError, wave.Error) as error:
        parser.exit(2, f"Banshee: {error}\n")


if __name__ == "__main__":
    main()
