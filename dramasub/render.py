"""Hardware-accelerated 9:16 video translation, soft subtitle-band blur masking, and batch concat."""
from __future__ import annotations

import concurrent.futures
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .asr import transcribe_video
from .subtitles import build_ass_subtitles, write_srt
from .translator import translate_lines_batch
from .utils import detect_hw_encoder, find_ffmpeg, get_media_info

COLOR_PRESETS = {
    "neutral": (1.01, 1.02, 0.0),
    "comic_pop": (1.06, 1.15, 0.015),
    "cinema": (1.10, 1.05, -0.02),
    "vibrant": (1.08, 1.22, 0.02),
}


def _escape_ass_path(path: Path) -> str:
    s = str(path.resolve())
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def _encoder_args(encoder: str) -> List[str]:
    if encoder == "h264_videotoolbox":
        return ["-c:v", "h264_videotoolbox", "-b:v", "4500k", "-maxrate", "6000k", "-allow_sw", "1"]
    if encoder == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", "p4", "-b:v", "4500k"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"]


def render_vertical_video(
    input_video: Path,
    output_video: Path,
    ass_path: Optional[Path] = None,
    layout: str = "fullscreen_punch",
    color_preset: str = "neutral",
    speed: float = 1.0,
    blur_band: bool = False,
    blur_y_pct: float = 75.0,
    blur_h_pct: float = 15.0,
    sharpen: bool = False,
    hw_accel: bool = True,
) -> Dict:
    """Render 1080x1920 30fps MP4 with optional soft subtitle-band blur mask and burned-in ASS captions."""
    ffmpeg = find_ffmpeg()
    output_video.parent.mkdir(parents=True, exist_ok=True)
    info = get_media_info(input_video)
    src_has_audio = info["has_audio"]
    spd = max(0.80, min(1.50, float(speed)))
    target_dur = info["duration"] / spd

    contrast, sat, bright = COLOR_PRESETS.get(color_preset, COLOR_PRESETS["neutral"])
    pre_ops = [f"setpts=PTS/{spd}", f"eq=contrast={contrast}:saturation={sat}:brightness={bright}"]
    if sharpen:
        pre_ops.append("unsharp=5:5:0.45:5:5:0.0")
    pre_chain = ",".join(pre_ops)

    if layout == "comic_frame":
        vf_core = (
            f"[0:v]{pre_chain},split=2[bg0][fg0];"
            "[bg0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:8,eq=brightness=-0.16[bg];"
            "[fg0]scale=1020:1180:force_original_aspect_ratio=decrease,pad=iw+16:ih+16:8:8:color=#1C2029[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2-20,fps=30,format=yuv420p[vbase]"
        )
    elif layout == "cinematic_blur":
        vf_core = (
            f"[0:v]{pre_chain},split=2[bg0][fg0];"
            "[bg0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:6,eq=brightness=-0.12[bg];"
            "[fg0]scale=1040:1040:force_original_aspect_ratio=decrease[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2-40,fps=30,format=yuv420p[vbase]"
        )
    else:
        vf_core = (
            f"[0:v]{pre_chain},"
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,fps=30,format=yuv420p[vbase]"
        )

    if blur_band:
        by = int(round(1920 * max(50.0, min(88.0, blur_y_pct)) / 100.0))
        bh = int(round(1920 * max(6.0, min(28.0, blur_h_pct)) / 100.0))
        bh = min(bh, 1920 - by)
        blur_stage = (
            f";[vbase]split=2[vm][vb];"
            f"[vb]crop=1080:{bh}:0:{by},boxblur=22:6[vbl];"
            f"[vm][vbl]overlay=0:{by}[vclean]"
        )
        last_v = "[vclean]"
    else:
        blur_stage = ""
        last_v = "[vbase]"

    if ass_path and ass_path.exists():
        esc = _escape_ass_path(ass_path)
        vfilter = f"{vf_core}{blur_stage};{last_v}ass='{esc}'[vout]"
    else:
        vfilter = f"{vf_core}{blur_stage};{last_v}null[vout]"

    if src_has_audio:
        afilter = f"[0:a]atempo={spd},aresample=44100[aout]"
    else:
        afilter = f"anullsrc=r=44100:cl=stereo,atrim=0:{target_dur:.2f}[aout]"

    encoder = detect_hw_encoder(ffmpeg) if hw_accel else "libx264"
    cmd = (
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(input_video),
            "-filter_complex", f"{vfilter};{afilter}",
            "-map", "[vout]",
            "-map", "[aout]",
            "-map_metadata", "-1",
            "-pix_fmt", "yuv420p",
            "-r", "30",
        ]
        + _encoder_args(encoder)
        + ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(output_video)]
    )

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0 and encoder != "libx264":
        return render_vertical_video(
            input_video=input_video,
            output_video=output_video,
            ass_path=ass_path,
            layout=layout,
            color_preset=color_preset,
            speed=speed,
            blur_band=blur_band,
            blur_y_pct=blur_y_pct,
            blur_h_pct=blur_h_pct,
            sharpen=sharpen,
            hw_accel=False,
        )
    if proc.returncode != 0:
        return {"ok": False, "error": proc.stderr.strip()[:500]}

    out_info = get_media_info(output_video)
    return {
        "ok": True,
        "input": str(input_video),
        "output": str(output_video),
        "encoder": encoder,
        "duration": round(out_info["duration"], 2),
        "size_mb": round(output_video.stat().st_size / (1024 * 1024), 2),
    }


