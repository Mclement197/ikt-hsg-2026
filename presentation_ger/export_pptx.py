# /// script
# requires-python = ">=3.11"
# dependencies = ["pymupdf==1.26.7", "python-pptx==1.0.2"]
# ///
"""Deutsche PDF- und PowerPoint-Fassung bauen: uv run presentation_ger/export_pptx.py"""
from datetime import datetime, timezone
from io import BytesIO
from itertools import pairwise
from pathlib import Path
from shutil import copy2
import subprocess
from tempfile import TemporaryDirectory

import pymupdf
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.lang import MSO_LANGUAGE_ID
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches

from assets.review_pdf import MODELS, PRESENTATION as HERE, STEM, checked_titles, diagram_regions, embedded_model_links, read_notes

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


def link_label(hotspot, text):
    hotspot.name = text
    hotspot._element.nvSpPr.cNvPr.hlinkClick.set("tooltip", text)


def pdf_reader_link(hotspot, fragment, label):
    hotspot.click_action.hyperlink.address = f"{PDF.name}#{fragment}"
    link_label(hotspot, label)


def add_scroll_animation(slide, picture, offsets):
    # PowerPoint's main click sequence consumes wheel/arrow events in Slide Show,
    # including reverse navigation. Motion paths use fractions of the slide size,
    # relative to the picture's ORIGINAL position, for both ends of each move.
    steps = []
    for i, ((x, y), (next_x, next_y)) in enumerate(pairwise(offsets)):
        tid = 3 + 4 * i
        path = f"M {x:.6f} {y:.6f} L {next_x:.6f} {next_y:.6f} E"
        steps.append(f"""
          <p:par><p:cTn id="{tid}" fill="hold">
            <p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
            <p:childTnLst><p:par><p:cTn id="{tid + 1}" fill="hold">
              <p:stCondLst><p:cond delay="0"/></p:stCondLst>
              <p:childTnLst><p:par><p:cTn id="{tid + 2}" presetClass="path" presetID="0"
                  nodeType="clickEffect" fill="hold" accel="25000" decel="25000">
                <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                <p:childTnLst><p:animMotion origin="layout" path="{path}" pathEditMode="relative">
                  <p:cBhvr><p:cTn id="{tid + 3}" dur="280" fill="hold"/>
                    <p:tgtEl><p:spTgt spid="{picture.shape_id}"/></p:tgtEl>
                    <p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst>
                  </p:cBhvr>
                </p:animMotion></p:childTnLst>
              </p:cTn></p:par></p:childTnLst>
            </p:cTn></p:par></p:childTnLst>
          </p:cTn></p:par>""")
    timing = parse_xml(f"""<p:timing {nsdecls('p')}><p:tnLst><p:par>
      <p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
        <p:childTnLst><p:seq concurrent="1" nextAc="seek">
          <p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>
            {''.join(steps)}
          </p:childTnLst></p:cTn>
          <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
          <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
        </p:seq></p:childTnLst>
      </p:cTn></p:par></p:tnLst></p:timing>""")
    slide._element.insert_element_before(timing, "p:extLst")


def add_scroll_diagram(deck, slide, page, bounds, windows):
    first = windows[0]
    scale = deck.slide_width / first.width
    header_height = round(deck.slide_height - first.height * scale)
    zoom = 2560 / first.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=bounds, annots=False)
    picture = slide.shapes.add_picture(
        BytesIO(pix.tobytes("png")), round((bounds.x0 - first.x0) * scale),
        header_height + round((bounds.y0 - first.y0) * scale),
        round(bounds.width * scale), round(bounds.height * scale))

    # The slide edges clip the other three sides of the oversized picture.
    # Keep the original opaque header above it throughout the animation.
    header = pymupdf.Rect(0, 0, page.rect.width, page.rect.height * header_height / deck.slide_height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2560 / page.rect.width, 1440 / page.rect.height), clip=header)
    slide.shapes.add_picture(BytesIO(pix.tobytes("png")), 0, 0, deck.slide_width, header_height).name = "Folienkopf"
    offsets = [((first.x0 - r.x0) * scale / deck.slide_width,
                (first.y0 - r.y0) * scale / deck.slide_height) for r in windows]
    add_scroll_animation(slide, picture, offsets)
    return picture


