"""Export only public bibliographic data, reviewed notes and approved figures."""
from pathlib import Path
import re

import frontmatter

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {
    "title", "authors", "institutions", "year", "conference", "track", "category",
    "session", "tags", "doi", "paper", "publication", "source", "project", "code",
    "video", "priority", "metadata_source", "award",
}
FIGURE = re.compile(r"/figures/[\w-]+(?:/[\w-]+)*/[\w-]+\.(?:jpe?g|png|webp)")
PERSONAL = re.compile(r"(?m)^[ \t]*#{1,6}[ \t]*个人笔记")
IMAGE = re.compile(r"!\[([^\]\n]*)\]\(([^)\n]+)\)")


def public_note(note):
    """False hides the entire entry. Missing publish flag releases metadata only."""
    if note.get("publish") is False:
        return None
    meta = {k: v for k, v in note.metadata.items() if k in FIELDS}
    approved = set()
    if note.get("publish") is True and note.get("status") == "completed":
        meta["status"] = "completed"
        if note.get("summary"):
            meta["summary"] = note["summary"]
        allowed = note.get("public_figures", [])
        if not isinstance(allowed, list) or not all(FIGURE.fullmatch(p) for p in allowed):
            raise ValueError("public_figures 应为 /figures/ 下的图片路径列表")
        if note.get("teaser") in allowed:
            approved.add(note["teaser"])
            meta["teaser"] = note["teaser"]
            if note.get("position"):
                meta["position"] = note["position"]

        def image(match):
            if match[2] in allowed:
                approved.add(match[2])
                return match[0]
            # Keep the independent caption with its original PDF page link.
            return ""

        body = PERSONAL.split(note.content, maxsplit=1)[0].strip()
        body = IMAGE.sub(image, body)
        # Preserve the opt-in on a fresh clone, without disclosing unused local paths.
        meta["publish"] = True
        if approved:
            meta["public_figures"] = sorted(approved)
        if "/pdfs/" in body:
            raise ValueError("请将本地 PDF 链接改成原文网址后再发布")
    else:
        meta["status"] = "pending"
        body = "# " + meta["title"]
        # Publishing a short brief must not opt a later full analysis into publication.
        if note.get("publish_summary") is True and note.get("status") != "completed":
            source = note.get("summary_source", "")
            if not note.get("summary") or not re.fullmatch(r"https://[^\s<>]+", source):
                raise ValueError("公开导读需包含 summary 和 HTTPS 格式的 summary_source")
            meta.update(publish_summary=True, summary=note["summary"], summary_source=source)

    result = frontmatter.dumps(frontmatter.Post(body, **meta), sort_keys=False) + "\n"
    if re.search(r"(?i)file://|localhost[:/]|127\.0\.0\.1|[a-z]:\\(?:users|projects)\\|"
                 r"(?:token|signature|api[_-]?key|password)=|<!--\s*@include:", result):
        raise ValueError("含本地地址、凭据或文件引用，请检查内容")
    return result.encode("utf-8"), approved


def export(root=ROOT):
    docs, dest = root / "docs", root / "published"
    files = {name: (docs / name).read_bytes() for name in ("index.md", "public/mark.svg")}
    sources = sorted((docs / "papers").glob("*/*/*.md"))
    if not sources:
        raise ValueError("本地没有论文，已停止导出。请先初始化 docs/papers。")
    for path in sources:
        try:
            result = public_note(frontmatter.loads(path.read_text(encoding="utf-8-sig")))
            if not result:
                continue
            body, images = result
            files[path.relative_to(docs).as_posix()] = body
            for url in images:
                asset = docs / "public" / url.lstrip("/")
                if not asset.resolve().is_relative_to(docs / "public" / "figures"):
                    raise ValueError("插图路径超出范围")
                files["public" + url] = asset.read_bytes()
        except Exception as exc:
            raise ValueError(f"{path.name}: {exc}") from exc

    # Validate the whole snapshot before touching any prior export. Never traverse links.
    if dest.resolve() != dest or any(p.resolve() != p for p in dest.rglob("*")):
        raise ValueError("published/ 不可包含链接或目录联接")
    stale = []
    for path in dest.rglob("*"):
        key = path.relative_to(dest).as_posix()
        # The report is a separately curated public snapshot, not a generated paper.
        if not path.is_file() or key in files or key == "reports/siggraph-asia-2026.md":
            continue
        if (key.startswith("papers/") and key.endswith(".md")) or FIGURE.fullmatch(key.removeprefix("public")):
            stale.append(path)
        else:
            raise ValueError(f"公开目录中有未识别的文件，请检查 {key}")
    for key, data in files.items():
        target = dest / key
        if not target.exists() or target.read_bytes() != data:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    for path in stale:
        path.unlink()
    print(f"公开目录已更新，共 {sum(k.startswith('papers/') for k in files)} 篇论文，"
          f"{sum(k.startswith('public/figures/') for k in files)} 张图片。")


if __name__ == "__main__":
    export()
