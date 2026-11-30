# The UK electric vehicle mileage tax — English speaker notes

**Mathis Clément · HSG · IKT · Case A**  
**Suggested running time: 13:11** for 32 main slides. Query results finish at 9:53, enterprise architecture at 11:38, and the three AI reflection slides take 1:30. The closing takes 3 seconds, leaving 1:49 of a 15-minute recording. The paragraphs marked **Script** are the narration. The source links, dictionary and appendix A00–A16 are for reference.

This English review deck is available as a [PDF](eved22_en.pdf) and a [PowerPoint with editable narration notes](eved22_en.pptx). The final course hand-in is a German PowerPoint narrated by the student. To rebuild the PDF from `presentation/`: `latexmk -r build/latexmkrc eved22_en.tex`. To rebuild both formats from the repository root: `uv run presentation/export_pptx.py`.

The value-added chains on 6, 9 and 12 are single-slide overviews. On the EPC slides, select a numbered section, choose **Zoom & scroll** for the continuous diagram, or scroll the text panel. On slides 16–17, click any table to magnify the diagram and pan on the same slide; the lower-left field list also scrolls. **Fit page** restores the overview. Slide 17 uses slide 16’s layout with the role badges from the supplied ANSI-SPARC drawing. Regenerate the [editable TikZ](assets/eved22/model-layouts.tex) with `uv run --with reportlab presentation/assets/eved22/make_model_layouts.py`. Slides 22–23 scroll the complete, comment-free executable SQL.

## 01 · The UK electric vehicle mileage tax

**22 s · 0:00–0:22**

**Script.** Cars still use the roads when they burn less petrol or diesel, but the government collects less fuel duty. Plug-in hybrid drivers can still pay duty on the fuel they buy. I’ll show how a mileage-based system could work for the UK’s planned Electric Vehicle Excise Duty, starting in April 2028.

**Sources:** HMRC, [*Electric Vehicle Excise Duty (eVED)*][HMRC], “Policy objective” and “Operative date”; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4. The [road image](assets/eved22/photos/s01-road.jpg) is an AI-generated editorial illustration from the approved design.

## 02 · The project boundary

**20 s · 0:22–0:42**

**Script.** I chose three processes to follow the information from an owner’s estimate, through an independent mileage check, to a decision about budgets and staff. SQLite, the SQL queries, validation and the offline portals all run. The bank, DVLA registration and inspection-centre interfaces are proposed.

**Sources:** [Scope and assumptions][Scope], especially “Prototype boundary”; [project README][Project]; [business process guide][Processes]; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Tasks 1–2. [HMRC][HMRC] identifies the DVLA as the national administrator. The mock portals illustrate the different actors; they do not send submissions to the DVLA or post payments to the database.

## 03 · Tax calculation

**18 s · 0:42–1:00**

**Script.** I use one April-to-March year for budgeting. UK implementation follows each vehicle’s renewal. For this case I fix the rates at three pence per mile for battery electrics and one and a half for plug-in hybrids. The advance gives an early revenue estimate.

**Calculation detail:** The owner declares expected miles and pays an advance; the authority reconciles it against verified miles. The sample year is **1 April 2028 to 31 March 2029 inclusive**. In SQLite the end is **1 April 2029 at 00:00 UTC, exclusive**. The rate is stored in half-pence per mile and each advance or assessment is rounded half up once to integer pence. These are case-period rates, not a forecast of future national rates.

**Sources:** [Scope][Scope]; [`database/queries/sample_data.sql`][Fixture] (`tax_years`, `tax_rates`); [HMRC][HMRC], “General description of the measure” and “Impact on individuals, households and families”; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 1. The [charging-port image](assets/eved22/photos/s03-charging-port.jpg) is an AI-generated illustration.

## 04 · Mileage evidence

**18 s · 1:00–1:18**

**Script.** I need two comparable readings from an authorised centre, not a record of anyone’s journeys. I assume the odometer hasn’t been reset or replaced. If a reading falls or belongs to the wrong vehicle, the officer requests a correction or holds the assessment.

**Sources:** [Scope][Scope], “Periods, evidence and money”; [P2 model][P2], **FAD 2 · Validate the evidence**; [`database/schema.sql`][Schema], `issuable_assessments`; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 1. The [instrument cluster](assets/eved22/photos/s04-instrument-cluster.jpg) is an AI-generated illustration, not a reading from the fixture.

