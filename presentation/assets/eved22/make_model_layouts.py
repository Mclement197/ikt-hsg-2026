"""Reflow the project drawings as editable TikZ. Run with: uv run --with reportlab make_model_layouts.py"""

from collections import defaultdict
from pathlib import Path
from string import ascii_uppercase
import xml.etree.ElementTree as ET

from reportlab.pdfbase.pdfmetrics import stringWidth


HERE = Path(__file__).resolve().parent
DIAGRAMS = HERE.parents[2] / "diagrams"
PROCESS_DIR = DIAGRAMS / "business_processes"
NAMES = ("One", "Two", "Three")

# A path ends at a branch, hand-off or terminal event. Only the reading order
# is specified here; its labels and next-path letters come from the source edges.
LANES = (
    (
        "open submit submitted", "submission_merge validate validation_split",
        "invalid request_correction correction_requested correct resubmitted",
        "accepted calculate calculated store_declaration stored check_requirement requirement_split",
        "zero_due confirm_zero zero_closed",
        "positive_due issue_request payment_requested reconcile receipts_reviewed compare_coverage coverage_split",
        "covered confirm_paid paid_closed", "partial notify_partial partial_notified",
        "unpaid notify_missing missing_notified", "followup_merge record_followup followup_open",
    ),
    (
        "start record verified", "reading_merge validate_pair validation_split",
        "needs_clarification request_clarification clarification_requested resolve_issue clarification_split",
        "corrected", "unavailable hold withheld", "pair_accepted calculate assessed compare decision",
        "due dueaction duestate check_payment payment_split", "payment_confirmed duepay dueend",
        "payment_unconfirmed document_payment_pending payment_pending", "zero zeroaction zerostate",
        "refund refundaction refundstate refundpay refund_split", "refund_confirmed record_refund refundend",
        "refund_unconfirmed document_refund_pending refund_pending", "completed_merge reconcile balance_split",
        "balance_zero close closed", "residual document_residual balance_open",
    ),
    (
        "start", "extract_merge extract available check quality_split",
        "issues", "correction_merge log withheld correct refreshed", "accepted analysis_split",
        "advance_query advance_ready", "adjustment_query adjustment_ready",
        "analysis_join compile compiled", "review_merge review review_split",
        "review_source_issue", "revision_needed revise revised", "approved release released plan end",
    ),
)


def command(name, *args):
    return "\\" + name + "".join("{" + (f"{v:.2f}" if isinstance(v, float) else str(v)) + "}" for v in args)


def tex(text):
    return text.replace("&", r"\&").replace("_", r"\_").replace("%", r"\%")


def wrapped(text, width, size, font):
    lines = []
    for word in text.split():
        if lines and stringWidth(lines[-1] + " " + word, font, size) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def fit(text, width, height, size, bold=False):
    font = "Helvetica-Bold" if bold else "Helvetica"
    while size >= 15:
        lines = wrapped(text, width, size, font)
        if (len(lines) - 1) * (size + 1.5) + size <= height and all(
            stringWidth(line, font, size) <= width for line in lines
        ):
            return size, r"\\".join(tex(line) for line in lines)
        size -= .5
    raise ValueError(f"Too little space for {text!r} in {width:.1f} × {height:.1f}")


def box(kind, x, y, width, height, label, size, bold=False):
    padding = 30 if kind.startswith("Chain") else 20
    size, label = fit(label, width - padding, height - 3, size, bold)
    return command("ModelNode", kind, x, y, width, height, size, label)


def reader_row(y, heading, nodes, destination=""):
    """One labelled path. Events, functions and gates keep their source notation."""
    result = [command("ReaderRowTitle", y, tex(heading), tex(destination))]
    gap = 27
    gates = sum(kind == "FlowGate" for kind, _ in nodes)
    available = 1056 - gap * (len(nodes) - 1) - 62 * gates
    width = min(395, available / max(1, len(nodes) - gates))
    x = 22
    for i, (kind, label) in enumerate(nodes):
        w = 62 if kind == "FlowGate" else width
        if kind == "FlowGate":
            result.append(command("ModelNode", kind, x, y + 72, w, w, 23, label))
        else:
            result.append(box(kind, x, y + 72, w, 85, label, 30))
        x += w
        if i + 1 < len(nodes):
            result.append(command("FlowArrow", x + 2, x + gap - 2, y + 72))
        x += gap
    return result


def chain(page):
    stages = page.findall(".//object[@kind='value-stage']")
    paths = defaultdict(dict)
    for task in page.findall(".//object[@kind='value-task']"):
        paths[int(task.get("stage"))].setdefault(task.get("lane"), []).append(task.get("full_value"))
    result = []
    for i, stage in enumerate(stages):
        label = " ".join(stage.get("label").split())
        result.append(box("ChainStage", 16 + i * 250, 97, 249, 63, label, 22, True))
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
                result.append(box("ChainTask", 221 + width * i, mid, width - 2,
                                  row - 5, task, 21 if row > 52 else 18.5))
            y += row
    return result


