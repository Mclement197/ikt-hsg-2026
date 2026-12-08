"""Prüft Folien, Verknüpfungen und Beispieldaten und rendert die deutsche Fassung.

Vom Repository-Stamm nach dem PDF-Build:
uv run --no-project --with pymupdf==1.26.7 --with pillow python presentation_ger/assets/review_pdf.py
"""
from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sqlite3
from unicodedata import normalize
from urllib.parse import parse_qs, unquote, urlsplit
import xml.etree.ElementTree as ET

import pymupdf

PRESENTATION = Path(__file__).resolve().parents[1]
STEM = "eved22_de"
DATABASE = PRESENTATION.parent / "database/electromobility.db"
MODELS = PRESENTATION / "assets/eved22/models"
TABLE_PAGES = (
    "vehicle_owners", "vehicle_types", "vehicles", "ownership_periods", "tax_years", "tax_rates",
    "tax_cases", "declarations", "declarations", "mot_centres", "odometer_readings", "odometer_readings",
    "tax_assessments", "tax_assessments", "payments", "payment_allocations",
)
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
        if name in views or not name.startswith(("diagram-", "read-", "er-", "ansi-")):
            continue
        fit, *coords = link["dest"].split()
        if fit != "/FitR" or len(coords) != 4 or link["page"] != page.number:
            raise ValueError(f"Invalid in-slide detail destination: {name}")
        rect = pymupdf.Rect(*map(float, coords)) * page.transformation_matrix
        if not page.rect.contains(rect) or rect.is_empty:
            raise ValueError(f"Off-page detail: {name}")
        views[name] = rect
    return views


def diagram_regions(page):
    views = {k: v for k, v in zoom_regions(page).items() if k.startswith("diagram-")}
    if not views:
        return None
    full, = (k for k in views if k.endswith("-full"))
    bounds = views.pop(full)
    prefix = full.removesuffix("-full")
    windows = [views[f"{prefix}-{i}"] for i in range(1, len(views) + 1)]
    if len(windows) < 2 or any(not (bounds + (-.01, -.01, .01, .01)).contains(r)
                               or abs(r.width - windows[0].width) > .01
                               or abs(r.height - windows[0].height) > .01 for r in windows):
        raise ValueError(f"Invalid diagram viewport on slide {page.number + 1}")
    return prefix.removeprefix("diagram-"), bounds, windows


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
        script = re.search(r"^\*\*Sprechtext\.\*\* (.+?)(?:\n\s*\n|\Z)", body, re.M | re.S)
        if not header.startswith(prefix) or not timing or not script:
            raise ValueError(f"Incomplete or out-of-order speaker notes: {header}")
        duration = int(timing[2])
        if seconds_at(timing[3]) != elapsed or seconds_at(timing[4]) != elapsed + duration:
            raise ValueError(f"Discontinuous timing on slide {number}")
        elapsed += duration
        notes.append(SlideNote(header[len(prefix):], timing[1], duration, script[1].strip()))
    return notes


def flat(text):
    return " ".join(normalize("NFKC", text).split())


def checked_titles(pdf, notes):
    if len(pdf) != 56 or len(notes) != 39:
        raise ValueError("Erwartet: 39 Hauptfolien und 17 Anhangseiten")
    titles = [note.title for note in notes] + ["A00 · Die Datenbank hinter den fünf Abrechnungen"]
    titles.extend(f"A{i:02} · {name}" for i, name in enumerate(TABLE_PAGES, 1))
    for i, (page, title) in enumerate(zip(pdf, titles, strict=True), 1):
        text = flat(page.get_text())
        if abs(page.rect.width / page.rect.height - 16 / 9) > .001 or "\ufffd" in text:
            raise ValueError(f"Unerwartetes Format oder Ersatzzeichen auf Folie {i}")
        if not all(part in text for part in title.split(" · ")):
            raise ValueError(f"Folie {i} entspricht nicht dem Notiz- oder Anhangtitel: {title}")
    return titles