## 05 · Ownership and liability

**18 s · 1:18–1:36**

**Script.** At a sale I need the seller, buyer, date and a centre reading for that vehicle. Whoever drove, the liable owner pays for the miles in their period. One reading ends the seller’s period and starts the buyer’s, so no mile is charged twice.

**Sources:** [Scope][Scope]; [P2 model][P2], **Handover evidence**; [schema][Schema], `ownership_periods`, `ownership_insert` and `ownership_update`; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 1. The [key handover](assets/eved22/photos/s05-key-handover.jpg) is an AI-generated illustration of a sale, not a photograph of a sample transaction.

## 06 · P1 · Value-added chain

**20 s · 1:36–1:56**

**Script.** I’ll follow Ben through the chain. As a new owner, he estimates 5,000 miles for the rest of the year. Once his declaration passes validation, the authority requests £150. Finance matches the bank receipt to his case. If only part arrives, the rest stays open.

**Detail:** A valid zero demand ends with a no-advance confirmation and no payment entry. A positive demand may be covered fully, partially or not at all.

**Sources:** [Value-added chain diagrams][Chains], p. 1, **P1 Declaration and advance payment**; [P1 model][P1], **Value-added chain**. The five numbered chevrons identify the stages; read each applicable task path horizontally. **Original diagram** opens the corresponding source page. HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 2.

## 07 · P1 · Event-driven process chain

**41 s · 1:56–2:37**

**Script.** I start at A with the owner’s estimate. At B the tax case officer checks the vehicle, owner and dates against registration data. The XOR means exactly one outcome follows. If a check fails, I follow C: the officer identifies the fields, the owner resubmits through the portal, and the arrow returns to B. Acceptance takes me to D to calculate the advance. A zero demand ends at E. For a positive demand, finance follows F and checks what actually reached the bank.

**Sources:** [P1 model][P1], **Process** and **FAD 2 · Validate the declaration**; [full extended EPC](assets/eved22/models/p1-extended-epc.pdf) and [validation branch](assets/eved22/models/p1-decision.pdf); [guide to control flow and satellites][Processes]. The EPC readers show every control-flow node. “Next” identifies the destination path; “continued” picks up the same path on the following row. The original drawings also show dashed associations for evidence, roles and applications.

## 08 · P1 · RASCI responsibilities

**12 s · 2:37–2:49**

**Script.** I read across each activity: responsible, accountable, supporting, consulted, informed. The case officer validates the declaration; the finance officer reconciles receipts. A dot means no explicit assignment.

**Role qualifiers:** The registration specialist is consulted **for disputed ownership**. The tax case officer supports the finance officer **for unmatched references**. The tax operations lead is accountable for validation; the finance team lead is accountable for reconciliation.

**Sources:** [P1 model][P1], **FAD 1 · Capture the declaration**, **FAD 2 · Validate the declaration**, **FAD 3 · Assess and notify the advance**, **FAD 4 · Reconcile advance receipts**, **FAD 5 · Confirm payment or follow up**. [Five projected activities](assets/eved22/tables/p1-rasci-slide.csv) · [all recorded P1 allocations](assets/eved22/tables/p1-rasci-all.csv).

## 09 · P2 · Value-added chain

**23 s · 2:49–3:12**

**Script.** I’ll take the ownership-transfer path. At 26,000 miles, the same verified reading closes Alice’s period and opens Ben’s. Alice owes £180 against the £300 she paid. Finance follows the refund path for £120 and closes her case after the bank confirms the transfer. Ben can declare his miles straight away.

**Sources:** [Value-added chain diagrams][Chains], p. 2, **P2 Mileage verification and final settlement**, including the transfer, evidence-hold and pending-payment paths; [P2 model][P2], **Value-added chain** and **Handover evidence**; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 2.

## 10 · P2 · Event-driven process chain

**46 s · 3:12–3:58**

**Script.** I need two accepted boundary readings. If a centre cannot supply the evidence, E holds the assessment open. Otherwise F compares final tax with the advance actually received. The XOR leads to G for an additional invoice, J for no adjustment, or K for a refund. For Alice, the refund approver authorises £120 and the payments officer executes the transfer. Only bank confirmation takes me to L, where finance records the refund. Without it, M keeps the case open. Ben’s declaration can already be under way.

