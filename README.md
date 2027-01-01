# Hostel Entry Logic Checker

A propositional-logic based hostel gate decision system. It returns **ALLOW**, **DENY**, or **NEEDS REVIEW**, handles unknown facts safely, verifies its rule base exhaustively, and demonstrates a sensor proposition derived from the UCI Occupancy Detection dataset.

## Live project
After GitHub Pages deployment: https://umairkhan54-bit.github.io/Hostel_entry/

## Project contents
- `index.html` — responsive interactive class-demonstration website (no server required).
- `hostel_checker.py` — Python implementation of Kleene three-valued logic, 11 rules, 12 tests, truth table and consistency checks.
- `prepare_dataset.py` — downloads and cleans the official UCI dataset and derives `CROWDED`.
- `tests/test_hostel_checker.py` — automated unit tests.
- `docs/PROJECT_REPORT.md` — report, assumptions, formulas, dataset preparation and demonstration guide.
- `.github/workflows/pages.yml` — tests Python and publishes the static website to GitHub Pages.

## Run locally
Python 3.10+ is recommended. No third-party packages are required for the rule checker.

```bash
python -m unittest discover -s tests -v
python hostel_checker.py --all
python hostel_checker.py --interactive
python prepare_dataset.py
```

Dataset preparation uses the Python standard library and downloads the official UCI archive. Internet access is required only for this step.

## Dataset
UCI Machine Learning Repository, [Occupancy Detection (ID 357)](https://archive.ics.uci.edu/dataset/357/occupancy+detection), by Luis Candanedo (2016), CC BY 4.0. The project uses it as a rule input source, **not** to train a machine-learning model. The proposition is `CROWDED = (Occupancy == 1) AND (CO2 > 1000 ppm)`.

## Safety note
This is an academic demonstration, not a production access-control or life-safety system. A real deployment needs locally approved policy, calibrated sensors, privacy safeguards, human oversight and security testing.
