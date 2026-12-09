"""Command-line interface for DramaSub."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .asr import transcribe_video
from .render import batch_translate_dir, concat_videos, translate_and_burn
from .subtitles import CAPTION_THEMES
from .utils import detect_hw_encoder, find_ffmpeg


def _cmd_doctor(_args) -> int:
    report = {"version": __version__, "python": sys.version.split()[0]}
    try:
        ffmpeg = find_ffmpeg()
        report["ffmpeg"] = ffmpeg
        report["encoder"] = detect_hw_encoder(ffmpeg)
    except Exception as exc:
        report["ffmpeg_error"] = str(exc)
    for mod in ("faster_whisper", "av", "numpy"):
        try:
            __import__(mod)
            report[f"pkg_{mod}"] = "ok"
        except Exception as exc:
            report[f"pkg_{mod}"] = f"missing ({exc})"
    print(json.dumps(report, indent=2))
    return 0 if "ffmpeg" in report else 1


def _cmd_transcribe(args) -> int:
    res = transcribe_video(
        video_path=Path(args.input),
        out_dir=Path(args.out_dir),
        model_size=args.model,
        language=args.source,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def _cmd_translate(args) -> int:
    out_path = Path(args.output) if args.output else Path(args.input).with_name(
        f"{Path(args.input).stem}_{args.target}.mp4"
    )
    res = translate_and_burn(
        input_video=Path(args.input),
        output_video=out_path,
        target_lang=args.target,
        source_lang=args.source,
        whisper_model=args.model,
        translator_backend=args.backend,
        layout=args.layout,
        caption_theme=args.theme,
        color_preset=args.color,
        top_banner=args.banner,
        blur_band=args.blur_band,
        blur_y_pct=args.blur_y,
        blur_h_pct=args.blur_h,
        speed=args.speed,
        hw_accel=not args.no_hw,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def _cmd_batch(args) -> int:
    res = batch_translate_dir(
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        workers=args.workers,
        target_lang=args.target,
        source_lang=args.source,
        whisper_model=args.model,
        translator_backend=args.backend,
        layout=args.layout,
        caption_theme=args.theme,
        color_preset=args.color,
        top_banner=args.banner,
        blur_band=args.blur_band,
        blur_y_pct=args.blur_y,
        blur_h_pct=args.blur_h,
        speed=args.speed,
        hw_accel=not args.no_hw,
    )
    print(json.dumps({"count": len(res), "results": res}, ensure_ascii=False, indent=2))
    return 0 if all(r.get("ok") for r in res) else 1


def _cmd_concat(args) -> int:
    out_resolved = Path(args.output).resolve()
    paths = []
    for raw in args.inputs:
        p = Path(raw)
        if p.is_dir():
            paths.extend(
                sorted(
                    x
                    for x in p.iterdir()
                    if x.suffix.lower() == ".mp4" and x.resolve() != out_resolved
                )
            )
        elif p.exists() and p.resolve() != out_resolved:
            paths.append(p)
    res = concat_videos(paths, Path(args.output), hw_accel=not args.no_hw)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dramasub",
        description="Local AI short-drama & vertical video translator with soft subtitle-band blur masking.",
    )
    parser.add_argument("--version", action="version", version=f"dramasub {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check FFmpeg, GPU encoder, and Python dependencies.")
    p_doc.set_defaults(func=_cmd_doctor)

    p_asr = sub.add_parser("transcribe", help="Transcribe a video locally to SRT, TXT, and JSON.")
    p_asr.add_argument("input", help="Path to input video")
    p_asr.add_argument("-o", "--out-dir", default="output/transcripts", help="Output directory")
    p_asr.add_argument("--model", default="base", help="Whisper model size (tiny/base/small/medium)")
    p_asr.add_argument("--source", default=None, help="Source language code (e.g. zh, ko, ja); auto if omitted")
    p_asr.set_defaults(func=_cmd_transcribe)

    def _add_render_flags(p):
        p.add_argument("--target", default="en", help="Target subtitle language (en, es, pt, ja, ko, zh-CN)")
        p.add_argument("--source", default=None, help="Source language hint for Whisper (auto-detect if omitted)")
        p.add_argument("--model", default="base", help="Whisper model size (tiny/base/small/medium)")
        p.add_argument("--backend", choices=["free", "openai"], default="free", help="Translator backend")
        p.add_argument("--layout", choices=["fullscreen_punch", "comic_frame", "cinematic_blur"], default="fullscreen_punch")
        p.add_argument("--theme", choices=list(CAPTION_THEMES.keys()), default="yellow_gold")
        p.add_argument("--color", choices=["neutral", "comic_pop", "cinema", "vibrant"], default="neutral")
        p.add_argument("--banner", default="", help="Optional top headline banner")
        p.add_argument("--blur-band", action="store_true", help="Soft-blur original hardcoded bottom subtitle band")
        p.add_argument("--blur-y", type=float, default=75.0, help="Blur band top Y position in %% (default 75)")
        p.add_argument("--blur-h", type=float, default=15.0, help="Blur band height in %% (default 15)")
        p.add_argument("--speed", type=float, default=1.0, help="Playback speed factor (0.8–1.5)")
        p.add_argument("--no-hw", action="store_true", help="Disable hardware GPU encoding")

    p_tr = sub.add_parser("translate", help="Transcribe, translate, blur original subs, and burn 9:16 captions.")
    p_tr.add_argument("input", help="Input video file")
    p_tr.add_argument("-o", "--output", default=None, help="Output MP4 path")
    _add_render_flags(p_tr)
    p_tr.set_defaults(func=_cmd_translate)

    p_batch = sub.add_parser("batch", help="Batch translate all episodes inside a folder.")
    p_batch.add_argument("input_dir", help="Folder of episode videos")
    p_batch.add_argument("-o", "--output-dir", default="output/translated", help="Output folder")
    p_batch.add_argument("--workers", type=int, default=2, help="Parallel workers (1-4)")
    _add_render_flags(p_batch)
    p_batch.set_defaults(func=_cmd_batch)

    p_cat = sub.add_parser("concat", help="Losslessly stitch rendered episodes into one compilation MP4.")
    p_cat.add_argument("inputs", nargs="+", help="Episode files or folder")
    p_cat.add_argument("-o", "--output", required=True, help="Output compilation MP4")
    p_cat.add_argument("--no-hw", action="store_true", help="Disable hardware GPU encoding on fallback")
    p_cat.set_defaults(func=_cmd_concat)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
