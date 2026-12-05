# Data dictionary

Folder `kitchen-production-planning/data` (not published, see `DATA_NOTICE.md`) holds the derived data of the kitchen production planning study of the university restaurant (RU), Sep-Nov 2026.
Raw sources (PDFs) are restricted and not published; the group's own measurement sheet is `shared/ru-data/station_measurements.csv`.

**Language note.** File and folder names are in English. Column identifiers and categorical values (dish names, family names, machine names, day abbreviations, status codes) are **intentionally kept in Portuguese** because they come from the source data and are used as keys by the scripts and other files. A glossary is at the end.

General conventions

- Meal (`refeicao`): `almoco` = lunch, `jantar` = dinner. `ceia` (late supper) is always 0; `cafe` = breakfast.
- Dates are ISO `YYYY-MM-DD`. `dia_sem` is the weekday number, 0 = Monday ... 6 = Sunday; text weekdays are `seg, ter, qua, qui, sex, sáb, dom` (Mon ... Sun).
- Masses are in kg, rates in percent (0-100) unless the column says otherwise, times in seconds.
- "Valid row" (`valido`) = complete service day + produced and leftover both present + leftover <= produced.
- Scripts are in `kitchen-production-planning/scripts` (`01_extract_meals.py` ... `10_leftover_statistics.py`); the producing script is given for each file.

---

## data/base

### daily_meals.csv (script 01; transcribed from `shared/ru-data/total_meals_last_3_months.pdf`)
Daily meals served, 91 rows (2026-09-01 to 2026-11-30).

| Column | Meaning |
|---|---|
| data | Date |
| almoco | Lunches served (count) |
| jantar | Dinners served (count) |
| ceia | Late-supper meals served (always 0) |
| cafe | Breakfasts served (count) |
| total_dia | Total meals of the day (= almoco + jantar + ceia + cafe) |

### lunch.csv / dinner.csv (script 07; consolidated extraction of the production PDFs)
One row per prepared dish per service (lunch 441 rows, dinner 365 rows). Source: `shared/ru-data/lunch_production_and_waste.pdf` and `dinner_production_and_waste.pdf`.

| Column | Meaning |
|---|---|
| data | Date of the service |
| refeicao | `almoco` or `jantar` |
| preparacao | Dish name as written in the source (Portuguese) |
| qtd_produzida_kg | Quantity produced (kg); may be empty if not reported |
| sobra_limpa_kg | "Clean" leftover (kg): food left over and still unserved/usable, as reported in the source |
| confianca | Confidence of the transcription (`alta` = high; other values come from the arbitration of divergent readings) |
| nota | Free-text notes: transcription remarks, `arbitragem: ...` (arbitration), `sobra>produzido na fonte` (leftover > produced in the source), `dia incompleto na fonte` (day incomplete in the source) |

### production_with_families.csv (script 03)
`lunch.csv` + `dinner.csv` stacked (806 rows) with classification and quality flags. Columns of lunch/dinner plus:

| Column | Meaning |
|---|---|
| familia | Product family assigned by keyword rules: `arroz branco`, `arroz integral`, `feijão`, `salada`, `guarnição`, `mistura carne`, `mistura vegetariana` |
| produto | Product group: `Base` (rice, beans), `Salada/Guarnição` (salad, side dish), `Mistura` (main dishes) |
| completo | True if the service day is complete (>= 6 dishes, has rice and beans, no missing production value) |
| sobra_maior_que_prod | True if leftover > produced (inconsistent row) |
| valido | True if the row is valid for leftover-% statistics (see conventions) |

---

## data/audit

### production_day_quality.csv (script 03)
One row per service (112 rows): completeness check.

| Column | Meaning |
|---|---|
| data, refeicao | Date and meal |
| n_pratos | Number of dishes listed |
| tem_arroz | A rice dish is present |
| tem_feijao | A beans dish is present |
| faltantes | Number of dishes with missing produced quantity |
| completo | Complete day (n_pratos >= 6, rice, beans, no missing values) |

### planning_quality.json (script 03)
Summary counters. `dias_completos` = complete days: `sum` (complete) and `count` (total) per meal; `linhas_sobra_maior_prod` = number of rows with leftover > produced.

### row_quality_funnel.csv (script 08)
Row-quality funnel per meal (2 rows).

