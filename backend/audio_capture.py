"""Microphone capture and WAV input validation for the audio pipeline.

This module only collects and validates audio. It does not perform speech,
speaker, or voice-cloning analysis.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np


DEFAULT_SAMPLE_RATE = 16_000


class AudioCaptureError(Exception):
    """Raised when capture, saving, or audio validation cannot be completed."""


def save_audio(audio: np.ndarray, output_path: str | Path, sample_rate: int) -> Path:
    """Save audio samples as a WAV file and return its absolute path."""
    path = Path(output_path).expanduser()
    if path.suffix.lower() != ".wav":
        raise AudioCaptureError("Output file must use the .wav extension.")
    if not isinstance(sample_rate, int) or sample_rate <= 0:
        raise AudioCaptureError("Sample rate must be a positive integer.")
    samples = np.asarray(audio)
    if samples.size == 0 or samples.ndim not in (1, 2):
        raise AudioCaptureError("Audio must contain non-empty mono or multi-channel samples.")
    if not np.issubdtype(samples.dtype, np.number) or not np.isfinite(samples).all():
        raise AudioCaptureError("Audio samples must be finite numeric values.")

    try:
        import soundfile as sf

        path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(path), samples, sample_rate, format="WAV")
    except (OSError, RuntimeError, ValueError) as exc:
        raise AudioCaptureError(f"Could not save WAV file '{path}': {exc}") from exc
    return path.resolve()


def record_audio(
    duration: float,
    output_path: str | Path,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    device: Any = None,
) -> Path:
    """Record mono audio from the system microphone and save it as WAV."""
    if not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
        raise AudioCaptureError("Recording duration must be a positive number of seconds.")
    if not isinstance(sample_rate, int) or sample_rate <= 0:
        raise AudioCaptureError("Sample rate must be a positive integer.")

    try:
        import sounddevice as sd

        print(f"Recording for {duration:g} seconds at {sample_rate} Hz...")
        samples = sd.rec(
            int(round(duration * sample_rate)),
            samplerate=sample_rate,
            channels=1,
            dtype="float32",
            device=device,
        )
        sd.wait()
    except (OSError, RuntimeError, ValueError) as exc:
        raise AudioCaptureError(f"Microphone recording failed: {exc}") from exc

    path = save_audio(np.asarray(samples).reshape(-1), output_path, sample_rate)
    print(f"Recording complete. WAV saved to: {path}")
    return path


def validate_audio_file(audio_path: str | Path) -> dict[str, Any]:
    """Load and validate an audio file; return properties for integration.

    Librosa is used to decode the audio without resampling. WAV is the supported
    upload format for this module.
    """
    path = Path(audio_path).expanduser()
    if path.suffix.lower() != ".wav":
        raise AudioCaptureError("Uploaded audio must be a WAV file (.wav).")
    if not path.is_file():
        raise AudioCaptureError(f"Audio file does not exist: {path}")

    try:
        import librosa

        samples, sample_rate = librosa.load(str(path), sr=None, mono=False)
    except Exception as exc:
        raise AudioCaptureError(f"Could not read WAV file '{path}': {exc}") from exc

    samples = np.asarray(samples)
    if samples.size == 0 or not np.isfinite(samples).all():
        raise AudioCaptureError("Audio file is empty or contains invalid sample values.")
    channels = 1 if samples.ndim == 1 else int(samples.shape[0])
    frame_count = int(samples.shape[-1])
    duration = frame_count / int(sample_rate)
    if not math.isfinite(duration) or duration <= 0:
        raise AudioCaptureError("Audio file has an invalid duration.")
    info = {
        "path": str(path.resolve()),
        "sample_rate": int(sample_rate),
        "duration_seconds": duration,
        "channels": channels,
        "frames": frame_count,
        "dtype": str(samples.dtype),
    }
    print(
        "Audio valid: {path} | {sample_rate} Hz | {duration_seconds:.2f} seconds | "
        "{channels} channel(s)".format(**info)
    )
    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Record or validate WAV audio input.")
    subparsers = parser.add_subparsers(dest="action", required=True)

    record_parser = subparsers.add_parser("record", help="Record from the microphone.")
    record_parser.add_argument("--duration", type=float, required=True, help="Seconds to record.")
    record_parser.add_argument("--output", required=True, help="Destination WAV file.")
    record_parser.add_argument("--sample-rate", type=int, default=DEFAULT_SAMPLE_RATE)
    record_parser.add_argument("--device", help="Optional sounddevice input device ID.")

    validate_parser = subparsers.add_parser("validate", help="Validate an uploaded WAV file.")
    validate_parser.add_argument("audio_file", help="Path to an existing WAV file.")
    args = parser.parse_args()

    try:
        if args.action == "record":
            device = int(args.device) if args.device is not None else None
            record_audio(args.duration, args.output, args.sample_rate, device)
        else:
            validate_audio_file(args.audio_file)
    except AudioCaptureError as exc:
        print(f"Audio capture error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
