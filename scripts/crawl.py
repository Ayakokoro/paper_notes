"""Collect conference catalogues from Ke-Sen Huang's index, one Markdown file per paper."""

import argparse
import hashlib
import re
import ssl
import unicodedata
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import frontmatter
import httpx
import yaml
from bs4 import BeautifulSoup, Tag


PAPERS = Path(__file__).resolve().parents[1] / "docs" / "papers"
INDEX = "https://kesen.realtimerendering.com/"
VENUES = {"siggraph": "SIGGRAPH", "siggraph-asia": "SIGGRAPH Asia", "egsr": "EGSR"}
TRACKS = {
    "SIG": "Conference", "SIG/TOG": "Journal", "TOG": "TOG",
    "J": "Journal", "S": "Conference", "I": "Industry", "CGF": "CGF",
}
TOPICS = {
    "Rendering": r"render|path trac|ray trac|light transport|illumination|restir|splatting|radiance field|shading|relight|monte[ -]carlo",
    "Appearance": r"material|texture|appearance|bsdf|brdf|reflectance|scattering",
    "Simulation": r"simulat|fluid|cloth|elastic|collision|rigid bod|deformable|physics|viscous",
    "Animation": r"animat|motion|rigging|avatar|digital human|character|locomotion",
    "Fabrication": r"fabricat|manufactur|printing|computational design",
    "Interaction": r"haptic|interact|percept|virtual reality|augmented reality|\b(?:vr|ar)\b",
    "Geometry": r"geometr|mesh|shape|surface|cad\b|b-rep|paramet(?:er|r)ization|reconstruct|topolog|sdf\b|spline",
    "Imaging": r"image|video|pixel|camera|photograph|imaging|holograph|display|styliz|vector graphics|sketch",
}


def clean(text: str) -> str:
    return " ".join(text.split())


def catalogue_url(html: str, venue: str, year: int) -> str:
    """Use the index rather than guessing filenames, which change across years."""
    label = f"{VENUES[venue]} {year}"
    for link in BeautifulSoup(html, "html.parser").select("a[href]"):
        if clean(link.get_text()).casefold() != label.casefold():
            continue
        target = urlsplit(urljoin(INDEX, link["href"].strip()))
        # The index links to both the /kesen/ mirror and the author's own domain.
        if target.hostname not in {"kesen.realtimerendering.com", "www.realtimerendering.com", "realtimerendering.com"}:
            continue
        name = target.path.removeprefix("/kesen/").lstrip("/")
        if re.fullmatch(r"[\w.-]+\.html?", name, re.I):
            return urljoin(INDEX, name)
    raise ValueError(f"索引未列出 {label}，请核对年份或稍后再同步。{INDEX}")


def category(venue: str, session: str, title: str) -> str:
    if venue == "egsr":
        return "Rendering"
    for text in (session, title):
        for topic, keywords in TOPICS.items():
            if re.search(keywords, text, re.I):
                return topic
    return "Other"


def authors_after(item: Tag) -> list[str]:
    # Author blocks use a mixture of links and plain text. Some omit the <dd>
    # opening tag or put names on separate lines without intervening commas.
    parts = []
    for sibling in item.next_siblings:
        if sibling.name in {"dt", "h2", "dl"}:
            break
        parts.append(sibling.get_text())
        if sibling.name == "dd":
            break
    text = "".join(parts)
    while re.search(r"\([^()]*\)", text):
        text = re.sub(r"\([^()]*\)", "", text)
    text = re.split(r"\*\s*(?:indicate|denote|joint|equal|both authors|co-first|these authors)|\bPresenters?", text, flags=re.I)[0]
    # Some affiliations on separate lines have missing opening parentheses.
    text = re.sub(r"(?im)^[^\n]*\b(?:institutes? of|center for|university of)\b[^\n]*$", "", text)
    names = [clean(part).strip(" *†‡()") for part in re.split(r"[,;\n]|\s+and\s+", text)]
    return list(dict.fromkeys(name for name in names if name))


def paper_links(item: Tag, source: str) -> dict:
    """The 'Author Preprint' icon usually points to an HTML project page."""
    links = {"paper": ""}
    for anchor in item.select("a[href]"):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        url = urljoin(source, href)
        target = urlsplit(url)
        if target.scheme not in {"http", "https"} or not target.hostname:
            continue
        alt = anchor.img.get("alt", "") if anchor.img else anchor.get_text()
        kind = clean(alt).lower()
        if target.hostname in {"doi.org", "dx.doi.org", "dl.acm.org"}:
            doi = re.search(r"10\.\d{4,9}/[^\s]+", target.path)
            if doi:
                links["doi"] = doi.group()
        elif target.hostname == "diglib.eg.org":
            # An EG handle is not necessarily the publication's DOI.
            links["publication"] = url
        elif "video" in kind:
            links["video"] = url
        elif "code" in kind or "demo" in kind:
            links["code"] = url
        elif "preprint" in kind or "abstract" in kind or kind in {"pdf", "paper", "related links"}:
            if target.path.lower().endswith(".pdf"):
                links["paper"] = url
            elif target.hostname in {"arxiv.org", "www.arxiv.org"} and target.path.startswith(("/abs/", "/pdf/")):
                if not links["paper"]:
                    links["paper"] = url.replace("/abs/", "/pdf/", 1)
            elif "preprint" in kind or "project" not in links:
                links["project"] = url
    return links