def process(page, paths, prefix):
    def local(node_id):
        return node_id.removeprefix(prefix)

    nodes = {}
    edges = defaultdict(list)
    for obj in page.iter("object"):
        cell = obj.find("mxCell")
        if cell.get("parent") != "flow":
            continue
        if obj.get("kind") == "control-flow":
            edges[local(cell.get("source"))].append(local(cell.get("target")))
        elif cell.get("vertex"):
            nodes[local(obj.get("id"))] = (obj.get("kind"), " ".join(obj.get("label").split()))

    lanes = [ids.split() for ids in paths]
    flattened = [node for lane in lanes for node in lane]
    assert len(flattened) == len(nodes) and set(flattened) == set(nodes)
    starts = {lane[0]: letter for lane, letter in zip(lanes, ascii_uppercase)}
    shapes = {"event": "FlowEvent", "function": "FlowFunction", "xor": "FlowGate", "and": "FlowGate"}
    rows, transcript = [], []
    for lane in lanes:
        for current, following in zip(lane, lane[1:]):
            assert edges[current] == [following], (current, edges[current], following)
        letter = starts[lane[0]]
        destinations = sorted(starts[t] for t in edges[lane[-1]])
        joiner = " + " if nodes[lane[-1]][0] == "and" else " / "
        end = "Next: " + joiner.join(destinations) if destinations else "End of path"
        transcript.append("Path " + letter)
        transcript.extend(f"{nodes[n][0].capitalize()}: {nodes[n][1]}"
                          if nodes[n][0] in ("event", "function") else nodes[n][1] for n in lane)
        transcript.extend([end, ""])
        # Split a long lane at an edge, never by dropping or abbreviating a node.
        split = (len(lane) + 1) // 2 if len(lane) > 4 else len(lane)
        for offset in range(0, len(lane), split):
            ids = lane[offset:offset + split]
            content = [(shapes[nodes[n][0]], nodes[n][1]) for n in ids]
            heading = "Path " + letter + (" · continued" if offset else "")
            rows.append((letter, heading, content, end if ids[-1] == lane[-1] else f"Continue on {letter}"))
    sections = []
    for start in range(0, len(rows), 3):
        group = rows[start:start + 3]
        title = "Path " + group[0][0] if group[0][0] == group[-1][0] else f"Paths {group[0][0]}–{group[-1][0]}"
        body = [command("ReaderHeading", title)]
        for i, (_, heading, content, end) in enumerate(group):
            body.extend(reader_row(86 + 133 * i, heading, content, end))
        sections.append(body)
    return sections, transcript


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


