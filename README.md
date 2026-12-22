# AI-Powered-Real-Time-Detection-and-Prevention-of-Voice-Cloning-Impersonation-Attacks

An intelligent voice security system designed to identify potential voice cloning and impersonation attacks using audio analysis and AI-based detection techniques.

## Problem Statement

The advancement of AI-powered voice cloning technology has increased the risk of voice impersonation, fraudulent communication, and identity misuse. Identifying cloned voices through ordinary listening is becoming increasingly difficult.

## Proposed Solution

This project aims to develop an AI-powered voice security system that captures audio, preprocesses the recording, extracts important voice features, and analyses audio characteristics to identify potential voice cloning and impersonation attacks.

## Modules

| S.No | Module Name | Description |
|---|---|---|
| 1 | Audio Capture Module | Captures audio through a microphone and validates the recorded audio. |
| 2 | Audio Preprocessing Module | Performs noise reduction, resampling, normalization, and silence removal. |
| 3 | Voice Feature Extraction Module | Extracts MFCC, pitch, spectral, zero-crossing rate, and RMS energy features. |
| 4 | AI-Based Voice Detection Module | Establishes the AI-based voice detection module structure and prepares the feature-based detection workflow. |
| 5 | Risk Scoring Module | Calculates the risk level based on voice detection results. |
| 6 | Alert and Prevention Module | Generates alerts for suspicious voice recordings. |
| 7 | History and Dashboard Module | Displays detection history and system results through a dashboard. |

## Tech Stack

- **Programming Language:** Python
- **Frontend:** React.js
- **Backend:** FastAPI
- **Machine Learning:** Scikit-learn, PyTorch
- **Audio Processing:** Librosa, SoundDevice, SoundFile
- **Database:** PostgreSQL
- **Tools:** VS Code, Git, GitHub

## Project Status

- [x] Audio Capture Module
- [x] Audio Preprocessing Module
- [x] Voice Feature Extraction Module
- [x] AI-Based Voice Detection Module
- [ ] Risk Scoring Module
- [ ] Alert and Prevention Module
- [ ] History and Dashboard Module

**Current Progress:** Initial project setup, Audio Capture Module, Audio Preprocessing Module, Voice Feature Extraction Module, and the initial AI-Based Voice Detection Module implementation have been completed. All 11 existing unit tests are passing. Dataset integration and model training will be carried out in the next stage. Other modules are under development.

## Project Structure

```text
project/
│
├── ai_model/
│
├── backend/
│   ├── audio_capture.py
│   ├── audio_preprocessing.py
│   ├── voice_feature_extraction.py
│   ├── README.md
│   └── requirements.txt
│
├── dataset/
│   ├── genuine/
│   ├── ai_generated/
│   └── asvspoof2019/
│
├── docs/
│
├── frontend/
│
├── tests/
│   ├── test_audio_capture.py
│   ├── test_audio_preprocessing.py
│   └── test_voice_feature_extraction.py
│
├── .gitignore
└── README.md
```

## Setup

1. Clone the repository:

```bash
git clone https://github.com/MohanaPreethivsb/AI-Powered-Real-Time-Detection-and-Prevention-of-Voice-Cloning-Impersonation-Attacks.git
```

2. Navigate to the project folder:

```bash
cd AI-Powered-Real-Time-Detection-and-Prevention-of-Voice-Cloning-Impersonation-Attacks
```

3. Create and activate a virtual environment.

4. Install the required dependencies:

```bash
pip install -r backend/requirements.txt
```

## Running the Modules

**Audio Capture:**

```bash
python -m backend.audio_capture record --duration 5 --output dataset/sample.wav
```

**Audio Validation:**

```bash
python -m backend.audio_capture validate dataset/sample.wav
```

**Audio Preprocessing:**

```bash
python -m backend.audio_preprocessing dataset/sample.wav --output dataset/processed.wav
```

**Voice Feature Extraction:**

```bash
python -m backend.voice_feature_extraction dataset/processed.wav --output dataset/features.json
```

## Testing

Run all unit tests:

```bash
python -m unittest discover -s tests
```

**Test Result:** 11 tests passed successfully.

## Future Scope

- Train and improve the voice detection model using genuine and AI-generated voice datasets.
- Improve detection accuracy using advanced machine learning techniques.
- Implement risk scoring and suspicious voice alerts.
- Develop a user-friendly dashboard to display detection results and history.

## Note

This project is developed for academic purposes. Detection results are intended to support human review and should not be treated as definitive proof of a speaker's identity.
