# IKT HS2026 · Case A: UK electric vehicle mileage tax

**[English review PowerPoint](presentation/eved22_en.pptx)** · [PDF](presentation/eved22_en.pdf) · [Speaker notes](presentation/eved22_en_notes.md) · **[SQLite database](database/electromobility.db)** · [Scope and assumptions](Scope.md)

The case charges 3 pence per mile for battery electric vehicles (BEV) and 1.5 for plug-in hybrids (PHEV). Owners estimate distance; verified odometer readings establish actual miles without a journey history. The tax authority assesses the difference. Money is stored in integer pence, rounded once after multiplication, half-pennies upwards.

## Follow one case through the design

1. **Declaration and advance:** `ownership_periods` identifies the owner of a vehicle at a given instant. Each `tax_cases` row links one ownership period to one `tax_years` row. The `case_periods` view gives their effective intersection. Estimates and assessments reference that stable case and their exact tax rate. Cash is posted against its owner and then allocated to cases.
2. **Verification and settlement:** on 1 January 2029 an authorised centre reads 26,000 miles on vehicle 1. Alice drove 6,000 miles, owes £180 and receives £120 back on her £300 advance. Ben takes over at exactly that reading, declares 5,000 remaining miles and pays £150. At 32,000 miles he owes £180 and pays £30 more. Clara breaks even, Daniel pays £30 extra and Emma still owes £30.
3. **Management reporting:** [expected final tax](database/queries/expected_revenue.sql) starts with every registered ownership segment in the April–March billing year that has begun by the cutoff. It uses an issued assessment, or a matching accepted estimate for a still-open segment, available at that cutoff. For each stored billing-year label and vehicle type it reports distinct vehicles, assessed or estimated miles, expected final tax in GBP and incomplete segments. A missing or late case, or a segment with neither usable source, withholds the group's miles and tax and the grand total. Complete groups remain visible while the source is corrected and revalidated.

   For 2028/29 the 3 January forecast is **£900**; without Ben’s case the BEV forecast is incomplete and PHEV remains £270. By 4 April the assessed tax is **£990**. [Gross adjustments](database/queries/additional_tax.sql) compare issued tax with the **original advance due** (five first accepted demands totalling £1,020): £90 in additions and £120 in refunds. The separate [case cash check](presentation/assets/outstanding_validation.sql) gives **£960 net received and £30 outstanding**; the [bank reconciliation](database/queries/queries.sql) checks unallocated payments. [Try these snapshots in the offline P3 portal](diagrams/business_processes/P3_Reporting_Portal.zip).

The demo is a staged fixture with validation, not a transfer service. The seller’s original demand and payment survive early closure; registration does not depend on settlement. See the [schema](database/schema.sql) and [checks](presentation/verification.md).

The [ER drawing](diagrams/er_diagram/ikt-proposed-er-diagram.drawio) defines the **13 tables and 21 foreign keys**. [Generated SQLite schema](diagrams/er_diagram/schema.svg) · [Three business processes](diagrams/business_processes/).

## Run the database demonstration

From the repository root, using Python 3.11+ and its standard library (SQLite 3.37+ for STRICT tables):

```sh
python scripts/queries.py
python presentation/assets/verify_database.py
```

The first command prints both management reports and both cash checks. The verifier compares the database with the ER drawing and with a fresh build from the shipped SQL. It also exercises revisions, split payments and invalid inputs on disposable copies. [Verification results](presentation/assets/database_verification.json): **£990 assessed = £960 net received + £30 outstanding**.

To reproduce the database **without touching the deliverable**, choose a new, unused path in an existing directory:

```sh
python scripts/setup_database.py case-review.db
python scripts/load_db.py case-review.db
python scripts/queries.py case-review.db
python presentation/assets/verify_database.py case-review.db
```

Setup creates the schema in a new file; load executes [`sample_data.sql`](database/queries/sample_data.sql) **once** on empty tables, validates, then commits. Both enable foreign keys and leave populated databases alone. With no path argument the scripts use `database/electromobility.db`. A candidate check does not replace the deliverable's evidence.

## Edit, rebuild and record the PowerPoint

The [LaTeX master](presentation/eved22_en.tex) keeps the value chains on slides 6, 9 and 12 as complete overviews. The EPCs and SQL have scrollable readers. The 13-table ER diagrams on slides 16–17 share one layout: click any table to zoom, scroll to pan, and choose **Fit page** to return. A lower-left list also scrolls through the fields. Slide 17 adds the owner and MOT-centre view badges and their legend. Codd’s rules and business requirements are slides 19 and 20. Query results are on 24, enterprise architecture on 25–28, and the personal AI reflection on **29–31**. Slide **32** closes with a thank you. The [notes](presentation/eved22_en_notes.md) budget **13:11**, including 1:30 for the reflection. The [database appendix](presentation/appendix/eVED_full_database_appendix.pdf) follows as **A00–A16**, covering all 63 sample rows.

- **PDF:** from `presentation/`, run `latexmk -r build/latexmkrc eved22_en.tex` (XeLaTeX, Beamer/TikZ, Perl and latexmk 4.87+). The PDF is published beside the source. In VS Code, LaTeX Workshop can build and preview the master.
- **PowerPoint:** from the repository root, run `uv run presentation/export_pptx.py`. The exporter rebuilds the PDF, checks the slides against the notes and supplied appendix, and writes `presentation/eved22_en.pptx`. Slide artwork is rendered at 2560 × 1440, with editable notes. For scrolling and zooming, the PowerPoint panels and section buttons open the corresponding page or detail in `eved22_en.pdf`; keep the two files together. The appendix navigation stays inside PowerPoint. For the local portal and source-diagram links, keep the repository layout.
- **Recording:** after [author review](presentation/author_review.md) and German translation, **Save As** a separate copy, record the main slides in your own voice, and leave the appendix unnarrated. Play back the recording to check the **15:00** limit.
- **Hand in:** upload the German voice-over PowerPoint and `database/electromobility.db` separately, and complete the official HSG AI-use declaration. The English deck contains no recording.
