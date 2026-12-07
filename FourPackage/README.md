# FourPackage

Two trucks, four packages, at least one delivered.  How the problems were
made and solved is in the [top-level README](../README.md) and
[scripts/README.md](../scripts/README.md).

## Problems

`gridNxN-K.pddl`, N = 6..15, K = 1..4 (the seed): an N×N grid with no
airports and every road between adjacent cells, in both directions; two
trucks and four packages placed at random, three possible destinations per
package (never its own start), and the goal that
**at least one** package reaches one of its destinations (`ppgen.sh --require
some`): a disjunction of twelve literals `(at pkgI <place>)`.  Drives cost 2,
each load and unload 1 (domain `clara-logistics.pddl`).  No preferences: the
hard disjunction is the only goal.

The **hypotheses** are the twelve literals, named `at-pkgI-<place>` by
`recognize.sh`; chance is 1/12.  FiFO's SatPlan axioms use the linear `mutex`
encoding at every size (it has the same plans as the pairwise one).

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
circuits/<problem>.dnnf     its d4 circuit, where d4 succeeded
results/                    plans.jsonl, originals.jsonl, runs.jsonl, compile-d4.jsonl:
                            a record per run
tables.md                   scripts/summarize.py's tables
*.log                       the stages' logs
```

`<goal>` is the problem name followed by the hypothesis's package and place,
e.g. `grid6x6-1-pkg1-p1-4`.  The true hypothesis of `<goal>-obs*.txt` is that
goal's.

## Results

Full tables: [tables.md](tables.md).  Every limit below is wall-clock time.
Planning and d4 ran under the stop rule: when a run of some kind failed by
timeout or memory at a size, that kind of run was stopped there for that size
and every larger one ("killed" in the tables).  Sizes run in parallel, so runs
at larger sizes that had already finished when a stop came are kept.
Accuracy scores a run 1/k when the true hypothesis ties with k − 1 others for
the highest posterior.

**Planning** (30 minutes per solver call).  tt-open-wbo-inc planned every
goal from 6×6 to 8×8.  The 30 minutes bound each call of the solver, one per
horizon tried, so a whole tt run can take longer.  At 9×9 it timed out on
`grid9x9-3-pkg2-p4-5` (83 minutes over its horizons), after planning 46 of
the 48 goals (grid9x9-1 and grid9x9-2 complete); 3 of the 10×10 goals had
been planned, and 11×11 and up were not.  EvalMaxSAT proved all 48 6×6 plans
optimal and 47 at 7×7, then timed out on `grid7x7-1-pkg4-p7-1` (horizon 18),
so it stopped at 7×7 (3 of the 8×8 plans were proved before that).  tt's plans
were optimal in every case EvalMaxSAT proved.  The evidence comes from
EvalMaxSAT's plan where it has one and from tt's otherwise (0, 1, 45, 46 and 3
goals at 6×6 … 10×10).  Mean horizon grows from 9.5 (6×6) to 14.0 (9×9).

**Original problems** (`scripts/plan-originals.py`, no evidence).
Each `gridNxN-K.pddl` was also planned as it is, its goal the disjunction (any
one package delivered).  tt-open-wbo-inc found the shortest feasible horizon
H0 with kissat (`--maxslices 200`); then tt-open-wbo-inc, and EvalMaxSAT at
`--numslices H0`, minimised cost at each of H0..H0+4 (`--longer 4`) and kept
the cheapest plan.  30 minutes per solver call, 24 hours per run; an
EvalMaxSAT plan counts only when it proved the optimum at all five horizons.
The originals are far easier than the single goals, because the quickest
delivery decides H0: mean H0 is 5.8 at 6×6 and only 11.0 at 15×15.
tt-open-wbo-inc planned **all 40 problems, 6×6 to 15×15**.  EvalMaxSAT proved
every optimum through 13×13 and three at 14×14, then timed out on
grid14x14-3 (H0 13, 89 minutes) and stopped at 14×14; three 15×15 runs had
already finished with proved optima, and grid15x15-3 was never started — 38
proved in all.  Runs at 13×13–15×15 take 1–1.5 hours (tt) and 30–50 minutes
(EvalMaxSAT) on average.  The kept plan's horizon was H0 every time: no
longer horizon was cheaper.  tt's plans were optimal wherever EvalMaxSAT
proved one.  Checked against the goal plans (any goal plan also solves the
original), which exist only up to 10×10: H0 equals the smallest shortest
horizon among the goals for the 14 problems whose goals were all planned, and
is no larger than it for the three partly planned (grid9x9-3, -4,
grid10x10-1); each of the 17 proved optima with goal plans to compare equals
the cheapest goal plan within H0..H0+4.  The 23 problems from grid10x10-2 on
have no goal plans to check against.  No check failed.

**Recognition** (none, 25%, 50%, 75% and 100% evidence; the 14 problems
whose goals were all planned: four each at 6×6, 7×7 and 8×8, and grid9x9-1
and -2).  Recognition was first run under the stop rule at 30 minutes per
run; every run that did not finish was then run again with no stop rule at
1 hour per run.  The tables' captions give both limits.

- **max-term** solved three of the four 6×6 problems (147 of 196 runs, 24–31
  minutes each on average) and two at 7×7 (97 of 196: all of grid7x7-3 and all
  but one 25% run of grid7x7-2, 33–39 minutes on average).  Every other run, and
  every run at 8×8 and 9×9, timed out.
- **SharpSAT-TD** and **MC-SAT** solved nothing at any size: every run timed
  out, except one SharpSAT-TD run at 6×6 that ended on an internal assertion
  of SharpSAT-TD's (status `error`).

Chance is 1/12.  max-term's accuracy rises with the evidence: 0.31, 0.47,
0.78 and 1.0 at 6×6 with 25, 50, 75 and 100% of the plan (mean P(true)
0.27, 0.43, 0.74, 0.94), and 0.28, 0.42, 0.74 and 1.0 at 7×7 (0.24, 0.41,
0.71, 0.94).  With the whole plan it put the true goal first, untied, every
time it finished.

**d4** (2 hours per compilation).  None of the four 6×6 theories compiled
within 2 hours (peak memory 36–46 GB), so no larger size was tried.