def check_database(pdf):
    # Run the unmodified queries against a copy; the published database stays read-only.
    with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as original, \
            closing(sqlite3.connect(":memory:")) as db:
        original.backup(db)
        total = 0
        for number, table in enumerate(TABLE_PAGES, 1):
            query = db.execute(f'SELECT * FROM "{table}" ORDER BY 1')
            names, rows = [c[0] for c in query.description], query.fetchall()
            columns = range(len(names))
            if TABLE_PAGES.count(table) == 2:
                columns = range(6) if number == TABLE_PAGES.index(table) + 1 else [0, *range(6, len(names))]
            if number == TABLE_PAGES.index(table) + 1:
                total += len(rows)
            text = flat(pdf[39 + number].get_text())
            for i in columns:
                values = [str(row[i]) if row[i] is not None else "NULL" for row in rows]
                if " ".join([names[i], *values]) not in text:
                    raise ValueError(f"Gespeicherte Werte fehlen in A{number:02}: {table}.{names[i]}")
        if (total, len(set(TABLE_PAGES))) != (63, 13) or f"{total} Datensätze in 13 Tabellen" not in flat(pdf[39].get_text()):
            raise ValueError("Der Anhang muss 63 Datensätze in 13 Tabellen ausweisen")

        for filename, expected in {
            "expected_revenue": [("2028/29", "BEV", 2, 22000, 660, 0), ("2028/29", "PHEV", 2, 22000, 330, 0)],
            "additional_tax": [("2028/29", 5, 3, 1, 90, 120, 0)],
        }.items():
            sql = (DATABASE.parent / f"queries/{filename}.sql").read_text(encoding="utf-8")
            if db.execute(sql).fetchall() != expected:
                raise ValueError(f"Unerwartetes Abfrageergebnis: {filename}.sql")
    text = flat(pdf[28].get_text()).replace(" ", "")
    for row in ("2028/29BEV222000£6600", "2028/29PHEV222000£3300", "2028/29531£90£1200", "£990", "£210", "−£30"):
        if row not in text:
            raise ValueError(f"Auf Folie 29 fehlt das Abfrageergebnis {row}")


def embedded_model_links(page):
    # MuPDF omits GoToE from get_links(). Read the actual attachment action and hit area.
    pdf = page.parent
    for xref, kind, _ in page.annot_xrefs():
        if kind != pymupdf.PDF_ANNOT_LINK or pdf.xref_get_key(xref, "A/S")[1] != "/GoToE":
            continue
        name = pdf.xref_get_key(xref, "A/T/N")[1]
        dest = re.fullmatch(r"\[(\d+)\s*/Fit\]", pdf.xref_get_key(xref, "A/D")[1])
        if not dest or name not in pdf.embfile_names():
            raise ValueError(f"Ungültiger PDF-Anhangverweis auf Folie {page.number + 1}: {name}")
        coords = pdf.xref_get_key(xref, "Rect")[1].strip("[]").split()
        yield name, int(dest[1]), pymupdf.Rect(*map(float, coords)) * page.transformation_matrix


