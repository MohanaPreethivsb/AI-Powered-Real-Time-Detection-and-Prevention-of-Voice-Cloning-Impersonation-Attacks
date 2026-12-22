"""Synthetic WAV tests for acoustic feature extraction."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from backend.voice_feature_extraction import (
    VoiceFeatureExtractionError,
    extract_voice_features,
)


class VoiceFeatureExtractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_tone(self, name="tone.wav", duration=1.0):
        rate = 16000
        t = np.arange(int(rate * duration), dtype=np.float32) / rate
        path = self.root / name
        sf.write(path, 0.4 * np.sin(2 * np.pi * 220 * t), rate)
        return path

    def test_successful_extraction_and_output_structure(self):
        result = extract_voice_features(self.write_tone())
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["metadata"]["sample_rate"], 16000)
        self.assertAlmostEqual(result["metadata"]["duration_seconds"], 1.0)
        self.assertEqual(set(result["features"]), {"mfcc", "pitch_hz", "spectral_centroid_hz",
                                                    "spectral_bandwidth_hz", "zero_crossing_rate", "rms_energy"})
        for name, feature in result["features"].items():
            if name == "mfcc":
                self.assertEqual(len(feature["mean"]), 13)
                self.assertEqual(len(feature["std"]), 13)
                numbers = feature["mean"] + feature["std"]
            else:
                self.assertIn("mean", feature)
                self.assertIn("std", feature)
                numbers = [feature["mean"], feature["std"]]
            self.assertTrue(np.isfinite(numbers).all())

    def test_invalid_and_corrupted_files_are_rejected(self):
        with self.assertRaises(VoiceFeatureExtractionError):
            extract_voice_features(self.root / "missing.wav")
        broken = self.root / "broken.wav"
        broken.write_bytes(b"not a wav")
        with self.assertRaises(VoiceFeatureExtractionError):
            extract_voice_features(broken)

    def test_empty_audio_is_rejected(self):
        empty = self.root / "empty.wav"
        empty.write_bytes(b"")
        with self.assertRaises(VoiceFeatureExtractionError):
            extract_voice_features(empty)

    def test_short_audio_is_supported(self):
        result = extract_voice_features(self.write_tone("short.wav", duration=0.05))
        self.assertTrue(np.isfinite(result["features"]["spectral_centroid_hz"]["mean"]))

    def test_unvoiced_silence_has_finite_zero_pitch_summary(self):
        silent = self.root / "silence.wav"
        sf.write(silent, np.zeros(1600, dtype=np.float32), 16000)
        pitch = extract_voice_features(silent)["features"]["pitch_hz"]
        self.assertEqual(pitch["voiced_frames"], 0)
        self.assertEqual(pitch["mean"], 0.0)
        self.assertEqual(pitch["std"], 0.0)


if __name__ == "__main__":
    unittest.main()
