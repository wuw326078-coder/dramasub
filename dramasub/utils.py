"""Cross-platform utilities for FFmpeg discovery, hardware encoder detection, and media inspection."""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Optional


def find_ffmpeg() -> str:
    """Locate an ffmpeg binary across PATH and common user install locations."""
    env_bin = os.environ.get("DRAMASUB_FFMPEG") or os.environ.get("FFMPEG_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin

    found = shutil.which("ffmpeg")
    if found:
        return found

    candidates = [
        Path.home() / ".local" / "bin" / "ffmpeg",
        Path("/opt/homebrew/bin/ffmpeg"),
        Path("/usr/local/bin/ffmpeg"),
        Path("/usr/bin/ffmpeg"),
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)
    raise FileNotFoundError(
        "FFmpeg not found. Install it via `brew install ffmpeg` (macOS), "
        "`apt install ffmpeg` (Ubuntu), or set DRAMASUB_FFMPEG=/path/to/ffmpeg."
    )


def detect_hw_encoder(ffmpeg_bin: Optional[str] = None) -> str:
    """Detect best available H.264 encoder (Apple VideoToolbox > NVIDIA NVENC > libx264)."""
    ffmpeg = ffmpeg_bin or find_ffmpeg()
    try:
        out = subprocess.run(
            [ffmpeg, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout
    except Exception:
        return "libx264"

    sys_name = platform.system().lower()
    if sys_name == "darwin" and "h264_videotoolbox" in out:
        return "h264_videotoolbox"
    if "h264_nvenc" in out:
        return "h264_nvenc"
    return "libx264"


def get_proxy_url() -> Optional[str]:
    """Read standard proxy env vars (HTTPS_PROXY / HTTP_PROXY) without hardcoded ports."""
    for key in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        val = os.environ.get(key, "").strip()
        if val:
            return val
    return None


def get_media_info(path: Path) -> Dict:
    """Inspect video duration, resolution, and audio presence using PyAV."""
    import av

    dur = 10.0
    has_audio = False
    width = 0
    height = 0
    with av.open(str(path)) as container:
        if container.duration is not None:
            dur = max(0.1, container.duration / 1_000_000.0)
        for stream in container.streams:
            if stream.type == "audio":
                has_audio = True
            elif stream.type == "video":
                width = getattr(stream, "width", 0) or 0
                height = getattr(stream, "height", 0) or 0
                if dur == 10.0 and stream.duration and stream.time_base:
                    dur = max(0.1, float(stream.duration * stream.time_base))
    return {
        "duration": round(dur, 3),
        "has_audio": has_audio,
        "width": width,
        "height": height,
    }
