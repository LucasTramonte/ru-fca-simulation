# FlexSim Simulation Results (Kitchen Production Planning)

One record per scenario. Each scenario has a code, a dashboard screenshot in `dashboards/` and a section below. Values were read from the screenshots (bars: ± 0.1 percentage point). When the group exports the 30 Experimenter replications, the table of means goes here.

> **Language note.** The FlexSim models are built with Portuguese object names (*Triagem*, *Forno frango*, *Cuba arroz*…). The images in this repository are **English**: the layout has its labels replaced ([`translate_layout_en.py`](translate_layout_en.py)) and each dashboard is redrawn from its values ([`make_dashboards_en.py`](make_dashboards_en.py)). The untouched Portuguese FlexSim screenshots are kept in [`dashboards/original_pt/`](dashboards/original_pt) and [`model/original_pt/`](model/original_pt). Redrawn values are those read from the originals (± 0.1 pp), so they can differ from the originals in the last digit.

| Portuguese (in the model / original screenshots) | English |
|---|---|
| Triagem | Sorting station (shared by rice and beans; sequencing is set here) |
| Panela arroz / feijão / frango | Rice / beans / chicken pot |
| Forno frango | Chicken oven |
| Lavagem, Corte | Washing, Cutting (salad) |
| Cuba(s) | Serving tray(s) (large metal pans the food is served from) |
| Montagem da refeição | Meal assembly |
| Alunos chegando no Bandeco | Students arriving at the canteen |
| Frango cru / cozido / estoque final | Raw chicken / cooked chicken / final stock |
| Vazão | Throughput |
| Cuba com comida (Releasing) | Tray holding food (share of time) |

## Group model

![FlexSim layout of the group model](model/layout_current_group.png)

Four lines (rice, beans, chicken, salad), one operator each. **Rice and beans go through the same Triagem**, which is where the sequencing is defined. Chicken goes through a pot and then an oven. Salad goes through Washing and then Cutting. The trays feed the "meal assembly" step, which also receives the students arriving at the canteen. Each item is **one person's portion** of a product.

## How to read the clock on the dashboard

The clock ("Day 1, hh:mm:ss") is the **time at which the simulation ended**, i.e. the end of the work. It is the makespan, counted from **06:00** (inferred start).

How we got there:

- **Throughput** times elapsed time gives the same value in all screenshots (≈ 37,200). Throughput is just the same total divided by time and is **not an independent indicator**. Use the makespan.
- Processing time in minutes (percentage × elapsed time) is constant: Sorting 111.6 min, salad Cutting and Washing 40.0 min in every screenshot. This only works out with a 06:00 start.
- Dashboard percentages depend on elapsed time. **Compare busy minutes, not percentages.**

## Index

| Code | Scenario | Simulation end | Makespan | Screenshot |
|---|---|---|---|---|
| C00 | Base (rice before beans, with setup) | 14:44:12 | **524.2 min** (8h44) | [C00](dashboards/C00_base_initial_version.png) |
| C03a | No setups | 13:58:48 | **478.8 min** (7h59) | [C03a](dashboards/C03a_no_setup.png) |
| C04 | No setups + beans before rice at the Triagem | 13:09:17 | **429.3 min** (7h09) | [C04](dashboards/C04_no_setup_beans_before_rice.png) |
| C02 | Beans before rice, **with** setup | 14:44:21 | **524.4 min** (8h44) | [C02](dashboards/C02_beans_before_rice_with_setup.png) |
| C05 | Process time of both protein steps (chicken pot and chicken oven) −50%, with setup | 14:25:03 | **505.1 min** (8h25) | [C05](dashboards/C05_protein_process_minus50.png) |
| C01 | Process time of protein and beans −30% (run separately and together) | | | to run |
| C03b | Setup × 0.5 | | | to run |

Convention: save the screenshot as `Cxx_short_name.png`, add a row to the index and a section below with the same indicators. The `.fsm` model behind each screenshot is still **to be confirmed**.

