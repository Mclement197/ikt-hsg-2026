"""Check the English deck against its notes and supplied appendix; render at 1280 × 720.

From the repository root, after building the PDF:
uv run --no-project --with pymupdf==1.26.7 --with pillow python presentation/assets/review_pdf.py
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from unicodedata import normalize
import xml.etree.ElementTree as ET

import pymupdf

PRESENTATION = Path(__file__).resolve().parents[1]
STEM = "eved22_en"
APPENDIX = PRESENTATION / "appendix/eVED_full_database_appendix.pdf"
OUT = PRESENTATION / "build/review"


@dataclass(frozen=True)
class SlideNote:
    title: str
    timing: str
    seconds: int
    script: str


def zoom_regions(page):
    """The named in-page zoom rectangles, in the order the reader encounters them."""
    views = {}
    for link in page.get_links():
        name = link.get("nameddest", "")
        if name in views or not name.startswith(("read-", "er-", "ansi-")):
            continue
        fit, *coords = link["dest"].split()
        if fit != "/FitR" or len(coords) != 4 or link["page"] != page.number:
            raise ValueError(f"Invalid in-slide detail destination: {name}")
        rect = pymupdf.Rect(*map(float, coords)) * page.transformation_matrix
        if not page.rect.contains(rect) or rect.is_empty:
            raise ValueError(f"Off-page detail: {name}")
        views[name] = rect
    return views


def seconds_at(timecode):
    minutes, seconds = map(int, timecode.split(":"))
    return minutes * 60 + seconds


def read_notes():
    source = (PRESENTATION / f"{STEM}_notes.md").read_text(encoding="utf-8")
    notes = []
    elapsed = 0
    for number, section in enumerate(re.split(r"^## ", source, flags=re.M)[1:], 1):
        header, body = section.split("\n", 1)
        prefix = f"{number:02d} · "
        timing = re.search(r"^\*\*((\d+) s · (\d+:\d{2})–(\d+:\d{2}))\*\*$", body, re.M)
        script = re.search(r"^\*\*Script\.\*\* (.+?)(?:\n\s*\n|\Z)", body, re.M | re.S)
        if not header.startswith(prefix) or not timing or not script:
            raise ValueError(f"Incomplete or out-of-order speaker notes: {header}")
        duration = int(timing[2])
        if seconds_at(timing[3]) != elapsed or seconds_at(timing[4]) != elapsed + duration:
            raise ValueError(f"Discontinuous timing on slide {number}")
        elapsed += duration
        notes.append(SlideNote(header[len(prefix):], timing[1], duration, script[1].strip()))
    return notes


def checked_titles(pdf, notes):
    """Match the narrated pages to their scripts and every appendix page to the original."""
    titles = []
    with pymupdf.open(APPENDIX) as appendix:
        if len(pdf) != len(notes) + len(appendix):
            raise ValueError("Page count does not match the notes plus the full database appendix")
        for i, page in enumerate(pdf):
            text = normalize("NFKC", " ".join(page.get_text().split()))
            if abs(page.rect.width / page.rect.height - 16 / 9) > .001 or "\ufffd" in text:
                raise ValueError(f"Unexpected page size or replacement glyph on page {i + 1}")
            if i < len(notes):
                title = notes[i].title
                # The process identifier and the RASCI title sit on separate header lines.
                if not all(part in text for part in title.split(" · ")):
                    raise ValueError(f"Slide {i + 1} does not match its notes: {title}")
            else:
                index = i - len(notes)
                original = appendix[index].get_text()
                if text != normalize("NFKC", " ".join(original.split())):
                    raise ValueError(f"Appendix page A{index:02d} differs from the supplied PDF")
                label, heading = original.splitlines()[1:3]
                title = f"{label} · {heading}"
            titles.append(title)
    return titles


def layout_issues(page):
    off_page, overlaps, lines = [], [], []
    bounds = page.rect + (-.5, -.5, .5, .5)
    for block_id, block in enumerate(page.get_text("dict")["blocks"]):
        for line in block.get("lines", []):
            text = "".join(span["text"] for span in line["spans"]).strip()
            if not text:
                continue
            rect = pymupdf.Rect(line["bbox"])
            if not bounds.contains(rect):
                off_page.append({"page": page.number + 1, "text": text, "bbox": list(rect)})
            for other_id, other_text, other in lines:
                intersection = rect & other
                if (block_id != other_id and min(intersection.width, intersection.height) > 2
                        and intersection.get_area() > .12 * min(rect.get_area(), other.get_area())):
                    overlaps.append({"page": page.number + 1, "a": other_text, "b": text})
            lines.append((block_id, text, rect))
    return off_page, overlaps


def check_readers(pdf):
    queries = {"Revenue": "expected_revenue.sql", "Adjustments": "additional_tax.sql"}
    readers = {}
    for page in pdf:
        for field in page.widgets(types=[pymupdf.PDF_WIDGET_TYPE_LISTBOX]):
            key = field.field_name.removeprefix("scroll-")
            views = zoom_regions(page)
            rows = field.choice_values
            if key in readers or not rows or len(views) < 2:
                raise ValueError(f"Incomplete or duplicate reader: {key}")
            readers[key] = {"rows": len(rows), "sections": len(views)}
            if key in queries:
                source = (PRESENTATION.parent / "database/queries" / queries[key]).read_text(encoding="utf-8")
                printed = [line.strip() for rect in views.values()
                           for line in page.get_textbox(rect).splitlines()[1:] if line.strip()]
                if (rows != source.splitlines() or printed != [line.strip() for line in rows if line.strip()]
                        or any(line.lstrip().startswith(("--", "/*")) for line in rows)):
                    raise ValueError(f"Scroll field or printed listing differs from the runnable SQL: {key}")
    expected = {"EpcOne", "EpcTwo", "EpcThree", "Entity", "Role"}
    if readers.keys() != expected | queries.keys():
        raise ValueError("Expected three EPC readers, two ER readers and both query readers")
    return readers


def check_ansi_drawing(pdf):
    source = PRESENTATION.parent / "diagrams/er_diagram/EV-Tax-ER-ANSI-SPARC.drawio"
    drawing = ET.parse(source)
    tables = [o.get("entity") for o in drawing.findall(".//object[@kind='table']")]
    diagrams = {}
    for page in pdf:
        regions = zoom_regions(page)
        for prefix in ("er-", "ansi-"):
            if not any(name.startswith(prefix) for name in regions):
                continue
            if regions.keys() != {prefix + table.replace("_", "-") for table in tables}:
                raise ValueError(f"Missing ER table on slide {page.number + 1}")
            diagrams[prefix] = {t: regions[prefix + t.replace("_", "-")] for t in tables}
            for table, rect in diagrams[prefix].items():
                text = page.get_textbox(rect)
                fields = drawing.findall(f".//object[@kind='field'][@entity='{table}']")
                if any(field.get("column") not in text for field in fields):
                    raise ValueError(f"A field is missing from {table} on slide {page.number + 1}")
                if prefix == "ansi-":
                    badges = [c.get("value") for c in drawing.iter("mxCell")
                              if c.get("id", "").startswith("view_field_") and
                              c.get("parent") in {field.get("id") for field in fields}]
                    printed = [s for s in text.splitlines() if s in ("O", "M", "O M")]
                    if sorted(printed) != sorted(badges):
                        raise ValueError(f"Role badges differ from the ANSI-SPARC source in {table}")
    if diagrams.keys() != {"er-", "ansi-"} or diagrams["er-"] != diagrams["ansi-"]:
        raise ValueError("The two ER slides must use the same table positions")


def main():
    from PIL import Image, ImageDraw

    OUT.mkdir(parents=True, exist_ok=True)
    notes = read_notes()
    budget = sum(note.seconds for note in notes)
    if budget > 15 * 60:
        raise ValueError("Narration exceeds the 15-minute recording budget")
    off_page, collisions = [], []
    with pymupdf.open(PRESENTATION / f"{STEM}.pdf") as pdf:
        titles = checked_titles(pdf, notes)
        readers = check_readers(pdf)
        check_ansi_drawing(pdf)
        text_pages = []
        sheet = None
        for number, page in enumerate(pdf, 1):
            text_pages.append(page.get_text())
            outside, overlaps = layout_issues(page)
            off_page.extend(outside)
            collisions.extend(overlaps)
            scale = pymupdf.Matrix(1280 / page.rect.width, 720 / page.rect.height)
            pix = page.get_pixmap(matrix=scale, alpha=False)
            image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            image.save(OUT / f"page-{number:02d}.png")
            position = (number - 1) % 4
            if position == 0:
                sheet = Image.new("RGB", (1600, 950), "#dce4e5")
            x, y = 10 + 800 * (position % 2), 25 + 475 * (position // 2)
            image.thumbnail((780, 440), Image.Resampling.LANCZOS)
            sheet.paste(image, (x, y))
            ImageDraw.Draw(sheet).text((x, y - 18), f"PDF page {number}", fill="black")
            if position == 3 or number == len(pdf):
                sheet.save(OUT / f"sheet-{number-position:02d}-{number:02d}.png")

    report = {"pages": len(titles), "main_slides": len(notes), "appendix_slides": len(titles) - len(notes),
              "spoken_words": sum(len(note.script.split()) for note in notes),
              "budget_seconds": budget, "slide_note_titles_match": True, "full_appendix_text_matches": True,
              "complete_query_listings": True, "complete_ansi_drawing": True,
              "scroll_readers": readers, "off_page_text": off_page,
              "possible_text_collisions": collisions, "all_pages_rendered": True, "visual_inspection_required": True}
    (OUT / "pdf_review.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUT / "all_pages.txt").write_text("\n\n".join(
        f"PAGE {i}\n{text}" for i, text in enumerate(text_pages, 1)), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if off_page:
        raise ValueError("Off-page text found; see pdf_review.json")


if __name__ == "__main__":
    main()