def parse_catalogue(html: str, venue: str, year: int, source: str, include_presentations=False) -> list[dict]:
    page = BeautifulSoup(html, "html.parser")
    heading = clean(page.h1.get_text(" ")) if page.h1 else ""
    name = "Eurographics Symposium on Rendering" if venue == "egsr" else VENUES[venue]
    if not any(f"{prefix} {year}".lower() in heading.lower() for prefix in (name, VENUES[venue])):
        raise ValueError(f"页面标题与目标会议不匹配：{heading!r} ({source})")
    papers = []
    session = ""
    for item in page.find_all(["h2", "dt"]):
        if item.name == "h2":
            session = re.sub(r"^Session\s+\d+\s*:\s*", "", clean(item.get_text(" ")), flags=re.I)
            continue
        title = clean(item.b.get_text()) if item.b else ""
        if not title:
            continue  # Empty placeholder entries are frequent for upcoming conferences.
        marker = clean(item.get_text(" "))[len(title):]
        track = re.search(r"\(\s*(SIG/TOG|SIG|TOG|J|S|I|CGF)\s*\)", marker, re.I)
        track = TRACKS[track[1].upper()] if track else "Unknown"
        links = paper_links(item, source)
        if venue == "egsr" and track == "Unknown" and "/10.2312/sr" in links.get("publication", ""):
            track = "Conference"
        if not include_presentations and track in {"TOG", "CGF", "Industry"}:
            continue
        papers.append({
            "title": title, "authors": authors_after(item), "conference": VENUES[venue],
            "year": year, "track": track, "session": session,
            "category": category(venue, session, title), "tags": [],
            **links, "source": source, "status": "pending",
        })
    if not papers:
        raise ValueError(f"未发现可导入的论文，请检查来源是否已更新。{source}")
    return papers


def fetch(venue: str, year: int, cache: Path | None, include_presentations: bool) -> list[dict]:
    with httpx.Client(
        timeout=25, follow_redirects=True, verify=ssl.create_default_context(),
        headers={"User-Agent": "GraphicsPaperNotes/1.0 (personal research catalogue)"},
    ) as client:
        def read(url):
            if cache:
                return (cache / (urlsplit(url).path.lstrip("/") or "index.html")).read_text(encoding="utf-8")
            response = client.get(url)
            response.raise_for_status()
            return response.text

        source = catalogue_url(read(INDEX), venue, year)
        return parse_catalogue(read(source), venue, year, source, include_presentations)


def slugify(title: str) -> str:
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub("[^a-z0-9]+", "-", ascii_title.lower())[:90].strip("-")
    if slug.startswith("8dna-"):
        return "8dna"
    if not slug or re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", slug):
        return "paper-" + hashlib.sha256(title.encode()).hexdigest()[:10]
    return slug


def identifiers(paper: dict) -> set[str]:
    result = set()
    if title := paper.get("title"):
        result.add("title:" + re.sub(r"\W+", "", title.casefold()))
    if doi := paper.get("doi"):
        result.add("doi:" + str(doi).lower().removeprefix("https://doi.org/"))
    return result


def import_papers(papers: list[dict], folder: Path, limit=None, dry_run=False) -> list[Path]:
    """Only create new notes. Existing content, status and filenames stay untouched."""
    known, filenames = set(), set()
    for existing in folder.glob("*.md"):
        known.update(identifiers(frontmatter.load(existing)))
        filenames.add(existing.stem.casefold())
    added = []
    for paper in papers:
        keys = identifiers(paper)
        if known.intersection(keys):
            continue
        title = paper["title"]
        stem = slugify(title)
        if stem in filenames:
            stem += "-" + hashlib.sha256(title.encode()).hexdigest()[:10]
        path = folder / (stem + ".md")
        if not dry_run:
            folder.mkdir(parents=True, exist_ok=True)
            metadata = yaml.safe_dump(paper, sort_keys=False, allow_unicode=True, width=500)
            # Avoid compiling a scraped title as HTML or a Vue expression.
            escaped = re.sub(r"[&<>\[\]{}*_`\\$]", lambda m: f"&#{ord(m[0])};", title)
            with path.open("x", encoding="utf-8", newline="\n") as out:
                out.write(f"---\n{metadata}---\n\n# {escaped}\n")
        added.append(path)
        known.update(keys)
        filenames.add(stem)
        if limit is not None and len(added) >= limit:
            break
    return added


def main():
    parser = argparse.ArgumentParser(description="从 Ke-Sen Huang 的年度目录增量导入论文 Markdown。")
    parser.add_argument("--venue", required=True, choices=VENUES)
    parser.add_argument("--year", required=True, type=int)
    parser.add_argument("--limit", type=int, help="最多新增多少篇")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不写入文件")
    parser.add_argument("--include-presentations", action="store_true", help="同时收录受邀 TOG / CGF 与工业稿")
    parser.add_argument("--from-cache", type=Path, help="离线读取已下载的 index.html 和年度 HTML 所在目录")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit 必须大于零")
    try:
        data = fetch(args.venue, args.year, args.from_cache, args.include_presentations)
        folder = PAPERS / args.venue / str(args.year)
        added = import_papers(data, folder, args.limit, args.dry_run)
    except (OSError, ValueError, httpx.HTTPError, yaml.YAMLError) as exc:
        parser.exit(1, f"导入失败：{exc}\n")
    print(data[0]["source"])
    action = "预计新增" if args.dry_run else "已新增"
    print(f"{VENUES[args.venue]} {args.year} · 目录解析 {len(data)} 条，{action} {len(added)} 篇。")
    for path in added[:5]:
        print(path.relative_to(PAPERS.parent.parent))
    if len(added) > 5:
        print("...")


if __name__ == "__main__":
    main()