| Column | Meaning |
|---|---|
| refeicao | Meal |
| linhas | Total rows |
| em_dias_incompletos | Rows in incomplete days |
| sem_valor | Rows in complete days with a missing produced/leftover value |
| sobra_maior_que_produzido | Rows in complete days with leftover > produced |
| validas | Valid rows |
| validas_pct | Valid rows as % of total |

### dinner_days_without_service.csv
Dates with no dinner service (10 rows; produced during the extraction audit, not by scripts 01-10).

| Column | Meaning |
|---|---|
| data | Date |
| motivo | Reason (Portuguese text, e.g. `Domingo sem expediente` = Sunday, no service; `Feriado sem expediente` = holiday, no service) |

### extraction_comparison.csv (script 06)
Row-by-row comparison between the old transcription and the independent re-extraction (934 rows). Written by `06_compare_extractions.py` (not re-run after the reorganization because it needs the old and new transcriptions as inputs).

| Column | Meaning |
|---|---|
| refeicao, data | Meal and date |
| prato | Dish name |
| prod_antigo, sobra_antiga | Produced / leftover kg in the old transcription |
| prod_novo, sobra_nova | Produced / leftover kg in the new re-extraction |
| status | `igual` (equal), `valor_diferente` (different value), `so_no_antigo` (only in old), `so_no_novo` (only in new) |
| nota | Note carried from the new extraction |

### value_discrepancies.csv
The 43 rows where old and new readings differed in value (produced during the extraction audit, not by scripts 01-10).

| Column | Meaning |
|---|---|
| ref | Meal (`almoco`/`jantar`) |
| data | Date |
| pos | Position of the dish within that day's list (1-based) |
| prato_antigo, prod_ant, sobra_ant | Dish name, produced kg and leftover kg in the old reading |
| prato_novo, prod_novo, sobra_novo | Same in the new reading |

### independent_reextraction/
Independent second reading of the production PDFs at native resolution (inputs of script 07).

