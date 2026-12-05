# FlexSim guide v2: rice, beans and chicken

> **Status:** this is a design guide for a lot-based model (one item per cooking lot). The group's final FlexSim model (see `../../../kitchen-production-planning/simulation-results/`) uses one item per student portion and a different layout with four lines (rice, beans, chicken, salad). Use this guide for the modelling logic and the scenario design, not as a description of the final model.

RU-FCA kitchen production planning · version of 2026-12-04

Step-by-step instructions for everything done inside FlexSim. Field names may differ slightly in your version. If one does not appear, look for its equivalent.

## 1. The idea in four sentences

1. The kitchen receives the production order (OS) at the start of the shift and produces everything in **lots**.
2. **Lot = one cooking cycle**: the full pot goes into the equipment, pays a setup, cooks and leaves. It is the item that circulates in the model (not the tray).
3. Three products, three output queues, one Sink. An **Operator** carries each finished lot to the Sink.
4. We measure the **makespan** (minutes until the last lot reaches the Sink), the waits in the queues and the utilization of equipment and operators.

This is not continuous flow: each replication is one shift, starts empty and inherits nothing from the previous shift.

## 2. Building the model, step by step

![layout](img/10_layout_v2.png)

**Step 1. Time unit.** Model Units: time in **minutes**. Save as `RU_producao_v2.fsm`.

**Step 2. Objects.** Create and rename them as in Figure 1: 3 Sources, 3 input Queues, 6 Processors (`Panelao_A`, `Panelao_B`, `Panelao_C`, `Panelao_D`, `Forno_1`, `Forno_2`), 3 output Queues (`Q_saida_x`), 1 Operator (later 2) and `Sink_Pronto`.

**Step 3. Connections** (key A: source, then destination).

- `S_x` → `Q_x` → the line's two Processors → `Q_saida_x` → `Sink_Pronto`.
- On the input queue with two outputs, Send To Port = *First Available*.
- The Operator is **not** connected with key A.

**Step 4. Sources.** Arrival Style = *Arrival Schedule*, one row: Time = 0, Quantity = number of lots (base: rice 2, beans 1, chicken 2), Item Type = 1, 2 and 3.

**Step 5. Processors.** Enter the values from Figure 2.

![parameters](img/11_parameters_v2.png)

**Step 6. Operator.** On each `Q_saida_x`, Flow tab, under Output, tick **Use Transport** and choose the Operator (or the automatic Dispatcher). On the Operator, set Capacity = 1, a high Travel Speed (for example, 100 m/s), and Load Time and Unload Time as in Figure 2. Creating 2 Operator objects gives 2 operators.

**Step 7. Run Time** = 240 min.

### Test before moving on

Run T0 once and check:

- 5 lots enter and 5 arrive at `Sink_Pronto`.
- Each Processor goes through setup and then processing.
- The makespan is close to 105 min (beans: setup 10 + cycle 90 + transport 5). This is a calculation with central values, not a result.

![gantt](img/12_gantt_t0.png)

## 2b. Checklist: what to set on each component, in flow order

| # | Component | Field | Value |
|---|---|---|---|
| 1 | `S_Arroz`, `S_Feijao`, `S_Frango` | Arrival Style → Arrival Schedule | Time = 0 · Quantity = 2, 1, 2 · Item Type = 1, 2, 3 |
| 2 | `Q_Arroz`, `Q_Feijao`, `Q_Frango` | Maximum Content · Send To Port | default (large) · First Available |
| 3 | `Panelao_A`, `Panelao_B` | Max Content · Setup Time · Process Time | 1 · tri(5, 10, 15) · tri(34, 40, 46) |
| 4 | `Panelao_C`, `Panelao_D` | Max Content · Setup Time · Process Time | 1 · tri(5, 10, 15) · tri(77, 90, 104) |
| 5 | `Forno_1`, `Forno_2` | Max Content · Setup Time · Process Time | 1 · tri(3, 5, 8) · tri(68, 80, 92) |
| 6 | `Q_saida_Arroz`, `_Feijao`, `_Frango` | Maximum Content · Output → Use Transport | default (large) · ticked, with the Operator |
| 7 | `Operator` (1 to 3 objects) | Capacity · Travel Speed · Load Time · Unload Time | 1 · 100 m/s · tri(1.5, 2.5, 4) · tri(1.5, 2.5, 4) |
| 8 | `Sink_Pronto` | nothing to enter | only receives; the makespan comes from its maximum Staytime |

The takt does **not** appear in this list because no Block A component uses it. It only comes in at Block B (section 6), in `Servimento_x`.

