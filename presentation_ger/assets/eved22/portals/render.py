# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Render the three initial offline scenarios for slide 17 with German UI and EPK labels."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[3] / "diagrams/business_processes"
SCENARIOS = (
    ("P1_Declaration_Portal", "01_annual_declaration_and_advance_german_version.drawio"),
    ("P2_Settlement_Portal", "02_mot_verification_and_settlement_german_version.drawio"),
    ("P3_Reporting_Portal", "03_management_reporting_german_version.drawio"),
)
# Only the screenshots are localised. The links on the slide open the original (EN) simulators.
UI = {
    "Business process lab": "Geschäftsprozesse", "Offline · Mock data": "Offline · Beispieldaten",
    "Play example": "Beispiel abspielen", "How it works": "Anleitung", "Change scenario": "Szenario wechseln",
    "Case A · Electromobility": "Fall A · Elektromobilität", "From business model to working portal": "Vom Geschäftsmodell zum Portal",
    "Demo case": "Beispielfall", "Scenario": "Szenario", "You are acting as": "Ihre Rolle",
    "eVED service portal": "eVED-Serviceportal", "Live EPC / EPK": "Aktuelle EPK",
    "Current process position": "Aktuelle Position im Geschäftsprozess",
    "Complete the action in the portal to move the process forward.": "Führen Sie die angezeigte Funktion im Portal aus, um den Prozess fortzusetzen.",
    "Overview": "Übersicht", "Current step": "Aktueller Schritt", "Follow": "Schritt folgen",
    "Current": "Aktuell", "Completed": "Abgeschlossen", "Not yet visited": "Noch nicht durchlaufen",
    "Show roles, systems and data": "Rollen, Anwendungssysteme und Daten anzeigen",
    "A working demonstration of the revised EPC. All people, records and transactions are fictional.": "Interaktive Demonstration der überarbeiteten EPK. Personen, Datensätze und Geschäftsvorfälle sind fiktiv.",
    "Vehicle": "Fahrzeug", "Vehicle owner": "Fahrzeughalter", "Billing period": "Abrechnungsperiode",
    "Vehicle registration": "Fahrzeugkennzeichen", "1 Jan to 31 Dec 2026": "1. Januar bis 31. Dezember 2026",
    "Not assessed": "Noch nicht festgesetzt", "Annual declaration & advance": "Jährliche Selbstdeklaration und Vorauszahlung",
    "From an owner’s mileage estimate to a confirmed receipt or an explicit follow-up.": "Von der Fahrleistungsschätzung zur bestätigten Zahlung oder zur Nachbearbeitung.",
    "A complete advance payment": "Vollständige Vorauszahlung", "Declaration & validation": "Deklaration und Prüfung",
    "Advance assessment": "Vorauszahlung festsetzen", "Receipts & follow-up": "Zahlungseingänge und Nachbearbeitung",
    "Owner": "Halter", "Declaration": "Deklaration", "Data": "Daten", "Fictional demonstration case": "Fiktiver Beispielfall",
    "Advance due": "Geschuldete Vorauszahlung", "Calculated from the mileage estimate": "Berechnung anhand der geschätzten Fahrleistung",
    "Confirmed cash": "Bestätigte Eingänge", "0 posted receipts": "0 gebuchte Eingänge",
    "Case position": "Fallstatus", "In progress": "In Bearbeitung", "Awaiting assessment": "Festsetzung ausstehend",
    "OWNER PORTAL · ANNUAL DECLARATION": "Halterportal · Jährliche Selbstdeklaration",
    "Declare your estimated mileage": "Geschätzte Fahrleistung deklarieren",
    "Estimate the miles you expect to drive during this billing period. Your declaration determines the advance amount.": "Schätzen Sie, wie viele Meilen Sie in dieser Periode fahren werden. Daraus ergibt sich Ihre Vorauszahlung.",
    "Vehicle on your account": "Zugeordnetes Fahrzeug", "Your owner reference": "Ihre Halterreferenz",
    "Liable owner reference": "Referenz des steuerpflichtigen Halters", "Vehicle type": "Fahrzeugtyp",
    "Estimated period mileage": "Geschätzte Meilen in dieser Periode",
    "Use the owner reference that applies to this billing period.": "Geben Sie die für diese Abrechnungsperiode gültige Halterreferenz an.",
    "BEV · Battery electric · 3p / mile": "BEV · Reines Elektrofahrzeug · 3 Pence je Meile",
    "PHEV · Plug-in hybrid · 1.5p / mile": "PHEV · Plug-in-Hybrid · 1,5 Pence je Meile",
    "Whole miles. Zero is allowed for a vehicle you do not expect to drive.": "Ganze Meilen angeben. Wird das Fahrzeug voraussichtlich nicht gefahren, ist null zulässig.",
    "Billing period starts": "Beginn der Abrechnungsperiode", "Billing period ends": "Ende der Abrechnungsperiode",
    "What happens next": "Nächster Schritt", "Submit declaration": "Selbstdeklaration einreichen",
    "Inspection & settlement": "Prüfung und Schlussabrechnung",
    "Turn verified mileage into a reconciled final tax statement.": "Aus der geprüften Fahrleistung die endgültige Steuer berechnen und den Zahlungssaldo abgleichen.",
    "Additional payment": "Nachzahlung", "MOT centre inspector": "Prüfperson im MOT-Prüfzentrum",
    "Reading evidence": "Nachweis der Ablesung", "Final tax assessment": "Endgültige Steuerfestsetzung",
    "Payment or refund": "Nachzahlung oder Erstattung", "Reconciliation": "Zahlungsabgleich",
    "Case": "Fall", "Current case status": "Aktueller Fallstatus", "Awaiting inspection evidence": "Prüfnachweis ausstehend",
    "Final assessed tax": "Endgültige Steuer", "Requires accepted evidence": "Geprüfte Nachweise erforderlich",
    "Advance received": "Erhaltene Vorauszahlung", "Confirmed cash already allocated": "Bereits bestätigter und zugeordneter Betrag",
    "Net cash retained": "Netto einbehalten", "Advances + receipts − refunds": "Voraus- und Nachzahlungen abzüglich Erstattungen",
    "Settlement balance": "Abrechnungssaldo", "Not calculated": "Noch nicht berechnet", "No liability yet": "Steuer noch nicht festgesetzt",
    "Riverside MOT Centre": "Prüfzentrum Riverside", "Record the closing inspection": "Abschlussprüfung erfassen",
    "Opening reading": "Anfangsstand", "40,000 miles": "40 000 Meilen", "Opening date": "Datum der Anfangsablesung",
    "Declared vehicle": "Deklariertes Fahrzeug", "Required closing boundary": "Vorgeschriebener Endstichtag",
    "Closing evidence date": "Datum der Schlussablesung", "Closing odometer · miles": "Endstand in Meilen",
    "Verified reading available": "Geprüfter Zählerstand liegt vor", "Reading unavailable": "Zählerstand fehlt",
    "Enter the verified observation. A lower value will be flagged by the authority.": "Geprüften Zählerstand eingeben. Die Steuerbehörde prüft einen gesunkenen Stand.",
    "Missing evidence is recorded explicitly, not replaced with an estimate.": "Fehlende Nachweise werden ausdrücklich erfasst. Der Zählerstand wird nicht geschätzt.",
    "Record inspection result": "Prüfergebnis erfassen",
    "Management reporting": "Berichtswesen für die Behördenleitung",
    "From validated source records to an accountable planning decision.": "Von geprüften Quelldaten zum dokumentierten Planungsentscheid.",
    "4 April · Final assessments": "4. April · Endgültige Festsetzungen", "Reporting analyst": "Fachperson Berichtswesen",
    "REPORTING ANALYST": "Fachperson Berichtswesen",
    "Data preparation": "Datenaufbereitung", "Parallel analyses": "Parallele Analysen",
    "Review & revision": "Prüfung und Überarbeitung", "Management planning": "Planung der Behördenleitung",
    "Billing year": "Abrechnungsjahr", "Cutoff (UTC)": "Stichtag (UTC)", "Snapshot": "Datenstand",
    "Not extracted": "Noch nicht ausgelesen", "Report version": "Berichtsversion", "Not compiled": "Noch nicht erstellt",
    "Registered segments": "Registrierte Segmente", "Incomplete segments": "Unvollständige Segmente",
    "Expected final tax": "Erwartete endgültige Steuer", "Analyses complete": "Abgeschlossene Analysen",
    "April–March 2028/29": "April bis März 2028/29", "2028/29 · April–March": "2028/29 · April bis März",
    "5 assessed · 0 estimated · 0 incomplete": "5 festgesetzt · 0 geschätzt · 0 unvollständig",
    "Assessments and eligible estimates": "Festsetzungen und zulässige Schätzungen",
    "Both required by the AND join": "Die UND-Zusammenführung verlangt beide Ergebnisse",
    "Prepare a reporting snapshot": "Berichtsdaten zum Stichtag aufbereiten",
    "What final tax do we expect for this billing year, by vehicle type, and is the forecast complete?": "Welche endgültige Steuer erwarten wir je Fahrzeugtyp in diesem Abrechnungsjahr, und ist die Prognose vollständig?",
    "April–March billing year": "Abrechnungsjahr April bis März", "Reporting cutoff (UTC)": "Berichtsstichtag (UTC)",
    "2029/30 · no demo records": "2029/30 · keine Beispieldaten",
    "The label comes from the tax year, including for a January buyer.": "Die Bezeichnung folgt dem Steuerjahr, auch bei einem Kauf im Januar.",
    "Start with the register": "Ausgangspunkt ist das Halterregister",
    "Include each ownership that overlaps the year and has started by the cutoff, even if its case is missing.": "Jede Halterperiode einbeziehen, die sich mit dem Steuerjahr überschneidet und bis zum Stichtag begonnen hat. Das gilt auch bei fehlendem Steuerfall.",
    "Extract reporting records": "Berichtsdaten auslesen", "Data workspace": "Datenansicht",
    "Source-record preview": "Vorschau der Quelldaten",
}

