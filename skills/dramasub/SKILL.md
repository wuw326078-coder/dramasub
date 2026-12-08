---
name: dramasub
description: Translate and localize vertical short dramas and 9:16 videos locally using Whisper ASR, soft Gaussian blur masking for hardcoded source subtitles, styled burned-in ASS captions, and lossless episode compilation. Use when the user asks to translate, subtitle, dub, clean hardcoded subtitles from, or batch-process TikTok/Reels/Shorts/C-drama videos locally.
---

# DramaSub — Local Short-Drama & Vertical Video Localization Skill

Use this skill whenever the user needs to transcribe, translate, mask hardcoded bottom subtitles, burn mobile-styled 9:16 captions, or stitch vertical video episodes locally without cloud SaaS fees.

## Prerequisites Check

Always verify environment readiness first:

```bash
dramasub doctor
```

Confirm `"ffmpeg"` is present and note `"encoder"` (`h264_videotoolbox` on macOS Apple Silicon, `h264_nvenc` on NVIDIA GPUs, or `libx264` CPU fallback).

## Core Workflows

### 1. Single Episode Localization (with Hard-Sub Blur Mask)
Use `--blur-band` whenever the source video already has burned-in subtitles (common in Chinese, Korean, or Japanese vertical dramas) so faces are never cropped:

```bash
dramasub translate "<input.mp4>" \
  -o "<output_en.mp4>" \
  --source zh \
  --target en \
  --blur-band \
  --blur-y 75 \
  --blur-h 15 \
  --theme yellow_gold
```

### 2. Batch Season Processing
For folders containing multiple episodes (`ep01.mp4`, `ep02.mp4`, ...):

```bash
dramasub batch "<input_dir>" \
  -o "<output_dir>" \
  --source zh \
  --target en \
  --blur-band \
  --workers 2
```

### 3. Binge-Watch Compilation Stitch
Combine rendered `1080x1920@30fps` episodes losslessly:

```bash
dramasub concat "<output_dir>" -o "<output_dir>/compilation.mp4"
```

### 4. High-Nuance Drama Localization (LLM Mode)
If `OPENAI_API_KEY` is configured in the user's environment, use `--backend openai` for idiom-aware dialogue translation instead of literal line translation.

## Quality Verification Checklist

After rendering, verify:
1. Command returned `"ok": true` and non-zero `"cue_count"`.
2. Generated `.srt` file exists alongside the MP4 and matches target language.
3. Extract a middle frame (`ffmpeg -ss 5 -i out.mp4 -vframes 1 preview.png`) to confirm the blur band covers original subtitles cleanly and new captions sit inside the mobile safe zone.