## 3. What each number means

**Triangular distribution tri(a, b, c)** = (minimum, most likely, maximum). Each lot draws a time between the minimum and the maximum, with higher probability near the middle value. For the times reported by the RU I used ±15% around the value (rice 40 min = tri(34, 40, 46)). The ±15% is a group assumption.

**Setup:** charged **once per lot**, before each cycle. A pot that runs 2 lots pays 2 setups and 2 cycles.

**Chicken:** the oven takes 40 min cooking and 40 min roasting, modelled as a single 80 min cycle, tri(68, 80, 92).

**Operator:** the transport time comes from Load Time + Unload Time (about 5 min per lot in total). Group assumption: nobody measured this at the RU.

**Quantity assumptions (to confirm with the RU):**

| Product | Order kg (average lunch) | kg per lot | Lots |
|---|---|---|---|
| Rice | 120 (12 trays of 10 kg) | 80 (pot, provisional) | 2 |
| Beans | 70 (7 trays of 10 kg) | 80 (pot, provisional) | 1 |
| Chicken | 75 (about 120 g per meal × 623) | 40 (provisional) | 2 |

The kg per lot are provisional. The real data needed is how much rice and beans the 300 L pot accepts and how much chicken fits per oven. Once it arrives, only the number of lots changes (Figures 4 and 5).

## 4. Scenarios

Run each one with 30 replications in the Experimenter and change one factor at a time.

![scenarios](img/15_scenarios_v2.png)

**T1, setup.** Multiply the Processors' Setup Time by 0.5 and by 1.5. If there is no Setup Time field, add the setup to the Process Time.

**T2, operators.** Create 1, 2 and 3 Operator objects. The wait for an operator shows up as Staytime in the `Q_saida` queues: close to 5 min means there was no wait; much higher means operators were short.

**T3, capacity.** Change the Sources' Quantity using Figure 4. The cycle does not change (beans take 90 min whatever the quantity); what changes is the number of lots and setups per machine.

![lots by capacity](img/13_lots_capacity_v2.png)

**T4, more equipment.** Add `Panelao_E` or `Forno_3` and run it together with the small capacity, which is when the extra equipment makes a difference. Also watch the output queues, because more machines finish lots at the same time.

**T5, more powerful equipment.** Process Time × 0.7, one machine at a time. The makespan drops until another machine becomes the slowest; that is the new bottleneck.

**T6, demand.** Change the Sources' Quantity using Figure 5.

![lots by demand](img/14_lots_demand_v2.png)

## 5. What to measure and where to read it

| Measure | Where to read it | Meaning |
|---|---|---|
| **Makespan** | **Maximum** Staytime of `Sink_Pronto` (all lots are born at t = 0). For the P95, export the 30 replications and use PERCENTILE in Excel | Minutes until the last lot is delivered |
| **Wait for operator** | Staytime (mean and maximum) and maximum Content of each `Q_saida_x` | How long a finished lot waits to be carried |
| **Equipment utilization** | Processor states (setup, processing, idle) ÷ makespan | Who is busy and who has spare time |
| **Operator utilization** | Operator statistics | Close to 100% = handling is the limit |

An improvement only counts if the 95% confidence interval of the makespan does not touch the T0 one and the drop is at least 5 min.

In the Experimenter, add the maximum Staytime of `Sink_Pronto` and the mean wait of each `Q_saida` as performance measures. If the variable selector cannot reach the field you want to change, create a Global Variable and point the field to it.

**Suggested dashboards:** histogram of the Sink Staytime; stacked bars of each Processor's states (they show the bottleneck); bars of Operator utilization; bars of `Q_saida` Staytime; time series of `Q_saida` Content; Experimenter bars with the confidence interval per scenario.

**Limitation to cite in the report:** the Processor becomes free as soon as the lot goes to the `Q_saida`, before the operator carries it. With 1 lot per machine (T0) this changes nothing. When a pot runs 2 lots (T3), the makespan comes out slightly optimistic. To be conservative, set Maximum Content = 1 on the `Q_saida` queues.

## 6. Takt time: where it comes in

The takt is the pace at which someone **consumes** the product (17.34 s per meal at lunch). `Sink_Pronto` only receives lots, so in Block A **there is no takt to configure**. What is compared is the makespan against the time the service starts, which is still pending data.

![takt](img/09_takt.png)

Since each meal takes one of each product, the customer takt is the same for rice, beans and chicken. The pace per tray differs because each product uses a different number of trays: product takt = window ÷ trays of the product:

| Product | Trays in the order | Takt per tray (180 min window) |
|---|---|---|
| Rice | 12 | 15.0 min |
| Beans | 7 | 25.7 min |
| Chicken | 7.5 (75 kg, assumption) | 24.0 min |

The chicken takt depends on the 75 kg, which is an assumption. If the RU reports another value, redo the calculation (180 ÷ trays).

## 6b. Block B step by step (optional): each product leaves at its own takt

**The problem:** three queues go to one Sink, but each product must leave at the pace of its own takt. A Sink holds nothing, so the pace needs one Processor per product, `Servimento_x`. Each one consumes one lot every "takt per lot" of its product.

![block B](img/16_block_b.png)

**Rule for the Servimento time:** Process Time = **window ÷ number of lots of the product**. This equals takt per tray × trays per lot, only easier to compute. With a 180 min window and the base order:

| Product | Lots | Servimento Process Time | Check |
|---|---|---|---|
| Rice | 2 | 180 ÷ 2 = **90 min per lot** | 6 trays per lot × 15.0 min = 90 |
| Beans | 1 | 180 ÷ 1 = **180 min per lot** | 7 trays × 25.7 min = 180 |
| Chicken | 2 | 180 ÷ 2 = **90 min per lot** | 3.75 trays per lot × 24.0 min = 90 |

If the number of lots changes (T3, T6), recalculate: 180 ÷ new number of lots.

**Steps, in order:**

1. **Copy the model** (`RU_producao_v2_blocoB.fsm`). Do not touch Block A.
2. **Create 3 Queues** `Q_Expedicao_Arroz`, `Q_Expedicao_Feijao`, `Q_Expedicao_Frango` (default Maximum Content). They hold the finished food waiting for service.
3. **Create 3 Processors** `Servimento_Arroz`, `Servimento_Feijao`, `Servimento_Frango`. Maximum Content = 1, Setup Time = 0, Process Time as in the table (fixed value, not triangular).
4. **Replace the Sink:** delete `Sink_Pronto` and create `Sink_Expedicao`.
5. **Redo the connections** (key A), per product: `Q_saida_x` → `Q_Expedicao_x` → `Servimento_x` → `Sink_Expedicao`. Delete the old link `Q_saida_x` → `Sink_Pronto`.
6. **Operator:** on each `Q_saida_x`, Use Transport stays ticked; the destination is now `Q_Expedicao_x`. Same Operator, Capacity = 1, as in Block A.
7. **Time Table (opens only for service):** create a Time Table with one row: On from **240 to 420 min**. Assign it to the 3 `Servimento_x` (the Processor's Time Table). Outside that window they do not work, and the food waits in `Q_Expedicao_x`.
8. **Run Time = 420 min.** The 240 min is only an example of the service start time (pending data from the group).

**Test (B0):** in T0 all lots reach the `Q_Expedicao_x` before 240 min, and each `Servimento_x` consumes one lot every 90, 180 and 90 min. Expected: each product finishes being consumed at 420 min, leftover = 0 lots and shortage = 0. If it differs, review the times table.

**How to read leftover and shortage:**

| Measure | Where to read it |
|---|---|
| **Leftover** | Content of each `Q_Expedicao_x` at the end of the replication (lots that were not consumed) |
| **Shortage** | Time in *Idle* state of each `Servimento_x` **inside** the 240 to 420 min window, with `Q_Expedicao_x` empty. It means the customer waited for the product |
| **Hot wait** | Staytime of each `Q_Expedicao_x`: how long the finished food waited before being served |

**Block B scenarios (one at a time):**

- **B1, higher demand:** `Servimento_x` Process Time × 0.8 (customers consume 25% faster). Expected: shortage appears at the end.
- **B2, lower demand:** Process Time × 1.2. Expected: leftover appears.
- **B3, late kitchen:** use T3 with small capacity, which pushes the makespan past 240 min. Expected: `Servimento_x` sits idle waiting for a lot, that is, shortage due to delay.

Leftover and shortage depend on how much was produced relative to demand, not on the kitchen's efficiency. Do not use these numbers to compare Block A scenarios.

## 7. Work order

1. Build the model and check T0 (steps 1 to 7 and the test).
2. Run T0, T1, T2, T3 and T5.
3. If time allows: T4, T6 and Block B.
4. For each scenario, record the makespan (mean and P95) and the wait per queue.

## 8. Limitations of the first version

The three products use different equipment and do not compete for any machine. Only the operator is shared. The bottleneck tends to be the beans (90 min). Improvements for a later version: side dish or polenta using the same pots, vegetables and chicken sharing the ovens, sequence-dependent setup, and using Block B with all three products.
