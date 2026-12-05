# Contributing

This repository is an academic project record, but fixes and improvements are welcome.

## Ground rules

- **Language:** documentation, scripts and comments are in English. Source data (CSV column names, dish and family names) stays in Portuguese and is described in [`kitchen-production-planning/docs/DATA_DICTIONARY.md`](kitchen-production-planning/data/DATA_DICTIONARY.md).
- **Where files go:** if one project uses it, it goes in that project's folder; if both do, in `shared/`.
- **Scenario results:** add a row to the index in [`kitchen-production-planning/simulation-results/README.md`](kitchen-production-planning/simulation-results/README.md), a dashboard entry in `kitchen-production-planning/simulation-results/make_dashboards_en.py`, and a section with the same indicators. Keep the original FlexSim screenshot in `dashboards/original_pt/`.
- **Scripts:** run from `kitchen-production-planning/` with `python -I scripts/<file>.py`. After changing a script, regenerate the outputs and check that the CSVs under `data/` did not change unexpectedly. Never rerun `06_compare_extractions.py` on consolidated data.
- **Checks:** run `make check` (ruff + pytest) before sending changes; the restaurant data is not in the repository, so the data tests are skipped on a fresh clone.
- **Restricted data:** never add the consent declaration (`declaracao-anuencia-*.pdf`) or new restaurant data without reading [`DATA_NOTICE.md`](DATA_NOTICE.md).
- **Numbers:** one FlexSim replication is not evidence. State the number of replications whenever you report a scenario result.

## Reporting problems

Open an issue (or message the authors) with the file, what you expected and what you found. For discrepancies in the data, include the date, service (lunch/dinner) and dish.
