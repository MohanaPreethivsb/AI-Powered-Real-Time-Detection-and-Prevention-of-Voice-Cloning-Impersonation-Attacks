# Audio Modules

The backend contains an Audio Capture, Audio Preprocessing, and Voice Feature Extraction Module.
Capture records/validates WAV input. Preprocessing converts WAV input to mono,
resamples to 16 kHz, applies gentle spectral noise reduction, trims silence,
normalizes volume and saves a WAV file. Neither module performs voice feature
extraction or voice-cloning detection.

## Extract voice features (Module 3)

Pass a preprocessed WAV file from Module 2 and choose a JSON destination:

```powershell
python -m backend.voice_feature_extraction dataset/processed.wav --output dataset/features.json
```

The JSON has a versioned schema with audio metadata (`sample_rate`,
`duration_seconds`, `channels`, and `frames`) and a `features` object. MFCC
contains 13 coefficient means and standard deviations. Pitch is summarized in
Hz over energetic voiced frames; when no voiced frames are detected its mean
and standard deviation are `0.0` and `voiced_frames` is `0`. Spectral centroid,
spectral bandwidth, zero crossing rate, and RMS energy each contain `mean` and
`std`. This module reports acoustic measurements only and does not classify or
score audio.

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

## Preprocess a WAV file

```powershell
python -m backend.audio_preprocessing dataset/uploaded.wav --output dataset/processed.wav
```

The output is mono PCM WAV at 16,000 Hz. Use `--sample-rate` to choose another
output rate or `--top-db` to adjust the silence trimming threshold (default 30).
Input and output must use the `.wav` extension.

## Basic tests

From the project root:

```powershell
python -m unittest discover -s tests -p "test_audio_capture.py"
python -m unittest discover -s tests -p "test_audio_preprocessing.py"
python -m unittest discover -s tests -p "test_voice_feature_extraction.py"
python -m unittest discover -s tests
```

Tests use generated WAV samples and do not require microphone access.