def check_links(pdf):
    sources = []
    for i, number in enumerate((8, 11, 14), 1):
        sources.append((number, f"p{i}-value-chain", "eVED_Value_Added_Chain_Diagrams_de.pdf", i - 1))
        sources.append((number + 1, f"p{i}-revised-process", f"p{i}-extended-epc-de.pdf", 0))
    sources += [(19, "ev-tax-er", "er-project-model-de.pdf", 0), (20, "ev-tax-er", "ansi-sparc-de.pdf", 0)]
    for number, tab, filename, target in sources:
        page = pdf[number - 1]
        web, = (l for l in page.get_links() if l.get("uri"))
        url = urlsplit(web["uri"])
        source_url = urlsplit(unquote(url.fragment.removeprefix("U")))
        source = PRESENTATION.parent / "diagrams" / source_url.path.split("/diagrams/")[-1]
        if (url.netloc != "viewer.diagrams.net" or parse_qs(url.query).get("page-id") != [tab]
                or source_url.netloc != "raw.githubusercontent.com" or not source.is_file()
                or ET.parse(source).find(f"diagram[@id='{tab}']") is None
                or (number in (19, 20) and ("ANSI-SPARC" in source.name) != (number == 20))):
            raise ValueError(f"Falsches draw.io-Register auf Folie {number}")
        (name, page_index, area), = embedded_model_links(page)
        if (name, page_index) != (filename, target) or pdf.embfile_get(name) != (MODELS / filename).read_bytes():
            raise ValueError(f"Falsches eingebettetes Modell auf Folie {number}")
        if not (web["from"] & area).is_empty:
            raise ValueError(f"Überlappende Modellverweise auf Folie {number}")
        for label, rect in (("Originaldiagramm", web["from"]), ("PDF (offline)", area)):
            text, = page.search_for(label)
            # The area must include whitespace on both sides and the underline below the text.
            if not rect.contains(text + (-1, 0, 1, 2)):
                raise ValueError(f"Ungültige Klickfläche auf Folie {number}: {label}")
        with pymupdf.open(stream=pdf.embfile_get(name), filetype="pdf") as document:
            if not document[target].get_drawings():
                raise ValueError(f"Kein Vektordiagramm: {filename}, Seite {target + 1}")
    portals = ("P1_Declaration_Portal", "P2_Settlement_Portal", "P3_Reporting_Portal")
    links = pdf[16].get_links()
    for portal in portals:
        path = f"diagrams/business_processes/{portal}"
        if (f"../{path}/index.html" not in {l.get("file") for l in links}
                or not (PRESENTATION.parent / path / "index.html").is_file()
                or f"https://github.com/Mclement197/ikt-hsg-2026/tree/main/{path}" not in {l.get("uri") for l in links}):
            raise ValueError(f"Fehlender Portal- oder Quellenverweis: {portal}")
    index = {l.get("nameddest"): l.get("page") for l in pdf[39].get_links()}
    for table in set(TABLE_PAGES):
        i = TABLE_PAGES.index(table) + 1
        if index.get(f"mock-A{i:02}") != 39 + i:
            raise ValueError(f"Falsches Indexziel: {table}")
    if index.get("abrechnungen") != 24 or "auf Folie 25" not in flat(pdf[39].get_text()):
        raise ValueError("A00 verweist nicht auf die fünf Abrechnungen")
    for page in list(pdf)[39:]:
        links = page.get_links()
        if (not any(l.get("nameddest") == "mock-A00" and l["page"] == 39 for l in links)
                or not any(l.get("uri", "").endswith("605cbeda667203568e21ff7c326a8a371bffa172/database/electromobility.db") for l in links)):
            raise ValueError(f"Rücksprung oder Datenbankquelle fehlt auf Seite {page.number + 1}")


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
        diagram = diagram_regions(page)
        if diagram:
            key, bounds, windows = diagram
            with pymupdf.open(MODELS / f"{key[:2]}-extended-epc-de.pdf") as source:
                if page.get_textbox(bounds).split() != source[0].get_text().split():
                    raise ValueError(f"Slide {page.number + 1} differs from the {key} vector export")
            words = page.get_text("words", clip=bounds)
            if not all(any(view.contains(pymupdf.Rect(word[:4])) for view in windows) for word in words):
                raise ValueError(f"Some diagram text is unreachable while scrolling {key}")
            readers[key] = {"windows": len(windows)}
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
    expected = {f"p{i}-process" for i in range(1, 4)}
    if (readers.keys() != expected | queries.keys()
            or [readers[f"p{i}-process"]["windows"] for i in (1, 2, 3)] != [15, 21, 17]
            or [(readers[k]["rows"], readers[k]["sections"]) for k in queries] != [(53, 5), (27, 3)]):
        raise ValueError("Unvollständige Prozess- oder SQL-Lesefelder")
    return readers


def check_ansi_drawing(pdf):
    source = PRESENTATION.parent / "diagrams/er_diagram/EV-Tax-ER-ANSI-SPARC_german_version.drawio"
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
                    constraint = drawing.find(f".//mxCell[@id='note_{table}']")
                    if constraint is not None and constraint.get("value") not in " ".join(text.split()):
                        raise ValueError(f"Missing ANSI-SPARC constraint in {table}")
                    # Both zoom rectangles include the same padding. A smaller
                    # table here would reintroduce the unreadable overview.
                    if abs(rect.width - diagrams["er-"][table].width) > .01:
                        raise ValueError(f"{table} differs in scale between the ER and ANSI-SPARC slides")
            if list(page.widgets()):
                raise ValueError(f"Unexpected scroll field on ER slide {page.number + 1}")
            if prefix == "ansi-":
                text = " ".join(page.get_text().split())
                for label in ("Externe Ebene", "Konzeptionelle Ebene", "Interne Ebene", "Datenbankseiten", "0..N", "Anfang", "Ende"):
                    if label not in text:
                        raise ValueError(f"Missing ANSI-SPARC explanation or diagram detail: {label}")
    if diagrams.keys() != {"er-", "ansi-"}:
        raise ValueError("Expected the ER model and the ANSI-SPARC drawing")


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
        check_database(pdf)
        check_links(pdf)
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
            ImageDraw.Draw(sheet).text((x, y - 18), f"Folie {number}", fill="black")
            if position == 3 or number == len(pdf):
                sheet.save(OUT / f"sheet-{number-position:02d}-{number:02d}.png")

    report = {"pages": len(titles), "main_slides": len(notes), "appendix_slides": len(titles) - len(notes),
              "spoken_words": sum(len(note.script.split()) for note in notes),
              "budget_seconds": budget, "slide_note_titles_match": True, "all_database_values_match": True,
              "query_results_match": True, "source_and_index_links": True,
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