**Sources:** [P2 model][P2], **Process**, **FAD 3 · Assess the final tax**, **FAD 4 · Collect, confirm or refund** and **Handover evidence**. [Full EPC](assets/eved22/models/p2-extended-epc.pdf) · [three-way comparison](assets/eved22/models/p2-decision.pdf) · [full handover figure](assets/eved22/models/p2-handover.pdf). [Fixture][Fixture], January handover and subsequent refund.

## 11 · P2 · RASCI responsibilities

**12 s · 3:58–4:10**

**Script.** I separate evidence from billing: the centre examiner records the inspection, the tax case officer validates the readings, and the finance officer reconciles the remaining balance.

**Role qualifier:** The authorised verification centre supports the evidence checks. The registration specialist is consulted during boundary validation **if ownership is disputed**. The owner is informed when an additional invoice is issued.

**Sources:** [P2 model][P2], **FAD 1 · Establish the mileage boundaries**, **FAD 2 · Validate the evidence**, **FAD 3 · Assess the final tax**, **FAD 4 · Collect, confirm or refund**, **FAD 5 · Reconcile and close the case**. [Five projected activities](assets/eved22/tables/p2-rasci-slide.csv) · [all recorded P2 allocations](assets/eved22/tables/p2-rasci-all.csv).

## 12 · P3 · Value-added chain

**22 s · 4:10–4:32**

**Script.** I start with the billing year and cutoff. Once every ownership period is accounted for, the chain splits into two analyses. In this sample, £990 informs the budget; three additional charges and one refund inform staffing. Management reviews both results before releasing the report and recording its plan.

**Sources:** [Value-added chain diagrams][Chains], p. 3, **P3 Management reporting and planning**, including both planning analyses and both revision paths; [P3 model][P3], **Value-added chain**; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 2.

## 13 · P3 · Event-driven process chain

**39 s · 4:32–5:11**

**Script.** At B I check every ownership period that has begun by the cutoff. Starting from tax cases alone would hide a missing buyer. Removing Ben’s case in January leaves one BEV segment incomplete. I withhold that group’s total; the £270 PHEV forecast stays visible. After correction and rechecking, E starts F and G together: one forecasts tax, the other counts settlement work. The AND at H waits for both. Management then reviews the figures before release.

**Coverage detail:** A missing case or unusable source withholds that group’s miles and tax and the combined total. A SQL `NULL` here is missing coverage, not a measured zero. A source repair receives a new dated snapshot and both queries run again; a wording-only change returns to review.

**Sources:** [P3 model][P3], **Process**, **FAD 2 · Validate coverage and repair gaps**, **FAD 3 · Run both planning analyses**, **FAD 4 · Compile and approve the report**; [full EPC](assets/eved22/models/p3-extended-epc.pdf) and [AND split and join](assets/eved22/models/p3-decision.pdf). [Expected revenue SQL][Revenue]; [disposable missing-buyer check][Verifier]; [verification results][Verification].

## 14 · P3 · RASCI responsibilities

**12 s · 5:11–5:23**

**Script.** I distinguish preparing figures from acting on them. The reporting analyst forecasts tax, the controlling analyst checks coverage, and authority management uses the reviewed report to plan capacity.

**Sources:** [P3 model][P3], **FAD 1 · Define the reporting population**, **FAD 2 · Validate coverage and repair gaps**, **FAD 3 · Run both planning analyses**, **FAD 4 · Compile and approve the report**, **FAD 5 · Release the report and plan**. [Five projected activities](assets/eved22/tables/p3-rasci-slide.csv) · [all recorded P3 allocations](assets/eved22/tables/p3-rasci-all.csv).

## 15 · Three interactive portals

**12 s · 5:23–5:35**

**Script.** I can try each process offline and watch the active step on the map. The portals illustrate the workflow; my financial results come from the five SQLite cases.

**Sources and access:**

