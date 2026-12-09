"""Dual-backend subtitle translator: zero-key free translator or OpenAI-compatible LLM."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import List, Optional

from .utils import get_proxy_url


def _build_opener():
    proxy = get_proxy_url()
    if proxy:
        return urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy})
        )
    return urllib.request.build_opener()


def _normalize_target(target_lang: str) -> str:
    t = (target_lang or "en").strip().lower()
    mapping = {
        "zh": "zh-CN",
        "cn": "zh-CN",
        "zh-cn": "zh-CN",
        "zh-tw": "zh-TW",
        "en": "en",
        "es": "es",
        "pt": "pt",
        "ja": "ja",
        "ko": "ko",
        "fr": "fr",
        "de": "de",
        "id": "id",
        "th": "th",
        "vi": "vi",
    }
    return mapping.get(t, target_lang)


def translate_text_free(text: str, target_lang: str = "en", source_lang: str = "auto") -> str:
    """Zero-API-key subtitle translation via public translate endpoint."""
    t = (text or "").strip()
    if not t:
        return ""
    tl = _normalize_target(target_lang)
    opener = _build_opener()
    q = urllib.parse.quote(t)
    url = (
        f"https://translate.googleapis.com/translate_a/single"
        f"?client=gtx&sl={urllib.parse.quote(source_lang)}&tl={urllib.parse.quote(tl)}&dt=t&q={q}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with opener.open(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            out = "".join(seg[0] for seg in data[0] if seg and seg[0])
            return out.strip() or t
    except Exception:
        return t


def _translate_chunk_openai(
    chunk: List[str],
    target_lang: str,
    model: str,
    api_key: str,
    base_url: str,
) -> List[str]:
    """Use any OpenAI-compatible endpoint (OpenAI / DeepSeek / Gemini / OpenRouter / local Ollama)."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        f"Translate these short-drama subtitle lines into natural, punchy {target_lang} "
        "optimized for TikTok/Reels mobile reading. "
        "Return ONLY a JSON object with key `lines` containing an array of the exact same length.\n\n"
        f"Input JSON:\n{json.dumps({'lines': chunk}, ensure_ascii=False)}"
    )
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "You are a concise short-drama localization specialist."},
                {"role": "user", "content": prompt},
            ],
        }
    ).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers=headers,
        method="POST",
    )
    opener = _build_opener()
    with opener.open(req, timeout=45) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        lines = parsed.get("lines")
        if isinstance(lines, list) and len(lines) == len(chunk):
            return [str(x).strip() for x in lines]
        raise RuntimeError(f"LLM backend returned {type(lines).__name__} with mismatched line count")


def translate_lines_batch(
    lines: List[str],
    target_lang: str = "en",
    source_lang: str = "auto",
    backend: str = "free",
    llm_model: Optional[str] = None,
) -> List[str]:
    """Translate subtitle lines in batches while guaranteeing strict 1:1 timeline alignment."""
    if not lines:
        return []

    if backend == "openai":
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
        is_local = any(h in base_url.lower() for h in ("127.0.0.1", "localhost", "0.0.0.0"))
        if not api_key and not is_local:
            raise RuntimeError(
                "OPENAI_API_KEY is required for --backend openai unless OPENAI_BASE_URL points to a local server (e.g. Ollama). "
                "Refusing to fall back silently to external free translation."
            )
        model = llm_model or os.environ.get("DRAMASUB_LLM_MODEL", "gpt-4o-mini")
        out: List[str] = []
        batch_size = 15
        for i in range(0, len(lines), batch_size):
            chunk = lines[i : i + batch_size]
            # Fail loud on errors — never silently leak user subtitle text to an external free endpoint!
            out.extend(_translate_chunk_openai(chunk, target_lang, model, api_key, base_url))
        return out

    out = []
    batch_size = 15
    sep = "\n|||SEP|||\n"

    for i in range(0, len(lines), batch_size):
        chunk = lines[i : i + batch_size]
        joined = sep.join(chunk)
        translated = translate_text_free(joined, target_lang=target_lang, source_lang=source_lang)
        parts = [p.strip() for p in translated.split("|||SEP|||")]
        if len(parts) == len(chunk):
            out.extend(parts)
        else:
            for line in chunk:
                out.append(translate_text_free(line, target_lang=target_lang, source_lang=source_lang))
    return out