def er_layout(drawing, ansi):
    groups = {o.get("entity"): "ER" + o.get("group") for o in drawing.findall(".//object[@kind='table']")}
    assert groups.keys() == TABLES.keys()
    anchors = {}
    tables = []
    regions = []
    index = []
    role_index = ["External: role views", "Conceptual: tables and links", "Internal: vehicle/date index", ""]
    for level in ("external", "conceptual", "internal"):
        role_index.append(level.capitalize() + " level")
        body = ansi.find(f".//mxCell[@id='level_{level}_body']").get("value")
        # The widescreen version uses the project group colours instead of the source's blue headers.
        role_index.extend(body.replace("Blue entity headers", "Entity headers").splitlines())
        role_index.append("")
    role_index.append("Keys and link ends")
    for key in ("footer_key", "footer_foreign", "footer_unique", "footer_nullable"):
        role_index.append(" ".join(ansi.find(f".//mxCell[@id='{key}']").get("value").split()))
    for i in range(3):
        symbol = ansi.find(f".//mxCell[@id='cardinality_legend_symbol_{i}']").get("value")
        meaning = ansi.find(f".//mxCell[@id='cardinality_legend_desc_{i}']").get("value")
        role_index.append(f"{symbol} = {meaning}")
    role_index.extend(["Accepted mileage evidence must have one verifying centre.",
                       "FK* references this table's primary key: at most one earlier record.", ""])
    for key in ("footer_summary", "footer_caveat"):
        role_index.append(ansi.find(f".//mxCell[@id='{key}']").get("value"))
    role_index.append("")
    link_ends = {c.get("parent"): c.get("value") for c in ansi.iter("mxCell")
                 if c.get("parent", "").startswith("field_") and c.get("id", "").startswith("cardinality_")}
    badges = {c.get("parent"): c.get("value") for c in ansi.iter("mxCell")
              if c.get("id", "").startswith("view_field_")}
    ansi_fields = {o.get("id") for o in ansi.findall(".//object[@kind='field']")}
    for table, (x, y, w) in TABLES.items():
        fields = drawing.findall(f".//object[@kind='field'][@entity='{table}']")
        tables.append(command("EntityHead", x, y, w, groups[table], tex(table)))
        index.append(table)
        role_index.append(table)
        for i, field in enumerate(fields):
            ansi_fields.remove(field.get("id"))
            row_y = y + 28 + i * 18.5
            key = field.get("key") or ""
            if field.get("column").startswith("supersedes_"):
                key = "FK*"
            value = field.get("column") + (" ?" if field.get("nullable") == "true" else "")
            anchors[field.get("id")] = (x, x + w, row_y + 9.25)
            size = min(16.5, (w - 45) / stringWidth(value, "Helvetica", 1))
            args = [x, row_y, w, "Stripe" if i % 2 else "white", key, size, tex(value)]
            badge = badges.pop(field.get("id"), "")
            if badge:
                badge_size = min(size, (w - 85) / stringWidth(value, "Helvetica", 1))
                tables.append(command("EntityViewField", *args, badge_size, badge))
            else:
                tables.append(command("EntityField", *args))
            entry = " · ".join(p for p in (value, key) if p)
            index.append(entry)
            end = link_ends.get(field.get("id"))
            role_index.append(" · ".join(p for p in (entry, badge, f"link end {end}" if end else "") if p))
        note = ansi.find(f".//mxCell[@id='note_{table}']")
        if note is not None:
            role_index.append(note.get("value"))
        index.append("")
        role_index.append("")
        height = 28 + len(fields) * 18.5
        tables.append(command("EntityBorder", x, y, w, height))
        regions.append(command("EntityZoom", table.replace("_", "-"), x, y, w, height))

    links = []
    endpoints = []
    for link in drawing.findall(".//object[@kind='relationship']"):
        cell = link.find("mxCell")
        style = dict(token.split("=", 1) for token in cell.get("style").split(";") if "=" in token)
        source = anchors[cell.get("source")]
        target = anchors[cell.get("target")]
        start = (source[int(style["exitX"])], source[2])
        end = (target[int(style["entryX"])], target[2])
        points = [(int(p.get("x")), int(p.get("y"))) for p in cell.iter("mxPoint")]
        route = [start, (TRACKS[points[0][0]], start[1])]
        route.extend((TRACKS[tx], CORRIDORS[ty]) for tx, ty in points[1:-1])
        route.extend([(TRACKS[points[-1][0]], end[1]), end])
        coords = " -- ".join(f"({px},{py:g})" for px, py in route)
        colour = groups[link.get("child_entity")]
        links.append(command("EntityLink", colour, coords))
        for px, py in (start, end):
            endpoints.append(command("EntityPort", colour, px, py))
    assert not badges and not ansi_fields, "Unmapped fields or role badges in the ANSI-SPARC drawing"
    contents = [r"\newcommand{\ProjectedER}{%", *("  " + s for s in links + tables + endpoints), "}",
                r"\newcommand{\EntityRegions}{%", *("  " + s for s in regions), "}"]
    for name, lines in (("Entity", index), ("Role", role_index)):
        contents.append(command("ReaderText", name) + "{%")
        for line in lines[:-1]:  # Separate tables, without a blank entry after the last one.
            for part in wrapped(line, 208, 16, "Helvetica") or [""]:
                contents.append("  " + command("ReadLine", part))
        contents.append("}")
    return contents


def main():
    contents = ["% Editable diagram layouts; regenerate from the draw.io models with make_model_layouts.py."]
    for i, name in enumerate(NAMES, 1):
        drawing = ET.parse(next(PROCESS_DIR.glob(f"0{i}_*.drawio")))
        overview = chain(drawing.find(".//diagram[@name='Value-added chain']"))
        contents.extend([r"\newcommand{\Chain" + name + "}{%", *("  " + s for s in overview), "}"])
        sections, transcript = process(drawing.find(".//diagram[@name='Process']"), LANES[i - 1], f"p{i}_")
        macro = "Epc" + name
        contents.append(command("ReaderCount", macro, len(sections)))
        contents.append(command("ReaderText", macro) + "{%")
        contents.extend("  " + command("ReadLine", line) for line in transcript[:-1])
        contents.append("}")
        for index, body in enumerate(sections, 1):
            contents.extend([command("ReaderPart", macro, index) + "{%", *("  " + s for s in body), "}"])
    er = ET.parse(DIAGRAMS / "er_diagram/ikt-proposed-er-diagram.drawio")
    ansi = ET.parse(DIAGRAMS / "er_diagram/EV-Tax-ER-ANSI-SPARC.drawio")
    contents.extend(er_layout(er, ansi))
    (HERE / "model-layouts.tex").write_text("\n".join(contents) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
