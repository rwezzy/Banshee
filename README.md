# Banshee

Banshee is a desk instrument that listens in four places at once. Its engineering question is whether a low-cost microphone array, synchronized stereo camera and two small range sensors can put a visible **candidate surface** behind a sound bearing. A laptop interprets the recordings locally. An optional robot can turn toward an operator-approved bearing.

**Start here in Kiro:** open this repository's root, then open the [instrument spec and first task](.kiro/specs/instrument/tasks.md). The foundation includes a runnable array replay, local sound recognition and transcription, the printable frame, hardware and data contracts, and bench acceptance procedures. Firmware, live hardware integration and real-world measurements are Kiro/operator milestones.

**Kiroween camera choice.** Use the Orbbec Gemini 2 for live color and depth once verified on the bench. The ELP stereo module is the budget build. Kiro owns the [camera adapter and its acceptance test](.kiro/specs/instrument/tasks.md#demo-camera-adapter).

## Try the reference on your laptop

Use 64-bit Python 3.11 or 3.12. In PowerShell:

```powershell
git clone https://github.com/rwezzy/Banshee.git Banshee-Kiroween
cd Banshee-Kiroween
git remote -v
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m banshee demo --bearing -35
.\.venv\Scripts\python -m banshee replay runs/demo/array.wav
.\.venv\Scripts\python -m unittest discover -s tests
```

Open the new Banshee-Kiroween folder in Kiro or your other editor. The displayed origin should be rwezzy/Banshee. Use GitHub’s commit view or a branch diff to inspect each change.

On Linux/macOS use `python3.12 -m venv .venv` and `.venv/bin/python` in place of the Windows interpreter path. The demo writes an actual four-channel WAV, reads it back and estimates a horizontal angle from its samples. Positive means camera-image right. Try +30 and 0. The event JSON identifies the synthetic source. Range stays unknown and the arm stays disconnected.

For local speech and environmental sound, use the same interpreter:

```powershell
.\.venv\Scripts\python -m pip install -r requirements-audio.txt
.\.venv\Scripts\python tools/fetch_models.py
.\.venv\Scripts\python -m banshee listen-file examples/bench-phrase.wav
.\.venv\Scripts\python -m banshee listen-file examples/ringback.wav
```

The explicit download installs two checksum-verified models. Inference reads local files and requires a CPU. Supply a mono or multichannel 16-bit PCM WAV at 16,000 samples/s and select a channel with `--channel 0`. Outputs include a transcript and ranked, timestamped sound candidates. See [actual reference outputs and limitations](evidence/README.md).

## Build and learn

| Where to start | What to use |
|---|---|
| Predict what the wires, clocks and sensors should do | [Four first-principles exercises with worked numbers](docs/first-principles.md) |
| Understand the system and FPGA tradeoffs | [Architecture](docs/architecture.md) |
| Print the frame and identify each board | [Assembly](mechanical/Build.md) · [nominal geometry in millimetres](hardware/bench.json) |
| Wire, power and clock the instrument | [Wiring diagram and package/header pins](hardware/wiring.md) · [timing and throughput](hardware/timing.md) |
| Develop against a fixed interface | [Binary contract and golden vectors](contracts/wire.md) · [host observations](contracts/observations.md) |
| Derive direction, depth and uncertainty | [Array mathematics](docs/acoustics.md) · [stereo and sensor fusion](docs/vision-fusion.md) |
| Bring up the Lite 6 | [Operator and arm procedure](docs/arm.md) |
| Plan the demo and measure it | [Thursday/Friday roadmap and acceptance tests](docs/bench-plan.md) |
| Inspect origin and eligibility | [Prior work, licenses and submission checklist](PROVENANCE.md) |

The inherited item in this repository is the previously designed adjustable bench frame. Banshee has a new Git history. The former SoundScope software and its experimental record are referenced in [provenance](PROVENANCE.md).
