Files for UVA DARPA CLARA: plan-recognition benchmarks, made and solved with
[FiFO](https://github.com/HenryKautz/FiFO).

## Contents

Each benchmark directory has its own README, describing its problems, how they
were made, and its results.

| Directory | What it holds | README |
|---|---|---|
| `SimpleGrid/` | One truck on an N×N grid (3×3–10×10) heading for one of N−1 destinations. | [SimpleGrid/README.md](SimpleGrid/README.md) |
| `TwoPackage/` | One truck, two packages with two destinations each, 3×3–7×7; four hypotheses (at least one package delivered). | [TwoPackage/README.md](TwoPackage/README.md) |
| `TwoPackageOneway/` | TwoPackage with 25% of the roads one-way. | [TwoPackageOneway/README.md](TwoPackageOneway/README.md) |
| `ThreePackage/` | One truck, three packages with two destinations each, all to be delivered, 5×5–7×7; eight hypotheses (destination combinations). | [ThreePackage/README.md](ThreePackage/README.md) |
| `FourPackage/` | Two trucks, four packages with three destinations each, 6×6–15×15; twelve hypotheses (at least one package delivered). | [FourPackage/README.md](FourPackage/README.md) |
| `scripts/` | The pipeline that makes and solves all five (below). | [scripts/README.md](scripts/README.md) |
| `reassemble.sh`, `unassemble.sh` | Files over GitHub's 100 MB limit (large d4 circuits) are committed as 90 MB `F.part-*` pieces, and `F` itself is git-ignored. After cloning or pulling, run `./reassemble.sh` to rebuild every `F` from its pieces. Before committing a new large file, run `./unassemble.sh` to split it and add it to `.gitignore`. Both are safe to run again: they report files that are already done. | |
| `AAAI-2010-Benchmarks/` | Ramírez & Geffner's BlockWords and IntrusionDetection, original and as recognition instances, with exact posteriors. | [AAAI-2010-Benchmarks/README.md](AAAI-2010-Benchmarks/README.md) |

## The datasets at a glance

All five grid families are made by FiFO's `ppgen.sh` with `--style grid
--airports 0 --airplanes 0 --handle-cost 1 --preferences none --domain
clara-logistics`, four problems per size (`--seed 1`…`4`), and solved by the
pipeline below: planning with tt-open-wbo-inc and EvalMaxSAT, recognition
with max-term, SharpSAT-TD and MC-SAT given none, 25%, 50%, 75% or 100% of a
plan's actions (30 minutes per run under the stop rule, then every run that
did not finish again at 1 hour with no stop rule), d4 compilation (2 hours).

The domain is FiFO's `clara-logistics`: `drive` costs `(drive-cost)`, `load`
and `unload` cost `(handle-cost)` = 1 each, and there is no `transfer` action
(a package changes vehicles by an unload and a load).  Goals carry no weights
or preferences: the goal is only the hard `(or …)` of the hypotheses (in
ThreePackage, `(and (or …) …)`).

| Family | Sizes | Other `ppgen.sh` settings | Hypotheses |
|---|---|---|---|
| SimpleGrid | 3×3–10×10 (32 problems) | `--trucks 1 --packages 0 --destinations N−1 --require all --mindist N+1` (3 at 3×3) `--drive-cost 1` | N−1 truck destinations |
| TwoPackage | 3×3–7×7 (20) | `--trucks 1 --packages 2 --destinations 2 --require some --drive-cost 1` | 4 literals |
| TwoPackageOneway | 3×3–7×7 (20) | TwoPackage's, plus `--oneway 25` | 4 literals |
| ThreePackage | 5×5–7×7 (12) | `--trucks 1 --packages 3 --destinations 2 --require all --drive-cost 2` | 8 destination combinations |
| FourPackage | 6×6–15×15 (40) | `--trucks 2 --packages 4 --destinations 3 --require some --drive-cost 2` | 12 literals |

No family removes roads (`--knockout`).  `--oneway 25` makes a quarter of the
two-way roads one-way while keeping every place reachable.  Each problem's
header lists every setting it was made with.

**Where planning and d4 stopped** — the smallest size at which a run failed
by timeout or memory, after which that solver was stopped (— means it
finished every size it was given; tt and EvalMaxSAT plan each hypothesis as
a goal, 30 minutes per solver call):

| Family | tt-open-wbo-inc | EvalMaxSAT | d4 |
|---|---|---|---|
| SimpleGrid | — | — | 10×10 (1 of 4 compiled) |
| TwoPackage | — | — | — |
| TwoPackageOneway | — | — | 7×7 (3 of 4 compiled) |
| ThreePackage | 6×6 | 6×6 | 6×6 |
| FourPackage | 9×9 | 7×7 | 6×6 (none compiled) |

**Where recognition was solved** — every run on every size that was planned
(SimpleGrid 3×3–10×10, TwoPackage and TwoPackageOneway 3×3–7×7, ThreePackage
5×5 and one 6×6 problem, FourPackage 6×6–8×8 and two 9×9 problems), 1 hour
per run, no stop rule.  Each cell gives the largest size up to which the
method solved every run, then the runs it solved at the sizes above that
(— : no size fully solved, so the share is of all its runs):

| Family | max-term | SharpSAT-TD | MC-SAT |
|---|---|---|---|
| SimpleGrid | 10×10 (all) | 6×6; above: 99/496 (20%) | 4×4; above: 139/648 (21%) |
| TwoPackage | 7×7 (all) | 3×3; above: 102/272 (38%) | —; 74/340 (22%) |
| TwoPackageOneway | 7×7 (all) | 3×3; above: 136/272 (50%) | —; 92/340 (27%) |
| ThreePackage | —; 92/165 (56%) | —; 66/165 (40%) | —; 0/165 |
| FourPackage | —; 244/686 (36%) | —; 0/686 | —; 0/686 |

SharpSAT-TD solves all of a problem's runs or none of them (one exception, a
single timeout on SimpleGrid grid7x7-4), so its shares are whole problems;
max-term mostly does too.  MC-SAT's unsolved runs include
many where it failed to mix (a frozen chain, status `nomix`), not only
timeouts; the family READMEs give its counts.

**Original problems** (`scripts/plan-originals.py`, one Slurm job per family
via `scripts/run-originals.sh`, no evidence).  Each top-level
`gridNxN-K.pddl` is also planned as it is, its goal the disjunction of the
hypotheses.  tt-open-wbo-inc finds the shortest feasible horizon H0 with
kissat (`--maxslices 200`); then tt-open-wbo-inc, and EvalMaxSAT at
`--numslices H0`, minimise cost at each of H0..H0+4 (`--longer 4`, since H0
is set by the quickest hypothesis, which need not be the cheapest), keeping
the cheapest plan.  30 minutes per solver call, 24 hours per run, the same
stop rule; an EvalMaxSAT plan counts only when it proved the optimum at all
five horizons.  Plans are `<F>/gridNxN-K-tt.answer` and `-eval.answer`,
records `<F>/results/originals.jsonl`.

| Family | tt-open-wbo-inc plans | EvalMaxSAT proved | Stopped at |
|---|---|---|---|
| SimpleGrid | 32/32 | 32/32 | — |
| TwoPackage | 20/20 | 20/20 | — |
| TwoPackageOneway | 20/20 | 20/20 | — |
| ThreePackage | 8/12 (5×5, 6×6) | 4/12 (5×5) | tt 7×7, EvalMaxSAT 6×6 |
| FourPackage | 40/40 | 38/40 (all through 13×13, 3 at 14×14, 3 at 15×15) | EvalMaxSAT 14×14 |

In all 234 plans (120 tt-open-wbo-inc, 114 EvalMaxSAT) the kept horizon is
H0: no longer horizon gave a cheaper plan.  tt-open-wbo-inc's plans are
optimal wherever EvalMaxSAT proved one.  Every plan was checked against the
goal plans (any goal plan also solves the original): H0 equals the smallest
shortest horizon among the problem's goals (no larger, where only some goals
were planned), and every proved optimum is no more than — in fact equal to —
the cheapest goal plan within H0..H0+4.  No check failed; FourPackage from
grid10x10-2 on, and ThreePackage grid6x6-4, have no goal plans to check
against.  FourPackage's originals are far easier than its goals (the quickest
delivery decides H0: 11 at 15×15).

## Problem sizes: the WCNF translations

There are **124 source problem instances**: the top-level `gridNxN-K.pddl`
of the five grid families, PDDL without evidence (32 SimpleGrid, 20
TwoPackage, 20 TwoPackageOneway, 12 ThreePackage, 40 FourPackage).  120 of
them have a plan; ThreePackage's four 7×7 do not.  Each planned one is
translated by FiFO and instantiated at its plan's horizon, with no solving.
These translations, and those of the goal variants, are in
`<F>/intermediates/` (`scripts/make-intermediates.py`; see
[File types](#file-types)).

Over the WCNF translations of the 120 planned source instances, counting
clauses as hard plus soft:

- **smallest:** 126 variables and 622 clauses (550 hard, 72 soft), SimpleGrid
  `grid3x3-3` at horizon 4.
- **largest:** 195,760 variables and 832,683 clauses (764,043 hard, 68,640
  soft), FourPackage `grid15x15-3` at horizon 14.

| Family | Source instances (planned) | Variables | Clauses |
|---|---|---|---|
| SimpleGrid | 32 (32) | 126 – 9,384 | 622 – 38,073 |
| TwoPackage | 20 (20) | 422 – 13,519 | 1,974 – 57,606 |
| TwoPackageOneway | 20 (20) | 501 – 14,055 | 2,450 – 64,750 |
| ThreePackage | 12 (8) | 7,123 – 16,962 | 31,858 – 74,022 |
| FourPackage | 40 (40) | 8,416 – 195,760 | 39,297 – 832,683 |

The 912 single-goal variants (`goals/<goal>.pddl`, 577 of them planned) range
from 126 variables and 622 clauses to 95,836 variables and 429,363 clauses
(FourPackage `grid9x9-1-pkg1-p5-9` at horizon 20).

## The pipeline

`scripts/make-problems.py` makes the problems with the `ppgen.sh` settings
above (`--check` compares a remake with the committed files, byte for byte).
Then, one Slurm job per family (`scripts/run-family.sh`):

1. **`plan-goals.py`** — each hypothesis as a hard goal (`goals/<goal>.pddl`),
   planned at its **shortest horizon** twice: by `tt-open-wbo-inc-Glucose4_1`
   (anytime) and by `EvalMaxSAT_bin` (exact) at the same horizon.  The evidence
   is cut from EvalMaxSAT's plan when it proved its optimum within 30 minutes,
   else from tt-open-wbo-inc's (`goals/<goal>.answer`; both plans are kept as
   `-tt.answer` / `-eval.answer`).  Then `recognition/<problem>.pddl`: the goal
   as one disjunction of the hypotheses, at the **recognition horizon**, the
   largest of their shortest horizons.
2. **Evidence**, pinned to time steps: none (`evidence/<problem>-none.txt`),
   the first 25%, 50% and 75% of the plan's actions, rounded up
   (`-obs25.txt`, `-obs50.txt`, `-obs75.txt`), and all of them
   (`-obs100.txt`).  Counted in actions, not time steps.
   `scripts/write-evidence.py` writes every fraction from the chosen plans
   and checks that existing files come out byte-identical.
3. **`run-recognize.py`** — the posterior of the hypotheses only, by
   `recognize.sh` with `max-term` (EvalMaxSAT), `sharpsat-td` and `mc-sat`,
   30 minutes per run under the stop rule.  Then every run that did not
   finish (other than `error`, and MC-SAT's `nomix`) was run again with
   `--limit 3600 --no-stop-rule` (`scripts/run-rerun.sh`, one Slurm job per
   family), so every recognition run had 1 hour and none was skipped.
4. **`compile-d4.py`** — each problem's evidence-free recognition theory
   compiled by d4, 2 hours per problem; each circuit's count checked against
   SharpSAT-TD.

**Stop rule**, for every solver and method separately, in planning, d4 and
recognition's 30-minute pass: when a run fails by timeout or by running out
of memory at some grid size, its other runs at that size are killed and
nothing is run at that size or larger.

d4 differs from the stop rule in one way: it finishes the size where a
compilation first fails, then tries nothing larger.  Circuits from SimpleGrid
8×8, TwoPackage 7×7 and some smaller ones are **unverified**: SharpSAT-TD's
count check did not finish in 30 minutes.  No check that finished disagreed.

`python3 scripts/summarize.py --family F` writes the tables in each family's
`tables.md`, ending with summary tables for 25%, 50% and 75% evidence.
Where planning and d4 stopped, and how far recognition got, are tabulated in
[The datasets at a glance](#the-datasets-at-a-glance); details are in each
family's README.

## File types

The grid benchmarks share one layout (each family's README lists it):

- **`*.pddl` — problems and domains.**  PDDL, made with FiFO's `ppgen.sh`.  Each
  problem opens with comment lines recording every `ppgen.sh` setting, so it can
  be regenerated exactly.  Its goal is the disjunction of the recognition
  hypotheses (ThreePackage: a conjunction of disjunctions, whose combinations
  are the hypotheses).
- **`goals/<goal>.pddl` — single-goal variants**: the problem with one
  hypothesis as its hard goal.
- **`*.answer` — plans**, as written by `planner.sh`: `SAT`, the cost as
  `(*OBJECTIVE* n)`, then the trajectory — `(HOLDS fluent t)` for what is true
  at time step `t`, and `(OCCURS action t)` for the action taken at step `t`.
- **`evidence/*.txt` — observations pinned to time steps**: one `(and ...)` of
  `(occurs action t)` literals (`<problem>-none.txt`: the empty `(and)`).  Use
  with `recognize.sh --evidence-kind fifo` or `planner.sh --evidence-file`.
  Each is a single form, which is what `recognize.sh` needs to negate it.
- **`recognition/<problem>.pddl` — the recognition problem**, with its
  recognition horizon in the header.
- **`scnf/`, `circuits/` — the evidence-free recognition theory** (FiFO's
  symbolic CNF) at that horizon, and its d4 circuit where d4 succeeded.  A pinned
  observation is a set of unit literals over the theory's atoms, so one theory
  and one circuit serve every evidence file of a problem.
- **`intermediates/`, `goals/intermediates/` — the files between a problem's
  PDDL and its plan** (translation and instantiation only, no solver run):
  - `P.wff`: FiFO's translation.
  - `P-H<h>.scnf.gz`: the translation instantiated at the plan's horizon `h`.
  - `P-H<h>.wcnf.gz` and `.map.gz`: the weighted CNF a MaxSAT solver
    minimizes, and its variable-to-atom map.

  These three are committed gzipped (0.7 GB; 6.0 GB raw); `gunzip -k` restores
  them.  Each family's `intermediates/README.md` gives the commands and checks.
- **`results/*.jsonl` — one JSON record per run**, appended as runs finish; a
  rerun supersedes the earlier record.  `scripts/summarize.py` turns them into
  `tables.md`.
