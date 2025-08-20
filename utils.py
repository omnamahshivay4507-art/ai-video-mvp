import os
import subprocess
from typing import Optional

def run(cmd: list[str]) -> None:
    print("RUN:", " ".join(cmd))
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout)

def ffmpeg_extract_audio(input_path: str, out_wav: str) -> None:
    run([
        "ffmpeg","-y",
        "-i", input_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        out_wav
    ])

def write_srt(segments, srt_path: str) -> None:
    def to_srt_time(t: float) -> str:
        h = int(t // 3600); t -= h*3600
        m = int(t // 60); t -= m*60
        s = int(t); ms = int((t - s) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            f.write(f"{i}\n")
            f.write(f"{to_srt_time(seg.start)} --> {to_srt_time(seg.end)}\n")
            f.write(seg.text.strip().replace("\n"," ") + "\n\n")

def ffmpeg_mux_with_music(input_video: str, music_path: Optional[str], out_video: str, burn_subs: bool, srt_path: str) -> None:
    if music_path and os.path.exists(music_path):
        # Simple background mix (no true ducking)
        if burn_subs:
            cmd = [
                "ffmpeg","-y",
                "-i", input_video,
                "-i", music_path,
                "-filter_complex", "[1:a]volume=0.15[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-vf", f"subtitles={srt_path}:force_style='Fontsize=24,Outline=1'",
                "-map", "0:v",
                "-map", "[aout]",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "18",
                "-c:a", "aac",
                "-b:a", "192k",
                out_video
            ]
        else:
            cmd = [
                "ffmpeg","-y",
                "-i", input_video,
                "-i", music_path,
                "-filter_complex", "[1:a]volume=0.15[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "0:v",
                "-map", "[aout]",
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                out_video
            ]
    else:
        # No music branch
        if burn_subs:
            cmd = [
                "ffmpeg","-y",
                "-i", input_video,
                "-vf", f"subtitles={srt_path}:force_style='Fontsize=24,Outline=1'",
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "18",
                "-c:a", "aac",
                "-b:a", "192k",
                out_video
            ]
        else:
            # Just copy video and audio
            cmd = [
                "ffmpeg","-y",
                "-i", input_video,
                "-c:v", "copy",
                "-c:a", "copy",
                out_video
            ]
    run(cmd)
