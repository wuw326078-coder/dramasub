"""Local ASR transcription via faster-whisper + FFmpeg 16kHz PCM pipe."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from .utils import find_ffmpeg


def format_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, msec = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{msec:03d}"


def decode_audio_16k(video_path: Path, ffmpeg_bin: Optional[str] = None) -> np.ndarray:
    """Decode any media file to 16kHz mono float32 PCM via FFmpeg."""
    ffmpeg = ffmpeg_bin or find_ffmpeg()
    cmd = [
        ffmpeg,
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "f32le",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=300)
    if proc.returncode != 0 or not proc.stdout:
        return np.zeros(0, dtype=np.float32)
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def transcribe_video(
    video_path: Path,
    out_dir: Path,
    model_size: str = "base",
    language: Optional[str] = None,
    device: str = "cpu",
    compute_type: str = "int8",
) -> Dict:
    """Run local faster-whisper transcription and emit SRT, TXT, and JSON files."""
    from faster_whisper import WhisperModel

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = video_path.stem
    audio_np = decode_audio_16k(video_path)

    srt_path = out_dir / f"{stem}.srt"
    txt_path = out_dir / f"{stem}.txt"
    json_path = out_dir / f"{stem}.json"

    if audio_np.size < 1600:
        srt_path.write_text("", encoding="utf-8")
        txt_path.write_text("", encoding="utf-8")
        json_path.write_text(
            json.dumps(
                {"video": str(video_path), "language": "unknown", "duration": 0.0, "segments": []},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return {
            "ok": True,
            "video": str(video_path),
            "language": "unknown",
            "duration": 0.0,
            "segments": [],
            "srt_path": str(srt_path),
            "txt_path": str(txt_path),
            "json_path": str(json_path),
        }

    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments_iter, info = model.transcribe(
        audio_np,
        language=language,
        vad_filter=True,
        beam_size=3,
    )

    segments: List[Dict] = []
    srt_lines: List[str] = []
    plain_lines: List[str] = []

    for idx, seg in enumerate(segments_iter, start=1):
        text = seg.text.strip()
        if not text:
            continue
        segments.append(
            {
                "id": idx,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": text,
            }
        )
        srt_lines.append(
            f"{idx}\n{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}\n{text}\n"
        )
        plain_lines.append(text)

    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    txt_path.write_text("\n".join(plain_lines), encoding="utf-8")
    meta = {
        "video": str(video_path),
        "language": info.language,
        "duration": round(float(info.duration), 2),
        "segment_count": len(segments),
        "segments": segments,
    }
    json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "ok": True,
        "video": str(video_path),
        "language": info.language,
        "duration": round(float(info.duration), 2),
        "segments": segments,
        "srt_path": str(srt_path),
        "txt_path": str(txt_path),
        "json_path": str(json_path),
    }
