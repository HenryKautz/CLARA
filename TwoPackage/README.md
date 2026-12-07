# TwoPackage

One truck, two packages, at least one of them delivered.  How the problems
were made and solved is in the [top-level README](../README.md) and
[scripts/README.md](../scripts/README.md).

## Problems

`gridNxN-K.pddl`, N = 3..7, K = 1..4 (the seed): an N×N grid with no airports,
one truck and two packages placed at random, two possible destinations per
package (never its own start; the packages may share one), and the goal that
**at least one** package reaches one of its destinations (`ppgen.sh --require
some`): `(or (at pkg1 a) (at pkg1 b) (at pkg2 c) (at pkg2 d))`.  Drives cost 1,
each load and unload 1 (domain `clara-logistics.pddl`).  No preferences.

The **hypotheses** are the four literals, named `at-pkgI-<place>` by
`recognize.sh`; chance is 1/4.

## Layout

```
gridNxN-K.pddl              problems; clara-logistics.pddl, their domain
gridNxN-K-tt.answer         the problem's own plan (its goal, any one hypothesis) by
                            tt-open-wbo-inc, cheapest over horizons H0..H0+4
gridNxN-K-eval.answer       EvalMaxSAT's, where it proved the optimum at all five
goals/
  <goal>.pddl               the problem with one hypothesis as its hard goal
  <goal>-tt.answer          tt-open-wbo-inc's plan at the goal's shortest horizon
  <goal>-eval.answer        EvalMaxSAT's, when it proved its optimum within 30 minutes
  <goal>.answer             the plan the evidence was cut from (EvalMaxSAT's, else tt's)
evidence/
  <problem>-none.txt        no observations: (and)
  <goal>-obs25.txt          the first 25% of the plan's actions (rounded up), pinned;
  <goal>-obs50.txt          likewise -obs50 and -obs75 with 50% and 75%
  <goal>-obs75.txt
  <goal>-obs100.txt         all of the plan's actions, pinned
recognition/<problem>.pddl  the goal as one disjunction of the hypotheses; its header
                            lists them, their shortest horizons, and the
                            RECOGNITION HORIZON (the largest), which every run uses
scnf/<problem>.scnf         the evidence-free recognition theory (compile-d4.py)
circuits/<problem>.dnnf     its d4 circuit, where d4 succeeded; one over 100 MB is
                            committed as .part-* pieces: cat <problem>.dnnf.part-* > <problem>.dnnf
results/                    plans.jsonl, originals.jsonl, runs.jsonl, compile-d4.jsonl:
                            a record per run
tables.md                   scripts/summarize.py's tables
*.log                       the stages' logs
```

`<goal>` is the problem name followed by the hypothesis's object and place,
e.g. `grid4x4-1-pkg1-p2-3`.  The true hypothesis of `<goal>-obs*.txt` is that
goal's.

## Results

Full tables: [tables.md](tables.md).  Every limit below is wall-clock time
for the whole run.  Planning and d4 ran under the stop rule: when a run of
some kind failed by timeout or memory at a size, that kind of run was stopped
there for that size and every larger one.  Accuracy scores a run 1/k when the
true hypothesis ties with k − 1 others for the highest posterior.

**Planning** (30 minutes per solver run).  Every goal at every size was
planned by tt-open-wbo-inc, and EvalMaxSAT proved every plan optimal; tt's
plans were all already optimal, so the evidence comes from EvalMaxSAT's
plans throughout.  Mean horizon grows from 6.4 (3×3) to 14.2 (7×7).

**Original problems** (`scripts/plan-originals.py`, no evidence).
Each `gridNxN-K.pddl` was also planned as it is, its goal the disjunction (any
one package delivered).  tt-open-wbo-inc found the shortest feasible horizon
H0 with kissat (`--maxslices 200`); then tt-open-wbo-inc, and EvalMaxSAT at
`--numslices H0`, minimised cost at each of H0..H0+4 (`--longer 4`) and kept
the cheapest plan.  30 minutes per solver call, 24 hours per run; an
EvalMaxSAT plan counts only when it proved the optimum at all five horizons.
Both solvers planned all 20 problems and EvalMaxSAT proved every optimum;
mean H0 grows from 5.0 (3×3) to 11.2 (7×7), where a run takes about 8
minutes (tt) and 7 (EvalMaxSAT).  The kept plan's horizon was H0 every time:
no longer horizon was cheaper.  tt's plans were all optimal.  Checked against
the goal plans (any goal plan also solves the original): H0 equals the
smallest shortest horizon among each problem's goals, and every optimum
equals the cheapest goal plan within H0..H0+4 — all 20 problems pass.  Plans:
`gridNxN-K-tt.answer`, `gridNxN-K-eval.answer`; records:
`results/originals.jsonl`.

**Recognition** (none, 25%, 50%, 75% and 100% evidence).  Recognition was
first run under the stop rule at 30 minutes per run; every run that did not
finish, other than `error` and `nomix`, was then run again with no stop rule
at 1 hour per run.  The tables' captions give both limits.

- **max-term** solved every run at every size (mean 10 s at 3×3, 560–690 s
  at 7×7).  Its accuracy (chance 0.25) and mean posterior of the true goal
  rise with the evidence: 0.41–0.50 and 0.39–0.47 with 25% of the plan,
  0.48–0.61 and 0.47–0.56 with 50%, 0.75–0.84 and 0.71–0.81 with 75%, and
  1.0 and at least 0.976 with the whole plan.
- **SharpSAT-TD** solved all of 3×3, then whole problems or none of them:
  three of four problems at 4×4 (51 of 68 runs), two at 5×5, none at 6×6
  and one at 7×7 (17 runs).  The rest timed out at 1 hour, except two runs
  (5×5 and 6×6) that ended on an internal assertion of SharpSAT-TD's
  (status `error`).  With the whole plan it put the true goal first every
  time it finished.
- **MC-SAT** often failed to mix (status `nomix`: the chain froze, so the
  estimate is unusable): 33 of 68 runs at 3×3 and 45 of 68 at 4×4.  At 5×5
  it solved 16 of 68 (18 `nomix`, 34 timed out), and from 6×6 on every run
  timed out.  Where both it and SharpSAT-TD finished, its posterior of the
  true goal differed from the exact one by more than 0.1 on 19 of 50
  evidence files (11 of them a posterior of exactly 0 or 1), and every
  evidence-free posterior (6) differed by more than 0.1.

**d4** (2 hours per compilation).  Every theory at every size compiled; 7×7
takes 1730 s on average and up to 24 GB.  sharpSAT confirmed the circuit's
model count for 11 of the 20 circuits, all 3×3–6×6; on the other nine the
check ran out of its 30 minutes, so those circuits — including all of 7×7 —
are unverified (d4 is known to miscompile larger theories).  No count check
disagreed.
