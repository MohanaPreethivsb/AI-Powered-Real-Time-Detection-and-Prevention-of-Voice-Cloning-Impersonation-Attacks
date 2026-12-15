# AI-Powered-Real-Time-Detection-and-Prevention-of-Voice-Cloning-Impersonation-Attacks
# AI-Powered Real-Time Detection and Prevention of Voice Cloning Impersonation Attacks

A prototype system that analyses voice recordings to identify potential AI-generated or cloned voices, calculates impersonation risk, and alerts users about suspicious audio.

## Problem

AI-based voice cloning technology can imitate a person's voice with high accuracy. Attackers may misuse cloned voices for impersonation, fraudulent communication, and social engineering attacks. Traditional voice verification methods may not reliably identify synthetic voices.

## Proposed Solution

The proposed system captures or accepts audio recordings and processes them using audio signal processing techniques. It extracts important voice characteristics and uses an AI-based detection model to classify audio as genuine or potentially AI-generated.

A risk scoring mechanism evaluates the detection result and generates alerts for suspicious audio. Previous analysis results are stored and displayed through a dashboard to help users review potential voice impersonation attempts.

## Modules

| Module | Folder | Description |
|---|---|---|
| Audio Capture | `backend/` | Record voice through a microphone and accept audio files for analysis. |
| Audio Preprocessing | `backend/` | Normalize audio, remove unwanted noise, and prepare audio for feature extraction. |
| Voice Feature Extraction | `ai_model/` | Extract MFCC, pitch, frequency, and other relevant audio features. |
| AI-Based Voice Detection | `ai_model/` | Analyse extracted features and classify genuine and AI-generated voices. |
| Risk Scoring | `backend/` | Calculate a risk score based on the voice detection result. |
| Alert and Prevention | `backend/` | Generate warnings when suspicious or potentially cloned audio is detected. |
| History and Dashboard | `frontend/` | Display analysis results, alerts, and previous detection history. |

## Tech Stack

Python, React.js, FastAPI, PyTorch, Librosa, SoundDevice, SoundFile, PostgreSQL

## Project Status

- [x] Audio Capture Module — Implemented and basic testing completed.
- [ ] Audio Preprocessing Module
- [ ] Voice Feature Extraction Module
- [ ] AI-Based Voice Detection Module
- [ ] Risk Scoring Module
- [ ] Alert and Prevention Module
- [ ] History and Dashboard Module

**Current Progress:** The Audio Capture Module is implemented. Microphone recording and WAV file validation have been tested successfully. All 3 automated unit tests passed. Remaining modules are under development.

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install the required dependencies:

```bash
pip install -r backend/requirements.txt
```

## Run Audio Capture Module

Record audio using the system microphone:

```bash
python -m backend.audio_capture record --duration 5 --output dataset/sample.wav
```

Validate an existing WAV audio file:

```bash
python -m backend.audio_capture validate dataset/sample.wav
```

## Run Tests

```bash
python -m unittest discover -s tests -p "test_audio_capture.py"
```

## Dataset

Audio recordings and datasets will be used for testing and training the voice detection model. Personal microphone recordings are excluded from the public repository.
