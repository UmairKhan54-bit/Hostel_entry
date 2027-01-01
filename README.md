# GateFlow — Hostel Gate Management & Entry Logic Checker

**Live presentation demo:** https://umairkhan54-bit.github.io/Hostel_entry/
**Repository:** https://github.com/UmairKhan54-bit/Hostel_entry

GateFlow is an academic decision-support prototype for hostel entry operations. It combines a browser-based gate dashboard with a Python propositional-logic checker.

## Important: current deployment mode

The GitHub Pages application currently runs in **local presentation/demo mode**:
- No login screen is required.
- Sample residents, visitors and gate events are loaded on first use.
- Changes are saved in the current browser's local storage and restored on reload on the same device/browser.
- Data is not shared with another phone, browser or gate station. Clearing browser/site data can erase it.
- Use **Settings & backup → Export data backup (JSON)** to keep a copy.
- **Reset demo data** clears the saved local demo records and reloads the sample data.

Do not enter real student personal information into this public demo. It is not currently connected to Firebase, and it is not a production access-control system.

## Application modules

- **Dashboard:** resident counts, people marked inside, pending visitor approvals and recent gate events.
- **Gate desk:** assess a resident or visitor using identity, registration, approval, time, curfew and safety checks; record entry, denial or a warden review override.
- **Biometric terminal:** demonstrates a fingerprint-style student lookup and presence workflow. It is a simulator; no physical fingerprint reader is connected.
- **Visitors:** register guests, link a host resident, and approve or reject visits.
- **Residents:** add/edit residents and change active/banned status.
- **Entry register:** review events and export the event log as CSV.
- **Entry rules:** inspect the 11 propositional rules.
- **Settings & backup:** configure demonstration policy timings and export a JSON backup.

## Decision outcomes

- ALLOW — all applicable admission conditions are satisfied.
- DENY — a definite blocking rule is triggered.
- NEEDS REVIEW — information is incomplete or a human review rule applies.

The precedence is **DENY → NEEDS REVIEW → ALLOW**. Unknown facts are not silently treated as permission.

## Propositional logic rules

The Python implementation uses three-valued logic (True, False, Unknown) and 11 rule elements:
- R1: banned person → DENY
- R2: identity not verified → DENY
- R3: neither resident nor visitor → DENY
- R4: conflicting resident and visitor flags → NEEDS REVIEW
- R5: visitor without host approval → DENY
- R6: visitor outside visiting hours → DENY
- R7: crowded entrance for visitor → DENY
- R8: resident after curfew → NEEDS REVIEW
- R9: safety check failed → NEEDS REVIEW
- R10: verified, unbanned resident within curfew and safe → ALLOW
- R11: verified visitor with host approval, within visiting hours, not crowded and safe → ALLOW

## Dataset

The preparation script uses the UCI Occupancy Detection dataset (dataset 357): https://archive.ics.uci.edu/dataset/357/occupancy+detection

The dataset's office-room occupancy and CO₂ measurements are used only to demonstrate a derived CROWDED proposition (Occupancy = 1 and CO₂ > 1000 ppm). This is an academic proxy, not a measurement of a hostel entrance. The project does not train a machine-learning model.

Prepare the dataset locally:
```bash
python prepare_dataset.py
```

## Run the Python project

Requires Python 3.10+; the core checker uses the Python standard library.

```bash
python -m unittest discover -s tests -v
python hostel_checker.py --tests
python hostel_checker.py --consistency
python hostel_checker.py --rules
python hostel_checker.py --interactive
```

The exhaustive Boolean checker enumerates all 512 assignments for nine variables and checks partial-input soundness across the 3-valued state space.

## Repository structure

- index.html — responsive browser demo and gate workflow.
- hostel_checker.py — propositional rules, decision engine, test scenarios and consistency checks.
- prepare_dataset.py — UCI dataset download and preparation.
- tests/test_hostel_checker.py — automated unit tests.
- docs/PROJECT_REPORT.md — academic project report.
- firestore.rules — reference security rules for a possible future authenticated Firebase implementation; these rules are **not active in the current GitHub Pages demo**.
- .github/workflows/pages.yml — automated Python checks and GitHub Pages deployment.

## Deployment checks

Every push to main runs the Python unit tests and exhaustive logic checks before deploying the static site to GitHub Pages. A successful workflow confirms those automated checks and deployment job completed; it does not replace manual browser/device testing.

## Limitations and responsible use

This is a classroom demonstration and decision-support prototype. It does not scan or authenticate identity documents, query government identity systems, detect actual crowding, connect to fingerprint hardware, operate an electronic lock, or provide multi-device data synchronization. The biometric screen is a simulation only.

A real deployment would require an approved policy, authenticated staff accounts, a secure shared backend, server-side authorization and audit controls, tested multi-device synchronization, backups, privacy and retention rules, physical hardware integration and a security review. Never store raw fingerprint images or unnecessary identity-document data in this prototype.