def copy_page_links(deck, slide, page):
    links = page.get_links()
    for link in links:
        if link.get("nameddest", "").startswith("diagram-"):
            # Keep the fixed header button active. The drawing itself uses native animations.
            if link["from"].y1 < page.rect.height * 54 / 720:
                pdf_reader_link(add_hotspot(deck, slide, page, link["from"]),
                                "nameddest=" + link["nameddest"], "Prozess im PDF durchblättern")
            continue
        hotspot = add_hotspot(deck, slide, page, link["from"])
        kind = link["kind"]
        if link.get("dest", "").startswith("/FitR"):
            name = link["nameddest"]
            if name.startswith("read-"):
                label = f"SQL-Abschnitt {name.rsplit('-', 1)[1]} im PDF vergrössern"
            else:
                table = name.split("-", 1)[1].replace("-", "_")
                label = f"Tabelle {table} im PDF vergrössern"
            pdf_reader_link(hotspot, "nameddest=" + name, label)
        elif kind in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED):
            target = deck.slides[link["page"]]
            hotspot.click_action.target_slide = target
            link_label(hotspot, f"Zur Folie: {target.shapes[0].name}")
        elif kind == pymupdf.LINK_URI:
            uri = link["uri"]
            hotspot.click_action.hyperlink.address = uri
            if uri.startswith("https://viewer.diagrams.net/"):
                link_label(hotspot, "Originaldiagramm in draw.io öffnen")
            else:
                link_label(hotspot, "Quellcode (EN) öffnen" if page.number == 16 else "SQLite-Datenbank auf GitHub öffnen")
        elif kind in (pymupdf.LINK_GOTOR, pymupdf.LINK_LAUNCH):
            target = link["file"]
            if not (HERE / target).is_file():
                raise ValueError(f"Missing linked file: {target}")
            if link.get("page", 0) > 0:
                target += f"#page={link['page'] + 1}"
            hotspot.click_action.hyperlink.address = target
            if target.endswith(".html"):
                label = "Lokales Portal (EN) öffnen"
            elif target.endswith(".sql"):
                label = f"SQL-Quelldatei öffnen: {Path(target).name}"
            else:
                label = f"Originaldiagramm öffnen · Seite {link.get('page', 0) + 1}"
            link_label(hotspot, label)
        else:
            raise ValueError(f"Unsupported PDF link on page {page.number + 1}: {link}")

    # Office uses the companion model files for the PDF's embedded-file actions.
    for filename, number, rect in embedded_model_links(page):
        path = MODELS / filename
        if path.read_bytes() != page.parent.embfile_get(filename):
            raise ValueError(f"Companion PDF differs from the embedded model: {filename}")
        hotspot = add_hotspot(deck, slide, page, rect)
        hotspot.click_action.hyperlink.address = path.relative_to(HERE).as_posix() + (f"#page={number + 1}" if number else "")
        link_label(hotspot, f"Modell-PDF offline öffnen · Seite {number + 1}")

    for field in page.widgets(types=[pymupdf.PDF_WIDGET_TYPE_LISTBOX]):
        pdf_reader_link(add_hotspot(deck, slide, page, field.rect), f"page={page.number + 1}&view=Fit",
                        "Vollständige SQL-Abfrage im PDF durchblättern")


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
    deck._element.sldSz.set("type", "screen16x9")
    deck.core_properties.title = scripts[0].title
    deck.core_properties.author = "Mathis Clément"
    deck.core_properties.last_modified_by = deck.core_properties.author
    deck.core_properties.created = deck.core_properties.modified = datetime.now(timezone.utc)
    deck.core_properties.subject = "HSG IKT · Fall A: Elektromobilität"
    deck.core_properties.language = "de-CH"
    deck.core_properties.comments = "Entwurf eines Informationssystems"
    with pymupdf.open(PDF) as pdf:
        titles = checked_titles(pdf, scripts)
        for i, (page, title) in enumerate(zip(pdf, titles, strict=True)):
            slide = deck.slides.add_slide(deck.slide_layouts[6])  # blank layout
            diagram = diagram_regions(page)
            if diagram:
                _, bounds, windows = diagram
                image = add_scroll_diagram(deck, slide, page, bounds, windows)
            else:
                pix = page.get_pixmap(matrix=pymupdf.Matrix(2560 / page.rect.width, 1440 / page.rect.height))
                image = slide.shapes.add_picture(BytesIO(pix.tobytes("png")), 0, 0,
                                                 width=deck.slide_width, height=deck.slide_height)
            image.name = title
            image._element.nvPicPr.cNvPr.set("descr", " ".join(page.get_text().split()))
            if i < len(notes):
                frame = slide.notes_slide.notes_text_frame
                frame.text = notes[i]
                for paragraph in frame.paragraphs:
                    for run in paragraph.runs:
                        run.font.language_id = MSO_LANGUAGE_ID.SWISS_GERMAN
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
        copy2(PDF, HERE / PDF.name)
        exported.replace(OUTPUT)
    print(f"{OUTPUT}: {len(titles)} Folien (16:9), {len(notes)} Sprechtexte")


if __name__ == "__main__":
    main()
