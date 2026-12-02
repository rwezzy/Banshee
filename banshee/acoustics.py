"""Far-field horizontal bearing reference. Angles increase toward image right."""
from itertools import chain, combinations
import json
from pathlib import Path

import numpy as np

RATE = 16_000
SOUND_SPEED = 343.0
BENCH = Path(__file__).resolve().parents[1] / "hardware" / "bench.json"


def microphone_positions():
    profile = json.loads(BENCH.read_text(encoding="utf-8"))
    face = np.asarray(profile["microphone_inlets_mm"], dtype=float) / 1000
    # At nominal zero tilt the rectified image axes point opposite the front-view x/y axes.
    return (face - face.mean(axis=0)) * [-1, -1, 1]


def synthetic_burst(angle_deg, *, seed=2026):
    if not -65 <= angle_deg <= 65:
        raise ValueError("Choose a horizontal angle between -65 and +65 degrees")
    rng = np.random.default_rng(seed)
    size = RATE // 2
    frequencies = np.fft.rfftfreq(size, 1 / RATE)
    reference = np.fft.rfft(rng.normal(size=size) * np.hanning(size))
    reference[(frequencies < 350) | (frequencies > 2800)] = 0
    angle = np.deg2rad(angle_deg)
    direction = np.array([np.sin(angle), 0, np.cos(angle)])
    arrival_s = -microphone_positions() @ direction / SOUND_SPEED
    spectra = reference[:, None] * np.exp(-2j * np.pi * frequencies[:, None] * arrival_s)
    signals = np.fft.irfft(spectra, n=size, axis=0)
    return signals * (0.7 / np.max(np.abs(signals)))


def horizontal_bearing(samples):
    """Estimate one horizontal angle for a single broad-band event in the forward half-space."""
    samples = np.asarray(samples, dtype=float)
    if samples.ndim != 2 or samples.shape[1] != 4 or len(samples) < 256:
        raise ValueError("Expected at least 256 simultaneous four-channel samples")
    # Cap the time window to avoid smearing different events. Select the strongest window.
    size = min(len(samples), 2048)
    last = len(samples) - size
    offsets = chain(range(0, last, max(1, size // 2)), (last,))
    start = max(offsets, key=lambda i: np.sum(samples[i:i+size] ** 2))
    event = samples[start:start+size]
    event = (event - event.mean(axis=0)) * np.hanning(size)[:, None]
    if np.any(np.max(np.abs(event), axis=0) < 1e-6):
        return None
    spec = np.fft.rfft(event, axis=0)
    freq = np.fft.rfftfreq(size, 1 / RATE)
    band = (freq >= 350) & (freq <= 1600)
    spec, freq = spec[band], freq[band]
    degrees = np.arange(-70, 71)
    angles = np.deg2rad(degrees)
    rays = np.stack((np.sin(angles), np.zeros_like(angles), np.cos(angles)), axis=1)
    scores = np.zeros(len(degrees))
    positions = microphone_positions()
    for a, b in combinations(range(4), 2):
        cross = spec[:, a] * np.conj(spec[:, b])
        magnitude = np.abs(cross)
        keep = magnitude > max(1e-12, 1e-3 * magnitude.max())
        if keep.sum() < 6:
            return None
        delay = -(rays @ (positions[a] - positions[b])) / SOUND_SPEED
        align = np.exp(2j * np.pi * delay[:, None] * freq[keep])
        scores += (align * (cross[keep] / magnitude[keep])).real.mean(axis=1)
    best = int(np.argmax(scores))
    # Reference thresholds on coherence and separation; bench tuning is a Kiro task.
    outside = np.abs(degrees - degrees[best]) >= 18
    if scores[best] / 6 < 0.60 or (scores[best] - scores[outside].max()) / 6 < 0.018:
        return None
    return int(degrees[best])
