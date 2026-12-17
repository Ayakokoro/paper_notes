from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import frontmatter

from scripts.export_pages import export, public_note


class ExportTests(TestCase):
    def setUp(self):
        self.note = frontmatter.Post(
            "# Paper\n\n## 方法\n\nPublic\n\n## 个人笔记\n\nPRIVATE\n\n## more\n\nPRIVATE",
            title="Paper", status="completed", summary="Abstract", internal="PRIVATE",
            teaser="/figures/paper/cover.jpg",
        )

    def test_default_metadata_only_and_explicit_opt_out(self):
        data, images = public_note(self.note)
        result = frontmatter.loads(data.decode())
        self.assertEqual(result.content, "# Paper")
        self.assertEqual(result["status"], "pending")
        self.assertFalse(images)
        for key in ["summary", "internal", "teaser"]:
            self.assertNotIn(key, result.metadata)
        self.note["publish"] = False
        self.assertIsNone(public_note(self.note))

    def test_explicit_opt_in_drops_personal_section_and_unapproved_images(self):
        self.note["publish"] = True
        self.note["public_figures"] = ["/figures/paper/approved.png"]
        self.note.content = (
            "![test](/figures/paper/approved.png)\n\n![other](/figures/paper/unreviewed.jpg)\n\n"
            "[Source](https://example.org/paper.pdf#page=1)\n\n" + self.note.content
        )
        data, images = public_note(self.note)
        self.assertEqual(images, {"/figures/paper/approved.png"})
        for value in [b"cover.jpg", b"PRIVATE", b"unreviewed.jpg"]:
            self.assertNotIn(value, data)
        for value in [b"Public", b"Abstract", b"paper.pdf#page=1"]:
            self.assertIn(value, data)
        self.assertEqual(public_note(frontmatter.loads(data.decode())), (data, images))

    def test_publish_brief_does_not_expose_body_or_future_full_analysis(self):
        self.note["status"] = "pending"
        self.note["summary_source"] = "https://doi.org/10.1145/example"
        self.assertNotIn(b"Abstract", public_note(self.note)[0])
        self.note["publish_summary"] = True
        data, images = public_note(self.note)
        brief = frontmatter.loads(data.decode())
        self.assertEqual(brief["summary"], "Abstract")
        self.assertEqual(brief["summary_source"], self.note["summary_source"])
        self.assertEqual(brief.content, "# Paper")
        self.assertFalse(images)
        self.assertEqual(public_note(brief)[0], data)
        self.note["status"] = "completed"
        self.assertNotIn(b"Abstract", public_note(self.note)[0])
        self.note["publish"] = False
        self.assertIsNone(public_note(self.note))

    def test_brief_without_remote_source_fails_closed(self):
        self.note["status"] = "pending"
        self.note["publish_summary"] = True
        self.note["summary_source"] = "javascript:alert(1)"
        with self.assertRaises(ValueError):
            public_note(self.note)

    def test_reject_private_paths_and_unsafe_image_paths(self):
        self.note["publish"] = True
        self.note["public_figures"] = ["/figures/../local.png"]
        with self.assertRaises(ValueError):
            public_note(self.note)
        self.note["public_figures"] = []
        self.note.content = "[Local](/pdfs/example.pdf#page=1)"
        with self.assertRaises(ValueError):
            public_note(self.note)

    def test_unpublishing_removes_old_pages_and_figures_only_from_snapshot(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            docs = root / "docs"
            page = Path("papers/egsr/2025/paper.md")
            asset = Path("public/figures/paper/cover.jpg")
            (docs / page.parent).mkdir(parents=True)
            (docs / asset.parent).mkdir(parents=True)
            for path in ["index.md", "public/mark.svg", asset]:
                (docs / path).write_bytes(b"example")
            self.note["public_figures"] = [self.note["teaser"]]
            for publish in (True, False):
                self.note["publish"] = publish
                (docs / page).write_text(frontmatter.dumps(self.note), encoding="utf-8")
                export(root)
                for path in [page, asset]:
                    self.assertEqual((root / "published" / path).exists(), publish)
                    self.assertTrue((docs / path).exists())
