"""Offline catalogue tests, using the dt/dd formats present in the three series."""

import tempfile
import unittest
from pathlib import Path

import frontmatter

from scripts import crawl


INDEX = """
<a href="sig2025.html">SIGGRAPH 2025</a>
<a href="https://www.realtimerendering.com/kesen/siga2025Papers.htm">
    SIGGRAPH Asia&nbsp;2025</a>
<a href="egsr2025Papers.htm">EGSR 2025</a>
"""
ASIA = """
<h1>SIGGRAPH Asia 2025 papers on the web</h1>
<h2>Light Transport</h2>
<dl>
  <!-- <dt><b>Commented-out placeholder</b></dt> -->
  <dt><b></b></dt>
  <dt><b>Sample: Paper &amp; Figures</b>
    <a href="https://doi.org/10.1145/12345"><img alt="ACM DOI"></a>
    <a href="https://example.org/page"><img alt="Paper Abstract"></a>
    <a href="https://arxiv.org/abs/2401.12345"><img alt="Author Preprint"></a>
    <a href="https://example.org/repo"><img alt="Demo Program or Source Code"></a>
    <a href="https://example.org/demo"><img alt="Paper Video"></a>
    (<b>SIG/TOG</b>)</dt>
  <dd>Alice A.* (University (London), UK), <a>Bob B.</a>*
      * Indicates equal contribution</dd>
  <dt><b>Another Paper</b>
    <a href="https://example.org/prj"><img alt="Author Preprint"></a>
    (<b>SIG</b>)</dt>
  First A.
  First B.
  </dd>
  <dt><b>Invited</b> (<b>TOG</b>)</dt>
  <dd>Invited C.</dd>
</dl>
"""
EGSR = """
<h1>Eurographics Symposium on Rendering 2025</h1>
<h2>Session 3: Sampling</h2>
<dt><b>Alpha</b> (J) (Best Paper)</dt><dd>A. Test</dd>
<dt><b>Beta</b> (S)
    <a href="https://diglib.eg.org/handle/10.2312/sr2025001"><img alt="EG DL"></a>
    <a href="https://example.org/file.pdf?download=yes"><img alt="Author Preprint"></a>
</dt><dd>B. Test</dd>
<dt><b>Industrial</b> (I)</dt><dd>C. Test</dd>
<dt><b>Earlier paper</b> (CGF)</dt><dd>D. Test</dd>
"""


class CrawlerTests(unittest.TestCase):
    def test_find_annual_page(self):
        self.assertEqual(crawl.catalogue_url(INDEX, "siggraph-asia", 2025), crawl.INDEX + "siga2025Papers.htm")
        self.assertEqual(crawl.catalogue_url(INDEX, "siggraph", 2025), crawl.INDEX + "sig2025.html")
        with self.assertRaises(ValueError):
            crawl.catalogue_url(INDEX, "egsr", 2026)

    def test_asia_metadata_and_nested_affiliations(self):
        first, second = crawl.parse_catalogue(ASIA, "siggraph-asia", 2025, crawl.INDEX)
        self.assertEqual(first["authors"], ["Alice A.", "Bob B."])
        self.assertEqual(first["paper"], "https://arxiv.org/pdf/2401.12345")
        self.assertEqual(first["project"], "https://example.org/page")
        self.assertEqual(first["doi"], "10.1145/12345")
        self.assertEqual(first["video"], "https://example.org/demo")
        self.assertEqual(first["code"], "https://example.org/repo")
        self.assertEqual(first["category"], "Rendering")
        self.assertEqual(first["track"], "Journal")
        self.assertEqual(second["authors"], ["First A.", "First B."])
        self.assertEqual(second["track"], "Conference")
        self.assertEqual(second["paper"], "")
        self.assertEqual(second["project"], "https://example.org/prj")

    def test_egsr_does_not_mislabel_handles_as_dois(self):
        a, b = crawl.parse_catalogue(EGSR, "egsr", 2025, crawl.INDEX)
        self.assertEqual((a["track"], b["track"]), ("Journal", "Conference"))
        self.assertEqual(b["session"], "Sampling")
        self.assertNotIn("doi", b)
        self.assertEqual(b["publication"], "https://diglib.eg.org/handle/10.2312/sr2025001")
        self.assertEqual(b["paper"], "https://example.org/file.pdf?download=yes")
        all_papers = crawl.parse_catalogue(EGSR, "egsr", 2025, crawl.INDEX, include_presentations=True)
        self.assertEqual([p["track"] for p in all_papers[2:]], ["Industry", "CGF"])

    def test_empty_or_incorrect_catalogue(self):
        with self.assertRaises(ValueError):
            crawl.parse_catalogue(ASIA, "siggraph", 2025, crawl.INDEX)
        with self.assertRaises(ValueError):
            crawl.parse_catalogue("<h1>SIGGRAPH 2025</h1>", "siggraph", 2025, crawl.INDEX)

    def test_deduplication_limit_and_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "papers"
            rows = crawl.parse_catalogue(ASIA, "siggraph-asia", 2025, crawl.INDEX)
            added = crawl.import_papers(rows, folder, dry_run=True)
            self.assertEqual(len(added), 2)
            self.assertFalse(folder.exists())
            [note] = crawl.import_papers(rows, folder, limit=1)
            self.assertEqual(frontmatter.load(note)["title"], rows[0]["title"])
            note = note.rename(folder / "custom.md")
            with note.open("a", encoding="utf-8") as out:
                out.write("## 个人笔记\n我的想法")
            before = note.read_bytes()
            rows.insert(0, {**rows[0], "title": "Title updated"})
            rows.append({**rows[1], "title": "another paper!"})
            [new] = crawl.import_papers(rows, folder, limit=1)
            self.assertEqual(new.stem, "another-paper")
            self.assertEqual(crawl.import_papers(rows, folder), [])
            self.assertEqual(before, note.read_bytes())

    def test_markdown_title_and_filename(self):
        self.assertEqual(crawl.slugify("8DNA: Light transport"), "8dna")
        with tempfile.TemporaryDirectory() as tmp:
            rows = [{"title": "A <script> {{ x }}"}, {"title": "CON"}]
            result, reserved = crawl.import_papers(rows, Path(tmp))
            body = frontmatter.load(result).content
            self.assertNotIn("<script>", body)
            self.assertNotIn("{{", body)
            self.assertNotEqual(reserved.stem, "con")


if __name__ == "__main__":
    unittest.main()
