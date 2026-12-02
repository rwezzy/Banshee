"""Read interleaved 16 kHz PCM for the array and mono inference paths."""
import wave

import numpy as np


def read_frames(path):
    with wave.open(str(path), "rb") as source:
        if source.getframerate() != 16_000 or source.getsampwidth() != 2:
            raise ValueError("Supply an uncompressed 16 kHz, 16-bit PCM WAV")
        count = source.getnframes()
        channels = source.getnchannels()
        raw = source.readframes(count)
    if count == 0 or len(raw) != count * channels * 2:
        raise ValueError("Empty or truncated audio")
    return np.frombuffer(raw, dtype="<i2").reshape(count, channels)
