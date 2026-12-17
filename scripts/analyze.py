"""Download public papers and turn selected notes into local Markdown via Codex CLI."""

import argparse
import ipaddress
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
import frontmatter
import httpx
import pymupdf

if __package__:
    from .figures import prepare
else:
    from figures import prepare

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = {
    "summary": "一句话总结", "background": "研究背景", "method": "方法",
    "experiments": "实验结果", "evaluation": "亮点与局限", "ideas": "延伸思考",
}
SCHEMA = {
    "type": "object",
    "properties": {
        **{key: {"type": "string"} for key in SECTIONS},
        "tags": {"type": "array", "items": {"type": "string"}},
    },
    "required": [*SECTIONS, "tags"],
    "additionalProperties": False,
}


def fetch(client, url):
    """Limit each request, including redirects to publisher or author CDNs."""
    for _ in range(6):
        parts = urlsplit(url)
        if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username:
            raise ValueError("仅接受公开 HTTP(S) 地址")
        addresses = socket.getaddrinfo(parts.hostname, parts.port or 443)
        if any(not ipaddress.ip_address(entry[4][0]).is_global for entry in addresses):
            raise ValueError("链接指向非公网地址")
        with client.stream("GET", url) as response:
            if response.has_redirect_location:
                url = urljoin(url, response.headers["location"])
                continue
            response.raise_for_status()
            data = bytearray()
            for chunk in response.iter_bytes(chunk_size=65536):
                data.extend(chunk)
                if len(data) > 100 * 1024 * 1024:
                    raise ValueError("下载超过 100 MiB，请自行保存 PDF")
            return str(response.url), bytes(data)
    raise ValueError("重定向次数过多")


def pdf_url(url):
    return re.sub(r"^https?://(?:www\.)?arxiv\.org/abs/", "https://arxiv.org/pdf/", url)


def paper_source(note):
    return note.get("paper") or note.get("project") or note.get("publication")


def paper_links(html, base):
    """Look only one page deep. Avoid following related papers or supplements."""
    soup = BeautifulSoup(html, "html.parser")
    for meta in soup.select('meta[name="citation_pdf_url"][content]'):
        yield urljoin(base, meta["content"])
    for tag in soup.select("a[href]"):
        link = urljoin(base, tag["href"])
        label = " ".join([tag.get_text(" ", strip=True), tag.get("title", ""), tag["href"]])
        if re.search(r"supplement|appendix|poster|slides|bibtex|\.zip|resume\.pdf|_sup\.pdf", label, re.I):
            continue
        file_link = "/bitstreams/" in link and ".pdf" in label.lower()
        if file_link or re.search(r"\.pdf(?:[?#]|$)|arxiv\.org/(abs|pdf)/", link, re.I):
            yield pdf_url(link)


def check_pdf(path, expected_title=None):
    with pymupdf.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass or not doc.page_count:
            raise ValueError("PDF 无效或需要密码")
        if expected_title:
            first_page = doc[0].get_text() + " " + (doc.metadata.get("title") or "")
            words = set(re.findall(r"[a-z0-9]{3,}", expected_title.lower()))
            if words and sum(word in first_page.lower() for word in words) < len(words) * 0.7:
                raise ValueError("PDF 首页与题名不符")


def publish(path, data):
    # Stage beside the destination so Windows inherits the project ACL instead
    # of the private ACL on the temporary directory used for the Codex run.
    handle = NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False)
    staged = Path(handle.name)
    try:
        with handle:
            handle.write(data)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def download(note, path, work):
    if path.exists():
        check_pdf(path)
        return
    tmp = work / "paper.pdf"
    url = paper_source(note)
    with httpx.Client(timeout=30, headers={"User-Agent": "GraphicsPaperNotes/1.0"}) as client:
        base, data = fetch(client, pdf_url(url))
        if b"%PDF-" in data[:1024]:
            tmp.write_bytes(data)
            check_pdf(tmp, note["title"])
        else:
            candidates = list(dict.fromkeys(paper_links(data[:4_000_000], base)))
            for link in candidates[:3]:
                try:
                    _, pdf = fetch(client, link)
                    if b"%PDF-" not in pdf[:1024]:
                        continue
                    tmp.write_bytes(pdf)
                    check_pdf(tmp, note["title"])
                except (httpx.HTTPError, OSError, ValueError, RuntimeError):
                    continue
                if not note.get("paper") and not urlsplit(link).query:
                    note["paper"] = link
                break
            else:
                raise ValueError("未找到与题名匹配的公开 PDF，请手动放入对应的 pdfs 目录")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError("PDF 已被其他任务保存，请重试")
    publish(path, tmp.read_bytes())


