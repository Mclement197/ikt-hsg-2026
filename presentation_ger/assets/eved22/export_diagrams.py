# /// script
# requires-python = ">=3.11"
# dependencies = ["pymupdf==1.26.7", "pillow", "reportlab"]
# ///
"""Export German process, value-chain and ER tabs as vectors, with in-slide process zooms."""
import argparse
from math import ceil
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from PIL import Image
import pymupdf

from make_model_layouts import DIAGRAMS, PROCESS_FILES

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "models"
# Display copy for the four compact information objects on slide 15.
# Their source identifiers, associations, full values and geometry are retained.
P3_INPUTS = {
    "sat-p3_extract-input": (11, "Stichtag und Steuerjahr\nregistrierte Halterperioden\nFälle und Nachweise"),
    "sat-p3_advance_query-input": (12, "Halterperiode × Steuerjahr\nFälle und Nachweise"),
    "sat-p3_adjustment_query-input": (11, "Festsetzungen\nursprüngliche\nVorauszahlungsforderung"),
    "sat-p3_compile-input": (10, "Jahr und Typ · Fahrzeuge\nMeilen · endgültige Steuer (GBP)\nunvollständige Segmente\nBruttodifferenzen"),
}


def select_tab(source, tab_id, destination, *, diagram_only=False):
    drawing = ET.parse(source)
    page = drawing.find(f"diagram[@id='{tab_id}']")
    if page is None:
        raise ValueError(f"{source.name}: missing tab {tab_id}")
    for other in drawing.findall("diagram"):
        if other is not page:
            drawing.getroot().remove(other)
    cells = page.find("mxGraphModel/root")
    for obj in list(cells):
        cell = obj if obj.tag == "mxCell" else obj.find("mxCell")
        if diagram_only and (obj.get("id") == "notes" or cell.get("parent") == "notes"):
            cells.remove(obj)
        else:
            obj.attrib.pop("link", None)  # Links into other tabs have no target in this export.
            if tab_id == "p3-revised-process" and obj.get("id") in P3_INPUTS:
                size, caption = P3_INPUTS[obj.get("id")]
                obj.set("label", "EINGABE\n" + caption)
                cell.set("style", re.sub(r"fontSize=\d+;", f"fontSize={size};", cell.get("style")))
    drawing.write(destination, encoding="utf-8", xml_declaration=True)


def stops(first, last, stride):
    if last <= first:
        return [first]
    count = ceil((last - first) / stride)
    return [first + (last - first) * i / count for i in range(count + 1)]


def reading_windows(page):
    """Scan overlapping bands of the actual artwork, including outlying branches and connectors."""
    w, h = page.rect.width, page.rect.height
    aspect = 1280 / (720 - 64)  # The compact slide header stays fixed.
    width = min(760, w, h * aspect)
    height = width / aspect
    pix = page.get_pixmap(colorspace=pymupdf.csGRAY)
    ink = Image.frombytes("L", (pix.width, pix.height), pix.samples).point(lambda v: 255 if v < 248 else 0)
    previous_x = 0
    for y in stops(0, h - height, .65 * height):
        band = ink.crop((0, int(y), ink.width, ceil(y + height))).getbbox()
        if band is None:
            continue
        left, right = max(0, band[0] - 12), min(w, band[2] + 12)
        if right - left <= width:
            positions = [min(w - width, max(0, (left + right - width) / 2))]
        else:
            positions = stops(left, right - width, .53 * width)
        if abs(positions[-1] - previous_x) < abs(positions[0] - previous_x):
            positions.reverse()
        for x in positions:
            yield pymupdf.Rect(x, y, x + width, y + height)
        previous_x = positions[-1]


def diagram_layout(key, filename, page):
    # Place the full vector sheet in the PDF. Its named detail rectangles also
    # give PowerPoint the exact positions through which to pan the same artwork.
    scale = min(1248 / page.rect.width, 636 / page.rect.height)
    w, h = page.rect.width * scale, page.rect.height * scale
    x, y = (1280 - w) / 2, 386 - h / 2
    lines = [rf"\DeclareDiagram{{{key}}}{{{x:.3f}}}{{{y:.3f}}}{{{w:.3f}}}{{{h:.3f}}}{{{filename}}}{{%"]
    for i, rect in enumerate(reading_windows(page), 1):
        coords = (x + rect.x0 * scale, y + rect.y0 * scale, x + rect.x1 * scale, y + rect.y1 * scale)
        lines.append(rf"  \DiagramWindow{{{i}}}" + "".join(f"{{{v:.3f}}}" for v in coords))
    lines.append("}")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawio", default="drawio", help="path to the draw.io Desktop executable")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        inputs, exports = Path(tmp) / "tabs", Path(tmp) / "pdf"
        inputs.mkdir()
        exports.mkdir()
        for i, filename in enumerate(PROCESS_FILES, 1):
            source = DIAGRAMS / "business_processes" / filename
            select_tab(source, f"p{i}-revised-process", inputs / f"p{i}-extended-epc-de.drawio", diagram_only=True)
            select_tab(source, f"p{i}-value-chain", inputs / f"p{i}-chain.drawio")
        for name, filename in (("er-project-model", "ikt-proposed-er-diagram"),
                               ("ansi-sparc", "EV-Tax-ER-ANSI-SPARC")):
            select_tab(DIAGRAMS / f"er_diagram/{filename}_german_version.drawio",
                       "ev-tax-er", inputs / f"{name}-de.drawio")
        subprocess.run([args.drawio, "--export", "--format", "pdf", "--crop", "--border", "10",
                        "--output", str(exports), str(inputs)], check=True)
        layout = ["% Vektoransichten der drei Prozessregister; erzeugt mit export_diagrams.py."]
        for i in range(1, 4):
            source = inputs / f"p{i}-extended-epc-de.drawio"
            with pymupdf.open(exports / source.with_suffix(".pdf").name) as pdf:
                if len(pdf) != 1 or not pdf[0].get_drawings():
                    raise ValueError(f"Expected one vector drawing for {source.stem}")
                text = " ".join(pdf[0].get_text().split())
                for obj in ET.parse(source).iter("object"):
                    label = " ".join(obj.get("label", "").split())
                    if label and label not in text:
                        raise ValueError(f"{source.stem} export is missing {obj.get('id')}: {label}")
                layout.extend(diagram_layout(f"p{i}-process", source.with_suffix(".pdf").name, pdf[0]))
        with pymupdf.open() as chains:
            for i in range(1, 4):
                path = exports / f"p{i}-chain.pdf"
                with pymupdf.open(path) as chain:
                    chains.insert_pdf(chain)
                path.unlink()
            chains.save(exports / "eVED_Value_Added_Chain_Diagrams_de.pdf", garbage=4, deflate=True)
        (exports / "views.tex").write_text("\n".join(layout) + "\n", encoding="utf-8")
        for path in exports.iterdir():
            path.replace(OUTPUT / path.name)


if __name__ == "__main__":
    main()