LOCALISE = """({ui, labels}) => {
  document.documentElement.lang = 'de-CH';
  const nodes = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node; node = nodes.nextNode();) {
    if (node.parentElement.closest('svg,script,style')) continue;
    const word = node.textContent.trim();
    const replacement = ui[word] ?? (/^£[\\d,]+\\.\\d{2}$/.test(word) ? word.replace('.', ',') : null);
    if (replacement) node.textContent = node.textContent.replace(word, replacement);
  }
  for (const group of document.querySelectorAll('#map-canvas [data-node]')) {
    const label = labels[group.dataset.node];
    if (!label) throw new Error(group.dataset.node);
    const texts = [...group.querySelectorAll('text')];
    const old = texts[0];
    const shape = group.querySelector('polygon,ellipse,rect,path').getBBox();
    const context = document.createElement('canvas').getContext('2d');
    let lines = [], size = +old.getAttribute('font-size');
    for (; size >= 8; size--) {
      context.font = `bold ${size}px sans-serif`;
      lines = [''];
      for (const word of label.split(/\\s+/)) {
        const next = [lines.at(-1), word].filter(Boolean).join(' ');
        if (lines.at(-1) && context.measureText(next).width > shape.width * .78) lines.push(word);
        else lines[lines.length-1] = next;
      }
      if (lines.length * size * 1.12 <= shape.height * .9 &&
          lines.every(l => context.measureText(l).width < shape.width * .88)) break;
    }
    texts.forEach(t => t.remove());
    lines.forEach((line, index) => {
      const t = old.cloneNode(false);
      t.setAttribute('x', shape.x + shape.width / 2);
      t.setAttribute('y', shape.y + shape.height / 2 + (index - (lines.length-1)/2) * size * 1.12 + .34 * size);
      t.setAttribute('font-size', size);
      t.textContent = line;
      group.append(t);
    });
  }
  document.querySelector('#current-task strong').textContent = labels[DemoApp.state.active[0]].replace(/\\s+/g, ' ');
  document.querySelector('#avatar').textContent = document.querySelector('#role').textContent.split(' ').filter(w => w !== 'im').slice(0,2).map(w => w[0]).join('');
  if (DemoApp.state.active[0] === 'record')
    document.querySelector('#phases .phase-item span:last-child').textContent = 'Nachweis der Zählerstände';
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", help="Chromium browser channel, e.g. msedge")
    args = parser.parse_args()
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel=args.channel)
        for i, (portal, model) in enumerate(SCENARIOS, 1):
            process = ET.parse(MODELS / model).find(f"diagram[@id='p{i}-revised-process']")
            labels = {obj.get("id"): obj.get("label") for obj in process.iter("object")
                      if obj.get("kind") in {"function", "event", "xor", "and"}}
            page = browser.new_page(viewport={"width": 1500, "height": 930}, device_scale_factor=1.25, locale="de-CH")
            page.goto((MODELS / portal / "index.html").as_uri())
            page.wait_for_selector("#map-canvas [data-node].active")
            page.evaluate(LOCALISE, {"ui": UI, "labels": labels})
            if i in (1, 2):
                # The longer German labels must leave the initial mileage and inspection fields in view.
                page.add_style_tag(content="""
                    .metric-strip .metric, .metric-strip.four .metric { padding-block: 9px; }
                    .portal-screen { padding-block-start: 16px; }
                    .card > .card-header { margin-bottom: 10px; }
                    .kv-list .kv-row { padding-block: 6px; }
                    select[name=vehicleType] { font-size: 13px; padding-inline: 8px; }
                """)
            page.evaluate("document.fonts.ready")
            page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
            page.screenshot(path=HERE / f"p{i}-portal-de.png")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
