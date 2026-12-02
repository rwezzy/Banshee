"""CPU-only inference for a single already selected 16 kHz speech/event channel."""
import json
from pathlib import Path

import numpy as np
from .pcm import read_frames


def read_pcm(path, channel):
    frames = read_frames(path)
    channels = frames.shape[1]
    if not 0 <= channel < channels:
        raise ValueError(f"Select a channel between 0 and {channels - 1}")
    return np.ascontiguousarray(frames[:, channel])


def transcribe(pcm, model_dir):
    from vosk import KaldiRecognizer, Model

    recognizer = KaldiRecognizer(Model(str(model_dir)), 16_000)
    phrases = []
    for start in range(0, len(pcm), 4000):
        if recognizer.AcceptWaveform(pcm[start:start+4000].astype("<i2", copy=False).tobytes()):
            phrases.append(json.loads(recognizer.Result())["text"])
    phrases.append(json.loads(recognizer.FinalResult())["text"])
    return " ".join(filter(None, phrases))


def sound_classes(pcm, model_file):
    from mediapipe.tasks import python as mp
    from mediapipe.tasks.python import audio
    from mediapipe.tasks.python.components import containers

    options = audio.AudioClassifierOptions(
        base_options=mp.BaseOptions(model_asset_path=str(model_file)),
        max_results=3,
    )
    values = pcm.astype(np.float32) / 32768
    with audio.AudioClassifier.create_from_options(options) as classifier:
        clip = containers.AudioData.create_from_array(values, 16_000)
        windows = classifier.classify(clip)
    return [
        {"start_ms": int(window.timestamp_ms),
         "candidates": [{"label": item.category_name, "score": round(item.score, 4)}
                        for item in window.classifications[0].categories]}
        for window in windows
    ]


def analyze(path, models, channel):
    directory = Path(models)
    speech = directory / "vosk-model-small-en-us-0.15"
    labels = directory / "yamnet.tflite"
    if not speech.is_dir() or not labels.is_file():
        raise ValueError("Install the two model assets with python tools/fetch_models.py")
    pcm = read_pcm(path, channel)
    return {"source": str(path), "channel": channel, "duration_s": len(pcm) / 16_000,
            "transcript": transcribe(pcm, speech), "sound_windows": sound_classes(pcm, labels)}
