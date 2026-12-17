"""Locate numbered paper figures, including vector labels, directly on PDF pages."""

from dataclasses import dataclass
from pathlib import Path
import re

import pymupdf


CAPTION = re.compile(r"^fig(?:ure|\.)\s*(\d{1,3})\s*[.:：–—]\s*(.+)", re.I)
METHOD = [
    r"\b(pipeline|workflow|architecture|framework|overview|block diagram)\b|^our (method|approach|system) (starts|begins|takes|consists)",
    r"^our (method|approach|model|training|system)\b|\b(construction|procedure|algorithm|parameterization)\b",
    r"\b(illustration|visualization|schematic|input|output|training|kernels|sampling)\b",
]
RESULT = [
    r"\b(qualitative|visual) (results?|comparison)|\b(comparison|results?) (of|with|on|to|between)\b",
    r"\b(ablations?|comparison|comparing|compare|impact|failure|results?|effect)\b",
    r"\b(renderings?|rendered|examples?|simulations?|ours|reconstruction)\b",
]


@dataclass(frozen=True)
class Figure:
    page: int  # one-based PDF page
    number: int
    file: Path


def _region(page, caption, blocks):
    """Follow a caption upwards in its column until a prose or caption boundary."""
    width, height = page.rect.width, page.rect.height
    center = (caption[0] + caption[2]) / 2
    left = width / 2 + 1 if center > .64 * width else 0
    right = width / 2 - 1 if center < .36 * width else width
    bottom = caption[1] - 1
    top = 0
    labels = []
    for block in blocks:
        x0, y0, x1, y1, text = block[:5]
        if x1 <= left or x0 >= right or y0 >= bottom:
            continue
        # Axis labels can be a single long line with large gaps between columns.
        lines = [" ".join(s.split()) for s in text.splitlines() if s.strip()]
        prose = len(lines) > 1 and any(len(s) >= 50 and s.count(" ") >= 5 for s in lines)
        if y1 < height * .09 or CAPTION.match(text.strip()) or prose:
            top = max(top, y1 + 1)
        else:
            labels.append(pymupdf.Rect(block[:4]))
    if bottom - top < 36:
        return None

    bounds = pymupdf.Rect(left, top, right, bottom)
    ink = pymupdf.Rect()
    for kind, coords in page.get_bboxlog():
        if kind not in {"fill-image", "fill-path", "stroke-path", "fill-shade"}:
            continue
        mark = pymupdf.Rect(coords)
        if mark.height > height * .8 or mark.width > width * 1.1:
            continue
        ink |= mark & bounds
    # Reject text-only captions, decorative rules, and graphics far above the caption.
    if ink.width < 66 or ink.height < 32 or bottom - ink.y1 > 44:
        return None
    for label in labels:
        if label.y0 >= ink.y0 - 25 and label.y0 < bottom:
            ink |= label & bounds
    return (ink + (-5, -5, 5, 4)) & bounds


def _score(text, patterns):
    return next((len(patterns)-i for i, pattern in enumerate(patterns)
                 if re.search(pattern, text[:175], re.I)), 0)


def prepare(doc, work):
    """Propose one method figure and one comparison, not full-page screenshots."""
    choices = {"method": [], "experiments": []}
    for page in doc:
        if page.rotation:
            continue
        blocks = page.get_text("blocks")
        for block in blocks:
            match = CAPTION.match(" ".join(block[4].split()))
            if not match:
                continue
            number, text = int(match[1]), match[2]
            for section, patterns in [("method", METHOD), ("experiments", RESULT)]:
                score = _score(text, patterns)
                if section == "method" and page.number > len(doc) / 2:
                    score -= 1
                if score <= 0:
                    continue
                if page.number == 0:  # A teaser often advertises both the method and results.
                    score -= 1
                choices[section].append((score, page.number, number, block, blocks))
    proposals = {}
    used = set()
    for section, candidates in choices.items():
        for _, index, number, block, blocks in sorted(candidates, key=lambda x: -x[0])[:5]:
            if number in used:
                continue
            page = doc[index]
            try:
                clip = _region(page, block, blocks)
                if clip is None or clip.height > 1.5 * clip.width:
                    continue
                scale = min(6, 1900 / max(clip.width, clip.height))
                file = work / f"{section}-page-{index+1}-fig-{number}.png"
                page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=clip,
                                alpha=False, annots=False).save(file)
            except (RuntimeError, ValueError, OSError) as exc:
                print(f"跳过 PDF 第 {index+1} 页图 {number}：{exc}")
                continue
            used.add(number)
            proposals[section] = Figure(index+1, number, file)
            break
    return proposals
