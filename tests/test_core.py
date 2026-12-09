"""Unit tests for DramaSub core formatting, subtitle wrapping, and CLI parsing."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from dramasub.asr import format_srt_time
from dramasub.cli import build_parser
from dramasub.subtitles import build_ass_subtitles, format_ass_time, wrap_caption, write_srt


class TestDramaSubCore(unittest.TestCase):
    def test_time_formatters(self):
        self.assertEqual(format_srt_time(0.0), "00:00:00,000")
        self.assertEqual(format_srt_time(65.432), "00:01:05,432")
        self.assertEqual(format_ass_time(65.43), "0:01:05.43")

    def test_wrap_caption_english_and_cjk(self):
        en = wrap_caption("Never underestimate the quiet delivery guy standing right behind you.", is_cjk=False)
        self.assertIn("\\N", en)
        self.assertEqual(len(en.split("\\N")), 2)

        zh = wrap_caption("永远不要小看站在你身后的那个安静外卖员", is_cjk=True)
        self.assertIn("\\N", zh)

    def test_build_ass_and_srt(self):
        cues = [(0.5, 2.5, "Wait, who is he?"), (2.6, 5.0, "He owns the entire building.")]
        with tempfile.TemporaryDirectory() as td:
            ass_path = Path(td) / "sample.ass"
            srt_path = Path(td) / "sample.srt"
            build_ass_subtitles(cues, ass_path, target_lang="en", top_banner="EP 01", caption_theme="yellow_gold")
            write_srt(cues, srt_path)

            ass_txt = ass_path.read_text(encoding="utf-8")
            srt_txt = srt_path.read_text(encoding="utf-8")
            self.assertIn("PlayResX: 1080", ass_txt)
            self.assertIn("EP 01", ass_txt)
            self.assertIn("He owns the entire building.", ass_txt)
            self.assertIn("00:00:00,500 --> 00:00:02,500", srt_txt)

    def test_cli_parser_commands(self):
        parser = build_parser()
        args = parser.parse_args(["translate", "demo.mp4", "--target", "en", "--blur-band", "--theme", "cyan_tech"])
        self.assertEqual(args.command, "translate")
        self.assertTrue(args.blur_band)
        self.assertEqual(args.theme, "cyan_tech")

    def test_openai_backend_no_silent_fallback(self):
        import os
        from dramasub.translator import translate_lines_batch

        old_key = os.environ.pop("OPENAI_API_KEY", None)
        old_url = os.environ.pop("OPENAI_BASE_URL", None)
        try:
            with self.assertRaises(RuntimeError):
                translate_lines_batch(["你好"], target_lang="en", backend="openai")
        finally:
            if old_key is not None:
                os.environ["OPENAI_API_KEY"] = old_key
            if old_url is not None:
                os.environ["OPENAI_BASE_URL"] = old_url


if __name__ == "__main__":
    unittest.main()
