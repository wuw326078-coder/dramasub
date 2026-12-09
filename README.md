# DramaSub

**Local AI Short-Drama & Vertical Video Translator — Auto Whisper ASR, Non-Destructive Hard-Sub Blur Masking, Styled 9:16 Burned-In Captions & Episode Batch Compiler.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-macOS%20Apple%20Silicon%20%7C%20Linux%20%7C%20Windows-lightgrey.svg)](#quick-start)

> Localize C-Drama, K-Drama, anime recaps, and vertical TikTok / Reels / YouTube Shorts episodes in **one command** — **local Whisper transcription and GPU rendering; translation depends on your chosen backend** (free public endpoint, OpenAI-compatible API, or local Ollama for fully offline workflows).

---

## Why DramaSub?

Most vertical video translators either charge $0.50–$2.00 per minute in the cloud or crop off the bottom 25% of the frame to hide burned-in source subtitles — cutting off actors and ruining 9:16 composition.

**DramaSub solves all four bottlenecks:**
1. **Zero-Breakage Local ASR**: Decodes audio via an FFmpeg 16 kHz PCM pipe directly into `faster-whisper` (`int8`), immune to PyAV codec mismatches.
2. **Signature Soft Subtitle-Band Blur Mask (`--blur-band`)**: Applies a clean, configurable Gaussian blur band strictly over original hardcoded subtitles (`--blur-y 75 --blur-h 15`), preserving **100% of the vertical frame** before burning crisp target-language captions on top.
3. **Strict Dual Translation Backends**: Run out-of-the-box with `--backend free` (sends subtitle text to Google's free translate endpoint) or switch to `--backend openai` (OpenAI, DeepSeek, OpenRouter, or **local Ollama** at `http://127.0.0.1:11434/v1` — fails loudly on error and **never** silently leaks text to external endpoints).
4. **Hardware-Accelerated 9:16 Batch & Concat**: Auto-detects Apple Silicon `h264_videotoolbox` and NVIDIA `h264_nvenc` (with automatic `libx264` fallback), exports standardized `1080×1920 @ 30fps` MP4s + `.srt` files, and stitches episodes losslessly with `dramasub concat`.

---

## Quick Start

### 1. Install
Requires **Python 3.10+** and **FFmpeg** (`brew install ffmpeg` on macOS or `apt install ffmpeg` on Ubuntu).

> **Important**: Install directly from this GitHub repository (not `pip install dramasub` — the PyPI package named `dramasub` is an unrelated third-party project).

```bash
git clone https://github.com/wuw326078-coder/dramasub.git
cd dramasub
pip install -e .
dramasub doctor
```

### 2. Translate a Single Episode (with Hard-Sub Blur Mask)
```bash
dramasub translate episode_01.mp4 \
  -o output/episode_01_en.mp4 \
  --source zh \
  --target en \
  --blur-band \
  --theme yellow_gold
```

### 3. Batch-Translate a Full Season Folder + Stitch Compilation
```bash
# Translate every episode in ./episodes with 2 parallel workers
dramasub batch ./episodes -o ./out_en --source zh --target en --blur-band --workers 2

# Losslessly compile rendered episodes into a separate output path
dramasub concat ./out_en -o ./season1_compilation.mp4
```

### 4. Use Studio-Grade LLM Translation (Optional)
```bash
export OPENAI_API_KEY="your-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # or DeepSeek / OpenRouter / local Ollama
export DRAMASUB_LLM_MODEL="gpt-4o-mini"

dramasub translate episode_01.mp4 --target en --backend openai --blur-band
```

---

## AI Agent Skill Support (Antigravity / Claude Code / Codex)

DramaSub ships with a ready-to-use `SKILL.md` so your coding or media agent can invoke it directly:

```bash
cp -r skills/dramasub ~/.gemini/config/skills/dramasub
# or for project-local agent setups:
cp -r skills/dramasub .agents/skills/dramasub
```

Then ask your agent:
> *"Batch translate all MP4 files in `./raw_drama` from Chinese to English with soft subtitle blur masking and golden viral captions."*

---

## Caption Themes & Layouts

| Option | Values | Description |
|---|---|---|
| `--theme` | `yellow_gold`, `white_bold`, `red_pop`, `cyan_tech` | High-contrast mobile ASS stroke presets |
| `--layout` | `fullscreen_punch`, `comic_frame`, `cinematic_blur` | Vertical 9:16 framing presets |
| `--color` | `neutral`, `comic_pop`, `cinema`, `vibrant` | Lightweight FFmpeg color-grading presets |
| `--blur-band` | flag (`--blur-y`, `--blur-h`) | Soft Gaussian mask over hardcoded source captions |

---

## Free & Open Source (MIT)

`dramasub` is **100% free and open source under the MIT license** — zero paywalls, zero cloud fees, zero telemetry. Contributions, pull requests, and new subtitle themes are welcome!

## License

MIT © 2026 **Hazelhollow Labs**.  
Users are solely responsible for ensuring they hold distribution rights or authorization for any video media they translate or publish.