## Summary

| Comparison | Makespan | Change |
|---|---|---|
| C00 → C03a (remove setups) | 524.2 → 478.8 min | **−45.4 min (−8.7%)** |
| C03a → C04 (beans before rice, no setup) | 478.8 → 429.3 min | **−49.5 min (−10.3%)** |
| C00 → C04 (both changes) | 524.2 → 429.3 min | **−94.9 min (−18.1%)** |
| C00 → C05 (protein process −50%, with setup) | 524.2 → 505.1 min | **−19.1 min (−3.7%)** |
| C00 → C02 (beans before rice, **with** setup) | 524.2 → 524.4 min | **+0.2 min (no effect)** |

Sequencing **only helps when there is no setup**: with setup (C02) the makespan does not change, and without setup (C03a → C04) it drops 49.5 min. With setup, the chicken oven (420 min busy) remains the critical path, and the order of rice and beans does not reach it.

## Busy minutes per equipment (percentage × elapsed time)

| Equipment | C00 | C02 | C03a | C04 |
|---|---|---|---|---|
| Chicken oven | 420.0 | 420.0 | 240.0 | 240.0 |
| Chicken pot | 280.0 | 280.0 | 160.0 | 160.0 |
| Beans pot | 240.0 | 240.0 | 180.0 | 180.0 |
| Rice pot | 210.0 | **249.4** | 120.0 | **159.3** |
| Sorting (Triagem) | 111.6 | 111.6 | 111.6 | 111.6 |
| Salad cutting and washing | 40.0 | 40.0 | 40.0 | 40.0 |

- **Setup removed:** oven −180 min, chicken pot −120, rice pot −90, beans pot −60. The oven was the equipment that spent the most on setup.
- **Rice pot in the swapped-sequence scenarios (C02 and C04):** +39.4 and +39.3 min, i.e. **one extra rice cycle (40 min)** for the same work. In the base, rice runs 3 cycles (120 min = 3 × 40; 620 meals ÷ 217 portions per batch). With the swap it runs 4. It shows up in both scenarios, so it is not random: the swap at the Triagem probably makes the model produce one extra rice batch (+217 portions). **Fix or explain before relying on the sequencing result.**
- **Cycle counts (base):** rice 3 cycles (setup 3 × 30), beans 2 cycles (2 × 30), chicken pot 4 cycles (4 × 30) and **chicken oven 6 cycles (6 × 30)**. Pot and oven of the same chicken have different counts (4 and 6): confirm whether this is each one's capacity.

## Scenario dashboards

**C00 – Base** (end 14:44:12, 524.2 min)

![C00](dashboards/C00_base_initial_version.png)

**C02 – Beans before rice, with setup** (end 14:44:21, 524.4 min)

![C02](dashboards/C02_beans_before_rice_with_setup.png)

**C03a – No setup** (end 13:58:48, 478.8 min)

![C03a](dashboards/C03a_no_setup.png)

**C04 – No setup and beans before rice** (end 13:09:17, 429.3 min)

![C04](dashboards/C04_no_setup_beans_before_rice.png)

**C05 – Protein process −50%** (end 14:25:03, 505.1 min) is in the C05 section further down.

## Dashboards: values read

| Indicator | C00 | C03a | C04 |
|---|---|---|---|
| Throughput (see note above) | 4257.9 (C02: 4256.6) | 4661.6 | 5199.4 |
| Tray holding food (Releasing): rice | 79.6% | 83.9% | 67.6% |
| beans | 58.9% | 60.5% | 67.4% |
| protein | 54.2% | 67.3% | 63.5% |
| salad | 86.4% | 85.1% | 83.4% |
| Average stock in trays (portions): rice | 76.9 | 83.6 | 52.9 |
| beans | 53.6 | 57.9 | 64.5 |
| protein | 13.0 | 17.1 | 14.8 |
| salad | 52.0 | 51.3 | 46.8 |
| Raw chicken (average wait) | 98.9 | 56.5 | 56.5 |
| Cooked chicken | 66.5 | 38.0 | 38.0 |
| Chicken final stock | 39.3 | 137.2 | 90.7 |
| Protein tray | 10.9 | 13.2 | 10.2 |

