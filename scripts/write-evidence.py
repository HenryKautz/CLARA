#!/usr/bin/env python3
"""write-evidence.py --family F [--check]

Write the evidence files of every evidence fraction in common.EVIDENCE_FRACTIONS
for every goal plan.jsonl has chosen a plan for (stage "goal"), from that plan,
goals/<goal>.answer -- exactly as plan-goals.py writes them when it settles a
problem.  For adding a fraction after planning has finished: plan-goals.py
writes evidence only once, when it first settles a problem.  No solver runs.

An evidence file that already exists must come out byte-identical; if any
would change, nothing is written and the script exits 1 (the plans and the
evidence on disk disagree: find out why before going on).  --check writes
nothing and reports what would be written.
"""
import argparse, os, sys
import common as C

ap = argparse.ArgumentParser()
ap.add_argument("--family", required=True)
ap.add_argument("--check", action="store_true", help="report only; write nothing")
A = ap.parse_args()
FAM = C.Family(A.family)

goals = {}
for r in C.load_jsonl(os.path.join(FAM.results, "plans.jsonl")):
    if r["stage"] == "goal":
        goals[r["name"]] = r                     # the last record counts

new, same, differ, missing = [], 0, [], []
for g, r in sorted(goals.items()):
    hyp = next((h for h in FAM.hypotheses(r["problem"]) if h.goal == g), None)
    answer = FAM.path("goals", g + ".answer")
    if hyp is None or not os.path.exists(answer):
        missing.append(g)
        continue
    for pct in C.EVIDENCE_FRACTIONS:
        text, _ = C.evidence_text(hyp, answer, C.evidence_source(r["plan_from"]), pct)
        path = FAM.path("evidence", f"{g}-obs{pct}.txt")
        if not os.path.exists(path):
            new.append((path, text))
        elif open(path).read() == text:
            same += 1
        else:
            differ.append(path)

C.say(f"{FAM.name}: {len(goals)} goals; {same} evidence files unchanged, "
      f"{len(new)} new, {len(differ)} would change, {len(missing)} goals without a plan file")
for g in missing:
    C.say(f"  no hypothesis or goals/{g}.answer for {g}")
for p in differ:
    C.say(f"  WOULD CHANGE: {os.path.relpath(p, FAM.dir)}")
if differ or missing:
    sys.exit(1)
if not A.check:
    for path, text in new:
        with open(path, "w") as f:
            f.write(text)
    C.say(f"wrote {len(new)} files")
