"""Export draw.io function allocations for the three standalone, offline portals."""

import json
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PROCESSES = Path(__file__).resolve().parents[1] / "diagrams" / "business_processes"
MODELS = {
    "01_annual_declaration_and_advance.drawio": "P1_Declaration_Portal",
    "02_mot_verification_and_settlement.drawio": "P2_Settlement_Portal",
    "03_management_reporting.drawio": "P3_Reporting_Portal",
}
EXPORT_MARKER = "\n// Function allocations exported from the editable EPC.\n"


def export_allocations(model_path, portal):
    diagram = ET.parse(model_path).getroot()
    process = diagram.find("diagram[@name='Process']")
    functions = {
        obj.attrib["id"]: [] for obj in process.findall(".//object[@kind='function']")
    }
    for page in diagram.findall("diagram"):
        for function in page.findall(".//object[@kind='function-reference']"):
            if function.get("source_page") != process.attrib["id"]:
                continue
            activity_id = function.attrib["activity_id"]
            satellites = page.findall(f".//object[@kind='satellite'][@activity_id='{activity_id}']")
            for obj in satellites:
                # The original inspector already shows the inputs, outputs and application type.
                if obj.attrib["association_type"] in {"input", "output", "type"}:
                    continue
                functions[activity_id].append({
                    "label": obj.attrib["label"].splitlines()[0],
                    "value": obj.attrib["full_value"],
                })
    if not functions or not all(functions.values()):
        raise ValueError(f"Incomplete allocation diagrams in {model_path.name}")

    model_js = portal / "assets" / "model.js"
    base = model_js.read_text(encoding="utf-8").split(EXPORT_MARKER, 1)[0]
    data = json.dumps(functions, ensure_ascii=False, indent=2)
    model_js.write_text(base + EXPORT_MARKER + "window.EPC_MODEL.satellites = " + data + ";\n",
                        encoding="utf-8")


def package_reporting_portal():
    portal = PROCESSES / "P3_Reporting_Portal"
    with tempfile.NamedTemporaryFile(dir=PROCESSES, suffix=".zip", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with ZipFile(temp_path, "w") as archive:
            for path in sorted(portal.rglob("*")):
                if path.is_file():
                    # Fixed archive metadata makes identical portal sources produce identical bytes.
                    entry = ZipInfo(path.relative_to(portal).as_posix())
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
        os.replace(temp_path, portal.with_suffix(".zip"))
    finally:
        temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    for model_name, portal_name in MODELS.items():
        export_allocations(PROCESSES / model_name, PROCESSES / portal_name)
    package_reporting_portal()
