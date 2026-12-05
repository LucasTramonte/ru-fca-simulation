<h1 align="center">University Restaurant Study: Serving-Line Layout and Kitchen Production Planning</h1>

<p align="center">
  Simulation-based analysis of the University Restaurant at FCA/Unicamp (Limeira): serving-line layout redesign and kitchen production scenarios in FlexSim.
</p>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/status-completed%20(academic)-informational">
  <img alt="Simulation" src="https://img.shields.io/badge/simulation-FlexSim-blue">
  <img alt="Python" src="https://img.shields.io/badge/python-3.12-3776AB">
  <img alt="Docs" src="https://img.shields.io/badge/docs-English-brightgreen">
  <img alt="License" src="https://img.shields.io/badge/code%20license-MIT-green">
  <img alt="Data" src="https://img.shields.io/badge/data-not%20published-orange">
  <img alt="Docker" src="https://img.shields.io/badge/docker-ready-2496ED">
</p>

> **Serving-line layout workbook:** [English (.xlsx)](serving-line-layout/deliverable/serving_line_layout_workbook_EN.xlsx) · [Portuguese original (.xlsx)](serving-line-layout/deliverable/serving_line_layout_workbook_PT.xlsx)
> **Kitchen production planning report (PDF):** [production_planning_report_EN.pdf](kitchen-production-planning/report/production_planning_report_EN.pdf)

Two university projects (Production Engineering, FCA/Unicamp, Limeira) about the same case, each in its own folder: the **University Restaurant (RU-FCA)**, which serves hundreds of meals at lunch and dinner (620 in the simulated day). Both use discrete-event simulation in **FlexSim** to find bottlenecks and test improvements.

| Project | Question | Main result |
|---|---|---|
| **Serving-line layout** ([`serving-line-layout/`](serving-line-layout/README.md)) | Where does the serving line lose time, and how should the layout change? | Station 2 (protein and side dish) is the bottleneck. Duplicating it and placing it next to Station 1 raises simulated throughput from 0.12 to 0.23 customers/s (**+91.7%**) and removes the queue. |
| **Kitchen production planning** ([`kitchen-production-planning/`](kitchen-production-planning/README.md)) | How does the kitchen produce a day of meals, and which changes finish production sooner? | The chicken oven is the bottleneck (setup is 180 of its 420 busy minutes). Removing setups cuts the makespan by **8.7%**; removing them *and* making beans before rice cuts it by **18.1%**. |

## Results at a glance

