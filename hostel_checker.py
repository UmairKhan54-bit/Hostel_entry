#!/usr/bin/env python3
"""Hostel Entry Logic Checker: propositional rules with three-valued logic."""
from __future__ import annotations
import argparse, csv, itertools
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

Tri = Optional[bool]
ALLOW, DENY, REVIEW = "ALLOW", "DENY", "NEEDS REVIEW"
VARS = ["R", "V", "ID", "BAN", "CUR", "HST", "VIS", "CRD", "HLT"]
DESCRIPTIONS = {
    "R": "Registered resident", "V": "Visitor", "ID": "Valid identity verified",
    "BAN": "On banned list", "CUR": "Within resident curfew",
    "HST": "Host approved visit", "VIS": "Within visiting hours",
    "CRD": "Entrance crowded (UCI Occupancy=1 and CO2>1000 ppm)",
    "HLT": "Health/safety check passed",
}

def NOT(a: Tri) -> Tri:
    return None if a is None else not a

def AND(*values: Tri) -> Tri:
    if any(v is False for v in values): return False
    return None if any(v is None for v in values) else True

def OR(*values: Tri) -> Tri:
    if any(v is True for v in values): return True
    return None if any(v is None for v in values) else False

@dataclass(frozen=True)
class Rule:
    rid: str
    verdict: str
    formula: str
    description: str
    evaluate: object

RULES = [
 Rule("R1", DENY, "BAN", "A banned person is never admitted.", lambda f: f["BAN"]),
 Rule("R2", DENY, "¬ID", "No entry without verified identity.", lambda f: NOT(f["ID"])),
 Rule("R3", DENY, "¬R ∧ ¬V", "An unregistered person who is not a visitor is refused.", lambda f: AND(NOT(f["R"]), NOT(f["V"]))),
 Rule("R4", REVIEW, "R ∧ V", "Resident and visitor flags together are a record conflict.", lambda f: AND(f["R"], f["V"])),
 Rule("R5", DENY, "V ∧ ¬HST", "A visitor without host approval is refused.", lambda f: AND(f["V"], NOT(f["HST"]))),
 Rule("R6", DENY, "V ∧ ¬VIS", "A visitor outside visiting hours is refused.", lambda f: AND(f["V"], NOT(f["VIS"]))),
 Rule("R7", DENY, "V ∧ CRD", "Visitors are refused while the entrance is crowded.", lambda f: AND(f["V"], f["CRD"])),
 Rule("R8", REVIEW, "R ∧ ¬CUR", "A resident returning after curfew needs warden review.", lambda f: AND(f["R"], NOT(f["CUR"]))),
 Rule("R9", REVIEW, "¬HLT", "A failed safety check requires staff review.", lambda f: NOT(f["HLT"])),
 Rule("R10", ALLOW, "R ∧ ¬V ∧ ID ∧ ¬BAN ∧ CUR ∧ HLT", "A verified, unbanned resident within curfew passes all checks.", lambda f: AND(f["R"], NOT(f["V"]), f["ID"], NOT(f["BAN"]), f["CUR"], f["HLT"])),
 Rule("R11", ALLOW, "V ∧ ¬R ∧ ID ∧ ¬BAN ∧ HST ∧ VIS ∧ ¬CRD ∧ HLT", "A verified visitor with host approval, during visiting hours, at a safe entrance passes.", lambda f: AND(f["V"], NOT(f["R"]), f["ID"], NOT(f["BAN"]), f["HST"], f["VIS"], NOT(f["CRD"]), f["HLT"])),
]

@dataclass
class Decision:
    verdict: str
    fired: list[str]
    unknown: list[str]
    reason: str

def decide(facts: dict[str, Tri]) -> Decision:
    values = {key: facts.get(key) for key in VARS}
    fired = {ALLOW: [], DENY: [], REVIEW: []}
    unknown = []
    for rule in RULES:
        result = rule.evaluate(values)
        if result is True: fired[rule.verdict].append(rule.rid)
        elif result is None: unknown.append(rule.rid)
    if fired[DENY]:
        verdict, reason = DENY, "Certain deny rule(s): " + ", ".join(fired[DENY])
    elif fired[REVIEW]:
        verdict, reason = REVIEW, "Human review rule(s): " + ", ".join(fired[REVIEW])
    elif fired[ALLOW]:
        verdict, reason = ALLOW, "All admission conditions satisfied: " + ", ".join(fired[ALLOW])
    else:
        missing = [key for key in VARS if values[key] is None]
        verdict, reason = REVIEW, "Missing facts: " + ", ".join(missing) if missing else "No admission rule applies."
    return Decision(verdict, fired[DENY] + fired[REVIEW] + fired[ALLOW], unknown, reason)

def crowded_from_sensors(occupancy: int, co2_ppm: float, limit: float = 1000.0) -> bool:
    """Derive CRD from UCI's binary Occupancy and CO2 sensor columns."""
    return int(occupancy) == 1 and float(co2_ppm) > limit

def resident(**overrides):
    facts = dict(R=True,V=False,ID=True,BAN=False,CUR=True,HST=None,VIS=None,CRD=False,HLT=True)
    facts.update(overrides); return facts

def visitor(**overrides):
    facts = dict(R=False,V=True,ID=True,BAN=False,CUR=None,HST=True,VIS=True,CRD=False,HLT=True)
    facts.update(overrides); return facts

