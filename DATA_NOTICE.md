# Data notice: restricted academic use

The restaurant data and documents used in this study were requested from the responsible Unicamp
sectors for two academic assignments (kitchen production planning and serving-line layout). The
course instructor issued a signed declaration of consent for that purpose. The declaration is
**not** published here.

The terms it sets, in short:

- The data and documents are of **restricted use** and may be used **only for the academic
  purposes** of the assignments.
- They may **not be disclosed, shared with third parties or used outside the scope of the work**
  without prior authorization from Unicamp.
- The declaration expresses the instructor's consent only. It does not replace the authorization
  of the Unicamp sectors that provide the data.
- The arrival records used contain no names, student IDs or other personal identifiers.

## What is not in this repository

To respect those terms, this repository was published **without** the following. They are
excluded through `.gitignore` and were removed from the Git history.

| Material | Path (local copy only) |
|---|---|
| Production, waste and meal-count sheets (PDF) and the station notes document | `shared/ru-data/` (except `station_measurements.csv`) |
| Floor plans and photos of the restaurant | `shared/photos-and-plans/` |
| Transcribed and derived data tables | `kitchen-production-planning/data/` |
| Assignment instructions (instructor's material) | `*/docs/assignment/` |
| FlexSim example model (FlexSim's material) | `shared/reference/` |
| The signed consent declaration | `declaracao-anuencia-*.pdf` |

## What is published

| Material | License |
|---|---|
| Code, tests, documentation, figures, report and workbooks written by the authors | MIT, see [`LICENSE`](LICENSE) |
| The group's own stopwatch measurements (`shared/ru-data/station_measurements.csv`) | MIT |

The figures and the report show **aggregated results** (rates, totals, model outputs). If Unicamp
objects to any of them, tell the authors and they will be removed.

## Using the pipeline

The scripts expect the unpublished data folders in place. Without them, `make check` still runs
(the data tests are skipped), but `make pipeline` stops with an explanatory message. To work with
the data, request it from the responsible Unicamp sectors under their terms.
