"""Basic tests for the audio capture module (no microphone required)."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from backend.audio_capture import AudioCaptureError, save_audio, validate_audio_file


class AudioCaptureTests(unittest.TestCase):
    def test_save_and_validate_wav_properties(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            wav_path = Path(temporary_directory) / "sample.wav"
            sample_rate = 16_000
            samples = np.zeros(sample_rate, dtype=np.float32)  # one second, mono

            saved_path = save_audio(samples, wav_path, sample_rate)
            properties = validate_audio_file(saved_path)

            self.assertEqual(properties["sample_rate"], sample_rate)
            self.assertAlmostEqual(properties["duration_seconds"], 1.0, places=3)
            self.assertEqual(properties["channels"], 1)
            self.assertEqual(properties["frames"], sample_rate)

    def test_rejects_non_wav_upload(self):
        with self.assertRaises(AudioCaptureError):
            validate_audio_file("recording.mp3")

    def test_rejects_missing_upload(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            missing_path = Path(temporary_directory) / "missing.wav"
            with self.assertRaises(AudioCaptureError):
                validate_audio_file(missing_path)


if __name__ == "__main__":
    unittest.main()
