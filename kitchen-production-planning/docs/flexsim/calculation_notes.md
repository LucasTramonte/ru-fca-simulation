# FlexSim model calculation notes, start to finish

Weekday lunch. All the numbers below come from the CSVs in `data/tables/` (not published), except the **assumptions**, marked as such.

## 1. Demand

- Average meals at lunch, weekdays (61 days): **623.2** (standard deviation 159.8).
- **Service window: 180 min (11:00 to 14:00). Assumption provided by the team** (`02_demanda_takt.py`), not yet confirmed by the RU.
- Arrival rate: 623.2 ÷ 3.0 h = **207.7 meals/h**.
- Customer takt: 10800 s ÷ 623.2 = **17.33 s per meal**.

Note: the window comes first and the rate follows from it. The rate does not prove the window.

## 2. How much to produce (order kg)

Regression of production against meals (R² = 0.84, 50 days): kg = 62.45 + 0.46 × meals.

Order kg = 62.45 + 0.46 × 623 = **349.1 kg**.

## 3. Split by product

Average g produced per meal, by family (lunch): total 654.0 g. Since 654.0 g × 623 = 408 kg, this total is the old Table 3 (~407 kg). The regression gives 349 kg. **We use the regression and only the proportion between families.**

| Product | g per meal | Share | Order kg | 10 kg trays |
|---|---|---|---|---|
| Rice | 191.8 | 29.3% | 102.4 | 10.2 |
| Beans | 129.1 | 19.7% | 68.9 | 6.9 |
| Chicken (meat mix) | 173.6 | 26.5% | 92.7 | 9.3 |
| **Sum of the 3 products** | 494.5 | 75.6% | 264.0 | 26.4 |

Side dish, salad and vegetarian mix are **outside** v1 (24.5% of the mass).

Assumption: the whole "meat mix" is treated as chicken.

## 4. Lots

Lots = product kg ÷ kg per lot, rounded up. The kg per lot are **provisional assumptions** (RU data is missing).

| Product | kg | kg per lot (assumption) | Lots |
|---|---|---|---|
| Rice | 102.4 | 80 | **2** |
| Beans | 68.9 | 80 | **1** |
| Chicken (meat mix) | 92.7 | 40 | **3** |

Total: **6 lots**.

## 5. Block A times

- Cycles reported by the RU: rice 40 min, beans 90 min, chicken 40 + 40 = 80 min in the oven. tri range = value ±15% (assumption): rice tri(34, 40, 46), beans tri(77, 90, 104), chicken tri(68, 80, 92).
- Setup (assumption): pot tri(5, 10, 15), oven tri(3, 5, 8). One per lot.
- Transport by the Operator (assumption): about 5 min per lot.

## 6. Expected makespan in T0 (central values, 2 operators)

- Rice: 2 lots in parallel (Panelao_A and B): 10 + 40 + 5 = 55 min.
- Beans: 1 lot: 10 + 90 + 5 = 105 min.
- Chicken: 3 lots in 2 ovens. One oven runs 2 lots in sequence: 2 × (5 + 80) + 5 = **175 min**.
- **Makespan ≈ 175 min, and the bottleneck is the chicken** (because of the 40 kg per lot assumption). If the oven accepts 50 kg or more per lot, the chicken drops to 2 lots and the bottleneck goes back to the beans (105 min).

## 7. Block B: Servimento time

Process Time = window ÷ number of lots of the product. Takt per tray = window ÷ trays.

| Product | Trays | Takt per tray | Lots | Servimento Process Time |
|---|---|---|---|---|
| Rice | 10.2 | 17.6 min | 2 | **90 min per lot** |
| Beans | 6.9 | 26.1 min | 1 | **180 min per lot** |
| Chicken (meat mix) | 9.3 | 19.4 min | 3 | **60 min per lot** |

## 8. Corrections to the numbers used before

| Item | Before | Now | Reason |
|---|---|---|---|
| Rice | 12 trays, 2 lots | 10.2 trays, 2 lots | 12 only matches the 407 kg of Table 3 (29.3% = 119 kg); I could not find the original calculation, and the rest of the guide uses 349 kg |
| Beans | 7 trays, 1 lot | 6.9 trays, 1 lot | same |
| Chicken | 75 kg (120 g × 623), 2 lots | 93 kg, 3 lots | now uses the real share of the meat mix |
| T0 makespan | ≈ 105 min (beans) | ≈ 175 min (chicken) | 3 chicken lots in 2 ovens |
| Servimento | 90 / 180 / 90 min | 90 / 180 / 60 min | 180 ÷ number of lots |
| 180 min window | "inferred from the rate" | team assumption (11:00 to 14:00) | the rate is computed from the window |
