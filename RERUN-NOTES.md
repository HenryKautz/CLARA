# Recognition reruns: notes

Reruns of every unfinished recognition run, plus 50% and 75% evidence, at
1 hour per run with no stop rule (see the commit that removed
`RERUN-RECOGNITION.md` for the instructions).

## Setup (2026-11-30)

- FiFO 2714105, CLARA 676bea03; `make install` from the FiFO checkout.
- CLARA was clean and up to date with origin; no unpushed `results/*.jsonl`
  records on this machine. No CLARA job was running.
- `write-evidence.py --check`: every family `0 new, 0 would change, 0 goals
  without a plan file`.
- Dry runs matched the Mac's totals exactly, all ending `planning ended`:
  SimpleGrid 1534, TwoPackage 763, TwoPackageOneway 720, ThreePackage 493,
  FourPackage 2055.
- Submitted Slurm jobs 7035495 (SimpleGrid), 7035496 (TwoPackage), 7035497
  (TwoPackageOneway), 7035498 (ThreePackage), 7035499 (FourPackage).

## Progress

- TwoPackageOneway: job 7035497 COMPLETED 2026-12-01 21:27 after 1-05:08:45;
  720 runs (374 ok, 281 timeout, 65 nomix); dry run `0 runs to make`.
- ThreePackage: job 7035498 COMPLETED 2026-12-02 02:23 after 1-10:04:53;
  493 runs (156 ok, 337 timeout); dry run `0 runs to make`.
- TwoPackage: job 7035496 COMPLETED 2026-12-02 02:30 after 1-10:11:13;
  763 runs (344 ok, 338 timeout, 2 error, 79 nomix); dry run `0 runs to make`.
- SimpleGrid: job 7035495 COMPLETED 2026-12-03 22:06 after 3-05:47:29;
  1534 runs (661 ok, 789 timeout, 4 error, 80 nomix); dry run `0 runs to make`.
- FourPackage: about 914 runs were left on 2026-12-04 06:10 with job
  7035499 due to hit Slurm's 4-day limit at 16:19, so its continuation was
  queued as job 7050033 with `--dependency=afterany:7035499` (it starts the
  moment the first ends; the two never run together).  7035499 ended
  TIMEOUT at 2026-12-04 16:34 (4-00:15:28) with 1265 runs recorded; its
  scratch on bigcat04 (442 MB, left because the job was killed before its
  `rm -rf`) was removed, and no solver was left running.  7050033 started
  17:07 on bigcat04 and COMPLETED 2026-12-07 11:50 (2-18:42:55); dry run
  `0 runs to make`.
- Done 2026-12-07 11:50: every family `0 runs to make`, no job running.
  Total wall time 6 days 19 h 31 min (2026-11-30 16:18 to 2026-12-07 11:50).
  Orphaned solvers (PPID 1) were looked for on each node at every check;
  none was ever found.

Runs made, by method (ok / timeout / memout / error / nomix):

| Family | Runs | max-term | SharpSAT-TD | MC-SAT |
|---|---|---|---|---|
| SimpleGrid | 1534 | 352/0/0/0/0 | 177/393/0/4/0 | 132/396/0/0/80 |
| TwoPackage | 763 | 160/0/0/0/0 | 131/168/0/2/0 | 53/170/0/0/79 |
| TwoPackageOneway | 720 | 160/0/0/0/0 | 161/136/0/0/0 | 53/145/0/0/65 |
| ThreePackage | 493 | 91/73/0/0/0 | 65/99/0/0/0 | 0/165/0/0/0 |
| FourPackage | 2055 | 241/442/0/0/0 | 0/685/0/1/0 | 0/686/0/0/0 |

## Errors