| Serving-line layout | Kitchen simulation | Leftover analysis |
|---|---|---|
| Station 2 is the bottleneck; duplicating it gives **+91.7%** throughput | Removing setups plus beans before rice: **−18.1%** makespan | **13.1%** (lunch) and **19.2%** (dinner) of produced food is left over; brown rice 39.5% |
| [Details](#serving-line-layout-redesign) | [Details](#simulation-results) | [Figures and numbers](#leftover-waste) |

![Leftover rate and volume by category](kitchen-production-planning/figures/report/fig3_leftover_categories.png)

All data analyses (demand, forecast, production vs. meals, **leftover**, equipment, serving capacity) with figures are in [Additional analyses](#additional-analyses) and in [`kitchen-production-planning/ANALYSIS.md`](kitchen-production-planning/ANALYSIS.md); proposed next steps are in [Improvement opportunities](#improvement-opportunities).

## Contents

1. [Reader guide](#reader-guide)
2. [Serving-Line Layout Redesign](#serving-line-layout-redesign)
3. [Kitchen Production Planning](#kitchen-production-planning)
4. [Additional analyses](#additional-analyses)
5. [Improvement opportunities](#improvement-opportunities)
6. [Repository structure](#repository-structure)
7. [Quick start](#quick-start)
8. [Language and data notes](#language-and-data-notes)
9. [Limitations and open items](#limitations-and-open-items)
10. [Contributing](#contributing)
11. [Citation](#citation)
12. [License](#license)
13. [Acknowledgements](#acknowledgements)
14. [Contributors](#contributors)

## Reader guide

| If you want to… | Go to |
|---|---|
| See the layout redesign (A3 report) | the workbook linked at the top (sheet *A3 Report*) and [`serving-line-layout/README.md`](serving-line-layout/README.md) |
| Understand the kitchen simulation results quickly | [Simulation results](#simulation-results) below |
| See every FlexSim dashboard with its interpretation | [`kitchen-production-planning/simulation-results/README.md`](kitchen-production-planning/simulation-results/README.md) |
| Rebuild the FlexSim model step by step | [`kitchen-production-planning/docs/flexsim/flexsim_guide_v2.md`](kitchen-production-planning/docs/flexsim/flexsim_guide_v2.md) (PDF alongside) and [`calculation_notes.md`](kitchen-production-planning/docs/flexsim/calculation_notes.md) |
| Read the full kitchen report | [`production_planning_report_EN.pdf`](kitchen-production-planning/report/production_planning_report_EN.pdf) |
| Reuse the scripts or see how the data is structured | [`kitchen-production-planning/scripts/`](kitchen-production-planning/scripts), the [data dictionary](kitchen-production-planning/docs/DATA_DICTIONARY.md) and [Quick start](#quick-start) |
| Check raw sources (PDFs, floor plans, photos) | [`shared/`](shared/README.md) |

FlexSim models (`.fsm`) need FlexSim to open. The images here are English: the dashboards are redrawn from the original FlexSim screenshots (kept in `kitchen-production-planning/simulation-results/dashboards/original_pt/`) and the layout has its labels translated; a glossary of the Portuguese model object names is in [`kitchen-production-planning/simulation-results/README.md`](kitchen-production-planning/simulation-results/README.md).

## Serving-Line Layout Redesign

**Scope:** micro layout and service flow in the meal-serving area of the RU. The restaurant receives about 582 customers per day, with arrival peaks at 11:00–11:30, 12:00–12:30 and 13:30–14:00.

**Current flow:** Arrival → Station 1 (tray, cutlery, plate, salad, rice, beans; 6 resources, 51.69 s per user) → Station 2 (protein and side dish; 2 resources, 16.37 s per user) → tables.

**Analysis.** Per resource, Station 1 releases 2 customers every ≈ 8.6 s (0.23 customers/s). Station 2 releases 1 customer every ≈ 8.2 s (0.12 customers/s). Station 2 has half the throughput of Station 1, so it limits the whole line and queue 2 grows (average wait 4.59 min).

**Proposal.** (1) Duplicate Station 2. (2) Place it next to Station 1 to reduce customer travel. (3) Add signage and queue organizers to avoid crossings.

| Indicator | Before | After |
|---|---|---|
| Average wait in queue 1 | 0.34 min | 0.34 min |
| Average wait in queue 2 | 4.59 min | 0 min |
| Station 2 idleness | 51.8% | 85.3% |
| System throughput | 0.12 customers/s | **0.23 customers/s (+91.7%)** |
| Estimated cost | | R$ 2,000/month (extra pan and employee) + R$ 800 (signage) |

Queue 1 becomes the bottleneck of the new model; the price is higher idleness at Station 2. Full detail, FlexSim before/after screenshots and the action plan are in the workbook; see [`serving-line-layout/README.md`](serving-line-layout/README.md).

## Kitchen Production Planning

### Approach

- **System:** Make-to-Stock kitchen in two stages: production in the central kitchen, then continuous serving at the buffet. Dishes are grouped into 4 product families (see Table 1 of the [report](kitchen-production-planning/report/production_planning_report_EN.pdf)).
- **Demand and takt:** lunch window 3.0 h (10,800 s), dinner 1.75 h (6,300 s). Average demand and arrival rate come from the operator's production data (three months).
- **Simulation:** terminating FlexSim simulation of one day (September 1, 2026, **620 meals**). Each item in the model is **one student's portion** of a product.
- **Process data:** setup 30 min on pots and ovens; process times: rice 40 min, beans 90 min, chicken 40 + 40 min (pot and oven), salad cutting 20 min.

### Model

![FlexSim layout of the group model](kitchen-production-planning/simulation-results/model/layout_current_group.png)

Four lines (rice, beans, chicken, salad), one operator each. **Rice and beans share the same sorting station (Triagem)**, which is where the production sequence is set. Chicken goes through a pot and then an oven; salad through washing and then cutting. Operators carry stock to the serving trays (*cubas*), which feed the "meal assembly" step together with the students arriving at the canteen.

### Simulation results

One replication per scenario. The dashboard clock is the **makespan**: when the day's production and serving finished, counted from an inferred 06:00 start.

| Code | Scenario | Makespan | Change vs base | Reading |
|---|---|---|---|---|
| C00 | Base (rice before beans, with setup) | 524.2 min | – | Bottleneck: chicken oven (420 min busy: 240 process + 180 setup) |
| C02 | Beans before rice, with setup | 524.4 min | +0.2 min | Sequence alone changes nothing |
| C05 | Chicken pot and oven process time −50% | 505.1 min | −19.1 min (−3.7%) | Small gain: setup weighs more than process |
| C03a | No setup | 478.8 min | −45.4 min (−8.7%) | Largest single lever |
| C04 | No setup + beans before rice | 429.3 min | **−94.9 min (−18.1%)** | Sequencing only pays once setup is gone |

**C00 – Base (524.2 min)**

![C00 base dashboard](kitchen-production-planning/simulation-results/dashboards/C00_base_initial_version.png)

The chicken oven is the busiest equipment and raw chicken waits 98.9 min before it. Protein has the lowest tray stock (13.0 portions vs 52 to 77) and its tray is empty 46% of the time.

**C02 – Beans before rice, with setup (524.4 min)**

![C02 dashboard](kitchen-production-planning/simulation-results/dashboards/C02_beans_before_rice_with_setup.png)

No improvement: the oven stays busy 420 of 524 min and sets the end, so the order of rice and beans cannot reach it. The rice pot runs a 4th cycle (+40 min) in this scenario, still to be verified in the model.

**C03a – No setup (478.8 min)**

![C03a dashboard](kitchen-production-planning/simulation-results/dashboards/C03a_no_setup.png)

Oven busy time drops from 420 to 240 min and raw-chicken waiting drops 43%. Cooked chicken now waits 137 min in final stock (was 39): the limit moved to after the oven.

**C04 – No setup and beans before rice (429.3 min)**

![C04 dashboard](kitchen-production-planning/simulation-results/dashboards/C04_no_setup_beans_before_rice.png)

Best combination, −18.1% against the base. Without setup the 90-min beans cycle limits the end of production, so starting with beans helps. Same caveat on the extra rice cycle.

**C05 – Protein process time −50% (505.1 min)**

![C05 dashboard](kitchen-production-planning/simulation-results/dashboards/C05_protein_process_minus50.png)

Oven busy time falls from 420 to 300 min but the makespan improves only 3.7%: in the oven, setup (180 min) already outweighs process (120 min). Cooked chicken waits 120.6 min in final stock.

### Conclusions

1. **The chicken oven is the bottleneck of the base model.** It is busy 420 of 524 min, and raw chicken queues before it.
2. **Setup is the biggest lever.** Removing it saves 45.4 min (8.7%); halving the protein process time saves only 19.1 min (3.7%).
3. **Sequencing works only without setup.** Beans first (longest cycle, 90 min) saves another 49.5 min after setup is removed, and nothing while setup remains.
4. **The constraint moves downstream.** After the oven improves, cooked chicken accumulates in final stock; the end of the day then depends on student arrivals and consumption (makespan 429 min vs at most 240 min busy on any machine).
5. **Protein is always the scarcest product at the serving tray** in every scenario.

### Practical viability

| Change | Feasibility | Comment |
|---|---|---|
| Reduce setup (pre-heat the oven, pre-clean equipment) | **Best option** | Low cost, uses the existing equipment |
| Swap rice and beans order | Free | Pays off only together with a setup reduction |
| Faster oven / pots (−50% process) | Poor return | About R$ 150k per oven for a 3.7% gain |

The full discussion is in the [report](kitchen-production-planning/report/production_planning_report_EN.pdf) (section 6). Per-scenario dashboards, busy-minute tables and caveats are in [`kitchen-production-planning/simulation-results/README.md`](kitchen-production-planning/simulation-results/README.md).

## Additional analyses

Beyond the simulations, the group analysed the restaurant's own records (September–October 2026, production sheets transcribed to CSV). All figures are regenerated by the scripts in [`kitchen-production-planning/scripts/`](kitchen-production-planning/scripts); the numbers come from derived tables built on the restaurant's data, which are not published (see [`DATA_NOTICE.md`](DATA_NOTICE.md)). Source column names stay in Portuguese ([data dictionary](kitchen-production-planning/docs/DATA_DICTIONARY.md)); the figure labels are English.

### Demand

**Demand by weekday**

![Demand by weekday](kitchen-production-planning/figures/report/fig1_demand_by_weekday.png)

**Daily meals served**

![Daily meals series](kitchen-production-planning/figures/support/daily_meals_series.png)

- Lunch peaks on **Thursday (mean 776.8 meals)** and is lowest on Saturday (264.8). Dinner peaks on Wednesday (497.9) and is lowest on Saturday (115.6).
- Variability is high: the coefficient of variation per weekday is 14–27% for lunch and 22–35% for dinner, so a single "average day" hides a lot.

### Production vs. demand and forecast error

**Production vs. meals served**

![Production vs meals](kitchen-production-planning/figures/report/fig2_production_vs_meals.png)

**Forecast error by method**

![Forecast error](kitchen-production-planning/figures/support/forecast_error_mape.png)

- Total production follows demand linearly: **lunch kg = 62 + 0.46 × meals (R² = 0.84)**, **dinner kg = 112 + 0.42 × meals (R² = 0.63)**. Dinner is much less predictable.
- Median production per meal is ≈ 604 g at lunch against ≈ 511 g actually consumed (about 15% above), and ≈ 756 g vs ≈ 588 g at dinner (about 22% above).
- Forecast error (MAPE, Mon–Fri): weekday exponential smoothing is the best of the three methods tried: **18.4% at lunch and 22.5% at dinner**, against 22.0% and 31.4% for the naive "same day last week" rule.

### Leftover (waste)

**Leftover rate and volume by category**

![Leftover categories](kitchen-production-planning/figures/report/fig3_leftover_categories.png)

**Leftover per produced kg, row by row**

![Leftover vs produced](kitchen-production-planning/figures/support/leftover_vs_produced.png)

![Leftover per day](kitchen-production-planning/figures/support/leftover_by_day.png)

- **Overall:** 1,890.9 kg of 14,451.6 kg produced at lunch (**13.1%**) and 2,414.2 kg of 12,580.8 kg at dinner (**19.2%**), counting valid rows only.
- **Highest rates (95% bootstrap CI):** brown rice **39.5%** (34.0–45.4), vegetarian dish 26.4% (16.9–36.5), beans 22.0% (19.0–25.4), side dishes 20.9% (17.8–24.2). Meat dishes are the lowest at **7.7%** (6.2–9.2).
- **Highest volume:** beans lead in kilograms (1,252 kg of leftover), followed by side dishes (978 kg) and white rice (954 kg).
- **Side dishes:** grains/couscous (31.4%) and vegetables (27.0%) are discarded most; pasta (8.8%) and potato/fried items (11.1%) least.
- Regression with controls: days with more users have less leftover (−24 percentage points per additional 1,000 users, CI −39 to −9), and dinner has about 5 points less than lunch once the meat type is controlled for.
- The scatter shows 38 rows where the sheet reports more leftover than produced; they are flagged and excluded from the percentages (see the data-quality rules in [`kitchen-production-planning/README.md`](kitchen-production-planning/README.md)).

### Kitchen equipment and lots

**Which equipment processes each family**

![Family by equipment](kitchen-production-planning/figures/support/family_x_equipment.png)

**Lot size by family**

![Lots by family](kitchen-production-planning/figures/support/lots_by_family.png)

- **Steam kettle (35.8% of the mass), stove and griddle (30.3%) and pressure cooker (21.0%)** carry about 87% of the load and are used every day. The oven (4.1%, used on 17% of days) and the fryer (2.7%, 11% of days) are occasional.
- White and brown rice run entirely on the steam kettle; beans entirely on the pressure cooker. Lots are large and variable: white rice and meat dishes reach up to about 170–190 kg.
- This is why the FlexSim model treats rice, beans, chicken and salad as separate lines. Note that the data shows the oven in use on few days, so the chicken-oven bottleneck found in the simulation is specific to the modelled day.

### Serving line capacity

**Arrivals vs. station capacity**

![Arrivals and capacity](kitchen-production-planning/figures/report/fig4_arrivals_capacity.png)

**Measured times and capacity**

![Times and capacity](kitchen-production-planning/figures/report/fig5_times_capacity.png)

- Station 1 can serve about **836 users/h**; Station 2 only **440 users/h** (16.37 s sheet measurement). The Thursday 12:00 peak is **452 users/h**, above Station 2's capacity.
- Duplicating Station 2 lifts its capacity to **880 users/h**, above the peak. This is the same conclusion as the serving-line simulation.
- The two sources for the Station 2 time disagree (16.37 s in the measurement sheet vs 9.41 s in the notes); with 9.41 s Station 2 would not be a bottleneck, so this needs a new measurement.

## Improvement opportunities

These are proposals suggested by the analyses above. None has been tested in the restaurant, and the simulation ones need more replications first.

| Area | Opportunity | Evidence |
|---|---|---|
| Waste | Smaller or staggered lots for brown rice, beans and grain/vegetable side dishes; review quantities on low-demand days | Highest leftover rates and volumes; leftover falls as users rise |
| Forecasting | Keep weekday exponential smoothing; add menu and calendar variables to cut the 22% (dinner) error | MAPE 18.4% lunch / 22.5% dinner; dinner R² only 0.63 |
| Production planning | Plan with the fixed + variable regression instead of a flat grams-per-meal target | Production ≈ 15% (lunch) to 22% (dinner) above consumption |
| Kitchen setup | Pre-heat ovens and pre-clean equipment (setup reduction) before buying faster equipment | C03a −8.7% vs C05 −3.7% in the simulation |
| Sequencing | After setup is reduced, start beans (longest cycle) first | C04: further −10.3% |
| Serving line | Duplicate Station 2 next to Station 1 | +91.7% simulated throughput; 452/h peak vs 440/h capacity |
| Simulation | Run 30 replications with confidence intervals; fix the extra rice cycle; add a multi-day horizon and a stochastic arrival process | One replication per scenario so far |
| Data | Record production and leftover digitally (no PDF transcription) and measure the "advance notice required" indicator | 12 low-confidence rows; several days cut by page breaks |

## Repository structure

```
.
├── README.md                     this file
├── LICENSE, DATA_NOTICE.md       MIT for code and docs; restricted-data terms
├── CONTRIBUTING.md, CITATION.cff how to contribute / how to cite
├── Makefile, Dockerfile, docker-compose.yml, requirements*.txt, pyproject.toml
├── tests/                        data-integrity tests (pytest)
├── .github/                      CI workflow, pull-request template
├── serving-line-layout/          project 1: serving-line layout redesign
│   ├── deliverable/              final workbooks (PT, EN) + FlexSim models
│   ├── data/                     CSV export of the A3 report
│   └── models/                   all FlexSim model versions
├── kitchen-production-planning/  project 2: kitchen production planning
│   ├── report/                   full report (English PDF + DOCX)
│   ├── simulation-results/       FlexSim scenario dashboards + interpretation (C00 to C05)
│   ├── docs/                     FlexSim guide, data dictionary, archive
│   ├── figures/                  report figures and support charts
│   ├── models/                   FlexSim models of the kitchen
│   └── scripts/                  Python analysis pipeline (01 to 10)
└── shared/                       the group's own station measurements (restaurant data is not published)
```

Each folder has its own README. Rule for new files: if one project uses it, it goes in that project's folder; if both use it, it goes in `shared/`.

## Quick start

Requirements: Python 3.12 and, to open the `.fsm` models, FlexSim. Docker is optional.

```bash
# Option A: local
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
make install-dev          # or: pip install -r requirements-dev.txt
make pipeline             # regenerate every table and figure of the data analysis
make check                # lint (ruff) + data-integrity tests (pytest)
make dashboards           # redraw the English FlexSim dashboards

# Option B: Docker (no local Python needed)
make docker-build
make docker-run           # or: docker compose run --rm pipeline
make docker-check         # or: docker compose run --rm check
```

`make help` lists all targets. Without `make` (plain Windows), run the commands from the [`Makefile`](Makefile) directly, for example `cd kitchen-production-planning && python -I scripts/01_extract_meals.py`.

**The restaurant's data is not in this repository** (see [`DATA_NOTICE.md`](DATA_NOTICE.md)). `make check` runs without it (the data tests are skipped), but `make pipeline` needs the data folders in place. With them, the pipeline is deterministic: rerunning it regenerates the CSVs under `kitchen-production-planning/data/` identically. Scripts `06` and `07` consolidate the two independent transcriptions of the source PDFs and only need to run if the transcription changes; **do not rerun `06`** on the consolidated data (it is not part of `make pipeline`). See [`kitchen-production-planning/README.md`](kitchen-production-planning/README.md) for the pipeline details and data-quality rules.

## Language and data notes

- The documentation, scripts, guides and the report are in English. The serving-line workbook was originally written in Portuguese; the Portuguese original is kept next to the English version.
- CSV **column names and category values remain Portuguese** (dish names, family names) because they are source data and the scripts depend on them; they are explained in [`kitchen-production-planning/docs/DATA_DICTIONARY.md`](kitchen-production-planning/docs/DATA_DICTIONARY.md).
- `kitchen-production-planning/docs/archive/` holds superseded Portuguese material kept for history and is not translated.
- FlexSim object names inside the `.fsm` models are Portuguese (glossary in [`kitchen-production-planning/simulation-results/README.md`](kitchen-production-planning/simulation-results/README.md)). The images in this repository are in English; the original Portuguese screenshots are in `kitchen-production-planning/simulation-results/*/original_pt/`.

## Limitations and open items

- **One replication per scenario.** No confidence intervals; 30 replications are needed to decide between close scenarios.
- **Inferred 06:00 start** of the simulation clock, from the fit of busy minutes.
- **Anomalies to verify:** the rice pot runs a 4th cycle in the swapped-sequence scenarios; the chicken pot shows 4 cycles against 6 for the oven.
- **Not measured yet:** the "advance notice required" indicator; kg per batch of the large pot and oven; setup × 0.5 and −30% scenarios (C01, C03b).
- **Report inconsistencies still to fix** (carried over from the original): Table 4 / section 2.1 (620 vs 600 users; takt 17.42 vs 18.00 s; dinner 350 / 18.00 s vs data 414 / 15.2 s).
- **Serving line:** Station 2 time (16.37 s in the measurement sheet vs 9.41 s in the notes) and the start point of the Station 1 stopwatch need confirmation.

## Contributing

Issues and pull requests are welcome; see [`CONTRIBUTING.md`](CONTRIBUTING.md) for the ground rules (language, file placement, how to add a scenario, how to rerun the pipeline).

## Citation

If you use this work, please cite it using [`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button from it).

## License

- **Code and original documentation** (scripts, tests, READMEs, guides, figures and reports written by the authors): [MIT](LICENSE).
- **Restaurant data and documents are not covered.** They were provided for academic use only and cannot be disclosed or shared outside the work without prior authorization from Unicamp, as stated in the consent declaration signed by the course instructor. The restricted material is excluded from this repository through `.gitignore` and its history; [`DATA_NOTICE.md`](DATA_NOTICE.md) lists exactly what is left out. The declaration itself is not published either.

## Acknowledgements

- The RU-FCA staff, for measurements, explanations and access to the kitchen.
- SAPORE (restaurant operator), for the production and waste data.
- The course instructors, Prof. Lucas Antonio Risso among them, for the assignments and feedback.

## Contributors

- Gabriel Henrique Mora Moreira
- Leonardo Antico Marques *(serving-line layout)*
- Lucas Tramonte
- Marco Gabriel Landivar Silva
- Pedro Schacht Iwankiw
- Rodrigo Mussolin *(serving-line layout)*