Note: stocks and tray percentages also depend on elapsed time (averages over different periods), so they are indicative only.

## Reading the results

- **Bottleneck in the base (C00): chicken oven.** It was the busiest equipment (420 min out of 524) and raw chicken waited 98.9 before it.
- **Removing setup (C03a):** the makespan drops 45.4 min. The raw-chicken wait drops 43%. Cooked chicken now waits longer in the final stock (137 vs 39), which indicates that the limit moved to after the oven, near consumption or transport.
- **Beans before rice (C04):** another 49.5 min drop over C03a, and the Triagem (shared) is where this happens. The rice stock in the tray falls (83.6 → 52.9) and the beans stock rises (57.9 → 64.5), showing beans arriving earlier. Since beans have the longest cycle (90 min), starting with them shortens the end of production.
- **The makespan (429 min) is larger than the busy time of any equipment (max. 240 min)**, so the machines are not the only limit. The end also depends on the arrival pace of students and on consumption.
- **Protein** is the product with the lowest tray stock (13 to 17 portions vs 47 to 84 for the others) in every scenario.

## Caveats

- One replication per scenario (one day). No confidence interval. To decide, run 30 replications.
- The 06:00 start is inferred from the fit of busy times. If the group knows the model's start time, confirm it.
- Average protein times are probably in minutes.
- No setup is an upper bound. C03b (setup × 0.5) shows the gain of a realistic improvement.

## C02 – Beans before rice, with setup

Simulation ends at **14:44:21** (524.4 min), 9 seconds after the base. All equipment has the same busy minutes as the base, except the rice pot (+39.4 min). Average tray stock: rice 52.4 · beans 67.1 · protein **8.6** · salad 49.4. Tray holding food: rice 67.8% · beans 68.1% · protein **44.9%** · salad 86.4%. Raw chicken 98.9 · cooked 66.5 · final stock 19.4 · protein tray 7.3.

**Reading:** swapping the order with setup does not help, because the chicken oven stays busy 420 of 524 min and defines the end. Protein gets even scarcer in the tray (8.6 portions, 44.9% of the time with food).

## C05 – Process time of both protein steps −50%

Chicken pot and chicken oven with half the process time, **keeping the setups**. End at **14:25:03** (505.1 min).

![C05](dashboards/C05_protein_process_minus50.png)

| Equipment | C00 (busy min) | C05 | Change |
|---|---|---|---|
| Chicken oven | 420.0 (240 process + 180 setup) | **300.0** (120 + 180) | −120 |
| Chicken pot | 280.0 (160 + 120) | **200.0** (80 + 120) | −80 |
| Rice pot · Beans pot · Triagem · salad | 210.0 · 240.0 · 111.6 · 40.0 | 210.0 · 240.0 · 111.6 · 40.0 | 0 |

Indicators: tray holding food rice 78.8% · beans 57.4% · protein 65.0% · salad 85.9%. Average tray stock: rice 78.1 · beans 54.1 · protein **16.8** · salad 53.0. Raw chicken **70.7** (base 98.9) · cooked 47.5 · chicken final stock **120.6** (base 39.3) · protein tray 13.6.

**Reading**

- **Halving the process yields little:** −19.1 min (−3.7%). Removing setups (C03a) yielded −45.4 min (−8.7%). For chicken, setup weighs more than process: in the oven, 180 min of setup vs 120 of process after the cut.
- **The bottleneck moved to after the oven:** cooked chicken now waits 120.6 in the final stock (was 39.3), as in C03a. The protein tray improves (65% of the time with food vs 54%) but is still the least supplied (16.8 portions vs 53 to 78 for the others).
