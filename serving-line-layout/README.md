# Serving-Line Layout Redesign

> **Deliverable workbook:** [English version (.xlsx)](deliverable/serving_line_layout_workbook_EN.xlsx) · [Original Portuguese version (.xlsx)](deliverable/serving_line_layout_workbook_PT.xlsx)

Layout redesign of the serving area of the University Restaurant (RU) at FCA/Unicamp, Limeira. The deliverable is a workbook with an **A3 Report** (problem, current situation, analysis, improvement proposal, action plan, indicators), a **Measurements** sheet with the field data, and answers to the assignment questions. The proposal was validated with a FlexSim model.

[← Back to the repository overview](../README.md)

## Key findings

| | Current layout | Proposed layout |
|---|---|---|
| Flow | Arrival → Station 1 → Station 2 → tables | Arrival → Station 1 → duplicated Station 2 (adjacent) → tables |
| Station 1 (tray, cutlery, plate, salad, rice, beans) | 6 resources, 51.69 s per user (≈ 8.6 s per resource, 2 customers at a time) | unchanged |
| Station 2 (protein and side dish) | 2 resources, 16.37 s per user (≈ 8.2 s per resource, 1 customer at a time) | **duplicated** |
| System throughput (simulated) | 0.12 customers/s | **0.23 customers/s (+91.7%)** |
| Average wait in queue 2 | 4.59 min | **0 min** |
| Station 2 idleness | 51.8% | 85.3% |

**Conclusion.** Station 2 (protein and side dish) is the bottleneck: it serves 0.12 customers/s against 0.23 at Station 1, so users pile up in front of it. Duplicating Station 2 and placing it next to Station 1 removes the queue and nearly doubles throughput. Queue 1 becomes the bottleneck of the new model. The only downside is the higher idleness of Station 2. Estimated cost: R$ 2,000/month (extra food pan and employee) and R$ 800 (signage and queue organizers). Demand basis: about 582 customers per day with peaks at 11:00–11:30, 12:00–12:30 and 13:30–14:00.

## Reading the workbook

| Sheet (EN) | Sheet (PT original) | Content |
|---|---|---|
| A3 Report | Relatório A3 | The one-page A3 report, FlexSim before/after screenshots and dashboards |
| Measurements | Medições | Stopwatch samples per station and arrival counts by time slot |
| Answers to assignment questions | Respostas para perguntas do doc | Written answers to the assignment |

The English workbook is a translation of the Portuguese one. Formulas and layout are preserved; the threaded comments of the original became plain notes. The four dashboard charts embedded in the English workbook were redrawn in English from the same values; the FlexSim layout screenshots use generic object names (Source1, Queue1, Processor1…). The Portuguese workbook keeps the original FlexSim captures.

## Folder structure

| Path | Content |
|---|---|
| `deliverable/` | Final workbooks (PT and EN) and the two FlexSim models cited in them (`RU_chegada.fsm` = current layout, `RU_melhoria.fsm` = improved layout) |
| `data/a3_report_PT.csv` | CSV export of the A3 Report sheet (Portuguese) |
| `models/` | All FlexSim model versions, including autosaves: `RU_chegada`, `RU_melhorado_chegada`, `RU_melhoria`, `RU_melhoria2` |

Station time measurements are in [`../shared/`](../shared/README.md). Floor plans and photos of the restaurant are not published (see [`../DATA_NOTICE.md`](../DATA_NOTICE.md)).

## Models

Open the `.fsm` files with FlexSim (autosave files can be ignored). Object names inside the models (Source1, Queue1, Processor1, Sink1) are generic.
