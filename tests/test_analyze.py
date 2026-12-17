"""Exercise the real PDF parser and Markdown writer without network or Codex usage."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import frontmatter
import httpx
import pymupdf

from scripts import analyze
from scripts.analyze import fetch


def fake_paper(title):
    with pymupdf.open() as doc:
        for text in [title, "Method", "Pipeline overview", "Table 1. Ablation", "References"]:
            page = doc.new_page()
            page.insert_text((30, 50), text + "\nExample text on rendering and Monte Carlo integration.")
        return doc.tobytes()


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        prompts = root / "prompts"
        prompts.mkdir()
        (prompts / "summary.md").write_text("阅读论文", encoding="utf-8")
        self.enterContext(patch.object(analyze, "ROOT", root))
        self.enterContext(patch.object(analyze, "codex_binary", return_value="codex"))
        self.fetch = self.enterContext(patch.object(analyze, "fetch"))
        self.codex = self.enterContext(patch.object(analyze.subprocess, "run"))
        self.md = root / "docs/papers/siggraph/2026/example.md"
        self.pdf = root / "pdfs/siggraph/2026/example.pdf"
        self.md.parent.mkdir(parents=True)
        self.pdf.parent.mkdir(parents=True)
        self.original = (
            "---\ntitle: Rendering Test\nstatus: pending\ncategory: Rendering\n"
            "project: https://example.com/research/\ntags: [GI]\n---\n"
            "# Rendering Test\n\n## 个人笔记\n\n核对实验设备。\n"
        )
        self.md.write_text(self.original, encoding="utf-8")
        self.payload = {"tags": ["GI", "Path Tracing"], **{k: f"{v}示例" for k, v in analyze.SECTIONS.items()}}
        self.paper = fake_paper("Rendering Test")

    def test_dry_run_and_filter(self):
        self.assertEqual(analyze.main(["--year", "2026", "--venue", "siggraph", "--dry-run"]), 0)
        for key, value in [("--slug", "other"), ("--year", "2025"), ("--category", "Geometry")]:
            self.assertEqual(analyze.main([key, value]), 0)
        self.fetch.assert_not_called()
        self.codex.assert_not_called()
        self.assertFalse(self.pdf.exists())

    def test_project_download_only(self):
        page = b'<a href="poster.pdf">Poster</a><a href="https://arxiv.org/abs/2601.12345">paper</a>'
        self.fetch.side_effect = [("https://example.com/", page), ("https://arxiv.org/pdf/2601.12345", self.paper)]
        self.assertEqual(analyze.main(["--download-only"]), 0)
        self.assertEqual(self.fetch.call_args.args[1], "https://arxiv.org/pdf/2601.12345")
        self.assertEqual(self.pdf.read_bytes(), self.paper)
        self.assertEqual(frontmatter.load(self.md)["status"], "downloaded")
        self.assertEqual(frontmatter.load(self.md)["paper"], "https://arxiv.org/pdf/2601.12345")
        self.assertEqual(analyze.main(["--download-only"]), 0)
        self.assertEqual(self.fetch.call_count, 2)
        self.codex.assert_not_called()

    def test_publication_fallback(self):
        self.md.write_text(self.original.replace("project:", "publication:"), encoding="utf-8")
        page = b'<a href="/bitstreams/123/download">article.pdf (4 MB)</a>'
        self.fetch.side_effect = [("https://example.com/", page), ("https://example.com/bitstreams/123/download", self.paper)]
        self.assertEqual(analyze.main(["--download-only"]), 0)
        self.assertEqual(self.fetch.call_args.args[1], "https://example.com/bitstreams/123/download")
        self.assertEqual(self.pdf.read_bytes(), self.paper)

    def test_failed_download_then_retry(self):
        self.fetch.side_effect = [
            httpx.ConnectError("timeout"),
            ("https://example.com/", fake_paper("Totally Different")),
            ("https://example.com/", self.paper),
        ]
        for _ in range(2):
            self.assertEqual(analyze.main(["--download-only"]), 1)
            self.assertFalse(self.pdf.exists())
            self.assertEqual(self.md.read_text(encoding="utf-8"), self.original)
        self.assertEqual(analyze.main(["--download-only"]), 0)
        self.assertEqual(self.pdf.read_bytes(), self.paper)

    def test_codex_contract_and_personal_notes(self):
        self.pdf.write_bytes(self.paper)

        def fake_exec(cmd, *, cwd, input, **options):
            self.assertIn("read-only", cmd)
            self.assertIn("--skip-git-repo-check", cmd)
            self.assertIn("阅读论文", input.decode())
            self.assertIn("[PDF 第 5 页]", input.decode())
            images = [Path(cmd[i+1]) for i, arg in enumerate(cmd) if arg == "--image"]
            self.assertEqual([im.name for im in images], ["page-1.png", "page-3.png", "page-4.png"])
            self.assertTrue(all(im.is_file() for im in images))
            output = Path(cmd[cmd.index("--output-last-message") + 1])
            output.write_text(json.dumps(self.payload), encoding="utf-8")
            return subprocess.CompletedProcess(cmd, 0)

        self.codex.side_effect = fake_exec
        self.assertEqual(analyze.main(["--slug", "example"]), 0)
        note = frontmatter.load(self.md)
        self.assertEqual(note["status"], "completed")
        self.assertEqual(note["tags"], ["GI", "Path Tracing"])
        self.assertEqual(note["summary"], "一句话总结示例")
        for heading in analyze.SECTIONS.values():
            self.assertIn("## " + heading, note.content)
        self.assertTrue(note.content.endswith("## 个人笔记\n\n核对实验设备。"))
        self.assertEqual(analyze.main([]), 0)
        self.codex.assert_called_once()
        self.fetch.assert_not_called()

    def test_invalid_content_does_not_replace_note(self):
        self.pdf.write_bytes(self.paper)
        for output in [{}, {**self.payload, "method": "<script>bad()</script>"}, {**self.payload, "ideas": ""}]:
            with patch.object(analyze, "summarize", return_value=(output, {})):
                self.assertEqual(analyze.main([]), 1)
            self.assertEqual(self.md.read_text(encoding="utf-8"), self.original)

    def test_numbered_figures_with_vector_labels(self):
        with pymupdf.open() as doc:
            for i, label in enumerate(("Introduction", "Fig. 2. Our pipeline.", "Figure 5: Qualitative comparison.")):
                page = doc.new_page()
                page.insert_text((40, 45), "A study of image generation and rendering with scientific diagrams.")
                if i:
                    page.draw_rect((55, 80, 225, 152), fill=(0, .5, 1))
                    page.insert_text((80, 123), "Input   ->   Output")
                page.insert_text((55, 174), label)
            doc.save(self.pdf)

        def fake_exec(cmd, *, input, **options):
            names = [Path(cmd[i+1]).name for i, arg in enumerate(cmd) if arg == "--image"]
            self.assertEqual(names[-2:], ["method-page-2-fig-2.png", "experiments-page-3-fig-5.png"])
            self.assertIn("PDF 第 2 页，图 2", input.decode())
            self.payload["method"] = "方法。\n\n[[FIG:2|从左向右依次输入、输出。]]\n\n[[FIG:2|重复。]]"
            self.payload["experiments"] = "实验。\n\n[[FIG:99|不存在。]]\n\n[[FIG:5|对比边缘。]]"
            Path(cmd[cmd.index("--output-last-message")+1]).write_text(json.dumps(self.payload), encoding="utf-8")
            return subprocess.CompletedProcess(cmd, 0)

        self.codex.side_effect = fake_exec
        self.assertEqual(analyze.main([]), 0)
        body = self.md.read_text(encoding="utf-8")
        self.assertNotIn("[[FIG", body)
        self.assertNotIn("不存在", body)
        self.assertNotIn("重复", body)
        self.assertEqual(body.count("!["), 2)
        for number, page in [(2,2), (5,3)]:
            url = f"/figures/siggraph/2026/example/fig{number:02d}.png"
            self.assertIn(url, body)
            self.assertIn(f"/pdfs/siggraph/2026/example.pdf#page={page}", body)
            image = pymupdf.Pixmap(str(analyze.ROOT / "docs/public" / url[1:]))
            self.assertGreater(image.width, image.height * 1.8)
        self.assertTrue(body.rstrip().endswith("核对实验设备。"))

    def test_no_figure_for_prose_or_missing_source(self):
        self.pdf.write_bytes(fake_paper("Figure 2: Pipeline without artwork"))
        _, _, proposals = analyze.extract(self.pdf, self.pdf.parent)
        self.assertFalse(proposals)
        body = analyze.insert_figure("正文\n\n[[FIG:2|无法核对。]]", None, "", "", {})
        self.assertEqual(body, "正文")

    def test_concurrent_edit_and_existing_body(self):
        self.pdf.write_bytes(self.paper)
        edited = self.original.replace("## 个人笔记", "手工添加\n\n## 个人笔记")

        def edit(*_):
            self.md.write_text(edited, encoding="utf-8")
            return self.payload, {}

        with patch.object(analyze, "summarize", side_effect=edit) as summarize:
            self.assertEqual(analyze.main([]), 1)
            self.assertEqual(analyze.main([]), 1)
        summarize.assert_called_once()
        self.assertEqual(self.md.read_text(encoding="utf-8"), edited)

    def test_non_public_address_blocked(self):
        for url in ["file:///tmp/a.pdf", "http://127.0.0.1/foo.pdf", "https://[::1]/foo.pdf"]:
            with self.assertRaises(ValueError):
                fetch(None, url)


if __name__ == "__main__":
    unittest.main()