def extract(path, work):
    """Supply context pages for reading and separate candidates for publication."""
    with pymupdf.open(path) as doc:
        pages = [page.get_text(sort=True) for page in doc]
        if not 150 <= sum(len(page.strip()) for page in pages) <= 230_000:
            raise ValueError("论文可提取文字过少或过长，请先 OCR 或拆分后重试")
        text = "\n".join(f"\n[PDF 第 {i} 页]\n{page}" for i, page in enumerate(pages, 1))
        figures = prepare(doc, work)
        selected = [0]
        for pattern in (r"overview|pipeline|architecture|framework", r"\btable\s+\d|\bablation\b"):
            candidates = [i for i in range(len(pages)) if i not in selected]
            if candidates:
                i = max(candidates, key=lambda n: len(re.findall(pattern, pages[n], re.I)))
                selected.append(i)
        images = []
        for i in sorted(selected):
            page = doc[i]
            scale = 1800 / max(page.rect.width, page.rect.height)
            image = work / f"page-{i+1}.png"
            page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(image)
            images.append(image)
        return text, images, figures


def codex_binary():
    binary = shutil.which("codex")
    if binary:
        return binary
    extensions = Path.home() / ".vscode" / "extensions"
    bundled = list(extensions.glob("openai.chatgpt-*/bin/windows-*/codex.exe"))
    if bundled:
        return str(max(bundled, key=lambda p: p.stat().st_mtime))
    raise FileNotFoundError("找不到 Codex CLI，请安装并登录后重试")


def summarize(path, work):
    text, images, figures = extract(path, work)
    prompt = (ROOT / "prompts" / "summary.md").read_text(encoding="utf-8")
    prompt += "\n附图按以下顺序排列，先是供阅读的整页：" + "、".join(p.stem for p in images)
    if figures:
        prompt += "\n随后是可以插入笔记的候选原图，依次为："
        for section, fig in figures.items():
            images.append(fig.file)
            prompt += f"\n- {section}：PDF 第 {fig.page} 页，图 {fig.number}。"
    else:
        prompt += "\n没有可用的候选原图，不要插入图像占位符。"
    prompt += "\n论文原文如下\n" + text
    schema = work / "schema.json"
    schema.write_text(json.dumps(SCHEMA), encoding="utf-8")
    result = work / "analysis.json"
    cmd = [codex_binary(), "-a", "never", "exec", "--sandbox", "read-only",
           "--skip-git-repo-check", "--ephemeral", "--output-schema", str(schema)]
    for image in images:
        cmd.extend(["--image", str(image)])
    proc = subprocess.run([*cmd, "--output-last-message", str(result), "-"],
                          cwd=work, input=prompt.encode("utf-8"),
                          capture_output=True, timeout=1200)
    if proc.returncode or not result.exists():
        error = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        detail = error[-1][:250] if error else "检查 codex login status 或套餐额度"
        raise RuntimeError(f"Codex 未生成笔记，请重试。{detail}")
    return json.loads(result.read_text(encoding="utf-8")), figures


def split_note(note):
    parts = re.split(r"(?m)^##[ \t]+个人笔记[ \t]*$", note.content, maxsplit=1)
    heading = parts[0].strip()
    if heading and not re.fullmatch(r"# [^\r\n]+", heading):
        raise ValueError("已有自定义正文，已跳过。请将手写内容移到「## 个人笔记」下")
    return heading or "# " + note["title"], ("\n\n## 个人笔记" + parts[1] if len(parts) > 1 else "")


FIGURE_MARKER = re.compile(r"(?m)^[ \t]*\[\[FIG:(\d{1,3})\|([^\n]*)\]\][ \t]*$")


def insert_figure(body, fig, asset_dir, pdf_link, assets):
    """The model chooses placement and wording. Local PDF metadata supplies all paths."""
    used = False

    def insert(match):
        nonlocal used
        caption = match[2].strip()
        if (used or not fig or int(match[1]) != fig.number
                or not 1 <= len(caption) <= 240 or re.search(r"[\[\]<>*_\x60{}\\|$]", caption)):
            return ""
        used = True
        target = f"{asset_dir}/fig{fig.number:02d}.png"
        assets[target] = fig.file
        return (f"\n![{caption}]({target})\n\n"
                f"*图 {fig.number} · {caption}[原论文，第 {fig.page} 页]({pdf_link}#page={fig.page})*\n")

    return FIGURE_MARKER.sub(insert, body).strip()


