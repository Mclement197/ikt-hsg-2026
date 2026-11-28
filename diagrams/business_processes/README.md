# eVED business process models

| Process | Extended EPC and editable value-added chain | Interactive case |
|---|---|---|
| P1. Declaration and advance payment | [Open the P1 draw.io model](01_annual_declaration_and_advance.drawio) | [Declaration portal](P1_Declaration_Portal/) |
| P2. Mileage verification and final settlement | [Open the P2 draw.io model](02_mot_verification_and_settlement.drawio) | [Settlement portal](P2_Settlement_Portal/) |
| P3. Management reporting and planning | [Open the P3 draw.io model](03_management_reporting.drawio) | [Reporting portal](P3_Reporting_Portal/) |

## Read the diagrams

Start on **Process**. Solid arrows trace the flow between events, functions and connectors. Dashed lines attach roles, applications, information, risks or KPIs to the function they describe. Select a green function to open the **function allocation diagram (FAD)** for its stage. Its green function box links back to the process page. In an offline portal, select a function and expand **Extended elements and responsibilities** for the same allocations.

Each **Value-added chain** tab contains the five macro stages and their micro task chains. The path labels distinguish standard work, alternatives and parallel analyses. Select a macro stage to open its FAD. For a side-by-side review of stages and outcomes, use the [three-page PDF](value_added_chains/eVED_Value_Added_Chain_Diagrams.pdf) or [standalone interactive diagrams](value_added_chains/eVED_Value_Added_Chains.html). Download the HTML and open it locally.

P2 also contains the **Handover evidence** page from the [scope and process model](../../eved_scope_and_processes.drawio). Acceptance starts seller settlement and buyer declaration independently. P3 uses the completeness of registered ownership periods to decide whether management can release its forecast.

## Read the satellites

- **Organisation.** R performs the task, A decides, S supports, C is consulted and I is informed. An organisational unit identifies the department. A role describes a responsibility, a position identifies a post, and a group identifies a collective participant. The detailed assignments are proposed for this case.
- **Information and systems.** Input and output carriers identify the evidence consumed and produced. A cluster groups related business objects. Application types describe the modelled services. Concrete application entries identify where SQLite or a named query implements part of a function.
- **Control.** A risk states what could go wrong. A policy states the governing business rule. A requirement gives the behaviour expected of the process or system. KPIs specify a count, amount or ratio at a defined stage. Workflow measures are proposed unless identified as fixture or query outputs.
- **Prototype scope.** Bank, registration and centre interfaces are conceptual. The case uses centre-verified odometer readings. It models no GPS device or software robot.

The editable models are the source for portal allocations. After editing a FAD, run `python scripts/sync_epc_portals.py` from the repository root to refresh all three local inspectors and the downloadable P3 ZIP. The PDF and HTML are review copies of the expanded value-added chains.
