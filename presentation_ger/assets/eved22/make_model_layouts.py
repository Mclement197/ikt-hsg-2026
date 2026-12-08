# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab"]
# ///
"""Generate the editable German value chains and both ER models from their draw.io sources."""
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

from reportlab.pdfbase.pdfmetrics import stringWidth


HERE = Path(__file__).resolve().parent
DIAGRAMS = HERE.parents[2] / "diagrams"
PROCESS_FILES = (
    "01_annual_declaration_and_advance_german_version.drawio",
    "02_mot_verification_and_settlement_german_version.drawio",
    "03_management_reporting_german_version.drawio",
)


def command(name, *args):
    return "\\" + name + "".join("{" + (f"{v:.2f}" if isinstance(v, float) else str(v)) + "}" for v in args)


def tex(text):
    return text.replace("&", r"\&").replace("_", r"\_").replace("%", r"\%")


def fit(text, width, height, size, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    while size >= 10:
        lines = []
        for word in text.split():
            if lines and stringWidth(lines[-1] + " " + word, font, size) <= width:
                lines[-1] += " " + word
            else:
                lines.append(word)
        if (len(lines) - 1) * (size + 1.5) + size <= height and all(
            stringWidth(line, font, size) <= width for line in lines
        ):
            return size, r"\\".join(tex(line) for line in lines)
        size -= .5
    raise ValueError(f"Too little space for {text!r} in {width:.1f} × {height:.1f}")


def chain_box(kind, x, y, width, height, label, size, bold=False):
    size, label = fit(label, width - 30, height - 3, size, bold)
    return command("ModelNode", kind, x, y, width, height, size, label)


def chain(page):
    stages = page.findall(".//object[@kind='value-stage']")
    paths = defaultdict(dict)
    for task in page.findall(".//object[@kind='value-task']"):
        paths[int(task.get("stage"))].setdefault(task.get("lane"), []).append(task.get("full_value"))
    result = []
    for i, stage in enumerate(stages):
        label = " ".join(stage.get("label").split())
        result.append(chain_box("ChainStage", 16 + i * 250, 97, 249, 63, label, 22, True))
    row = 558 / sum(len(group) for group in paths.values())
    y = 144
    for stage, lanes in paths.items():
        result.append(command("ChainGroup", stage, y, len(lanes) * row))
        for label, tasks in lanes.items():
            mid = y + row / 2
            size, label = fit(label, 155, row - 6, 20, True)
            result.append(command("ChainCondition", mid, size, label))
            width = 1045 / len(tasks)
            for i, task in enumerate(tasks):
                result.append(chain_box("ChainTask", 221 + width * i, mid, width - 2,
                                        row - 5, task, 21 if row > 52 else 18.5))
            y += row
    return result


# Keep the four columns and original links to individual fields. Moving the
# tables closer vertically leaves room for 16.5 px field names on a 720p slide.
TABLES = {
    "vehicle_owners": (18, 72, 224), "vehicles": (18, 239, 224), "vehicle_types": (18, 418, 224),
    "ownership_periods": (307, 72, 238), "tax_cases": (307, 237, 238),
    "payments": (307, 380, 238), "payment_allocations": (307, 569, 238),
    "tax_years": (649, 72, 249), "tax_rates": (649, 237, 249), "declarations": (649, 413, 249),
    "mot_centres": (973, 72, 255), "odometer_readings": (973, 189, 255),
    "tax_assessments": (973, 435, 255),
}
TRACKS = {
    435: 248, 450: 255, 465: 262, 490: 269, 520: 277, 545: 284, 550: 292, 570: 299,
    960: 555, 990: 568, 1010: 581, 1015: 595, 1045: 609, 1080: 626,
    1470: 910, 1500: 924, 1530: 940, 1550: 956, 2020: 1240, 2055: 1253, 2100: 1266,
}
CORRIDORS = {560: 211, 980: 357, 1510: 675}
# In the ANSI-SPARC drawing, stack the three short left-hand tables above the level captions.
# Leave room under the other tables for the constraint notes in the ANSI drawing.
ANSI_TOPS = {"vehicles": 176, "vehicle_types": 280, "ownership_periods": 68,
             "tax_cases": 231, "odometer_readings": 181, "tax_assessments": 439}


def er_layout(drawing, *, ansi=False):
    groups = {o.get("entity"): "AnsiBlue" if ansi else "ER" + o.get("group")
              for o in drawing.findall(".//object[@kind='table']")}
    assert groups.keys() == TABLES.keys()
    badges = {c.get("parent"): c.get("value") for c in drawing.iter("mxCell")
              if c.get("id", "").startswith("view_field_")}
    anchors = {}
    tables = []
    regions = []
    for table, (x, y, w) in TABLES.items():
        if ansi:
            y = ANSI_TOPS.get(table, y)
        fields = drawing.findall(f".//object[@kind='field'][@entity='{table}']")
        tables.append(command("EntityHead", x, y, w, groups[table], tex(table)))
        for i, field in enumerate(fields):
            key = field.get("key") or ""
            if field.get("column").startswith("supersedes_"):
                key = "FK*"
            value = field.get("column") + (" ?" if field.get("nullable") == "true" else "")
            row_y = y + 28 + i * 18.5
            anchors[field.get("id")] = (x, x + w, row_y + 9.25)
            badge = badges.get(field.get("id"))
            size = min(16.5, (w - 45 - (36 if badge else 0)) / stringWidth(value, "Helvetica", 1))
            tables.append(command("EntityField", x, row_y, w, "Stripe" if i % 2 else "white", key, size, tex(value)))
            if badge:
                tables.append(command("ViewBadge", x + w - 19, row_y + 9.25, badge))
        height = 28 + len(fields) * 18.5
        note = drawing.find(f".//mxCell[@id='note_{table}']") if ansi else None
        if note is not None:
            label = note.get("value")
            size = min(13.5, (w - 12) / stringWidth(label, "Helvetica", 1))
            tables.append(command("EntityNote", x, y + height, w, size, tex(label)))
            height += 18
        tables.append(command("EntityBorder", x, y, w, height))
        regions.append(command("EntityZoom", table.replace("_", "-"), x, y, w, height))

    links = []
    endpoints = []
    # The ANSI source leaves 160 extra draw.io units above its tables for the three level cards.
    corridors = {y + (160 if ansi else 0): slide_y for y, slide_y in CORRIDORS.items()}
    edge_labels = {c.get("parent"): c.get("value") for c in drawing.iter("mxCell")
                   if c.get("style", "").startswith("edgeLabel;") and c.get("value")}
    for link in drawing.findall(".//object[@kind='relationship']"):
        cell = link.find("mxCell")
        style = dict(token.split("=", 1) for token in cell.get("style").split(";") if "=" in token)
        source = anchors[cell.get("source")]
        target = anchors[cell.get("target")]
        start = (source[int(style["exitX"])], source[2])
        end = (target[int(style["entryX"])], target[2])
        points = [(int(p.get("x")), int(p.get("y"))) for p in cell.iter("mxPoint")]
        route = [start, (TRACKS[points[0][0]], start[1])]
        route.extend((TRACKS[tx], corridors[ty]) for tx, ty in points[1:-1])
        route.extend([(TRACKS[points[-1][0]], end[1]), end])
        coords = " -- ".join(f"({px},{py:g})" for px, py in route)
        colour = groups[link.get("child_entity")]
        links.append(command("EntityLink", colour, coords))
        for px, py in (start, end):
            endpoints.append(command("EntityPort", colour, px, py))
        if ansi and link.get("id") in edge_labels:
            endpoints.append(command("ReadingLinkLabel", route[1][0], (start[1] + end[1]) / 2,
                                     edge_labels[link.get("id")]))
    if ansi:
        for cell in drawing.iter("mxCell"):
            field = cell.get("parent")
            if field in anchors and cell.get("id", "").startswith("cardinality_"):
                left, right, y = anchors[field]
                on_left = float(cell.find("mxGeometry").get("x")) < 0
                endpoints.append(command("LinkEnd", "east" if on_left else "west",
                                         left - 3 if on_left else right + 3, y - 2, cell.get("value")))
    figure, zooms = ("AnsiDrawing", "AnsiRegions") if ansi else ("ProjectedER", "EntityRegions")
    return [rf"\newcommand{{\{figure}}}{{%", *("  " + s for s in links + tables + endpoints), "}",
            rf"\newcommand{{\{zooms}}}{{%", *("  " + s for s in regions), "}"]


def main():
    contents = ["% Deutsche draw.io-Modelle; erzeugt mit make_model_layouts.py."]
    for i, (name, filename) in enumerate(zip(("One", "Two", "Three"), PROCESS_FILES), 1):
        source = DIAGRAMS / "business_processes" / filename
        overview = chain(ET.parse(source).find(f"diagram[@id='p{i}-value-chain']"))
        contents.extend([rf"\newcommand{{\Chain{name}}}{{%", *("  " + s for s in overview), "}"])
    contents.extend(er_layout(ET.parse(DIAGRAMS / "er_diagram/ikt-proposed-er-diagram_german_version.drawio")))
    contents.extend(er_layout(ET.parse(DIAGRAMS / "er_diagram/EV-Tax-ER-ANSI-SPARC_german_version.drawio"), ansi=True))
    (HERE / "model-layouts.tex").write_text("\n".join(contents) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
