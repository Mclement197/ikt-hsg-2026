# /// script
# requires-python = ">=3.11"
# dependencies = ["pymupdf==1.26.7", "python-pptx==1.0.2"]
# ///
"""Run `uv run presentation/export_pptx.py` to rebuild and export the English deck."""
from io import BytesIO
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import pymupdf
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches

from assets.review_pdf import PRESENTATION as HERE, STEM, checked_titles, read_notes

BUILD = HERE / "build"
PDF = BUILD / f"{STEM}.pdf"
OUTPUT = HERE / f"{STEM}.pptx"


def add_hotspot(deck, slide, page, rect):
    sx, sy = deck.slide_width / page.rect.width, deck.slide_height / page.rect.height
    hotspot = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, round(rect.x0 * sx), round(rect.y0 * sy),
                                     round(rect.width * sx), round(rect.height * sy))
    # A filled but fully transparent rectangle remains clickable over its whole area.
    hotspot.fill.solid()
    hotspot.fill.fore_color.rgb = RGBColor(255, 255, 255)
    alpha = OxmlElement("a:alpha")
    alpha.set("val", "0")
    hotspot._element.spPr.solidFill.srgbClr.append(alpha)
    hotspot.line.fill.background()
    hotspot.shadow.inherit = False
    return hotspot


def pdf_reader_link(hotspot, fragment):
    hotspot.click_action.hyperlink.address = f"{PDF.name}#{fragment}"
    hotspot.name = f"Open PDF reader · {fragment}"


def copy_page_links(deck, slide, page):
    links = page.get_links()
    for link in links:
        hotspot = add_hotspot(deck, slide, page, link["from"])
        kind = link["kind"]
        if link.get("dest", "").startswith("/FitR"):
            pdf_reader_link(hotspot, "nameddest=" + link["nameddest"])
        elif kind in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED):
            target = deck.slides[link["page"]]
            hotspot.click_action.target_slide = target
            hotspot.name = f"Go to {target.shapes[0].name}"
        elif kind == pymupdf.LINK_URI:
            hotspot.click_action.hyperlink.address = link["uri"]
            hotspot.name = link["uri"]
        elif kind in (pymupdf.LINK_GOTOR, pymupdf.LINK_LAUNCH):
            target = link["file"]
            if not (HERE / target).is_file():
                raise ValueError(f"Missing linked file: {target}")
            if link.get("page", 0) > 0:
                target += f"#page={link['page'] + 1}"
            hotspot.click_action.hyperlink.address = target
            hotspot.name = target
        else:
            raise ValueError(f"Unsupported PDF link on page {page.number + 1}: {link}")

    for field in page.widgets(types=[pymupdf.PDF_WIDGET_TYPE_LISTBOX]):
        pdf_reader_link(add_hotspot(deck, slide, page, field.rect), f"page={page.number + 1}&view=Fit")
    # get_links() omits SetOCGState actions. Use the corresponding vector zoom
    # in the companion PDF instead of exporting a non-functional section button.
    doc = page.parent
    for xref, _, _ in page.annot_xrefs():
        if doc.xref_get_key(xref, "A/S")[1] != "/SetOCGState":
            continue
        state = re.fullmatch(r"\[/ON (\d+) 0 R\]", doc.xref_get_key(xref, "A/State")[1])
        if not state:
            raise ValueError(f"Unknown reader control on page {page.number + 1}")
        key, section = doc.xref_get_key(int(state[1]), "Name")[1].split(" section ")
        dest = f"read-{key}-{section}"
        if not any(link.get("nameddest") == dest for link in links):
            raise ValueError(f"No zoom destination for {dest}")
        coords = doc.xref_get_key(xref, "Rect")[1].strip("[]").split()
        rect = pymupdf.Rect(*map(float, coords)) * page.transformation_matrix
        pdf_reader_link(add_hotspot(deck, slide, page, rect), "nameddest=" + dest)


def main():
    # -g reruns LaTeX even when latexmk finds no changed inputs. Read only the
    # build output from this successful run, never a pre-existing published PDF.
    previous = PDF.stat().st_mtime_ns if PDF.exists() else None
    subprocess.run(["latexmk", "-g", "-r", "build/latexmkrc", f"{STEM}.tex"],
                   cwd=HERE, check=True)
    if not PDF.is_file() or PDF.stat().st_mtime_ns == previous:
        raise RuntimeError(f"LaTeX did not produce a fresh {PDF.name}")

    scripts = read_notes()
    notes = [f"{note.timing}\n\n{note.script}" for note in scripts]
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(40 / 3), Inches(7.5)
    deck.core_properties.title = scripts[0].title
    deck.core_properties.author = "Mathis Clément"
    deck.core_properties.subject = "Case A · English review draft"
    with pymupdf.open(PDF) as pdf:
        titles = checked_titles(pdf, scripts)
        for i, (page, title) in enumerate(zip(pdf, titles, strict=True)):
            w, h = page.rect.width, page.rect.height
            pix = page.get_pixmap(matrix=pymupdf.Matrix(2560 / w, 1440 / h), alpha=False)
            slide = deck.slides.add_slide(deck.slide_layouts[6])  # blank layout
            image = slide.shapes.add_picture(BytesIO(pix.tobytes("png")), 0, 0,
                                             width=deck.slide_width, height=deck.slide_height)
            image.name = title
            image._element.nvPicPr.cNvPr.set("descr", " ".join(page.get_text().split()))
            if i < len(notes):
                slide.notes_slide.notes_text_frame.text = notes[i]
        # Create all destination slides before wiring the two-way appendix index.
        for slide, page in zip(deck.slides, pdf, strict=True):
            copy_page_links(deck, slide, page)

    with TemporaryDirectory(dir=BUILD) as tmp:
        exported = Path(tmp) / OUTPUT.name
        deck.save(exported)
        reopened = Presentation(exported)
        if [s.shapes[0].name for s in reopened.slides] != titles:
            raise ValueError("Slide order did not survive PowerPoint export")
        if [s.notes_slide.notes_text_frame.text for s in list(reopened.slides)[:len(notes)]] != notes:
            raise ValueError("Speaker notes did not survive PowerPoint export")
        exported.replace(OUTPUT)
    print(f"{OUTPUT}: {len(titles)} widescreen slides, {len(notes)} sets of speaker notes")


if __name__ == "__main__":
    main()