SharpSAT-TD aborts on its own assertion on some long runs:

    component_management.h:187 removeAllCachePollutionsOf:
    Assertion `cache_.hasEntry(component_stack_[u]->id())' failed.

Each time it had run 500-2130 s and its log shows the cache table at
2^24 entries (`c o ts 16777216`), so it looks like a defect when the
cache fills. No record from the earlier 30-minute runs has it.

| Family | Evidence | Wall s |
|---|---|---|
| TwoPackage | grid5x5-4-pkg1-p4-2-obs25 | 729 |
| SimpleGrid | grid8x8-4-truck1-p5-6-obs25 | 668 |
| TwoPackage | grid6x6-1-pkg2-p3-4-obs50 | 523 |
| SimpleGrid | grid9x9-3-truck1-p8-4-obs25 | 1491 |
| SimpleGrid | grid9x9-3-truck1-p9-4-obs25 | 1508 |
| SimpleGrid | grid9x9-4-truck1-p9-3-obs25 | 786 |
| FourPackage | grid6x6-1-pkg4-p5-2-obs100 | 2128 |

## Decisions

- **SharpSAT-TD assertion failures stay `error`.** They come from the
  solver on these problems, not the environment (disk, PATH, node), and
  patching or swapping the solver would change results, which is out of
  scope. They are final records, as the scripts treat every `error`.
- **FourPackage's second job logs to `FourPackage/rerun-run-2.log`**, not
  `rerun-run.log`: Slurm truncates the `-o` file, which would have erased the
  first job's log.  Otherwise the same command as in the instructions.

## Script fixes

(none)

## Result checks (step 3)

Over the last record per evidence file and method.

**No `killed` record, and every new record has `stop_rule: false` and `limit_s: 3600`:**

- SimpleGrid: 0 killed; 1534 new records, 0 with another stop_rule or limit.
- TwoPackage: 0 killed; 763 new records, 0 with another stop_rule or limit.
- TwoPackageOneway: 0 killed; 720 new records, 0 with another stop_rule or limit.
- ThreePackage: 0 killed; 493 new records, 0 with another stop_rule or limit.
- FourPackage: 0 killed; 2055 new records, 0 with another stop_rule or limit.

**100% evidence, true hypothesis first:**

- SimpleGrid: max-term 176/176 ok runs (130 of them tied); sharpsat-td 27/80 ok runs.
- TwoPackage: max-term 80/80 ok runs; sharpsat-td 40/40 ok runs.
- TwoPackageOneway: max-term 80/80 ok runs; sharpsat-td 48/48 ok runs.
- ThreePackage: max-term 23/23 ok runs; sharpsat-td 16/16 ok runs.
- FourPackage: max-term 60/60 ok runs; sharpsat-td 0/0 ok runs.

SimpleGrid is the exception, and the family README explains it: every run
uses the recognition horizon, so after reaching a nearer destination the truck
can still drive on to another, and those destinations keep posterior mass.
max-term ties the true goal with others; SharpSAT-TD, counting every such
continuation, ranks another destination first in 53 of 80 runs.

**Monotonicity, 25% → 50% → 75% → 100%** (per method and size, over ok runs, so the runs compared can differ where some did not finish). Reversals of accuracy or mean P(true):

- SimpleGrid mc-sat 3×3 accuracy 25%→50%: 0.750 → 0.500 (n = 8 → 8)
- SimpleGrid mc-sat 4×4 accuracy 25%→50%: 0.250 → 0.167 (n = 12 → 12)
- SimpleGrid mc-sat 4×4 P(true) 25%→50%: 0.330 → 0.327 (n = 12 → 12)
- SimpleGrid mc-sat 5×5 accuracy 25%→50%: 0.364 → 0.231 (n = 11 → 13)
- SimpleGrid mc-sat 5×5 P(true) 25%→50%: 0.350 → 0.213 (n = 11 → 13)
- SimpleGrid mc-sat 6×6 accuracy 50%→75%: 0.286 → 0.125 (n = 7 → 8)
- SimpleGrid mc-sat 6×6 P(true) 50%→75%: 0.283 → 0.222 (n = 7 → 8)
- SimpleGrid sharpsat-td 3×3 accuracy 25%→50%: 0.688 → 0.438 (n = 8 → 8)
- SimpleGrid sharpsat-td 5×5 accuracy 25%→50%: 0.312 → 0.250 (n = 16 → 16)
- SimpleGrid sharpsat-td 6×6 accuracy 25%→50%: 0.350 → 0.250 (n = 20 → 20)
- TwoPackage mc-sat 4×4 accuracy 25%→50%: 0.400 → 0.250 (n = 5 → 4)
- TwoPackage mc-sat 4×4 P(true) 25%→50%: 0.400 → 0.250 (n = 5 → 4)
- TwoPackageOneway mc-sat 5×5 accuracy 25%→50%: 0.300 → 0.000 (n = 10 → 5)
- TwoPackageOneway mc-sat 5×5 P(true) 25%→50%: 0.350 → 0.160 (n = 10 → 5)
- TwoPackageOneway sharpsat-td 5×5 accuracy 25%→50%: 0.500 → 0.417 (n = 12 → 12)
- ThreePackage sharpsat-td 5×5 accuracy 25%→50%: 0.250 → 0.188 (n = 16 → 16)

None in max-term.  SharpSAT-TD's are all in accuracy (which of the hypotheses comes first); its mean P(true) never falls.  The rest are MC-SAT's, over few ok runs per cell.

**SharpSAT-TD (exact) vs MC-SAT, both ok on the same evidence, difference > 0.1** (on P(true); with no evidence, the largest difference over the hypotheses):

- **SimpleGrid**: 113 of 226:
  - `grid3x3-1-truck1-p3-3-obs25.txt`: exact 0.500, MC-SAT 0.391
  - `grid3x3-1-truck1-p3-3-obs50.txt`: exact 0.500, MC-SAT 0.674
  - `grid3x3-2-none.txt`: no evidence, largest difference 0.112
  - `grid3x3-2-truck1-p2-3-obs25.txt`: exact 0.500, MC-SAT 0.364
  - `grid3x3-2-truck1-p2-3-obs75.txt`: exact 0.333, MC-SAT 0.565
  - `grid3x3-3-truck1-p2-3-obs100.txt`: exact 0.333, MC-SAT 0.513
  - `grid3x3-3-truck1-p2-3-obs75.txt`: exact 0.333, MC-SAT 0.480
  - `grid3x3-4-none.txt`: no evidence, largest difference 0.147
  - `grid3x3-4-truck1-p2-3-obs25.txt`: exact 0.500, MC-SAT 0.650
  - `grid3x3-4-truck1-p2-3-obs75.txt`: exact 0.333, MC-SAT 0.465
  - `grid4x4-1-truck1-p3-4-obs100.txt`: exact 0.250, MC-SAT 0.530
  - `grid4x4-2-truck1-p3-4-obs100.txt`: exact 0.250, MC-SAT 0.358
  - `grid4x4-3-truck1-p3-4-obs100.txt`: exact 0.250, MC-SAT 0.478
  - `grid4x4-3-truck1-p4-4-obs50.txt`: exact 0.500, MC-SAT 0.349
  - `grid4x4-4-truck1-p3-4-obs100.txt`: exact 0.250, MC-SAT 0.367
  - `grid4x4-4-truck1-p4-3-obs50.txt`: exact 0.167, MC-SAT 0.306
  - `grid4x4-4-truck1-p4-4-obs75.txt`: exact 0.750, MC-SAT 0.639
  - `grid5x5-1-none.txt`: no evidence, largest difference 0.560
  - `grid5x5-1-truck1-p3-5-obs25.txt`: exact 0.288, MC-SAT 0.125
  - `grid5x5-1-truck1-p4-4-obs50.txt`: exact 0.153, MC-SAT 0.464
  - `grid5x5-1-truck1-p5-5-obs25.txt`: exact 0.281, MC-SAT 0.539
  - `grid5x5-1-truck1-p5-5-obs50.txt`: exact 0.317, MC-SAT 0.000
  - `grid5x5-2-none.txt`: no evidence, largest difference 0.250
  - `grid5x5-2-truck1-p4-5-obs25.txt`: exact 0.462, MC-SAT 0.271
  - `grid5x5-2-truck1-p4-5-obs50.txt`: exact 0.353, MC-SAT 0.071
  - `grid5x5-2-truck1-p4-5-obs75.txt`: exact 0.444, MC-SAT 0.056
  - `grid5x5-2-truck1-p5-3-obs100.txt`: exact 0.250, MC-SAT 0.972
  - `grid5x5-2-truck1-p5-3-obs50.txt`: exact 0.235, MC-SAT 0.130
  - `grid5x5-2-truck1-p5-4-obs50.txt`: exact 0.500, MC-SAT 0.270
  - `grid5x5-3-none.txt`: no evidence, largest difference 0.250
  - `grid5x5-3-truck1-p4-5-obs100.txt`: exact 0.200, MC-SAT 0.437
  - `grid5x5-3-truck1-p4-5-obs75.txt`: exact 0.164, MC-SAT 0.028
  - `grid5x5-3-truck1-p5-3-obs100.txt`: exact 0.124, MC-SAT 0.741
  - `grid5x5-3-truck1-p5-3-obs25.txt`: exact 0.177, MC-SAT 0.978
  - `grid5x5-3-truck1-p5-3-obs50.txt`: exact 0.195, MC-SAT 0.093
  - `grid5x5-3-truck1-p5-3-obs75.txt`: exact 0.105, MC-SAT 0.851
  - `grid5x5-3-truck1-p5-4-obs100.txt`: exact 0.197, MC-SAT 0.511
  - `grid5x5-3-truck1-p5-5-obs25.txt`: exact 0.371, MC-SAT 0.029
  - `grid5x5-3-truck1-p5-5-obs75.txt`: exact 0.667, MC-SAT 0.558
  - `grid5x5-4-truck1-p3-5-obs25.txt`: exact 0.375, MC-SAT 0.741
  - `grid5x5-4-truck1-p3-5-obs50.txt`: exact 0.444, MC-SAT 0.097
  - `grid5x5-4-truck1-p4-5-obs25.txt`: exact 0.375, MC-SAT 0.254
  - `grid5x5-4-truck1-p4-5-obs50.txt`: exact 0.375, MC-SAT 0.171
  - `grid5x5-4-truck1-p5-3-obs100.txt`: exact 0.250, MC-SAT 0.925
  - `grid5x5-4-truck1-p5-3-obs50.txt`: exact 0.261, MC-SAT 0.384
  - `grid5x5-4-truck1-p5-3-obs75.txt`: exact 0.182, MC-SAT 0.336
  - `grid5x5-4-truck1-p5-4-obs25.txt`: exact 0.375, MC-SAT 0.014
  - `grid6x6-1-truck1-p4-5-obs25.txt`: exact 0.181, MC-SAT 0.416
  - `grid6x6-1-truck1-p4-6-obs50.txt`: exact 0.264, MC-SAT 0.771
  - `grid6x6-1-truck1-p5-4-obs25.txt`: exact 0.097, MC-SAT 0.205
  - `grid6x6-1-truck1-p5-5-obs75.txt`: exact 0.093, MC-SAT 0.231
  - `grid6x6-1-truck1-p6-6-obs25.txt`: exact 0.349, MC-SAT 0.000
  - `grid6x6-1-truck1-p6-6-obs50.txt`: exact 0.536, MC-SAT 0.000
  - `grid6x6-1-truck1-p6-6-obs75.txt`: exact 0.861, MC-SAT 0.228
  - `grid6x6-2-none.txt`: no evidence, largest difference 0.303
  - `grid6x6-2-truck1-p3-6-obs25.txt`: exact 0.242, MC-SAT 0.378
  - `grid6x6-2-truck1-p4-5-obs100.txt`: exact 0.026, MC-SAT 0.376
  - `grid6x6-2-truck1-p5-6-obs25.txt`: exact 0.248, MC-SAT 0.000
  - `grid6x6-2-truck1-p5-6-obs50.txt`: exact 0.224, MC-SAT 0.000
  - `grid6x6-3-none.txt`: no evidence, largest difference 0.354
  - `grid6x6-3-truck1-p4-6-obs100.txt`: exact 0.198, MC-SAT 0.340
  - `grid6x6-3-truck1-p4-6-obs25.txt`: exact 0.179, MC-SAT 0.383
  - `grid6x6-3-truck1-p5-5-obs75.txt`: exact 0.092, MC-SAT 0.558
  - `grid6x6-3-truck1-p5-6-obs25.txt`: exact 0.279, MC-SAT 0.000
  - `grid6x6-3-truck1-p5-6-obs50.txt`: exact 0.283, MC-SAT 0.026
  - `grid6x6-3-truck1-p6-5-obs50.txt`: exact 0.684, MC-SAT 0.973
  - `grid6x6-4-none.txt`: no evidence, largest difference 0.698
  - `grid6x6-4-truck1-p5-4-obs25.txt`: exact 0.114, MC-SAT 0.000
  - `grid6x6-4-truck1-p5-6-obs100.txt`: exact 0.165, MC-SAT 0.035
  - `grid6x6-4-truck1-p5-6-obs25.txt`: exact 0.290, MC-SAT 0.014
  - `grid6x6-4-truck1-p5-6-obs50.txt`: exact 0.201, MC-SAT 0.016
  - `grid6x6-4-truck1-p5-6-obs75.txt`: exact 0.264, MC-SAT 0.040
  - `grid6x6-4-truck1-p6-6-obs75.txt`: exact 0.704, MC-SAT 0.183
  - `grid7x7-1-none.txt`: no evidence, largest difference 0.833
  - `grid7x7-1-truck1-p4-7-obs50.txt`: exact 0.047, MC-SAT 1.000
  - `grid7x7-1-truck1-p4-7-obs75.txt`: exact 0.133, MC-SAT 1.000
  - `grid7x7-1-truck1-p5-5-obs25.txt`: exact 0.154, MC-SAT 0.000
  - `grid7x7-1-truck1-p6-4-obs50.txt`: exact 0.142, MC-SAT 0.000
  - `grid7x7-1-truck1-p6-5-obs25.txt`: exact 0.179, MC-SAT 0.000
  - `grid7x7-1-truck1-p6-5-obs50.txt`: exact 0.170, MC-SAT 0.000
  - `grid7x7-1-truck1-p7-3-obs25.txt`: exact 0.120, MC-SAT 0.000
  - `grid7x7-1-truck1-p7-3-obs50.txt`: exact 0.191, MC-SAT 0.000
  - `grid7x7-1-truck1-p7-6-obs25.txt`: exact 0.320, MC-SAT 0.000
  - `grid7x7-1-truck1-p7-6-obs50.txt`: exact 0.504, MC-SAT 0.000
  - `grid7x7-2-truck1-p3-7-obs25.txt`: exact 0.108, MC-SAT 1.000
  - `grid7x7-2-truck1-p3-7-obs50.txt`: exact 0.154, MC-SAT 1.000
  - `grid7x7-2-truck1-p3-7-obs75.txt`: exact 0.208, MC-SAT 1.000
  - `grid7x7-2-truck1-p5-6-obs50.txt`: exact 0.108, MC-SAT 0.000
  - `grid7x7-2-truck1-p5-7-obs25.txt`: exact 0.160, MC-SAT 0.000
  - `grid7x7-2-truck1-p5-7-obs50.txt`: exact 0.147, MC-SAT 0.000
  - `grid7x7-2-truck1-p6-7-obs25.txt`: exact 0.267, MC-SAT 0.000
  - `grid7x7-2-truck1-p6-7-obs50.txt`: exact 0.466, MC-SAT 0.000
  - `grid7x7-2-truck1-p7-5-obs50.txt`: exact 0.293, MC-SAT 0.000
  - `grid7x7-3-none.txt`: no evidence, largest difference 0.689
  - `grid7x7-3-truck1-p4-6-obs50.txt`: exact 0.156, MC-SAT 0.000
  - `grid7x7-3-truck1-p4-7-obs100.txt`: exact 0.827, MC-SAT 0.061
  - `grid7x7-3-truck1-p4-7-obs25.txt`: exact 0.088, MC-SAT 1.000
  - `grid7x7-3-truck1-p4-7-obs50.txt`: exact 0.173, MC-SAT 1.000
  - `grid7x7-3-truck1-p4-7-obs75.txt`: exact 0.419, MC-SAT 0.546
  - `grid7x7-3-truck1-p5-6-obs100.txt`: exact 0.083, MC-SAT 0.780
  - `grid7x7-3-truck1-p5-6-obs25.txt`: exact 0.179, MC-SAT 0.000
  - `grid7x7-3-truck1-p5-6-obs50.txt`: exact 0.172, MC-SAT 0.000
  - `grid7x7-3-truck1-p6-5-obs25.txt`: exact 0.190, MC-SAT 0.000
  - `grid7x7-3-truck1-p7-6-obs25.txt`: exact 0.172, MC-SAT 0.000
  - `grid7x7-4-none.txt`: no evidence, largest difference 0.833
  - `grid7x7-4-truck1-p3-7-obs100.txt`: exact 0.873, MC-SAT 1.000
  - `grid7x7-4-truck1-p3-7-obs25.txt`: exact 0.125, MC-SAT 1.000
  - `grid7x7-4-truck1-p3-7-obs50.txt`: exact 0.269, MC-SAT 1.000
  - `grid7x7-4-truck1-p3-7-obs75.txt`: exact 0.577, MC-SAT 1.000
  - `grid7x7-4-truck1-p5-5-obs25.txt`: exact 0.140, MC-SAT 0.000
  - `grid7x7-4-truck1-p6-4-obs50.txt`: exact 0.159, MC-SAT 0.000
  - `grid7x7-4-truck1-p7-6-obs25.txt`: exact 0.207, MC-SAT 0.000
  - `grid7x7-4-truck1-p7-6-obs50.txt`: exact 0.683, MC-SAT 0.000
- **TwoPackage**: 25 of 56:
  - `grid3x3-1-none.txt`: no evidence, largest difference 0.508
  - `grid3x3-1-pkg2-p1-1-obs25.txt`: exact 0.481, MC-SAT 0.644
  - `grid3x3-1-pkg2-p1-1-obs50.txt`: exact 0.372, MC-SAT 0.611
  - `grid3x3-2-pkg1-p1-2-obs50.txt`: exact 0.504, MC-SAT 0.723
  - `grid3x3-2-pkg1-p1-2-obs75.txt`: exact 0.963, MC-SAT 0.861
  - `grid3x3-2-pkg1-p2-2-obs75.txt`: exact 0.495, MC-SAT 0.084
  - `grid3x3-3-none.txt`: no evidence, largest difference 0.414
  - `grid3x3-3-pkg1-p3-2-obs25.txt`: exact 0.500, MC-SAT 0.000
  - `grid3x3-3-pkg2-p2-1-obs50.txt`: exact 0.925, MC-SAT 0.801
  - `grid3x3-3-pkg2-p3-2-obs25.txt`: exact 0.427, MC-SAT 0.532
  - `grid3x3-3-pkg2-p3-2-obs50.txt`: exact 0.432, MC-SAT 0.330
  - `grid4x4-1-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-1-pkg2-p1-4-obs50.txt`: exact 0.987, MC-SAT 0.000
  - `grid4x4-1-pkg2-p3-1-obs75.txt`: exact 0.109, MC-SAT 1.000
  - `grid4x4-3-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-4-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-4-pkg1-p1-4-obs25.txt`: exact 0.672, MC-SAT 1.000
  - `grid4x4-4-pkg1-p3-3-obs25.txt`: exact 0.409, MC-SAT 0.000
  - `grid4x4-4-pkg1-p3-3-obs50.txt`: exact 0.328, MC-SAT 0.000
  - `grid4x4-4-pkg1-p3-3-obs75.txt`: exact 0.288, MC-SAT 1.000
  - `grid5x5-1-none.txt`: no evidence, largest difference 0.750
  - `grid5x5-1-pkg1-p4-4-obs50.txt`: exact 0.933, MC-SAT 0.000
  - `grid5x5-1-pkg2-p3-4-obs25.txt`: exact 0.421, MC-SAT 1.000
  - `grid5x5-1-pkg2-p3-4-obs50.txt`: exact 0.381, MC-SAT 1.000
  - `grid5x5-1-pkg2-p3-4-obs75.txt`: exact 0.438, MC-SAT 1.000
- **TwoPackageOneway**: 39 of 80:
  - `grid3x3-1-none.txt`: no evidence, largest difference 0.250
  - `grid3x3-1-pkg1-p1-3-obs25.txt`: exact 0.399, MC-SAT 0.085
  - `grid3x3-1-pkg1-p1-3-obs50.txt`: exact 0.618, MC-SAT 0.060
  - `grid3x3-1-pkg1-p2-1-obs25.txt`: exact 0.601, MC-SAT 0.225
  - `grid3x3-1-pkg2-p2-1-obs25.txt`: exact 0.438, MC-SAT 0.273
  - `grid3x3-2-none.txt`: no evidence, largest difference 0.318
  - `grid3x3-2-pkg1-p1-2-obs25.txt`: exact 0.394, MC-SAT 0.187
  - `grid3x3-2-pkg1-p2-2-obs50.txt`: exact 0.373, MC-SAT 0.239
  - `grid3x3-3-pkg2-p2-1-obs25.txt`: exact 0.515, MC-SAT 0.753
  - `grid3x3-3-pkg2-p2-1-obs50.txt`: exact 0.539, MC-SAT 0.980
  - `grid3x3-3-pkg2-p3-2-obs25.txt`: exact 0.485, MC-SAT 0.070
  - `grid4x4-1-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-1-pkg2-p3-1-obs25.txt`: exact 0.356, MC-SAT 0.000
  - `grid4x4-3-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-3-pkg1-p1-3-obs50.txt`: exact 0.564, MC-SAT 0.000
  - `grid4x4-3-pkg2-p1-1-obs25.txt`: exact 0.561, MC-SAT 0.000
  - `grid4x4-3-pkg2-p3-3-obs25.txt`: exact 0.195, MC-SAT 1.000
  - `grid4x4-3-pkg2-p3-3-obs50.txt`: exact 0.342, MC-SAT 1.000
  - `grid4x4-4-none.txt`: no evidence, largest difference 0.750
  - `grid4x4-4-pkg1-p1-4-obs25.txt`: exact 0.679, MC-SAT 0.000
  - `grid4x4-4-pkg1-p1-4-obs50.txt`: exact 0.956, MC-SAT 0.000
  - `grid4x4-4-pkg1-p3-3-obs25.txt`: exact 0.413, MC-SAT 1.000
  - `grid4x4-4-pkg1-p3-3-obs50.txt`: exact 0.321, MC-SAT 1.000
  - `grid4x4-4-pkg1-p3-3-obs75.txt`: exact 0.268, MC-SAT 1.000
  - `grid5x5-1-none.txt`: no evidence, largest difference 0.750
  - `grid5x5-1-pkg1-p4-1-obs25.txt`: exact 0.426, MC-SAT 0.220
  - `grid5x5-1-pkg1-p4-1-obs50.txt`: exact 0.380, MC-SAT 0.172
  - `grid5x5-1-pkg1-p4-4-obs25.txt`: exact 0.574, MC-SAT 0.113
  - `grid5x5-1-pkg1-p4-4-obs50.txt`: exact 0.805, MC-SAT 0.324
  - `grid5x5-2-none.txt`: no evidence, largest difference 0.425
  - `grid5x5-2-pkg1-p4-2-obs25.txt`: exact 0.374, MC-SAT 0.000
  - `grid5x5-2-pkg2-p5-3-obs25.txt`: exact 0.440, MC-SAT 0.964
  - `grid5x5-2-pkg2-p5-3-obs50.txt`: exact 0.424, MC-SAT 0.302
  - `grid5x5-2-pkg2-p5-4-obs25.txt`: exact 0.531, MC-SAT 0.205
  - `grid5x5-2-pkg2-p5-4-obs50.txt`: exact 0.456, MC-SAT 0.001
  - `grid5x5-3-none.txt`: no evidence, largest difference 0.750
  - `grid5x5-3-pkg2-p1-5-obs25.txt`: exact 0.391, MC-SAT 1.000
  - `grid5x5-3-pkg2-p1-5-obs75.txt`: exact 0.140, MC-SAT 1.000
  - `grid5x5-3-pkg2-p4-4-obs50.txt`: exact 0.803, MC-SAT 0.000
- **ThreePackage**: 0 of 0.
- **FourPackage**: 0 of 0.
