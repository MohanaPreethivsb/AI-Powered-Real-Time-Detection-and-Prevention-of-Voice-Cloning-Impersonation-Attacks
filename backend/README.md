# Audio Capture Module

This module records mono microphone audio to WAV and validates an existing WAV
file for use by a future preprocessing module. It does not detect voice cloning.

## Install

From the project root, create/activate a virtual environment if desired, then run:

```powershell
python -m pip install -r backend/requirements.txt
```

Microphone capture requires an available input device and the operating system's
microphone permission. SoundDevice device IDs can be listed with
`python -m sounddevice`.

## Record a short sample

```powershell
python -m backend.audio_capture record --duration 5 --output dataset/sample.wav
```

The sample rate defaults to 16,000 Hz. Set it explicitly with
`--sample-rate 16000`; choose an input device with `--device ID` if needed. The
command prints the recording status and absolute WAV path.

## Validate an uploaded WAV file

An uploaded file can be placed in the project, then checked by its path:

```powershell
python -m backend.audio_capture validate dataset/uploaded.wav
```

Validation reports its location, sample rate, duration, channel count, and
frame count. It confirms that Librosa can decode the file and that it contains
valid, non-empty samples; it does not resample or modify the upload.

## Basic tests

From the project root:

```powershell
python -m unittest discover -s tests -p "test_audio_capture.py"
```

Tests use generated WAV samples and do not require microphone access.
