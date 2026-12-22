# 🎤 AI Karaoke Maker

A Streamlit web app that uses **Demucs** to split an uploaded song into:
- **Vocals** — the isolated singer / vocal stem
- **Instrumental** — the accompaniment with vocals removed, suitable as a karaoke backing track

## Features

- Upload MP3, WAV, FLAC, M4A, OGG, and AIFF audio
- AI source separation using the high-quality Demucs `htdemucs` model
- Preview both output stems in the browser
- Download vocals and instrumental as WAV
- Adjustable model, shifts, and overlap settings

## Run locally

Python 3.10 is recommended.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1

# macOS / Linux:
source .venv/bin/activate

# 2. Install FFmpeg
# Windows: install FFmpeg and add its bin folder to PATH
# Ubuntu/Debian: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg

# 3. Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Start the app
streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository, for example `AI-Karaoke-Maker`.
2. Upload all files and folders from this project to the repository root.
3. Open [Streamlit Community Cloud](https://share.streamlit.io/).
4. Connect GitHub and choose your repository.
5. Set **Main file path** to `app.py`.
6. Deploy. The `packages.txt`, `requirements.txt`, and `runtime.txt` files provide deployment configuration.

### Important deployment limitations

Demucs uses PyTorch and downloads model weights the first time it runs. This is a relatively large dependency and can exceed the RAM, disk, or build-time limits of free hosting. A first deployment may fail or processing may be too slow for long audio files. If this happens, use a machine with more memory or deploy the processing backend to a suitable CPU/GPU service and keep Streamlit as the front end.

For a first public demo, test with a short audio clip (around 1–3 minutes). There is no guarantee that every file or length will fit the hosting resource limits.

## Model notes

- `htdemucs` is the default general-purpose model.
- `htdemucs_ft` is an alternative fine-tuned model and may be slower / more resource intensive.
- Increasing shifts can improve separation in some cases but increases processing time.
- Source separation is not perfect; backing vocals, reverb, and instruments that resemble voices can leak between stems.

## Privacy and responsible use

The app processes audio in a temporary server directory and does not intentionally save uploads after the session finishes. Hosting providers may have their own infrastructure logs and retention behavior. Do not upload private recordings or content you do not have permission to process. Only process audio you own or are authorized to use.

## Project structure

```text
AI-Karaoke-Maker/
├── app.py
├── requirements.txt
├── packages.txt
├── runtime.txt
├── README.md
├── .gitignore
└── utils/
    ├── __init__.py
    └── audio_processor.py
```

## License

This project is provided as a starter template. Check the licenses of Demucs, its model weights, and any audio you process before commercial use.
