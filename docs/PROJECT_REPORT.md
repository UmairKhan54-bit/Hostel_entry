# Hostel Entry Logic Checker — Project Report

**Course area:** Propositional Logic / Discrete Structures  
**Implementation:** Python 3, standard library  
**Dataset:** UCI Occupancy Detection, dataset 357  
**Decision outputs:** ALLOW / DENY / NEEDS REVIEW

## 1. Problem and objectives
A hostel gate must decide whether a resident or visitor may enter. The decision depends on identity, registration, visitor approval, timing, banned status and safety. This project models those conditions with propositional variables and compound propositions. It demonstrates NOT, AND, OR, truth tables, exhaustive consistency checks and a Python implementation.

## 2. Logic foundations
A proposition has a truth value: True (1) or False (0). NOT reverses a value; AND is true only when all inputs are true; OR is true when at least one input is true. Implication (p \to q) is false only when p is true and q is false.

For incomplete gate information, the implementation uses strong Kleene three-valued logic: True (T), False (F), and Unknown (U). Examples: F AND U = F; T OR U = T; NOT U = U. Unknown information is never silently treated as permission.

## 3. Propositional variables

| Symbol | Meaning |
|---|---|
| R | Person is a registered resident |
| V | Person is a visitor |
| ID | Valid identity has been verified |
| BAN | Person is on the banned list |
| CUR | Resident entry is within curfew |
| HST | Resident host approved the visitor |
| VIS | Current time is within visiting hours |
| CRD | Entrance is crowded, derived from UCI sensor readings |
| HLT | Health/safety check passed |

## 4. Rule base (11 knowledge elements)

| Rule | Compound proposition | Result |
|---|---|---|
| R1 | BAN | DENY |
| R2 | ¬ID | DENY |
| R3 | ¬R ∧ ¬V | DENY |
| R4 | R ∧ V | NEEDS REVIEW |
| R5 | V ∧ ¬HST | DENY |
| R6 | V ∧ ¬VIS | DENY |
| R7 | V ∧ CRD | DENY |
| R8 | R ∧ ¬CUR | NEEDS REVIEW |
| R9 | ¬HLT | NEEDS REVIEW |
| R10 | R ∧ ¬V ∧ ID ∧ ¬BAN ∧ CUR ∧ HLT | ALLOW |
| R11 | V ∧ ¬R ∧ ID ∧ ¬BAN ∧ HST ∧ VIS ∧ ¬CRD ∧ HLT | ALLOW |

Verdict precedence: **DENY > NEEDS REVIEW > ALLOW**. If no rule conclusively applies, default to NEEDS REVIEW. Admission rules explicitly negate restrictive conditions so an ALLOW cannot conflict with a denial or review condition.

## 5. Dataset and preparation
The [UCI Occupancy Detection dataset](https://archive.ics.uci.edu/dataset/357/occupancy+detection) contains time-stamped environmental measurements including temperature, humidity, light, CO2, humidity ratio and a binary Occupancy label. It contains 20,560 instances according to the UCI dataset record. The dataset is used only to derive a sensor proposition; **no machine-learning model is trained**.

Preparation script `prepare_dataset.py`:
1. Downloads the official UCI ZIP archive.
2. Reads the training file (or first available text data file).
3. Converts sensor fields to numeric values and validates Occupancy ∈ {0,1}.
4. Drops malformed rows and duplicate observations.
5. Derives `CROWDED = (Occupancy == 1) AND (CO2 > 1000 ppm)`.
6. Writes `data/prepared_occupancy.csv` and `data/dataset_summary.txt`.

The 1000 ppm threshold is a configurable academic assumption, not a universal hostel safety standard. The dataset measures an office room, not an actual hostel entrance; this limitation must be stated during presentation.

## 6. Algorithm
1. Read each fact as True, False or Unknown.
2. Evaluate all rule predicates with three-valued NOT/AND.
3. If any DENY rule is certainly true, return DENY.
4. Otherwise, if any REVIEW rule is certainly true, return NEEDS REVIEW.
5. Otherwise, if an ALLOW rule is certainly true, return ALLOW.
6. Otherwise return NEEDS REVIEW and list missing facts.

## 7. Test scenarios
The implementation includes 12 named test cases: safe resident, approved visitor, banned resident, missing ID, visitor without host approval, visitor outside visiting hours, crowded entrance, resident after curfew, failed safety check, unknown host approval, crowded entrance with resident returning, and banned person with unknown ID.

Run `python hostel_checker.py --tests` or `python -m unittest discover -s tests -v`. The expected outputs are encoded in the tests and compared with actual outputs.

## 8. Truth table and consistency
There are nine Boolean variables, therefore (2^9 = 512) complete assignments. The program enumerates all assignments and exports `truth_table.csv`. It checks that no assignment fires an ALLOW rule together with DENY or REVIEW, and that every assignment receives exactly one final verdict. It also checks all (3^9 = 19,683) partial assignments for three-valued soundness: a certain ALLOW or DENY must remain unchanged when unknown facts are completed.

Run `python hostel_checker.py --consistency`. Use the generated CSV as a reproducible truth-table artifact. Do not claim results from an unrun environment; the live CI workflow executes the tests on every push.

## 9. Example outcomes

- **ALLOW:** R=T, V=F, ID=T, BAN=F, CUR=T, HLT=T.
- **DENY:** BAN=T, regardless of other known facts.
- **NEEDS REVIEW:** visitor approval HST=Unknown, with no certain denial.
- **Sensor example:** Occupancy=1 and CO2=1350 ppm makes CRD=True; a visitor is denied under R7. The crowd rule is visitor-specific, so it does not block a resident's return.

## 10. Live demonstration
1. Open the GitHub Pages site.
2. Use the decision simulator to select resident/visitor and set each proposition.
3. Demonstrate ALLOW, DENY and NEEDS REVIEW.
4. Open the rules section and explain R1, R5 and R11.
5. Show the truth-table summary and consistency checker.
6. Run the Python commands locally to show test logs and the CSV export.
7. Explain why the UCI dataset is a sensor input and not a trained AI model.

## 11. Limitations and future work
Rules are illustrative and must be approved by a real hostel. Curfew and visiting hours are supplied as propositions rather than inferred from a clock. The crowd threshold is not calibrated for a hostel. Production use would need secure identity integration, audit logging, access controls, privacy review, human escalation and fail-safe hardware.

## 12. References
- Candanedo, L. (2016). [Occupancy Detection dataset](https://doi.org/10.24432/C5X01N). UCI Machine Learning Repository. CC BY 4.0.
- Rosen, K. H. *Discrete Mathematics and Its Applications*, propositional logic and truth tables.
- Kleene, S. C. (1952). *Introduction to Metamathematics*.
