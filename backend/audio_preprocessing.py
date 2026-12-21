"""Prepare WAV audio for later analysis; no voice analysis is performed here."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import librosa
import numpy as np
import soundfile as sf


DEFAULT_SAMPLE_RATE = 16_000
TARGET_PEAK = 0.98


class AudioPreprocessingError(Exception):
    """Raised when a WAV file cannot be preprocessed or saved."""


def _reduce_noise(samples: np.ndarray, sample_rate: int) -> np.ndarray:
    """Apply gentle spectral subtraction using the quietest frames as noise.

    The low 20th percentile magnitude in each frequency bin acts as a simple
    noise estimate. A soft floor avoids abruptly deleting speech components.
    """
    if samples.size < 2:
        return samples
    spectrum = librosa.stft(samples.astype(np.float32), n_fft=512, hop_length=128)
    magnitude, phase = np.abs(spectrum), np.angle(spectrum)
    noise = np.percentile(magnitude, 20, axis=1, keepdims=True)
    cleaned = np.maximum(magnitude - 1.5 * noise, 0.15 * magnitude)
    result = librosa.istft(cleaned * np.exp(1j * phase), hop_length=128, length=len(samples))
    return result.astype(np.float32)


def preprocess_audio(
    input_path: str,
    output_path: str,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    top_db: float = 30.0,
) -> Path:
    """Convert a WAV input to cleaned, normalized mono WAV and return its path."""
    source = Path(input_path).expanduser()
    destination = Path(output_path).expanduser()
    if source.suffix.lower() != ".wav":
        raise AudioPreprocessingError("Input audio must be a WAV file (.wav).")
    if destination.suffix.lower() != ".wav":
        raise AudioPreprocessingError("Output file must use the .wav extension.")
    if not source.is_file():
        raise AudioPreprocessingError("Input file does not exist: {}".format(source))
    if not isinstance(sample_rate, int) or sample_rate <= 0:
        raise AudioPreprocessingError("Sample rate must be a positive integer.")
    if not np.isfinite(top_db) or top_db <= 0:
        raise AudioPreprocessingError("Silence threshold must be a positive number.")

    try:
        audio, original_rate = sf.read(str(source), dtype="float32", always_2d=True)
    except Exception as exc:
        raise AudioPreprocessingError("Could not read WAV file '{}': {}".format(source, exc)) from exc
    if audio.size == 0 or audio.shape[0] == 0:
        raise AudioPreprocessingError("Audio file is empty.")
    if not np.isfinite(audio).all():
        raise AudioPreprocessingError("Audio file contains invalid sample values.")

    # SoundFile returns [frames, channels]; averaging channels produces mono.
    mono = np.mean(audio, axis=1, dtype=np.float32)
    if original_rate != sample_rate:
        mono = librosa.resample(mono, orig_sr=original_rate, target_sr=sample_rate)
    mono = _reduce_noise(mono, sample_rate)

    if mono.size:
        trimmed, _ = librosa.effects.trim(mono, top_db=top_db)
        mono = trimmed if trimmed.size else mono[:1]
    peak = float(np.max(np.abs(mono))) if mono.size else 0.0
    if peak > 0:
        mono = mono * (TARGET_PEAK / peak)
    mono = np.clip(mono, -1.0, 1.0).astype(np.float32)
    if mono.size == 0:
        raise AudioPreprocessingError("Audio contains no samples after preprocessing.")

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(destination), mono, sample_rate, format="WAV", subtype="PCM_16")
    except (OSError, RuntimeError, ValueError) as exc:
        raise AudioPreprocessingError("Could not save WAV file '{}': {}".format(destination, exc)) from exc
    return destination.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description="Preprocess a WAV file for later audio analysis.")
    parser.add_argument("input_file", help="Source WAV file.")
    parser.add_argument("--output", required=True, help="Destination WAV file.")
    parser.add_argument("--sample-rate", type=int, default=DEFAULT_SAMPLE_RATE)
    parser.add_argument("--top-db", type=float, default=30.0, help="Silence trim threshold in dB.")
    args = parser.parse_args()
    try:
        path = preprocess_audio(args.input_file, args.output, args.sample_rate, args.top_db)
    except AudioPreprocessingError as exc:
        print("Audio preprocessing error: {}".format(exc), file=sys.stderr)
        return 1
    print("Preprocessed WAV saved to: {}".format(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
