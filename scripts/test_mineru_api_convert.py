#!/usr/bin/env python3
"""Offline tests for mineru_api_convert.py."""

from __future__ import annotations

import argparse
import importlib.util
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch


SCRIPT_PATH = Path(__file__).with_name("mineru_api_convert.py")
SPEC = importlib.util.spec_from_file_location("mineru_api_convert", SCRIPT_PATH)
mineru = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(mineru)


def conversion_args(**overrides: object) -> argparse.Namespace:
    values = {
        "api_mode": "auto",
        "model": "vlm",
        "language": "en",
        "pages": None,
        "ocr": False,
        "no_formula": False,
        "no_table": False,
        "extra_formats": None,
        "data_id": None,
        "timeout": mineru.POLL_TIMEOUT,
        "poll_interval": mineru.POLL_INTERVAL,
        "output": "mineru-output",
        "token": None,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


class MinerUApiConvertTests(unittest.TestCase):
    def test_get_token_reads_token_file_without_environment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".mineru_token").write_text(" token-from-file \n", encoding="utf-8")
            with patch.dict(os.environ, {}, clear=True), patch.object(
                mineru, "read_windows_user_env", return_value=None
            ):
                self.assertEqual(mineru.get_token([root]), "token-from-file")

    def test_get_token_missing_error_includes_configuration_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {}, clear=True), patch.object(
                mineru, "read_windows_user_env", return_value=None
            ):
                with self.assertRaises(mineru.MinerUApiError) as ctx:
                    mineru.get_token([Path(tmp)])
        message = str(ctx.exception)
        self.assertIn("MINERU_API_TOKEN", message)
        self.assertIn("SetEnvironmentVariable", message)
        self.assertIn(".mineru_token", message)

    def test_token_setup_hint_guides_first_time_application_and_safe_save(self) -> None:
        hint = mineru.token_setup_hint()
        self.assertIn("https://mineru.net/apiManage/docs?openApplyModal=true", hint)
        self.assertIn("--save-token", hint)
        self.assertIn("--check-token", hint)
        self.assertIn("never prints", hint)
        self.assertNotIn("C:\\Users\\Liang", hint)

    def test_save_user_token_trims_and_uses_user_environment_name(self) -> None:
        captured = {}

        def fake_setter(name: str, value: str) -> None:
            captured[name] = value

        with patch.dict(os.environ, {}, clear=True):
            mineru.save_user_token(" token-from-api-page \n", setter=fake_setter)
            self.assertEqual(os.environ["MINERU_API_TOKEN"], "token-from-api-page")

        self.assertEqual(captured, {"MINERU_API_TOKEN": "token-from-api-page"})

    def test_save_user_token_rejects_empty_token(self) -> None:
        with self.assertRaises(mineru.MinerUApiError) as ctx:
            mineru.save_user_token(" \n")
        self.assertIn("empty", str(ctx.exception).lower())

    def test_safe_extract_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            zip_path = root / "bad.zip"
            with zipfile.ZipFile(zip_path, "w") as archive:
                archive.writestr("../escape.txt", "nope")
            with self.assertRaises(mineru.MinerUApiError):
                mineru.safe_extract(zip_path, root / "out")

    def test_normalize_outputs_writes_manifest_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw"
            raw.mkdir()
            (raw / "full.md").write_text("# Title\n\n![](images/hash-one.jpg)", encoding="utf-8")
            (raw / "layout.json").write_text("{}", encoding="utf-8")
            (raw / "content_list.json").write_text(
                '[{"type":"chart","img_path":"images/hash-one.jpg",'
                '"chart_caption":["Global average surface temperature"],'
                '"bbox":[1,2,3,4],"page_idx":2}]',
                encoding="utf-8",
            )
            images = raw / "images"
            images.mkdir()
            (images / "hash-one.jpg").write_bytes(b"jpg")

            manifest = mineru.normalize_outputs(raw, root / "out", "paper", root / "paper.pdf")

            self.assertEqual(manifest["primary"], "markdown")
            self.assertEqual(manifest["primary_path"], manifest["markdown_path"])
            rewritten_markdown = Path(manifest["markdown_path"]).read_text(encoding="utf-8")
            self.assertIn("assets/figures/fig-001-p03-global-average-surface-temperature.jpg", rewritten_markdown)
            self.assertEqual(len(manifest["json_paths"]), 2)
            self.assertTrue(Path(manifest["json_dir"]).is_dir())
            self.assertEqual(manifest["asset_count"], 1)
            self.assertTrue(Path(manifest["asset_index_json"]).exists())
            self.assertTrue(Path(manifest["asset_index_markdown"]).exists())
            index = mineru.load_json(Path(manifest["asset_index_json"]))
            self.assertEqual(index["assets"][0]["original_path"], "images/hash-one.jpg")
            self.assertEqual(index["assets"][0]["page_number"], 3)
            self.assertEqual(index["assets"][0]["label"], "Figure 1")
            self.assertTrue(Path(manifest["manifest_path"]).exists())

    def test_build_request_data_keeps_default_markdown_json_and_optional_formats(self) -> None:
        args = conversion_args(pages="1-3", extra_formats="docx, html")
        request = mineru.build_request_data(Path("paper.pdf"), args)
        self.assertEqual(request["model_version"], "vlm")
        self.assertTrue(request["enable_formula"])
        self.assertTrue(request["enable_table"])
        self.assertEqual(request["language"], "en")
        self.assertEqual(request["files"][0]["page_ranges"], "1-3")
        self.assertEqual(request["extra_formats"], ["docx", "html"])

    def test_auto_mode_routes_small_supported_markdown_only_file_to_agent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "short.pdf"
            source.write_bytes(b"%PDF-1.4\n/Type /Page\n%%EOF")
            decision = mineru.choose_api_mode(source, conversion_args())

        self.assertEqual(decision.mode, "agent")
        self.assertIn("eligible", decision.reason)

    def test_auto_mode_routes_extra_formats_and_large_files_to_precision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "paper.pdf"
            source.write_bytes(b"%PDF-1.4\n/Type /Page\n%%EOF")
            extra = mineru.choose_api_mode(source, conversion_args(extra_formats="docx"))
            self.assertEqual(extra.mode, "precision")
            self.assertIn("extra formats", extra.reason)

            with patch.object(mineru.Path, "stat") as stat_mock:
                stat_mock.return_value.st_size = mineru.AGENT_MAX_FILE_BYTES + 1
                large = mineru.choose_api_mode(source, conversion_args())

        self.assertEqual(large.mode, "precision")
        self.assertIn("larger than", large.reason)

    def test_auto_mode_routes_complex_page_ranges_to_precision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "paper.pdf"
            source.write_bytes(b"%PDF-1.4\n/Type /Page\n%%EOF")
            decision = mineru.choose_api_mode(source, conversion_args(pages="1-3,5"))

        self.assertEqual(decision.mode, "precision")
        self.assertIn("complex page range", decision.reason)

    def test_build_agent_request_data_uses_lightweight_page_range_name(self) -> None:
        request = mineru.build_agent_request_data(Path("paper.pdf"), conversion_args(pages="1-3"))
        self.assertEqual(request["file_name"], "paper.pdf")
        self.assertEqual(request["page_range"], "1-3")
        self.assertNotIn("page_ranges", request)
        self.assertTrue(request["enable_formula"])
        self.assertTrue(request["enable_table"])
        self.assertFalse(request["is_ocr"])

    def test_agent_fallback_detects_lightweight_limits_and_rate_limit(self) -> None:
        self.assertTrue(mineru.should_fallback_from_agent(mineru.MinerUApiError("Agent request failed -30002")))
        self.assertTrue(mineru.should_fallback_from_agent(mineru.MinerUApiError("HTTP 429: too many requests")))
        self.assertFalse(mineru.should_fallback_from_agent(mineru.MinerUApiError("Network error: DNS failed")))

    def test_normalize_agent_markdown_writes_manifest_without_json_sidecars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "note.pdf"
            source.write_bytes(b"pdf")
            manifest = mineru.normalize_agent_markdown(
                "# Agent Result\n",
                root / "out",
                "note",
                source,
                "https://cdn-mineru.example/full.md",
            )

            self.assertEqual(manifest["api_mode"], "agent")
            self.assertEqual(manifest["primary"], "markdown")
            self.assertEqual(manifest["json_paths"], [])
            self.assertIsNone(manifest["json_dir"])
            self.assertEqual(Path(manifest["markdown_path"]).read_text(encoding="utf-8"), "# Agent Result\n")
            self.assertTrue(Path(manifest["manifest_path"]).exists())

    def test_slug_hint_from_content_uses_table_header_when_caption_missing(self) -> None:
        content = "| Age (Thousand years ago) | Relative temp. (deg C) |\n| --- | --- |"
        self.assertEqual(
            mineru.slug_hint_from_content(content),
            "age-thousand-years-ago-relative-temp-deg-c",
        )

    def test_slug_hint_from_content_skips_mermaid_declaration(self) -> None:
        content = '```mermaid\ngraph TD\nA["Arctic sea ice"] --> B["Greenland ice sheet"]\n```'
        self.assertEqual(
            mineru.slug_hint_from_content(content),
            "arctic-sea-ice-greenland-ice-sheet",
        )

    def test_parser_allows_check_token_without_source(self) -> None:
        parser = mineru.create_parser()
        args = parser.parse_args(["--check-token"])
        self.assertTrue(args.check_token)
        self.assertIsNone(args.source)

    def test_parser_allows_save_token_without_source(self) -> None:
        parser = mineru.create_parser()
        args = parser.parse_args(["--save-token"])
        self.assertTrue(args.save_token)
        self.assertIsNone(args.source)

    def test_parser_defaults_to_auto_api_mode(self) -> None:
        parser = mineru.create_parser()
        args = parser.parse_args(["paper.pdf"])
        self.assertEqual(args.api_mode, "auto")


if __name__ == "__main__":
    unittest.main()
