"""Tests for WAV preprocessing; all samples are generated locally."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from backend.audio_preprocessing import AudioPreprocessingError, preprocess_audio


class AudioPreprocessingTests(unittest.TestCase):
    def test_stereo_resamples_trims_and_saves_mono(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            rate = 22050
            signal = np.zeros(rate * 2, dtype=np.float32)
            signal[rate // 2: rate + rate // 2] = 0.2 * np.sin(
                2 * np.pi * 440 * np.arange(rate) / rate
            )
            sf.write(str(root / "in.wav"), np.column_stack((signal, signal)), rate)
            result = preprocess_audio(str(root / "in.wav"), str(root / "out.wav"))
            data, output_rate = sf.read(str(result), always_2d=True)
            self.assertEqual(output_rate, 16000)
            self.assertEqual(data.shape[1], 1)
            self.assertLess(data.shape[0], 2 * 16000)
            self.assertGreater(np.max(np.abs(data)), 0.5)
            self.assertLessEqual(np.max(np.abs(data)), 1.0)

    def test_silence_is_valid_and_does_not_clip(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            sf.write(str(root / "in.wav"), np.zeros(8000), 8000)
            result = preprocess_audio(str(root / "in.wav"), str(root / "out.wav"))
            data, rate = sf.read(str(result))
            self.assertEqual(rate, 16000)
            self.assertTrue(np.all(data == 0))

    def test_invalid_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            with self.assertRaises(AudioPreprocessingError):
                preprocess_audio(str(root / "missing.wav"), str(root / "out.wav"))
            with self.assertRaises(AudioPreprocessingError):
                preprocess_audio("audio.mp3", str(root / "out.wav"))
            sf.write(str(root / "empty.wav"), np.array([], dtype=np.float32), 16000)
            with self.assertRaises(AudioPreprocessingError):
                preprocess_audio(str(root / "empty.wav"), str(root / "out.wav"))


if __name__ == "__main__":
    unittest.main()