TESTS = [
 ("T1 safe resident", resident(), ALLOW),
 ("T2 approved visitor", visitor(), ALLOW),
 ("T3 banned resident", resident(BAN=True), DENY),
 ("T4 resident without ID", resident(ID=False), DENY),
 ("T5 visitor without host approval", visitor(HST=False), DENY),
 ("T6 visitor outside visiting hours", visitor(VIS=False), DENY),
 ("T7 visitor at crowded entrance", visitor(CRD=crowded_from_sensors(1,1350)), DENY),
 ("T8 resident after curfew", resident(CUR=False), REVIEW),
 ("T9 failed safety check", resident(HLT=False), REVIEW),
 ("T10 unknown host approval", visitor(HST=None), REVIEW),
 ("T11 crowded sensor does not block resident", resident(CRD=crowded_from_sensors(1,1350)), ALLOW),
 ("T12 banned person with unknown ID", resident(BAN=True,ID=None), DENY),
]

def run_tests() -> bool:
    ok = True
    print("\nTEST CASES")
    for name, facts, expected in TESTS:
        actual = decide(facts).verdict
        passed = actual == expected
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'} {name}: expected={expected}; actual={actual}")
    print(f"{len(TESTS)} tests: {'ALL PASSED' if ok else 'FAILURES'}")
    return ok

def truth_table(path: str = "truth_table.csv"):
    rows = []
    for combo in itertools.product([False, True], repeat=len(VARS)):
        facts = dict(zip(VARS, combo)); decision = decide(facts)
        rows.append((combo, decision))
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle); writer.writerow(VARS + ["VERDICT","FIRED_RULES"])
        for combo, decision in rows:
            writer.writerow([int(x) for x in combo] + [decision.verdict, " ".join(decision.fired)])
    return rows

def consistency_check() -> bool:
    conflicts = overlaps = gaps = 0
    counts = {ALLOW:0,DENY:0,REVIEW:0}
    for combo in itertools.product([False,True], repeat=len(VARS)):
        facts = dict(zip(VARS,combo))
        fired = {v:[] for v in (ALLOW,DENY,REVIEW)}
        for rule in RULES:
            if rule.evaluate(facts) is True: fired[rule.verdict].append(rule.rid)
        conflicts += bool(fired[ALLOW] and (fired[DENY] or fired[REVIEW]))
        overlaps += bool(fired[DENY] and fired[REVIEW])
        gaps += not any(fired.values())
        counts[decide(facts).verdict] += 1
    soundness_violations = 0
    for combo in itertools.product([False,True,None], repeat=len(VARS)):
        facts = dict(zip(VARS,combo)); verdict = decide(facts).verdict
        if verdict == REVIEW: continue
        unknown = [k for k in VARS if facts[k] is None]
        for fill in itertools.product([False,True], repeat=len(unknown)):
            completed = dict(facts); completed.update(zip(unknown,fill))
            if decide(completed).verdict != verdict:
                soundness_violations += 1; break
    total = 2 ** len(VARS)
    ok = conflicts == 0 and soundness_violations == 0 and sum(counts.values()) == total
    print("\nEXHAUSTIVE CONSISTENCY CHECK")
    print(f"Variables: {len(VARS)}; assignments: {total}")
    print(f"ALLOW vs DENY/REVIEW conflicts: {conflicts}")
    print(f"DENY + REVIEW overlaps (DENY precedence): {overlaps}")
    print(f"No-rule gaps (default review): {gaps}")
    print(f"Verdict counts: {counts}")
    print(f"3-valued soundness violations: {soundness_violations} (checked all 3^{len(VARS)} partial inputs)")
    print(f"RESULT: {'CONSISTENT' if ok else 'CHECK FAILED'}")
    return ok

def sensor_demo(path="prepared_occupancy.csv"):
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    except FileNotFoundError:
        print("Dataset not prepared. Run: python prepare_dataset.py"); return False
    print(f"\nSENSOR DEMO ({len(rows)} prepared records)")
    for row in rows[:8]:
        crowded = row.get("CROWDED","").strip().lower() in ("1","true","yes")
        facts = visitor(CRD=crowded)
        print(f"Occupancy={row['Occupancy']} CO2={row['CO2']} ppm CRD={crowded} -> {decide(facts).verdict}")
    return True

def interactive():
    print("\nINTERACTIVE GATE DEMO (y=yes, n=no, ?=unknown)")
    facts = {}
    for key in VARS:
        while True:
            answer = input(f"{key} — {DESCRIPTIONS[key]} [y/n/?]: ").strip().lower()
            if answer in ("y","yes"): facts[key] = True; break
            if answer in ("n","no"): facts[key] = False; break
            if answer in ("?",""): facts[key] = None; break
            print("Enter y, n or ?.")
    result = decide(facts)
    print(f"\nVERDICT: {result.verdict}\n{result.reason}\nRules: {', '.join(result.fired) or 'none'}")

def show_rules():
    print("\nRULE BASE")
    for rule in RULES: print(f"{rule.rid}: {rule.formula} -> {rule.verdict} | {rule.description}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for flag in ("all","rules","tests","consistency","sensor","interactive"):
        group.add_argument("--"+flag, action="store_true")
    args = parser.parse_args()
    if args.rules: show_rules()
    elif args.tests: run_tests()
    elif args.consistency:
        truth_table(); consistency_check()
    elif args.sensor: sensor_demo()
    elif args.interactive: interactive()
    else:
        show_rules(); tests_ok=run_tests(); consistency_ok=consistency_check(); sensor_demo()
        raise SystemExit(0 if tests_ok and consistency_ok else 1)

if __name__ == "__main__": main()
