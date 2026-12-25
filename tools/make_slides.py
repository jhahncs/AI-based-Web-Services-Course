#!/usr/bin/env python3
"""AI활용SW개발 강의 슬라이드 생성기.

사용법:
    python tools/make_slides.py materials/slides/week01-video.md \
        materials/slides/week01-video.pptx

아웃라인(.md) 형식:
    # 덱 제목            <- 표지 제목 (첫 줄)
    부제 한 줄           <- 표지 부제 (선택, # 다음 줄)
    ## 슬라이드 제목
    - 불릿
      - 하위 불릿 (공백 2칸)
    > 발표자 노트 한 줄  <- 슬라이드 노트에 누적

16:9, 한국어 템플릿. .pptx는 GitHub에 올리지 않고 아웃라인(.md)과
이 스크립트만 저장소에 둔다.
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
TEAL = RGBColor(0x0E, 0x7C, 0x86)
LIGHT = RGBColor(0xF2, 0xF5, 0xF8)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x5A, 0x6B, 0x7C)
FONT = "맑은 고딕"


def parse_outline(text: str):
    title, subtitle, slides = "", "", []
    current = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            current = {"title": line[3:].strip(), "bullets": [], "notes": []}
            slides.append(current)
        elif current is None:
            if line.strip() and not subtitle:
                subtitle = line.strip()
        elif line.startswith("> "):
            current["notes"].append(line[2:].strip())
        elif line.lstrip().startswith("- "):
            indent = len(line) - len(line.lstrip())
            current["bullets"].append((indent // 2, line.lstrip()[2:].strip()))
    return title, subtitle, slides


def _box(slide, x, y, w, h):
    return slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))


def _set(run, size, bold=False, color=DARK):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
    bar = slide.shapes.add_shape(1, Inches(0.9), Inches(2.55), Inches(1.2), Inches(0.08))
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    tf = _box(slide, 0.9, 2.8, 11.5, 1.6).text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; _set(p.add_run(), 40, True, RGBColor(0xFF, 0xFF, 0xFF))
    p.runs[0].text = title
    if subtitle:
        tf2 = _box(slide, 0.9, 4.5, 11.5, 1.0).text_frame; tf2.word_wrap = True
        p2 = tf2.paragraphs[0]; _set(p2.add_run(), 20, False, RGBColor(0xC7, 0xD2, 0xDE))
        p2.runs[0].text = subtitle
    tf3 = _box(slide, 0.9, 6.6, 11.5, 0.5).text_frame
    p3 = tf3.paragraphs[0]; _set(p3.add_run(), 13, False, RGBColor(0x8A, 0x9B, 0xB0))
    p3.runs[0].text = "AI활용SW개발 · 2027년 1학기 · 제주대학교 경영정보학과"


def add_content_slide(prs, spec, number, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = LIGHT; bg.line.fill.background()
    bar = slide.shapes.add_shape(1, 0, 0, Inches(0.18), prs.slide_height)
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    tf = _box(slide, 0.7, 0.45, 11.9, 1.0).text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; _set(p.add_run(), 30, True, NAVY); p.runs[0].text = spec["title"]
    body = _box(slide, 0.9, 1.7, 11.6, 5.2).text_frame; body.word_wrap = True
    for i, (level, text) in enumerate(spec["bullets"]):
        para = body.paragraphs[0] if i == 0 else body.add_paragraph()
        para.level = min(level, 2)
        para.space_after = Pt(14 if level == 0 else 8)
        prefix = "•  " if level == 0 else "–  "
        run = para.add_run(); _set(run, 22 if level == 0 else 19, False, DARK)
        run.text = prefix + text
    foot = _box(slide, 11.6, 6.95, 1.2, 0.4).text_frame
    fp = foot.paragraphs[0]; fp.alignment = PP_ALIGN.RIGHT
    _set(fp.add_run(), 12, False, GRAY); fp.runs[0].text = f"{number} / {total}"
    if spec["notes"]:
        slide.notes_slide.notes_text_frame.text = "\n".join(spec["notes"])


def build(outline_path: Path, out_path: Path) -> int:
    title, subtitle, slides = parse_outline(outline_path.read_text(encoding="utf-8"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)  # 16:9
    add_title_slide(prs, title, subtitle)
    total = len(slides) + 1
    for i, spec in enumerate(slides, start=2):
        add_content_slide(prs, spec, i, total)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)
    return total


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    n = build(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"{sys.argv[2]}: {n} slides")
