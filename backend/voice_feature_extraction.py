"""Extract acoustic features from a preprocessed WAV file.

This module produces descriptive audio features only; it does not classify
speakers or assess impersonation risk.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import soundfile as sf


class VoiceFeatureExtractionError(Exception):
    """Raised when an input WAV cannot be decoded or analysed."""


def _summary(values: np.ndarray) -> dict[str, float]:
    """Return finite mean and population standard deviation for an array."""
    clean = np.asarray(values, dtype=np.float64)
    clean = clean[np.isfinite(clean)]
    if clean.size == 0:
        return {"mean": 0.0, "std": 0.0}
    return {"mean": float(np.mean(clean)), "std": float(np.std(clean))}


def extract_voice_features(audio_path: str | Path) -> dict[str, Any]:
    """Load a WAV and return metadata plus MFCC, pitch, and spectral features.

    Feature means and standard deviations use population standard deviation.
    Pitch statistics include only energetic frames with a valid F0 estimate;
    silence or unvoiced input therefore reports zero values and zero frames.
    """
    path = Path(audio_path).expanduser()
    if path.suffix.lower() != ".wav":
        raise VoiceFeatureExtractionError("Input audio must be a WAV file (.wav).")
    if not path.is_file():
        raise VoiceFeatureExtractionError(f"Audio file does not exist: {path}")
    try:
        samples, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    except Exception as exc:
        raise VoiceFeatureExtractionError(f"Could not read WAV file '{path}': {exc}") from exc
    if samples.size == 0 or samples.shape[0] == 0:
        raise VoiceFeatureExtractionError("Audio file is empty.")
    if not np.isfinite(samples).all():
        raise VoiceFeatureExtractionError("Audio file contains invalid sample values.")
    if sample_rate <= 0:
        raise VoiceFeatureExtractionError("Audio file has an invalid sample rate.")

    mono = np.mean(samples, axis=1, dtype=np.float32)
    duration = len(mono) / int(sample_rate)
    if not math.isfinite(duration) or duration <= 0:
        raise VoiceFeatureExtractionError("Audio file has an invalid duration.")
    # Librosa's default analysis window works well for Module 2's 16 kHz audio,
    # and centered frames also support clips shorter than one analysis window.
    n_fft, hop_length = 2048, 512
    try:
        mfcc = librosa.feature.mfcc(y=mono, sr=sample_rate, n_mfcc=13, n_fft=n_fft, hop_length=hop_length)
        pitch = librosa.yin(y=mono, fmin=50.0, fmax=min(500.0, sample_rate / 2 - 1),
                            sr=sample_rate, frame_length=n_fft, hop_length=hop_length)
        rms = librosa.feature.rms(y=mono, frame_length=n_fft, hop_length=hop_length, center=True)[0]
        voiced_mask = (rms > 1e-6) & np.isfinite(pitch)
        centroid = librosa.feature.spectral_centroid(y=mono, sr=sample_rate, n_fft=n_fft, hop_length=hop_length)[0]
        bandwidth = librosa.feature.spectral_bandwidth(y=mono, sr=sample_rate, n_fft=n_fft, hop_length=hop_length)[0]
        zcr = librosa.feature.zero_crossing_rate(y=mono, frame_length=n_fft, hop_length=hop_length)[0]
    except Exception as exc:
        raise VoiceFeatureExtractionError(f"Could not analyse WAV file '{path}': {exc}") from exc

    if mfcc.shape[1] == 0:
        raise VoiceFeatureExtractionError("Audio is too short to produce feature frames.")
    values = {
        "mfcc": {"mean": [_summary(row)["mean"] for row in mfcc],
                 "std": [_summary(row)["std"] for row in mfcc]},
        "pitch_hz": {**_summary(pitch[voiced_mask]), "voiced_frames": int(np.count_nonzero(voiced_mask))},
        "spectral_centroid_hz": _summary(centroid),
        "spectral_bandwidth_hz": _summary(bandwidth),
        "zero_crossing_rate": _summary(zcr),
        "rms_energy": _summary(rms),
    }
    # Guard the JSON contract against unexpected NaN/Inf from a library edge case.
    def finite_tree(value: Any) -> bool:
        if isinstance(value, dict):
            return all(finite_tree(item) for item in value.values())
        if isinstance(value, list):
            return all(finite_tree(item) for item in value)
        return not isinstance(value, float) or math.isfinite(value)

    if not finite_tree(values):
        raise VoiceFeatureExtractionError("Audio analysis produced non-finite feature values.")
    return {
        "schema_version": 1,
        "metadata": {"sample_rate": int(sample_rate), "duration_seconds": float(duration),
                     "channels": int(samples.shape[1]), "frames": int(samples.shape[0])},
        "features": values,
    }


def save_features(features: dict[str, Any], output_path: str | Path) -> Path:
    """Write extracted features as UTF-8 JSON and return the destination path."""
    destination = Path(output_path).expanduser()
    if destination.suffix.lower() != ".json":
        raise VoiceFeatureExtractionError("Feature output must use the .json extension.")
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(features, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, TypeError, ValueError) as exc:
        raise VoiceFeatureExtractionError(f"Could not save feature JSON '{destination}': {exc}") from exc
    return destination.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract acoustic features from a preprocessed WAV file.")
    parser.add_argument("audio_file", help="Input WAV file produced by Module 2.")
    parser.add_argument("--output", required=True, help="Destination JSON file.")
    args = parser.parse_args()
    try:
        result = extract_voice_features(args.audio_file)
        path = save_features(result, args.output)
    except VoiceFeatureExtractionError as exc:
        print(f"Voice feature extraction error: {exc}", file=sys.stderr)
        return 1
    print(f"Features saved to: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