def translate_and_burn(
    input_video: Path,
    output_video: Path,
    target_lang: str = "en",
    source_lang: Optional[str] = None,
    whisper_model: str = "base",
    translator_backend: str = "free",
    layout: str = "fullscreen_punch",
    caption_theme: str = "yellow_gold",
    color_preset: str = "neutral",
    top_banner: str = "",
    blur_band: bool = True,
    blur_y_pct: float = 75.0,
    blur_h_pct: float = 15.0,
    speed: float = 1.0,
    hw_accel: bool = True,
) -> Dict:
    """Full pipeline: ASR -> Translate -> ASS/SRT -> Soft Blur Mask + 9:16 Burn-in."""
    work_dir = output_video.parent / "_dramasub_tmp" / output_video.stem
    work_dir.mkdir(parents=True, exist_ok=True)

    asr_res = transcribe_video(
        video_path=input_video,
        out_dir=work_dir,
        model_size=whisper_model,
        language=source_lang,
    )
    segments = asr_res.get("segments", [])
    raw_lines = [s["text"] for s in segments]

    if raw_lines:
        translated = translate_lines_batch(
            raw_lines,
            target_lang=target_lang,
            source_lang=source_lang or "auto",
            backend=translator_backend,
        )
    else:
        translated = []

    cues: List[Tuple[float, float, str]] = [
        (seg["start"] / speed, seg["end"] / speed, txt)
        for seg, txt in zip(segments, translated)
    ]

    srt_out = output_video.with_suffix(f".{target_lang}.srt")
    ass_out = work_dir / f"{output_video.stem}.{target_lang}.ass"
    write_srt(cues, srt_out)
    build_ass_subtitles(
        cues=cues,
        out_ass=ass_out,
        target_lang=target_lang,
        top_banner=top_banner,
        caption_theme=caption_theme,
    )

    render_res = render_vertical_video(
        input_video=input_video,
        output_video=output_video,
        ass_path=ass_out,
        layout=layout,
        color_preset=color_preset,
        speed=speed,
        blur_band=blur_band,
        blur_y_pct=blur_y_pct,
        blur_h_pct=blur_h_pct,
        hw_accel=hw_accel,
    )
    render_res.update(
        {
            "detected_language": asr_res.get("language"),
            "target_lang": target_lang,
            "cue_count": len(cues),
            "srt_path": str(srt_out),
        }
    )
    return render_res


def batch_translate_dir(
    input_dir: Path,
    output_dir: Path,
    workers: int = 2,
    **kwargs,
) -> List[Dict]:
    """Batch translate all video files inside a directory in sorted episode order."""
    exts = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
    videos = sorted(p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in exts)
    output_dir.mkdir(parents=True, exist_ok=True)
    if not videos:
        return []

    def _run_one(vp: Path) -> Dict:
        out_path = output_dir / f"{vp.stem}_{kwargs.get('target_lang', 'en')}.mp4"
        return translate_and_burn(input_video=vp, output_video=out_path, **kwargs)

    results: List[Dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 4))) as pool:
        futs = [pool.submit(_run_one, vp) for vp in videos]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())
    results.sort(key=lambda r: r.get("input", ""))
    return results


def concat_videos(video_paths: List[Path], output_video: Path, hw_accel: bool = True) -> Dict:
    """Losslessly stitch normalized vertical episodes into a single binge compilation."""
    if not video_paths:
        return {"ok": False, "error": "no_videos_to_concat"}
    ffmpeg = find_ffmpeg()
    output_video.parent.mkdir(parents=True, exist_ok=True)
    list_file = output_video.parent / "_dramasub_tmp" / f"{output_video.stem}_concat.txt"
    list_file.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    for vp in video_paths:
        safe = str(vp.resolve()).replace("'", "'\\''")
        lines.append(f"file '{safe}'")
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy", "-movflags", "+faststart", str(output_video),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        enc = detect_hw_encoder(ffmpeg) if hw_accel else "libx264"
        cmd2 = (
            [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-map_metadata", "-1",
            ]
            + _encoder_args(enc)
            + ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(output_video)]
        )
        proc = subprocess.run(cmd2, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        return {"ok": False, "error": proc.stderr.strip()[:400]}

    info = get_media_info(output_video)
    return {
        "ok": True,
        "output": str(output_video),
        "episode_count": len(video_paths),
        "duration": round(info["duration"], 2),
        "size_mb": round(output_video.stat().st_size / (1024 * 1024), 2),
    }