| Demonstration | Open the local entry point | GitHub source | Slide image |
|---|---|---|---|
| P1 · Declare mileage | [P1 `index.html`](../diagrams/business_processes/P1_Declaration_Portal/index.html) | [Source files](https://github.com/Mclement197/ikt-hsg-2026/tree/main/diagrams/business_processes/P1_Declaration_Portal) | [Screenshot](assets/eved22/portals/p1-portal.png) |
| P2 · Verify and settle | [P2 `index.html`](../diagrams/business_processes/P2_Settlement_Portal/index.html) | [Source files](https://github.com/Mclement197/ikt-hsg-2026/tree/main/diagrams/business_processes/P2_Settlement_Portal) | [Screenshot](assets/eved22/portals/p2-portal.png) |
| P3 · Report and plan | [P3 `index.html`](../diagrams/business_processes/P3_Reporting_Portal/index.html) | [Source files](https://github.com/Mclement197/ikt-hsg-2026/tree/main/diagrams/business_processes/P3_Reporting_Portal) | [Screenshot](assets/eved22/portals/p3-portal.png) |

Each screenshot includes the action and the live EPC position; the demo names, vehicles or dates may differ from the fixture. If the PDF viewer blocks **Open local portal**, open the corresponding `index.html` in a browser with its `assets/` directory alongside it. **Source files** opens the GitHub folder and does not execute the portal. When distributing the PDF outside the checkout, preserve the relative paths from `presentation/` to `../diagrams/business_processes/` or rebase the links.

## 16 · Entity–relationship model

**42 s · 5:35–6:17**

**Script.** I follow one vehicle through the model. It can change hands several times, but each ownership period links it to just one liable owner. A tax case pairs that period with a billing year. Its declaration records the advance. Two accepted readings support an issued assessment, and the same handover reading can close Alice’s case and open Ben’s. Payments are separate: a bank movement belongs to an owner, and an allocation says which case it covers. The drawing matches thirteen SQLite tables and twenty-one foreign keys, including three revision links.

**Table dictionary (reference):**

| Group | Table | What it stores |
|---|---|---|
| Registration | `vehicle_owners` | Liable owner identities and postal addresses. |
| Registration | `vehicle_types` | BEV and PHEV category codes. |
| Registration | `vehicles` | Vehicle registrations and their vehicle type. |
| Registration | `ownership_periods` | The vehicle, owner and effective start/end of liability. |
| Tax setup and cases | `tax_years` | Billing-year label and interval. |
| Tax setup and cases | `tax_rates` | Rate by type and year, in half-pence per mile. |
| Tax setup and cases | `tax_cases` | Stable identity for an ownership period’s case in one tax year. |
| Tax setup and cases | `declarations` | Versioned mileage estimates, coverage, applicable rate and advance due. |
| Evidence and decisions | `mot_centres` | Authorised centre identifiers and contact details. |
| Evidence and decisions | `odometer_readings` | Dated readings with vehicle, centre, evidence reference and verification status. |
| Evidence and decisions | `tax_assessments` | Versioned decisions, opening/closing readings, rate and final tax. |
| Cash | `payments` | Money received or sent, its owner and its external bank reference. |
| Cash | `payment_allocations` | How much of a payment is applied to a particular case. |

**Sources:** [Editable ER drawing](../diagrams/er_diagram/ikt-proposed-er-diagram.drawio), **EV tax ER diagram**; [original PDF](assets/eved22/models/er-project-model.pdf); [widescreen diagram layouts](assets/eved22/model-layouts.tex); [schema][Schema]; [ER-to-SQLite verification][Verifier]; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Tasks 3–4. Each line joins a parent key to the corresponding foreign-key field. **FK\*** marks the three self-references for revisions of declarations, readings and assessments.

## 17 · One odometer reading at three levels

**35 s · 6:17–6:52**

**Script.** I’ll use the 26,000-mile handover. The red O and M badges show that the owner and the MOT centre both see the observation date and mileage. Only the centre’s example screen shows the evidence reference. Conceptually, one vehicle has many dated readings; this one ends Alice’s period and starts Ben’s. Internally, SQLite uses an index on vehicle and observation time to find the accepted row. All three views describe the same reading.

**Internal detail:** The drawing illustrates a vehicle/date index. In the implemented schema the index is partial and unique: for `vehicle_id = 1` at `2029-01-01T00:00:00Z`, the accepted reading is `reading_id = 2`, evidence `SALE-101`. With the `verification_status = 'ACCEPTED'` predicate, SQLite’s `EXPLAIN QUERY PLAN` reports `SEARCH odometer_readings USING INDEX current_reading (vehicle_id=? AND observed_at=?)`. Pending and superseded rows are outside the index. The O/M badges represent proposed role views, not enforced permissions.

```sql
CREATE UNIQUE INDEX current_reading ON odometer_readings(vehicle_id, observed_at)
WHERE verification_status = 'ACCEPTED';
```

**Sources:** [EV-Tax-ER-ANSI-SPARC.drawio](../diagrams/er_diagram/EV-Tax-ER-ANSI-SPARC.drawio), **EV tax · ANSI-SPARC**; [original vector sheet](assets/eved22/models/ansi-sparc.pdf). All 13 tables, fields, 18 cross-table relationships and three revision links retain slide 16’s positions. The 29 field badges come from the drawing: O = vehicle owner, M = MOT centre, O M = both. The scroll panel includes the three levels, table constraints and marked fields. HSG *VL03 Datenmodellierung*, slide **19/42**; [schema][Schema], `current_reading`; [fixture][Fixture], `SALE-101`.

## 18 · What must the database support?

**28 s · 6:52–7:20**

**Script.** I ask what people need to know, what they do with the data, and what reports they need. An owner needs a statement explaining the miles, rate, advance and remaining cash balance. Officers need the evidence to issue that statement. Management needs grouped figures for the budget and the settlement team. Those are the two aggregate analyses; the individual statement is a separate operational requirement.

**Sources:** HSG *VL03 Datenmodellierung*, slide **23/42**; [Scope][Scope]; [P2 model][P2], **FAD 5 · Reconcile and close the case**; [expected revenue][Revenue] and [gross adjustments][Adjustments].

## 19 · Codd’s relational rules

**18 s · 7:20–7:38**

**Script.** I can retrieve one reading by its table, key and column. With foreign keys enabled, SQLite also rejects a case for a nonexistent ownership period. But the views are read-only here, and a direct writer can disable foreign-key checks. That’s why the twelve verdicts differ.

**Evidence by rule.** “Demonstrated” refers to the behaviour shown in this prototype. It is not a certification of SQLite against Codd’s full relational model.

| Rule | Status | Why |
|---|---|---|
| 01 Information in tables | Demonstrated | Mileage is a value in `odometer_readings`; assessed tax and actual cash have their own tables and columns. |
| 02 Guaranteed access | Demonstrated | `SELECT odometer_miles FROM odometer_readings WHERE reading_id = 2` identifies the 26,000-mile value by table, key and column. |
| 03 Systematic treatment of NULL | Demonstrated | `valid_to_at IS NULL` means ongoing ownership. A missing usable amount leaves the affected forecast group’s total NULL; a genuine zero remains a number. |
| 04 Queryable catalogue | Demonstrated | A regular `SELECT type, name FROM sqlite_schema` enumerates the schema, including the three views. |
| 05 Comprehensive data language | Partial | SQL handles schema definitions, views, constraints, manipulation and transactions. SQLite does not implement SQL `GRANT` and `REVOKE` for authorisation. |
| 06 Updating eligible views | Not implemented | SQLite views are read-only by default. This schema defines no `INSTEAD OF` triggers to support updates through a view. |
| 07 Set-level insert, update and delete | Demonstrated | The fixture inserts multiple rows in a statement. SQLite also applies `UPDATE` or `DELETE` to every row selected by its predicate, subject to constraints. |
| 08 Physical data independence | Demonstrated | The report names tables and columns. Adding a lookup index lets SQLite choose a different physical access path without altering that query or its results. |
| 09 Logical data independence | Partial | `case_periods` shields clients from the joins that derive a case period. The assignment queries also reference base tables directly, so not every logical change is transparent. |
| 10 Integrity independence | Demonstrated | Foreign-key declarations, uniqueness checks and non-overlap triggers live in the schema. The project’s write connections enable foreign keys. |
| 11 Distribution independence | Not implemented | One local database stores the entire fixture; there is no transparent distribution layer. |
| 12 Non-subversion | Not implemented | SQLite allows a direct writer to open a connection without foreign-key enforcement. The application’s connection settings are not a non-bypassable database-wide policy. |

**Sources:** HSG *VL04 Datenbanken und BI*, slide **10/64** (rules 1–12); [schema][Schema], [fixture][Fixture], [integrity checks][Verifier]. SQLite: [schema catalogue](https://sqlite.org/schematab.html), [omitted SQL features](https://sqlite.org/omitted.html), [view updates](https://sqlite.org/lang_createview.html), [foreign-key enforcement](https://sqlite.org/foreignkeys.html#fk_enable).

## 20 · Business requirements for the database

**17 s · 7:38–7:55**

**Script.** I judge the same database against its users’ needs. The index finds a vehicle’s reading, but five cases don’t prove national throughput. The portals help an owner correct a declaration; they don’t enforce production permissions. A clean rebuild also differs from restoring a live backup.

| Business requirement | Status | Why |
|---|---|---|
| Logical and physical independence | Partial | A stable view can shield its readers from schema changes. Storage indexes can change; clients that refer to changed base columns may need migration. |
| Integrity | Demonstrated | A required FK ties a case to a real ownership period. Triggers reject overlapping periods for a vehicle. |
| Speed | Partial | SQLite uses `current_reading` for the accepted vehicle/date lookup on slide 17. The five-case fixture does not test national throughput. |
| Flexibility | Demonstrated | The same stored facts support both a revenue forecast and the invoice/refund workload analysis, without duplicating cases. |
| Security and recovery | Partial | The report runner opens the database read-only, and the verifier reproduces the fixture from scratch. No operational backup-and-restore exercise is evidenced. |
| Privacy and access control | Partial | The model collects boundary mileage rather than GPS or journey histories. The example screens do not implement production role-based access. |
| User-friendliness | Demonstrated in the interface | The offline portals show the active process step and correction prompts. This is an interface feature, not a measured usability score. |

**Sources:** HSG *VL04 Datenbanken und BI*, slides **11–12/64** (business requirements); [schema][Schema], [report runner](../scripts/queries.py), [rebuild and integrity verification][Verifier], [offline portals][Processes].

## 21 · Five settlements implemented in SQLite

**40 s · 7:55–8:35**

**Script.** I’ll follow the shaded rows. Alice drives from 20,000 to 26,000 miles; Ben takes over there and finishes at 32,000. Each owes £180 for 6,000 miles. Alice paid £300 in advance and gets £120 back. Ben paid £150 and owes another £30, which he pays. Clara breaks even. Daniel pays his extra £30; Emma’s £30 remains outstanding. In all, five assessments on four vehicles total £990 against £1,020 in original advances.

**Cash detail:** In owner order, signed adjustments against original demand are **−£120, +£30, £0, +£30, +£30**. Net cash is **£180, £180, £300, £150, £150**. All five original advances were paid in this fixture; issuing an invoice alone does not settle it.

**Sources:** [SQLite deliverable](../database/electromobility.db); [fixture][Fixture]; [five-settlement CSV with intervals, readings, signed adjustments and cash](assets/eved22/tables/five-settlements.csv); [cash by case][Cash]; [verification results][Verification]; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 4.

## 22 · Expected tax by billing year and vehicle type

**24 s · 8:35–8:59**

**Script.** I start with the periods the authority expects, so a missing case cannot disappear. Each period contributes its issued tax or, if still open, a matching accepted estimate. The final SELECT groups by year and vehicle type. If a group has missing evidence, it reports the gap and withholds that total.

**Query detail:** `expected_segments` intersects ownership with tax years. `segments` applies the cutoff, retrieves readings and decisions and tests estimate coverage. The final query counts distinct vehicles and incomplete segments, and returns miles and pounds only when all the relevant values are known.

**Sources:** [Full SQL shown on the slide][Revenue]; [expected output](assets/eved22/tables/expected_revenue.csv); [missing-buyer check][Verifier]; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 5.

## 23 · Additional charges and refunds by billing year

**18 s · 8:59–9:17**

**Script.** For workload I compare issued tax with the first accepted advance demand. A positive difference means another invoice; a negative one means a refund. I count and total them separately because a net figure hides work. This compares demands, not bank payments.

**Query detail:** The ordered subquery takes the first `ACCEPTED` or subsequently `SUPERSEDED` declaration. A missing original advance raises `missing_advance_cases` and withholds the monetary totals. Zero differences count as assessed cases but do not add to either workload count.

**Sources:** [Full SQL shown on the slide][Adjustments]; [expected output](assets/eved22/tables/additional_tax.csv); [read-only query runner](../scripts/queries.py); HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 5.

## 24 · Query results and their planning use

**36 s · 9:17–9:53**

**Script.** On 4 April, each vehicle type covers 22,000 miles across two vehicles, with no gaps. The different rates give £660 for battery electrics and £330 for plug-in hybrids. I would budget £990 for this sample. For staffing, three additional charges total £90 and one refund is £120. That is four cases and £210 of work by value. The net adjustment of minus £30 hides that workload. One owner needed no adjustment.

**Cash cross-check:** **£960 net received + £30 outstanding = £990 assessed.** The outstanding amount is Emma’s unpaid invoice. The first table is the 4 April 2029 forecast snapshot; the second groups the database’s issued assessments for 2028/29 and has no separate 4 April cutoff. Both tables describe the fictional fixture, not national revenue.

**Sources:** [Expected revenue SQL][Revenue] and its [full output](assets/eved22/tables/expected_revenue.csv); [gross adjustments SQL][Adjustments] and its [full output](assets/eved22/tables/additional_tax.csv); [case cash check][Cash]; [bank reconciliation](../database/queries/queries.sql); [verification results][Verification]; HSG *Cases-IKT-HS2026*, Case A, pp. 3–4, Task 5.

## 25 · From the prototype to the proposed operating architecture

**30 s · 9:53–10:23**

**Script.** Those two queries gave me a budget figure and a count of invoices and refunds from just five sample cases. Today I run them with Python against one local SQLite database. Everything on the right is proposed. I’d first agree what owners, DVLA and inspection centres send the authority. Once it can validate those records, it can separate management reporting and decide who needs access to the underlying detail.

**Sources:** [Current scope][Scope], “Prototype boundary”; [schema][Schema]; [report runner](../scripts/queries.py); [editable architecture diagram](assets/architecture.tex); [original EA narration](speaker_notes_en.md), slide 12; HSG *VL05 Architektur und Integration*, PDF pp. 12, 15–16; *Cases-IKT-HS2026*, Case A, Task 6.

## 26 · Keep tax processing available during reporting peaks

**25 s · 10:23–10:48**

**Script.** At the annual peak I’d run both queries on the snapshot so a long report doesn’t hold up a payment. A fresher copy costs the operational database more work; the date tells management what it’s reading. I’d test peak load and recovery by interrupting a payment and retrying it: only one receipt should appear.

**Cutoff detail:** 4 April 2029 at 00:00 UTC is the [sample revenue query’s cutoff][Revenue]. The [settlement-adjustment query][Adjustments] groups the issued assessments in whatever dataset it reads. In the proposed architecture that is the same dated snapshot. No refresh frequency or service level has been implemented.

**Sources:** Both [revenue][Revenue] and [adjustment][Adjustments] queries; [schema][Schema], `payments` (unique source and external reference); [original EA narration](speaker_notes_en.md), slide 13; HSG *VL04 Datenbanken und BI*, PDF pp. 48–49; *VL05 Architektur und Integration*, pp. 12, 15–16; *VL06 IT-Strategie und Enterprise Transformation*, p. 18.

## 27 · Define who owns each piece of shared data

**25 s · 10:48–11:13**

**Script.** I’d match seller, buyer, vehicle, date and centre reading before accepting the transfer. A duplicate submission must still produce just one handover. Alice keeps her historical liability after Ben becomes the registered keeper. The equal bands show miles, not months. If a partner changes its data format, both sides must agree which interface version to use.

**Sources:** [Scope][Scope], “Verification and settlement”; [P2 model][P2], **Handover evidence**; [fixture][Fixture], `SALE-101`, ownership periods 1–2 and assessments 1–2; [original EA narration](speaker_notes_en.md), slide 14; HSG *VL05 Architektur und Integration*, PDF pp. 12, 15–16; *VL06 IT-Strategie und Enterprise Transformation*, p. 18.

## 28 · Limit access to personal and financial data

**25 s · 11:13–11:38**

**Script.** I only need boundary readings, not journey histories. These are proposed role views. Alice’s refund equals the total because the sample contains just one refund. I’d test denied access, review access logs, protect data in storage and in transit, and assign responsibility for retention. Keeping less detail also limits what the authority can investigate later.

**Sources:** [Scope][Scope]; [offline portal designs][Processes]; [fixture][Fixture], handover reading 2, Alice’s assessment and payments; [gross adjustments][Adjustments]; [original EA narration](speaker_notes_en.md), slide 15; HSG *Cases-IKT-HS2026*, Case A, p. 3; *VL05 Architektur und Integration*, PDF pp. 12, 15–16.

## 29 · How I used AI and what I designed myself

**24 s · 11:38–12:02**

**Script.** I used AI for research, most initial assumptions, all the draw.io diagrams and the presentation wording. I chose the lecture models and outlined each workflow before asking AI to draw it. One boundary was mine: P1 collects an advance on estimated miles. P2 starts from verified mileage, establishes final tax and settles the difference against the advance received.

**Sources:** Author’s account of the design and drafting process; [P1 declaration and advance][P1] and [P2 verification and settlement][P2], **Value-added chain** and **Process** tabs; [project walkthrough][Project].

## 30 · The assumption I changed after coaching

**38 s · 12:02–12:40**

**Script.** AI initially suggested assuming that a vehicle would keep the same owner throughout the tax year. I raised this assumption in coaching, and the lecturer pointed out that it was too simplistic. A car can be sold after the first owner has already paid an advance. I therefore revised the design so that each owner is liable for the miles accumulated during their own ownership period. One handover reading closes Alice’s period and opens Ben’s. Both owe £180, but their different advances give Alice a £120 refund and Ben a £30 additional payment.

**Sources:** Author’s account of the coaching discussion; [scope][Scope]; [README, “Follow one case through the design”][Project]; [fixture][Fixture], DEMO001, readings 1–3, `SALE-101`, assessments and original advances for cases 1–2. The axis shows miles, not elapsed time.

## 31 · How I checked the settlement logic

**28 s · 12:40–13:08**

**Script.** I compared the generated diagrams with my written outline or rough sketch to check whether the activities were in the right process and in the intended order. XOR means exclusive OR. When we subtract the advance received from the final tax, the result is positive, zero or negative. Exactly one branch applies. We can check all three branches against Ben, Clara and Alice.

**Demonstration:** Point to each branch in order. Ben: £180 − £150 = +£30 due. Clara: £300 − £300 = £0. Alice: £180 − £300 = −£120, a refund. These are balances at the **initial settlement decision**, before later transfers. The historical review method was comparing diagrams with the written outline or sketch; this three-case walkthrough is the demonstration for this presentation.

**Sources:** [P2 draw.io model][P2], **Process** tab: `compare` → `decision` → `due`, `zero` or `refund`; [fixture][Fixture], assessments and advance receipts (including allocations) for cases 2, 3 and 1; [README walkthrough][Project]. The separate HSG AI-use declaration remains a submission deliverable.

## 32 · Thank you

**3 s · 13:08–13:11**

**Script.** Thank you for listening.

**Unnarrated appendix · A00–A16.** [The supplied full database appendix](appendix/eVED_full_database_appendix.pdf) follows slide 32 in both formats. A00 links to all 13 tables; A01–A16 show all 63 stored rows and every source column. Three wide tables span two pages each, with the primary key repeated so the columns can be matched. The source is the [SQLite database](../database/electromobility.db).

[HMRC]: https://www.gov.uk/government/publications/electric-vehicle-excise-duty-eved/electric-vehicle-excise-duty-eved
[Scope]: ../Scope.md
[Project]: ../README.md
[Processes]: ../diagrams/business_processes/README.md
[Chains]: ../diagrams/business_processes/value_added_chains/eVED_Value_Added_Chain_Diagrams.pdf
[P1]: ../diagrams/business_processes/01_annual_declaration_and_advance.drawio
[P2]: ../diagrams/business_processes/02_mot_verification_and_settlement.drawio
[P3]: ../diagrams/business_processes/03_management_reporting.drawio
[Schema]: ../database/schema.sql
[Fixture]: ../database/queries/sample_data.sql
[Revenue]: ../database/queries/expected_revenue.sql
[Adjustments]: ../database/queries/additional_tax.sql
[Cash]: assets/outstanding_validation.sql
[Verifier]: assets/verify_database.py
[Verification]: verification.md
