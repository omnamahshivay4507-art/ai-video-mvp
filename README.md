# AI Video Editing MVP (Auto Subtitles + Background Music)

This is a small **MVP** web app:
- Upload a video
- It generates **subtitles** using `faster-whisper`
- It **adds background music** (simple amix)
- Optionally **burns subtitles** into the output video
- Returns a **download link**

## Prerequisites
1) **FFmpeg** installed (`ffmpeg -version` should work).
2) Python 3.10+ recommended.
3) (Optional but helpful) A machine with AVX for faster-whisper CPU, or CUDA GPU.

## Setup
```bash
cd ai-video-mvp
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
```

> If `faster-whisper` pulls PyTorch/ONNXRuntime variants, install as prompted.
> If installation is heavy, you can switch to **openai-whisper** (update code accordingly).

## Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

Open: http://localhost:8000

## Add background music
Put your MP3s in `app/assets/` folder. Two placeholder files are referenced in the form:
- `lofi.mp3`
- `cinematic.mp3`

> Replace them with your own music files using the same names (or edit the select options in `templates/index.html`).

## Notes
- Subtitles are hard-burned only if you check the option.
- Without hard-burn, many players still show soft subtitles if you open the `.srt` file; this app defaults to hard-burn when enabled.
- This is a simple MVP: audio ducking is **not** true side-chain ducking; it simply lowers bg music volume via `amix`.
- Improve later with: scene-cut, noise reduction, style presets, cloud storage (S3), job queue (RQ/Celery), authentication.

## Folder structure
```
ai-video-mvp/
  app/
    main.py
    utils.py
    templates/
      index.html
    assets/
      lofi.mp3        # <- replace with your music
      cinematic.mp3   # <- replace with your music
  uploads/
  outputs/
  requirements.txt
  README.md
```