- `lunch_set.csv`, `lunch_out.csv`, `dinner_set.csv`, `dinner_out.csv`: dish rows for September (`_set`, "setembro") and October (`_out`, "outubro"). Columns: `data` (date), `preparacao` (dish), `qtd_produzida_kg` (produced kg), `sobra_limpa_kg` (leftover kg), `nota` (note, e.g. `sobra>prod conferida` = leftover > produced, double-checked in the source).
- `resolved_lunch.csv`, `resolved_dinner.csv`: decision for the rows where the readings differed. Columns: `ref` (meal), `data`, `pos` (position in the day's list), `prato` (dish), `prod_final` / `sobra_final` (final produced / leftover kg), `confianca` (confidence), `obs` (arbitration remark).

### v1_initial_transcription/
`lunch.csv`, `dinner.csv`: first transcription (dish names and values). Columns: `data`, `refeicao`, `preparacao`, `qtd_produzida_kg`, `sobra_limpa_kg` (as in data/base).

---

## data/tables/demand

### kpis_demand_takt_weekdays.csv (script 02)
Demand and takt time, Monday-Friday, excluding holidays and zero-demand days (2 rows).

| Column | Meaning |
|---|---|
| refeicao | Meal |
| dias | Number of days |
| media, desvio | Mean and standard deviation of meals per day |
| cv_pct | Coefficient of variation (%) |
| maximo, minimo | Maximum / minimum meals per day |
| janela_min | Service window (minutes): lunch 180, dinner 105 (team assumption) |
| lambda_media_h, lambda_pico_h | Mean / peak arrival rate (meals per hour) = meals / window in hours |
| takt_media_s, takt_pico_s | Takt time (s per meal) = window in seconds / mean (or peak) meals |

### kpis_demand_by_weekday.csv (script 02)
Demand by meal and weekday (Mon-Sat). First two (unnamed) columns are meal and weekday.

| Column | Meaning |
|---|---|
| (1st, unnamed) | Meal |
| (2nd, unnamed) | Weekday (`seg` ... `sáb`) |
| count | Number of days |
| mean, std, max | Mean, standard deviation, maximum of meals per day |
| cv_pct | Coefficient of variation (%) |

### planning_demand_profile_by_weekday.csv (script 03)
Same as above for the production planning analysis, with `min` added and the CV column named `cv_%`. Columns: meal, weekday (unnamed), `count`, `mean`, `std`, `min`, `max`, `cv_%`.

### planning_weekly_demand.csv (script 03)
Weekly mean of daily demand, Mon-Fri. Columns: `semana` (Monday date of the week), `almoco`, `jantar` (mean meals per day).

### planning_daily_forecasts.csv (script 03)
Daily one-step forecasts per meal (open days only).

| Column | Meaning |
|---|---|
| data | Date |
| real | Actual meals served |
| naive_sem_ant | Naive forecast: same weekday of the previous week |
| media_3_sem | Mean of the same weekday over the previous (up to) 3 weeks |
| suav_exp_dia_sem | Exponential smoothing per weekday (alpha = 0.4) |
| refeicao | Meal |
| dia_sem | Weekday number (0 = Monday) |
| feriado | True if the date is a holiday |

### planning_forecast_accuracy.csv (script 03)
Forecast error by meal and method (Mon-Fri, no holidays, from 2026-09-22). Columns: `refeicao`, `metodo` (method; names as in planning_daily_forecasts), `n` (days evaluated), `MAPE_pct` (mean absolute percentage error), `vies` (bias = mean forecast minus actual, meals), `MAE` (mean absolute error), `RMSE` (root mean squared error).

### planning_distribution_fits.csv (script 03)
Candidate distributions fitted by maximum likelihood for FlexSim inputs.

| Column | Meaning |
|---|---|
| variavel | Variable fitted (Portuguese label, e.g. `demanda almoço seg-sex` = lunch demand Mon-Fri; `CT ...` = cycle time of a station; `lote ... (kg)` = batch size) |
| dist | Distribution (`norm`, `lognorm`, `gamma`, `weibull_min`) |
| params | Fitted parameters (scipy order: shape(s), loc, scale) |
| AIC | Akaike information criterion (lower is better) |
| KS_p | Kolmogorov-Smirnov goodness-of-fit p-value |
| n | Sample size |
| melhor | True for the best fit (lowest AIC) of that variable |

## data/tables/production

### planning_production_vs_demand.csv (script 03)
Production vs. demand per complete service.

| Column | Meaning |
|---|---|
| data, refeicao | Date, meal |
| kg | Total produced (kg) |
| sobra | Total leftover (kg) |
| n | Meals served |
| dia_sem, feriado | Weekday number, holiday flag |
| g_por_ref | Grams produced per meal served |
| consumo_kg | Consumed kg = produced - leftover |
| g_consumido_por_ref | Grams consumed per meal served |

### planning_production_regression.csv (script 03)
Linear regression kg = intercept + slope * meals, per meal (holidays excluded), plus per-meal indicators.

| Column | Meaning |
|---|---|
| refeicao | Meal |
| n_dias | Days used |
| kg_fixo_intercepto | Intercept (fixed kg per service) |
| kg_por_refeicao_inclinacao | Slope (kg per additional meal) |
| R2 | Coefficient of determination |
| g_prod_mediana, g_prod_p10, g_prod_p90 | Median / 10th / 90th percentile of g produced per meal |
| g_consumido_mediana | Median g consumed per meal |
| cv_consumido_pct, cv_produzido_pct | Coefficient of variation (%) of g consumed / produced per meal |

### planning_lots_by_family.csv (script 03)
Batch (lot) size statistics by meal and family (complete days). Columns: `refeicao`, `familia`, `count`, `mean`, `std`, `median`, `min`, `max` (of produced kg per dish row).

### planning_g_per_meal_family.csv (script 03)
Grams produced per meal served, by meal and family. Columns: `refeicao`, `familia`, `mean`, `std`, `median`.

### planning_family_mix.csv (script 03)
Product mix on valid rows. Columns: `refeicao`, `familia`, `kg` (produced), `sobra` (leftover kg), `pratos` (number of dish rows), `sobra_%` (leftover as % of produced).

## data/tables/leftover

### kpis_leftover_summary.csv (script 08)
Leftover KPIs per meal on valid rows.

| Column | Meaning |
|---|---|
| refeicao | Meal |
| linhas_validas | Valid rows |
| produzido_kg, sobra_kg | Total produced / leftover (kg) |
| pct_mediano_por_linha, pct_p90_por_linha, pct_max_por_linha | Median / 90th percentile / maximum of leftover % per row |
| sobra_pct_ponderada | Weighted leftover % (total leftover / total produced) |

### kpis_leftover_by_family.csv (script 08)
Same KPIs by meal and family. Columns: `refeicao`, `familia`, `linhas` (rows), `produzido_kg`, `sobra_kg`, `pct_mediano` (median % per row), `pct_p90`, `sobra_pct_ponderada`.

### leftover_daily_valid_rows.csv (script 08)
Daily totals using valid rows only. Columns: `data`, `refeicao`, `produzido_kg`, `sobra_kg`, `sobra_pct` (leftover % of the service), `dia_sem`.

### leftover_categories_ci.csv (script 10)
Weighted leftover rate by dish category with 95% bootstrap CI (resampling services).

| Column | Meaning |
|---|---|
| grupo | Grouping: `família` (family), `tipo de carne` (meat type), `tipo de guarnição` (side-dish type) |
| categoria | Category within the grouping (e.g. `bovina` beef, `frango` chicken, `suína` pork, `peixe` fish, `massa` pasta, `legumes e verduras` vegetables) |
| linhas | Valid rows |
| servicos | Distinct services (date + meal) |
| pratos_distintos | Distinct dishes |
| produzido_kg, sobra_kg | Total produced / leftover (kg) |
| sobra_pct | Weighted leftover % |
| ic95_inf, ic95_sup | Lower / upper bound of the 95% CI |
| mediana_linha_pct | Median leftover % per row |

### leftover_regression_meat.csv / leftover_regression_side.csv (script 10)
OLS of leftover % per row (percentage points) on dish category plus controls, with 95% bootstrap CI. Meat regression: reference `bovina`; side regression: reference `legumes e verduras`. The first (unnamed) column is the regressor.

| Column | Meaning |
|---|---|
| (unnamed) | Regressor: `const` (intercept), category dummies, `jantar` (dinner vs. lunch), `log_kg` (log of produced kg), `usuarios_mil` (users that day, thousands) |
| coef_pp | Coefficient, percentage points of leftover |
| ic95_inf, ic95_sup | 95% CI bounds |

### leftover_combinations_n.csv (script 10)
Number of services for each meat type (rows, column `carne`) x side-dish type (other columns) combination, for services with a single meat dish.

### leftover_combinations_pct_side.csv (script 10)
Mean leftover % of the side dish for the same meat x side-dish combinations. Same layout as above (`carne` + one column per side-dish type).

## data/tables/kitchen

Machine names (kept in Portuguese): `Caldeirão a vapor` = steam kettle, `Panela de pressão` = pressure cooker, `Fogão e chapa` = stove and griddle, `Forno` = oven, `Fritadeira` = fryer, `Bancada fria` = cold counter. Equipment is assigned to each dish by name keywords (a verifiable assumption).

### products_family_profile.csv (script 09)
Profile of each family (complete days).

| Column | Meaning |
|---|---|
| familia | Family |
| kg | Total produced (kg) |
| linhas | Dish rows |
| pratos_distintos | Distinct dishes |
| lote_medio_kg | Mean batch size (kg) |
| lote_cv | Coefficient of variation of batch size (ratio) |
| pct_massa | Share of total produced mass (%) |
| itens_por_servico | Dishes of this family per service |
| sobra_pct | Weighted leftover % (valid rows) |

### products_family_x_equipment_kg.csv (script 09)
Kilograms of each family processed in each machine. Columns: `familia` + one column per machine (kg).

### products_load_per_machine.csv (script 09)
Mean kg per service on each machine. Columns: `equip` (machine), `almoco`, `jantar` (mean kg per service), `pct_massa_total` (share of total mass, %), `dias_com_uso_pct` (% of services using the machine).

### products_machine_load_per_service_rows.csv (script 09)
Load per machine for every real service (5 machines after merging fryer into stove/griddle). Columns: `data`, `refeicao`, `maquina`, `kg`, `pratos` (dishes), `lotes` (batches), `carga_min` (workload, minutes), `util_pct` (utilization = workload / 240 min production window, %). Batch capacity, cycle times, setup times and the 240 min window are assumptions.

### products_machine_load_service.csv (script 09)
Summary of the above by meal and machine. Columns: `refeicao`, `maquina`, `kg_medio`, `pratos_medio`, `lotes_medio`, `carga_min_media` (means), `util_media_pct`, `util_p90_pct`, `util_max_pct` (mean / P90 / max utilization %), `servicos_acima_100_pct` (% of services above 100% utilization).

### products_min_capacity_kgh.csv (script 09)
Implied minimum capacity (kg/h) each machine needed to deliver the services (independent of cycle and batch size). Columns: `refeicao` (`almoco`, `jantar`, `ambos` = both), `maquina`, `servicos` (number of services), `kg_medio`, `kg_p95`, `kg_max` (kg per service), `kgh_min_p95_janela180/240/300` (P95 kg divided by a 180/240/300 min production window), `kgh_min_max_janela240` (maximum kg / 4 h).

## data/tables/buffet

Source: `shared/ru-data/station_measurements.csv` (measurements taken at the serving line, Nov-Dec 2026), script 05. Station 1 = first serving station (base items, 12 customers in parallel); Station 2 = protein + side-dish station (2 resources in series).

### station_time_measurements.csv
Service-time statistics. Columns: `serie` (series label; `planilha Medições` = measurements sheet, `Dados.docx` = earlier notes document `station_time_notes.docx`), `n`, `media_s` (mean, s), `desvio_s` (std, s), `cv` (coefficient of variation, ratio), `min_s`, `max_s`.

### station_capacity_measurements.csv
Capacity of each station scenario. Columns: `cenario` (scenario; `atual` = current, `duplicada` = duplicated), `tempo_s` (service time used, s), `cap_h` (capacity, users per hour).

### arrivals_utilization_measurements.csv
Arrivals per 30-min slot and implied utilization.

| Column | Meaning |
|---|---|
| faixa | Arrival slot start (e.g. `12h00` = 12:00-12:30) |
| media, qua_0212, qui_2611, sex_2711 | Users arriving in the 30-min slot: mean, Wednesday 02/12, Thursday 26/11, Friday 27/11 |
| media_h, qua_0212_h, qui_2611_h, sex_2711_h | Same as users per hour (x 2) |
| rho_E1_*, rho_E2_*, rho_E2dup_* | Utilization (arrival rate / capacity) of Station 1, Station 2 and duplicated Station 2, for `media` (mean) and `qui_2611` (Thursday 26/11) |

### estimated_queue_station2.csv
Approximate M/G/c (Allen-Cunneen) queue at Station 2. Columns: `situacao` (situation, Portuguese label), `lambda_h` (arrival rate, users/h), `linhas` (number of lines c), `rho` (utilization), `Wq_s` (mean wait in queue, s), `Lq` (mean queue length, users).

---

## Glossary of Portuguese terms in the data

| Portuguese | English |
|---|---|
| almoco / almoço | lunch |
| jantar | dinner |
| cafe / café | breakfast (coffee) |
| ceia | late supper |
| refeicao / refeição | meal |
| arroz branco / arroz integral | white rice / brown rice |
| feijão | beans |
| mistura | main dish (protein dish served with rice and beans) |
| mistura carne | main dish, meat |
| mistura vegetariana | main dish, vegetarian |
| guarnição | side dish |
| salada | salad |
| preparacao / preparação, prato | dish / preparation |
| sobra | leftover |
| sobra limpa | clean leftover (food left over, not plate waste) |
| produzido / produção | produced / production |
| lote | batch / lot |
| servico / serviço | service (one meal period on one day) |
| carne; bovina, frango, suína, peixe | meat; beef, chicken, pork, fish |
| massa | pasta |
| legumes e verduras | vegetables |
| cremosa (purê, creme, polenta) | creamy (puree, cream, polenta) |
| grãos, cuscuz, virado | grains, couscous, virado (bean and flour mash) |
| batata e fritura | potato and fried items |
| familia / família | family (product family) |
| completo | complete |
| valido / válido; validas | valid |
| feriado | holiday |
| dia_sem | weekday |
| seg, ter, qua, qui, sex, sáb, dom | Mon, Tue, Wed, Thu, Fri, Sat, Sun |
| semana | week |
| janela | window |
| faixa | time slot |
| estação | station |
| fila | queue |
| cenario / cenário | scenario |
| atual / duplicada | current / duplicated |
| media / média, desvio, mediana | mean, standard deviation, median |
| maximo / máximo, minimo / mínimo | maximum, minimum |
| vies / viés | bias |
| melhor | best |
| variavel / variável | variable |
| motivo | reason |
| prato_antigo / prato_novo, prod_antigo / prod_novo | old dish / new dish, old produced / new produced |
| igual, valor_diferente, so_no_antigo, so_no_novo | equal, different value, only in old, only in new |
| confianca / confiança; alta | confidence; high |
| nota, obs | note, remark |
| arbitragem | arbitration (resolving a disagreement between two readings) |
| usuarios_mil | users (thousands) |
| pct_massa | share of mass (%) |
| Caldeirão a vapor, Panela de pressão, Fogão e chapa, Forno, Fritadeira, Bancada fria | steam kettle, pressure cooker, stove and griddle, oven, fryer, cold counter |
