"""Mobile-first 9:16 ASS subtitle styling and smart line wrapping."""
from __future__ import annotations

import platform
import re
from pathlib import Path
from typing import Dict, List, Tuple

CAPTION_THEMES: Dict[str, Tuple[str, str]] = {
    "yellow_gold": ("&H0000E5FF", "&H00000000"),  # High-contrast viral gold + black outline
    "white_bold": ("&H00FFFFFF", "&H00000000"),   # Clean cinema white + thick black outline
    "red_pop": ("&H004848FF", "&H00FFFFFF"),      # Thriller red + crisp white stroke
    "cyan_tech": ("&H00FFE63C", "&H00000000"),    # Electric cyan + black outline
}


def format_ass_time(seconds: float) -> str:
    cs = int(round(max(0.0, seconds) * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


def wrap_caption(text: str, is_cjk: bool = False, max_chars: int = 28) -> str:
    """Wrap subtitle text cleanly into at most 2 readable mobile lines."""
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if not cleaned:
        return ""
    limit = 14 if is_cjk else max_chars
    if len(cleaned) <= limit:
        return cleaned

    if is_cjk:
        mid = len(cleaned) // 2
        return f"{cleaned[:mid]}\\N{cleaned[mid:]}"

    words = cleaned.split(" ")
    lines: List[str] = []
    buf = ""
    for w in words:
        candidate = f"{buf} {w}".strip()
        if len(candidate) <= limit or not buf:
            buf = candidate
        else:
            lines.append(buf)
            buf = w
    if buf:
        lines.append(buf)
    if len(lines) > 2:
        half = (len(lines) + 1) // 2
        lines = [" ".join(lines[:half]), " ".join(lines[half:])]
    return "\\N".join(lines)


def _default_font(is_cjk: bool) -> str:
    sys_name = platform.system().lower()
    if is_cjk:
        if sys_name == "darwin":
            return "PingFang SC"
        if sys_name == "windows":
            return "Microsoft YaHei"
        return "Noto Sans CJK SC"
    if sys_name == "darwin":
        return "Arial"
    if sys_name == "windows":
        return "Arial"
    return "DejaVu Sans"


def build_ass_subtitles(
    cues: List[Tuple[float, float, str]],
    out_ass: Path,
    target_lang: str = "en",
    top_banner: str = "",
    caption_theme: str = "yellow_gold",
    margin_v: int = 310,
) -> Path:
    """Generate a styled 1080x1920 ASS subtitle script ready for FFmpeg burn-in."""
    is_cjk = target_lang.lower().startswith(("zh", "ja", "ko"))
    font_name = _default_font(is_cjk)
    font_size = 58 if is_cjk else 52
    prim, outl = CAPTION_THEMES.get(caption_theme, CAPTION_THEMES["yellow_gold"])

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{font_name},{font_size},{prim},&H00FFFFFF,{outl},&H80000000,-1,0,0,0,100,100,1,0,1,5,2,2,80,80,{margin_v},1
Style: TopTitle,{font_name},62,&H003CE6FF,&H00FFFFFF,&H00000000,&H99000000,-1,0,0,0,100,100,2,0,1,6,3,8,80,80,165,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: List[str] = []
    total_end = max((e for _, e, _ in cues), default=10.0) + 0.5
    if top_banner.strip():
        safe_title = top_banner.strip().replace("\n", "\\N")
        events.append(
            f"Dialogue: 1,{format_ass_time(0.0)},{format_ass_time(total_end)},TopTitle,,0,0,0,,{safe_title}"
        )

    for start, end, text in cues:
        wrapped = wrap_caption(text, is_cjk=is_cjk)
        if not wrapped:
            continue
        events.append(
            f"Dialogue: 0,{format_ass_time(start)},{format_ass_time(end)},Caption,,0,0,0,,{wrapped}"
        )

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def write_srt(cues: List[Tuple[float, float, str]], out_srt: Path) -> Path:
    """Save translated cues as standard UTF-8 SRT file."""
    from .asr import format_srt_time

    blocks = []
    for idx, (s, e, txt) in enumerate(cues, start=1):
        if not txt.strip():
            continue
        blocks.append(f"{idx}\n{format_srt_time(s)} --> {format_srt_time(e)}\n{txt.strip()}\n")
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt
