"""Den deutschen Tabellenanhang aus der ausgelieferten SQLite-Datenbank setzen."""
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
DATABASE = HERE.parents[1] / "database/electromobility.db"

GROUPS = {
    "Zulassung und Halterschaft": ("vehicle_owners", "vehicle_types", "vehicles", "ownership_periods"),
    "Steuergrundlagen und Selbstdeklarationen": ("tax_years", "tax_rates", "tax_cases", "declarations"),
    "Nachweise und Steuerfestsetzung": ("mot_centres", "odometer_readings", "tax_assessments"),
    "Zahlungen": ("payments", "payment_allocations"),
}
SPLITS = {
    "declarations": ("Gültigkeitszeitraum und geschätzte Fahrleistung", "Vorauszahlung und frühere Fassungen"),
    "odometer_readings": ("Fahrzeug, Ablesung und Zählerstand", "Prüfung und Herkunft des Nachweises"),
    "tax_assessments": ("Steuerfall und zugehörige Zählerstände", "Zeitraum, Betrag und Status der Festsetzung"),
}
CAPTIONS = {
    "vehicle_owners": "Die Beispieldaten umfassen fünf registrierte Halter. Über die owner_id verweisen weitere Tabellen auf dieselbe Person.",
    "vehicle_types": "Zwei Codes unterscheiden reine Elektrofahrzeuge (BEV) und Plug-in-Hybride (PHEV).",
    "vehicles": "Vier Fahrzeuge sind registriert. Alices und Bens Halterperioden verweisen auf dasselbe Fahrzeug.",
    "ownership_periods": "Bei Fahrzeug 1 endet Alices Periode genau dann, wenn Bens beginnt. NULL als Endzeitpunkt kennzeichnet eine offene Periode.",
    "tax_years": "Der Endzeitpunkt ist ausgeschlossen. Das Abrechnungsjahr 2028/29 reicht vom 1. April 2028 bis einschliesslich 31. März 2029.",
    "tax_rates": "Steuersätze sind in halben Pence je Meile gespeichert. Die Werte 6 und 3 entsprechen 3 bzw. 1,5 Pence je Meile.",
    "tax_cases": "Jeder Steuerfall verbindet eine Halterperiode mit einem Abrechnungsjahr. Durch den Halterwechsel hat DEMO001 zwei Steuerfälle.",
    "declarations": "Jede Zeile enthält die eingereichte Fahrleistungsschätzung für einen Steuerfall. Die geschuldete Vorauszahlung wird in ganzen Pence gespeichert.",
    "mot_centres": "In den Beispieldaten verweist jede Ablesung über mot_centre_id auf ein zugelassenes Prüfzentrum.",
    "odometer_readings": "Ablesung 2 ist der gemeinsame Übergabestand von 26 000 Meilen. Er ist der Endstand der ersten und der Anfangsstand der zweiten Festsetzung.",
    "tax_assessments": "Festsetzung 1 endet mit Ablesung 2. Festsetzung 2 beginnt mit derselben Ablesung. Die endgültige Steuer beträgt je Halter 18 000 Pence (£180).",
    "payments": "Die Zahlungsrichtung wird getrennt vom Betrag gespeichert. Zahlung 6 ist die Erstattung von £120 an Alice.",
    "payment_allocations": "Eine Zuordnung verbindet eine Bankzahlung mit einem Steuerfall. Emma sind £150 Vorauszahlung zugeordnet. £30 sind noch offen.",
}


def tex(value):
    text = "NULL" if value is None else str(value)
    substitutions = {c: "\\" + c for c in "_&%$#{}"}
    substitutions.update({"\\": r"\textbackslash{}", "^": r"\textasciicircum{}",
                          "~": r"\textasciitilde{}", " ": r"\,"})
    return "".join(substitutions.get(c, c) for c in text)


def command(name, *args):
    return "\\" + name + "".join("{" + str(arg) + "}" for arg in args)


def data_page(label, group, table, columns, rows, indexes, subtitle, part):
    # Use the longest actual cell in each column to allocate the available width.
    data = [[tex(row[i]) for row in rows] for i in indexes]
    widths = [max(.86 * len(columns[i]), *(len(str(row[i]) if row[i] is not None else "NULL")
                                           for row in rows)) for i in indexes]
    size = min(23, (1170 - 24 * len(indexes)) / (.60 * sum(widths)))
    padding = (1170 - .60 * size * sum(widths)) / len(indexes)
    row_height = min(46, 324 / len(rows))
    count = f"{len(rows)} {'Zeile' if len(rows) == 1 else 'Zeilen'} / {len(columns)} Quellspalten{part}"
    lines = [rf"\begin{{frame}}[plain,noframenumbering,label=mock-{label}]", r"\begin{SlideCanvas}",
             command("DBTabellenkopf", group, label, tex(table), subtitle, count),
             command("DBZeilen", len(rows), f"{row_height:.2f}")]
    x = 67
    for i, width, values in zip(indexes, widths, data):
        cells = ",".join("{" + value + "}" for value in values)
        lines.append(command("DBSpalte", f"{x:.2f}", f"{size:.2f}", f"{row_height:.2f}", tex(columns[i]), cells))
        x += .60 * size * width + padding
    lines.extend([command("DBHinweis", round(279 + row_height * len(rows)), tex(CAPTIONS[table])),
                  r"\DBFuss", r"\end{SlideCanvas}", r"\end{frame}"])
    return lines


def main():
    index, pages = [], []
    total = page_number = 0
    connection = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)
    try:
        for (group, tables), (x, y) in zip(GROUPS.items(), ((55, 251), (655, 251), (55, 432), (655, 432))):
            index.append(command("DBGruppe", x, y, group))
            for line, table in enumerate(tables):
                cursor = connection.execute(f'SELECT * FROM "{table}" ORDER BY 1')
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                total += len(rows)
                index.append(command("DBEintrag", x, y + 30 + 26 * line, f"A{page_number+1:02}", tex(table), len(rows)))
                sections = [(range(len(columns)), "Alle gespeicherten Spalten", "")]
                if table in SPLITS:
                    left, right = SPLITS[table]
                    sections = [(range(6), left, " / Teil 1 von 2"),
                                ([0, *range(6, len(columns))], right, " / Teil 2 von 2")]
                for indexes, title, part in sections:
                    page_number += 1
                    pages.extend(data_page(f"A{page_number:02}", group, table, columns, rows, indexes, title, part))
    finally:
        connection.close()
    lines = [r"% Aus database/electromobility.db; erneuern mit make_mock_data.py.",
             r"\input{appendix/layout}", r"\begin{frame}[plain,noframenumbering,label=mock-A00]",
             r"\begin{SlideCanvas}", command("DBIndexKopf", total, len(CAPTIONS)), *index, r"\DBFuss",
             r"\end{SlideCanvas}", r"\end{frame}", *pages]
    (HERE / "mock-data.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