def apply_result(note, result, figures, paper_id):
    title, personal = split_note(note)
    if not isinstance(result, dict) or set(result) != set(SCHEMA["required"]):
        raise ValueError("分析结果缺少栏目")
    tags = result["tags"]
    if not isinstance(tags, list) or not all(isinstance(tag, str) and tag.strip() for tag in tags):
        raise ValueError("标签格式不正确")
    content = [title]
    assets = {}
    url = (note.get("paper") or "").split("#")[0]
    if not re.fullmatch(r"https?://[^\s<>()\[\]{}]+", url):
        url = f"/pdfs/{paper_id}.pdf"
    for key, heading in SECTIONS.items():
        body = result[key]
        if not isinstance(body, str) or not body.strip() or re.search(
            r"^#{1,2}\s|<[/!]?[a-zA-Z][^>]*>|\{\{|!\[|\]\(\s*(?:javascript|data):", body, re.M | re.I
        ):
            raise ValueError(f"「{heading}」为空、含多余标题或不安全的标记")
        body = insert_figure(body, figures.get(key), f"/figures/{paper_id}", url, assets)
        if not body or "[[FIG:" in body:
            raise ValueError(f"请检查「{heading}」正文及插图标记")
        content.append(f"## {heading}\n\n{body}")
    note.content = "\n\n".join(content) + personal
    note["summary"] = " ".join(result["summary"].split())
    note["status"] = "completed"
    note["tags"] = list(dict.fromkeys([*(note.get("tags") or []), *tags]))
    return assets


def process(note, md, pdf, original, download_only):
    cache = ROOT / ".cache" / "analyze"
    cache.mkdir(parents=True, exist_ok=True)
    if not download_only:
        split_note(note)
    with TemporaryDirectory(dir=cache) as folder:
        work = Path(folder)
        download(note, pdf, work)
        assets = {}
        if not download_only:
            result, figures = summarize(pdf, work)
            paper_id = pdf.relative_to(ROOT / "pdfs").with_suffix("").as_posix()
            assets = apply_result(note, result, figures, paper_id)
        elif note.get("status") == "completed":
            return
        else:
            note["status"] = "downloaded"
        output = frontmatter.dumps(note, sort_keys=False) + "\n"
        if md.read_bytes() != original:
            raise RuntimeError("处理期间笔记已被修改，未覆盖现有内容")
        for url, file in assets.items():
            dest = ROOT / "docs" / "public" / url.lstrip("/")
            dest.parent.mkdir(parents=True, exist_ok=True)
            publish(dest, file.read_bytes())
        publish(md, output.encode("utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="批量下载 PDF 并用 Codex 精读。默认每次一篇。")
    parser.add_argument("--venue", choices=["siggraph", "siggraph-asia", "egsr"])
    parser.add_argument("--year", type=int)
    parser.add_argument("--slug", help="Markdown 文件名，省略 .md")
    parser.add_argument("--category", help="例如 Rendering")
    parser.add_argument("--limit", type=int, default=1)
    parser.add_argument("--dry-run", action="store_true", help="预览待处理项，不联网或写文件")
    parser.add_argument("--download-only", action="store_true", help="仅下载缺失 PDF，不运行 Codex")
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit 必须为正整数")
    papers = ROOT / "docs" / "papers"
    selected = failed = missing = 0
    for md in sorted(papers.glob("*/*/*.md")):
        relative = md.relative_to(papers)
        venue, year, _ = relative.parts
        if args.venue and venue != args.venue or args.year and year != str(args.year):
            continue
        if args.slug and md.stem != args.slug:
            continue
        pdf = (ROOT / "pdfs" / relative).with_suffix(".pdf")
        try:
            original = md.read_bytes()
            note = frontmatter.loads(original.decode("utf-8-sig"))
            if args.category and args.category.casefold() != str(note.get("category")).casefold():
                continue
            if args.download_only and pdf.is_file():
                continue
            if not args.download_only and note.get("status") == "completed":
                continue
            source = pdf if pdf.is_file() else paper_source(note)
            if not source:
                missing += 1
                print(f"[跳过] 缺少链接，请将 PDF 保存到 {pdf}")
                continue
            selected += 1
            print(f"[{selected}] {relative} ← {source}", flush=True)
            if not args.dry_run:
                process(note, md, pdf, original, args.download_only)
        except Exception as exc:
            failed += 1
            print(f"[失败] {relative} {exc}", file=sys.stderr)
        if selected >= args.limit:
            break
    action = "预览" if args.dry_run else "选中"
    print(f"{action} {selected} 篇，失败 {failed} 篇，缺少来源 {missing} 篇")
    return int(failed > 0 or (missing and not selected))


if __name__ == "__main__":
    raise SystemExit(main())
