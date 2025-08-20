import os
import uuid
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from faster_whisper import WhisperModel

from .utils import ffmpeg_extract_audio, write_srt, ffmpeg_mux_with_music

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE_DIR)
UPLOAD_DIR = os.path.join(ROOT, "uploads")
OUT_DIR = os.path.join(ROOT, "outputs")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

app = FastAPI()

# Static for assets (music files)
app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Lazy global model (smaller model for CPU; change to 'medium' or 'large-v3' later)
MODEL = None

def get_model():
    global MODEL
    if MODEL is None:
        # Use small model for speed; change device="cuda" if you have GPU
        MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    return MODEL

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/process")
async def process_video(
    video: UploadFile = File(...),
    music: str = Form(default=""),
    burn_subs: str = Form(default="false")
):
    burn = (burn_subs.lower() == "true")

    # Save upload
    uid = str(uuid.uuid4())[:8]
    in_path = os.path.join(UPLOAD_DIR, f"{uid}_{video.filename}")
    with open(in_path, "wb") as f:
        f.write(await video.read())

    # Extract mono wav for transcription
    wav_path = os.path.join(UPLOAD_DIR, f"{uid}.wav")
    ffmpeg_extract_audio(in_path, wav_path)

    # Transcribe
    model = get_model()
    segments, info = model.transcribe(wav_path, vad_filter=True)
    srt_path = os.path.join(UPLOAD_DIR, f"{uid}.srt")
    write_srt(segments, srt_path)

    # Choose music file if provided
    music_path = os.path.join(ASSETS_DIR, music) if music else None

    # Produce final video
    out_path = os.path.join(OUT_DIR, f"edited_{uid}.mp4")
    ffmpeg_mux_with_music(in_path, music_path, out_path, burn, srt_path)

    # Serve link
    download_url = f"/download/{os.path.basename(out_path)}"
    return JSONResponse({"download": download_url})

@app.get("/download/{fname}")
def download(fname: str):
    path = os.path.join(OUT_DIR, fname)
    if not os.path.exists(path):
        return JSONResponse({"error": "file not found"}, status_code=404)
    return FileResponse(path, media_type="video/mp4", filename=fname)
