"""Independent sign convention, abstention, round trip and local channel routing."""
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from banshee.__main__ import replay
from banshee.acoustics import horizontal_bearing, synthetic_burst
from banshee.local_audio import read_pcm


class ArrayReference(unittest.TestCase):
    def test_physical_right_pair_leads_independently_of_fixture_generator(self):
        # Face-view A/C lie on image right. B/D arrive two samples later.
        pulse = np.random.default_rng(9).normal(size=2048)
        delayed = np.r_[0, 0, pulse[:-2]]
        right = np.column_stack((pulse, delayed, pulse, delayed))
        expected = np.degrees(np.arcsin(2 * 343 / (16000 * .094)))
        self.assertAlmostEqual(horizontal_bearing(right), expected, delta=2)
        self.assertAlmostEqual(horizontal_bearing(right[:, [1, 0, 3, 2]]), -expected, delta=2)

    def test_center_and_off_axis(self):
        for direction in (-45, 0, 45):
            with self.subTest(direction=direction):
                self.assertAlmostEqual(horizontal_bearing(synthetic_burst(direction)), direction, delta=2)

    def test_silence_and_disconnected_mic_abstain(self):
        self.assertIsNone(horizontal_bearing(np.zeros((1024, 4))))
        samples = synthetic_burst(15)
        samples[:, 2] = 0
        self.assertIsNone(horizontal_bearing(samples))

    def test_pure_tone_alone_abstains(self):
        tone = np.sin(2*np.pi*1000*np.arange(2048)/16000)
        self.assertIsNone(horizontal_bearing(np.column_stack([tone]*4)))

    def test_event_in_tail_between_window_steps(self):
        samples = np.zeros((3000, 4))
        # The final burst starts after the first analysis window has ended.
        samples[-700:] = synthetic_burst(30)[2500:3200]
        self.assertAlmostEqual(horizontal_bearing(samples), 30, delta=2)

    def test_wav_replay_and_mono_extraction_keep_channel_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "event.wav"
            data = np.rint(synthetic_burst(-30) * 32767).astype("<i2")
            with wave.open(str(path), "wb") as sink:
                sink.setparams((4, 2, 16000, len(data), "NONE", ""))
                sink.writeframes(data.tobytes())
            self.assertEqual(replay(path), -30)
            np.testing.assert_array_equal(read_pcm(path, 2), data[:, 2])
            with self.assertRaises(ValueError):
                read_pcm(path, 4)

    def test_truncated_wav_with_whole_missing_frame_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "short.wav"
            with wave.open(str(path), "wb") as sink:
                sink.setparams((4, 2, 16000, 512, "NONE", ""))
                sink.writeframes(bytes(512 * 8))
            path.write_bytes(path.read_bytes()[:-8])
            with self.assertRaisesRegex(ValueError, "truncated"):
                replay(path)
            with self.assertRaisesRegex(ValueError, "truncated"):
                read_pcm(path, 0)


if __name__ == "__main__":
    unittest.main()
