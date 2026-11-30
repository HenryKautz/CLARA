#!/usr/bin/env python3
"""summarize.py --family F -- markdown tables of F's results/*.jsonl.

Planning original disjunctive goal problems: per size, plans of each
gridNxN-K.pddl by tt-open-wbo-inc and EvalMaxSAT (results/originals.jsonl).

Planning with a single fixed goal: per size, the goal variants of
results/plans.jsonl (made only to supply the evidence) -- goals planned by
tt-open-wbo-inc, EvalMaxSAT runs that proved an optimum (and that did not),
which plan the evidence came from, horizons, and how far tt's cost was above
the proved optimum.

Recognition: per size, evidence (none, or P% for P in common.EVIDENCE_FRACTIONS)
and method, runs ok of those attempted, timeouts/memouts/killed, mean wall time
of the ok runs, and with evidence the accuracy -- the mean of score (1/k when
the true hypothesis is among k tied argmax hypotheses, else 0) -- and the mean
posterior of the true hypothesis.  "chance" is 1/(number of hypotheses).  The
caption says, from the records, which runs had a stop rule and which limits.

Summary: one table per evidence fraction below 100% that has runs (25% also
when only d4 has results): per size, each method's runs solved of every
instance of the problems with a recognition problem, mean time and mean
P(true), and d4's problems compiled, mean d4 time and circuit size.

d4: per size, problems compiled (count verified against SharpSAT-TD /
unverified), timeouts/memouts, mean compile time, nodes and circuit size.

The LAST record of a run counts (a rerun supersedes).
"""
import argparse, collections, statistics as st
import common as C

ap = argparse.ArgumentParser()
ap.add_argument("--family", required=True)
A = ap.parse_args()
FAM = C.Family(A.family)


def last_by(recs, key):
    out = {}
    for r in recs:
        out[key(r)] = r
    return list(out.values())


def mean(xs, fmt="{:.1f}"):
    xs = [x for x in xs if x is not None]
    return fmt.format(st.mean(xs)) if xs else "-"


def dur(s):
    s = int(s)
    if s % 3600 == 0:
        return f"{s // 3600} h"
    if s % 60 == 0:
        return f"{s // 60} min"
    return f"{s} s"


def limits(recs, key="limit_s"):
    """The time limits the records were run with, e.g. "30 min" (or "30 min / 1 h")."""
    vs = sorted({r[key] for r in recs if r.get(key)})
    return " / ".join(dur(v) for v in vs) or "unrecorded"


def stop_rule_text(runs):
    """What the caption says about the stop rule, from the runs' stop_rule
    field (absent = made under the stop rule)."""
    rule = ("a method was not run at sizes larger than the first one where a run "
            "of it failed by timeout or memory")
    off = [r for r in runs if r.get("stop_rule") is False]
    if not off:
        return f"Stop rule: {rule}."
    on = len(runs) - len(off)
    top = max(r["limit_s"] for r in runs)
    # runs whose failure was never retried at the largest limit
    stale = sum(r["status"] == "killed" or
                (r["status"] in ("timeout", "memout") and r["limit_s"] < top) for r in runs)
    text = (f"{len(off)} of these runs were made with no stop rule"
            + (f", and {on} under a stop rule ({rule})." if on else "."))
    if on and not stale:
        text += (f" Every run that failed or was killed under the stop rule was made "
                 f"again without it, at {dur(top)}; a run that finished within a "
                 f"shorter limit would also have finished within {dur(top)}, so every "
                 f"run had {dur(top)}.")
    elif stale:
        text += (f" {stale} runs that were killed, or failed under a limit shorter "
                 f"than {dur(top)}, have not been made again.")
    return text


def caption(intro, terms):
    """A table's caption: how it was made, then each column or abbreviation."""
    flat = lambda s: " ".join(s.split())
    print(flat(intro) + "\n")
    for term, text in terms:
        print(f"- **{term}**: {flat(text)}")
    print()


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def single_goal():
    recs = FAM.load("plans.jsonl")
    if not recs:
        return
    print(f"## {FAM.name}: planning with a single fixed goal\n")
    tt = last_by([r for r in recs if r["stage"] == "tt"], lambda r: r["name"])
    ev = last_by([r for r in recs if r["stage"] == "eval"], lambda r: r["name"])
    goals = last_by([r for r in recs if r["stage"] == "goal"], lambda r: r["name"])
    probs = last_by([r for r in recs if r["stage"] == "problem"], lambda r: r["name"])
    rows = []
    for s in FAM.sizes:
        n_goals = sum(len(FAM.hypotheses(p)) for p in FAM.problems([s]))
        t = [r for r in tt if r["size"] == s]
        e = [r for r in ev if r["size"] == s]
        g = [r for r in goals if r["size"] == s]
        p = [r for r in probs if r["size"] == s]
        if not (t or e or g):
            rows.append([f"{s}x{s}", n_goals] + ["-"] * 9)
            continue
        t_ok = [r for r in t if r["status"] == "ok"]
        e_ok = [r for r in e if r["status"] == "ok"]
        e_bad = collections.Counter(r["status"] for r in e if r["status"] != "ok")
        gaps = [r["tt_cost"] - r["eval_cost"] for r in g if r.get("eval_cost") is not None]
        rows.append([f"{s}x{s}", n_goals, len(t_ok),
                     len(e_ok), ", ".join(f"{v} {k}" for k, v in sorted(e_bad.items())) or "-",
                     sum(r["plan_from"] == "tt" for r in g),
                     f"{sum(r['status'] == 'ok' for r in p)}/{len(FAM.problems([s]))}",
                     mean([r["horizon"] for r in g]),
                     mean([r["wall_s"] for r in t_ok]), mean([r["wall_s"] for r in e_ok]),
                     f"{sum(x > 0 for x in gaps)}/{len(gaps)}, mean {mean(gaps, '{:.2f}')}" if gaps else "-"])
    table(["size", "goals", "tt plans", "EvalMaxSAT proved", "EvalMaxSAT not",
           "evidence from tt", "problems ready", "mean H", "tt s", "EvalMaxSAT s",
           "tt above optimum (n, mean)"], rows)
    caption(f"""
Made by `scripts/plan-goals.py` only to generate the evidence for the
recognition runs. Each problem is split into one single-goal problem per
hypothesis (`goals/<goal>.pddl`, the hypothesis as its hard goal), planned by
FiFO's `planner.sh` at its shortest horizon H, found with kissat, by both
solvers. The evidence is cut from EvalMaxSAT's plan where it proved the
optimum, else from tt's. Limits: {limits(tt + ev, "solver_limit_s")} per solver
call, {limits(tt + ev)} per `planner.sh` run.""", [
        ("goals", "single-goal problems at that size (problems × hypotheses)."),
        ("tt", "tt-open-wbo-inc-Glucose4_1, an anytime solver; **tt plans**: "
               "goals it planned."),
        ("EvalMaxSAT proved", "goals for which EvalMaxSAT_bin (exact), at the "
                              "same H, proved the optimum."),
        ("EvalMaxSAT not", "its runs that did not, by status: timeout, memout, "
                           "failed, or killed (stopped by the stop rule after a "
                           "run of that solver failed by timeout or memory at "
                           "this size or a smaller one). \"-\" = none."),
        ("evidence from tt", "goals whose evidence was cut from tt's plan, for "
                             "want of a proved EvalMaxSAT plan."),
        ("problems ready", "problems all of whose goals were planned, so that "
                           "their recognition problem was written."),
        ("mean H", "the mean shortest horizon (number of time steps) of the "
                   "goals."),
        ("tt s, EvalMaxSAT s", "mean wall-clock seconds of a whole `planner.sh` "
                               "run, over the plans found."),
        ("tt above optimum (n, mean)", "of n goals with a proved optimum, how "
                                       "many have a tt plan costing more, and "
                                       "the mean excess cost over all n."),
    ])


def originals():
    recs = FAM.load("originals.jsonl")
    if not recs:
        return
    ks = sorted({r["longer"] for r in recs if r["stage"] in ("tt", "eval")})
    print(f"## {FAM.name}: planning original disjunctive goal problems"
          f"{' (MIXED --longer windows)' if len(ks) > 1 else ''}\n")
    tt = last_by([r for r in recs if r["stage"] == "tt"], lambda r: r["name"])
    ev = last_by([r for r in recs if r["stage"] == "eval"], lambda r: r["name"])
    ck = last_by([r for r in recs if r["stage"] == "check"], lambda r: r["name"])
    rows = []
    for s in FAM.sizes:
        n = len(FAM.problems([s]))
        t = [r for r in tt if r["size"] == s]
        e = [r for r in ev if r["size"] == s]
        if not (t or e):
            rows.append([f"{s}x{s}", n] + ["-"] * 9)
            continue
        t_ok = [r for r in t if r["status"] == "ok"]
        e_ok = [r for r in e if r["status"] == "ok"]
        bad = lambda xs: ", ".join(f"{v} {k}" for k, v in
                                   sorted(collections.Counter(r["status"] for r in xs
                                                              if r["status"] != "ok").items())) or "-"

        def longer(xs):
            d = [r["horizon"] - r["shortest_horizon"] for r in xs]
            k = [x for x in d if x > 0]
            return f"{len(k)}/{len(d)}" + (f", +{mean(k)}" if k else "") if d else "-"
        c = [r for r in ck if r["size"] == s]
        rows.append([f"{s}x{s}", n, f"{len(t_ok)} ({bad(t)})", f"{len(e_ok)} ({bad(e)})",
                     mean([r["shortest_horizon"] for r in t_ok]),
                     longer(t_ok), longer(e_ok),
                     mean([r["cost"] for r in e_ok]),
                     mean([r["wall_s"] for r in t_ok], "{:.0f}"), mean([r["wall_s"] for r in e_ok], "{:.0f}"),
                     f"{sum(r['status'] == 'ok' for r in c)}/{len(c)}" if c else "-"])
    table(["size", "problems", "tt plans (not ok)", "EvalMaxSAT proved (not ok)", "mean H0",
           "tt kept H > H0 (n, mean +)", "EvalMaxSAT kept H > H0 (n, mean +)", "mean optimum",
           "tt s", "EvalMaxSAT s", "checks ok"], rows)
    K = "/".join(map(str, ks))
    caption(f"""
Made by `scripts/plan-originals.py --longer {K}`. Each original problem
`gridNxN-K.pddl` (its goal the disjunction of the hypotheses, no evidence) is
planned by FiFO's `planner.sh` with two MaxSAT
solvers. The shortest horizon at which any plan exists, H0, is found with
kissat; each solver then minimises plan cost at every horizon H0..H0+{K}
and keeps the cheapest plan. Limits:
{limits(tt + ev, "solver_limit_s")} per solver call, {limits(tt + ev)} per
`planner.sh` run.""", [
        ("tt", "tt-open-wbo-inc-Glucose4_1, an anytime solver: its plan is the "
               "best it found, not proved optimal."),
        ("EvalMaxSAT", "EvalMaxSAT_bin, an exact solver. A run counts as proved "
                       "only when it proved the optimum at every horizon H0..H0+" + K + "."),
        ("(not ok)", "the runs that did not finish, by status: timeout, memout, "
                     "failed, or killed (stopped by the stop rule after a run of "
                     "that solver failed by timeout or memory at this size or a "
                     "smaller one). \"-\" = none."),
        ("H0", "the shortest horizon (number of time steps) at which any plan "
               "exists. Mean over tt's plans."),
        ("kept H > H0 (n, mean +)", "of n plans, how many have their cheapest plan "
                                    "at a horizon H longer than H0, and how many "
                                    "steps longer on average."),
        ("mean optimum", "the mean cost of EvalMaxSAT's proved-optimal plans."),
        ("tt s, EvalMaxSAT s", "mean wall-clock seconds of a whole `planner.sh` "
                               "run (the horizon search and every cost "
                               "minimisation), over the plans found."),
        ("checks ok", "problems whose plans agree with the single-goal plans made "
                      "to generate evidence (any of those also solves the "
                      "original): H0 equals the smallest of their shortest "
                      "horizons, and the proved optimum is no more than the "
                      "cheapest of them within H0..H0+" + K + "."),
    ])


def recognition():
    recs = FAM.load("runs.jsonl")
    if not recs:
        return
    print(f"## {FAM.name}: recognition (posterior of the hypotheses)\n")
    runs = last_by(recs, lambda r: (r["evidence"], r["method"]))
    rows = []
    for s in FAM.sizes:
        rs = [r for r in runs if r["size"] == s]
        if not rs:
            continue
        nh = len(FAM.hypotheses(FAM.problems([s])[0]))
        for pct in (0,) + C.EVIDENCE_FRACTIONS:
            for m in C.METHODS:
                x = [r for r in rs if r["evidence_pct"] == pct and r["method"] == m]
                if not x:
                    continue
                ok = [r for r in x if r["status"] == "ok"]
                bad = collections.Counter(r["status"] for r in x if r["status"] != "ok")
                acc = mean([r.get("score") for r in ok], "{:.3f}") if pct else "-"
                ptrue = mean([r["posterior"].get(r["true_goal"]) for r in ok if r.get("true_goal")],
                             "{:.3f}") if pct else "-"
                rows.append([f"{s}x{s}", "none" if pct == 0 else f"{pct}%", m,
                             f"{len(ok)}/{len(x)}", ", ".join(f"{v} {k}" for k, v in sorted(bad.items())) or "-",
                             mean([r["wall_s"] for r in ok]), acc, ptrue, f"{1 / nh:.3f}"])
    table(["size", "evidence", "method", "ok", "not ok", "mean s (ok)", "accuracy",
           "mean P(true)", "chance"], rows)
    caption(f"""
FiFO's `recognize.sh` computes the posterior probability of each hypothesis
given the evidence, on the recognition problem: the goal as the disjunction of
the hypotheses, at the recognition horizon (the largest of the hypotheses'
shortest horizons). Limit: {limits(runs)} per run. {stop_rule_text(runs)}""", [
        ("max-term", "Ramírez & Geffner's cost-based estimate: for each "
                     "hypothesis, the cost of the cheapest plan achieving it that "
                     "agrees with the observations and of the cheapest that does "
                     "not, both by exact MaxSAT (EvalMaxSAT_bin)."),
        ("sharpsat-td", "the exact posterior, by weighted model counting with "
                        "SharpSAT-TD."),
        ("mc-sat", "an estimate of the same posterior by MC-SAT sampling "
                   "(WalkSAT)."),
        ("evidence", "none = no observations (one run per problem). P% = the "
                     "first P% of the actions (rounded up) of a plan for one "
                     "hypothesis, each pinned to its time step; 100% = all of "
                     "that plan's actions. With evidence there is one run per "
                     "hypothesis of each problem, and the true hypothesis is the "
                     "plan's goal. The plan is EvalMaxSAT's optimal single-goal "
                     "plan where it proved one, else tt-open-wbo-inc's."),
        ("ok", "runs that finished, of those started."),
        ("not ok", "the others, by status: timeout; memout; error; nomix = "
                   "MC-SAT's chain never sampled some hypothesis (a failed "
                   "estimate, not a timeout); killed = stopped by the stop rule "
                   "after a run of that method failed by timeout or memory at "
                   "this size or a smaller one."),
        ("mean s (ok)", "mean wall-clock seconds of a whole `recognize.sh` run, "
                        "over the ok runs."),
        ("accuracy", "mean score of the ok runs, a run scoring 1/k when the "
                     "true hypothesis is one of k hypotheses tied for the "
                     "highest posterior, else 0."),
        ("mean P(true)", "mean posterior of the true hypothesis over the ok "
                         "runs."),
        ("chance", "1 / the number of hypotheses."),
        ("-", "none, or not applicable (with no evidence there is no true "
              "hypothesis)."),
    ])


def d4():
    recs = FAM.load("compile-d4.jsonl")
    if not recs:
        return
    rs = last_by(recs, lambda r: r["instance"])
    print(f"## {FAM.name}: d4 compilation ({limits(rs)} limit)\n")
    rows = []
    for s in FAM.sizes:
        x = [r for r in rs if r["size"] == s]
        if not x:
            continue
        ok = [r for r in x if r["status"] == "ok"]
        bad = collections.Counter(r["status"] for r in x if r["status"] != "ok")
        rows.append([f"{s}x{s}", f"{len(ok)}/{len(FAM.problems([s]))}",
                     sum(r.get("count_check") == "agrees" for r in ok),
                     ", ".join(f"{v} {k}" for k, v in sorted(bad.items())) or "-",
                     mean([r["wall_s"] for r in ok]), mean([r.get("d4_s") for r in ok]),
                     mean([r.get("nodes") for r in ok], "{:.0f}"),
                     mean([r.get("circuit_bytes", 0) / 2**20 for r in ok])])
    table(["size", "compiled", "count verified", "not ok", "mean s", "mean d4 s",
           "mean nodes", "mean MB"], rows)
    caption(f"""
Each problem's evidence-free recognition theory (FiFO's symbolic CNF at the
recognition horizon) is compiled by d4 into a d-DNNF circuit with
`marginals.sh --solver d4 --project`, projected onto the action atoms, the
final-slice goal atoms and the weighted atoms (proved exact by a Padoa check).
Every evidence file is a set of unit literals over those actions, so one
circuit answers them all by conditioning. Limit: {limits(rs)} per compilation.
All means are over the compiled problems.""", [
        ("compiled", "problems compiled, of the problems at that size."),
        ("count verified", "circuits whose model count equals SharpSAT-TD's exact "
                           "count of d4's input CNF. The other compiled circuits "
                           "are unverified: the check did not finish within its "
                           "limit (`compile-d4.py --verify-limit`, default 30 min). "
                           "A circuit whose count differed would be discarded and "
                           "compiled again."),
        ("not ok", "by status: timeout; memout; error; wrong = the count still "
                   "differed after the last attempt. \"-\" = none."),
        ("mean s", "mean wall-clock seconds of the whole compilation (theory "
                   "import, projection check, d4 and circuit import; not the "
                   "count check)."),
        ("mean d4 s", "d4 alone."),
        ("mean nodes", "nodes in d4's circuit."),
        ("mean MB", "size of the saved circuit file, in MiB."),
    ])


def summary(pct=25):
    """One row per size: each recognition method's runs with pct% evidence, and d4."""
    runs = last_by(FAM.load("runs.jsonl"), lambda r: (r["evidence"], r["method"]))
    plans = FAM.load("plans.jsonl")
    ready = {r["name"] for r in last_by([r for r in plans if r["stage"] == "problem"],
                                        lambda r: r["name"]) if r["status"] == "ok"}
    # only goals of problems with a recognition problem are ever run
    goals = [r for r in last_by([r for r in plans if r["stage"] == "goal"], lambda r: r["name"])
             if r["problem"] in ready]
    comp = last_by(FAM.load("compile-d4.jsonl"), lambda r: r["instance"])
    if not any(r["evidence_pct"] == pct for r in runs) and \
            not (comp and pct == C.EVIDENCE_FRACTIONS[0]):
        return
    print(f"## {FAM.name}: summary, {pct}% evidence\n")
    rows = []
    for s in FAM.sizes:
        m = sum(r["size"] == s for r in goals)    # the pct% evidence files of size s
        row = [f"{s}x{s}"]
        for meth in C.METHODS:
            ok = [r for r in runs if r["size"] == s and r["evidence_pct"] == pct
                  and r["method"] == meth and r["status"] == "ok"]
            row += [f"{len(ok)}/{m}", mean([r["wall_s"] for r in ok]),
                    mean([r["posterior"].get(r["true_goal"]) for r in ok if r.get("true_goal")],
                         "{:.3f}")]
        ok = [r for r in comp if r["size"] == s and r["status"] == "ok"]
        row += [f"{len(ok)}/{len(FAM.problems([s]))}", mean([r.get("d4_s") for r in ok]),
                mean([r.get("circuit_bytes", 0) / 2**20 for r in ok])]
        rows.append(row)
    head = ["size"]
    for meth in C.METHODS:
        head += [f"{meth} solved", f"{meth} s", f"{meth} P(true)"]
    table(head + ["d4 compiled", "d4 s", "d4 MB"], rows)
    caption(f"""
A summary of the recognition and d4 tables above, for recognition with {pct}%
evidence: the first {pct}% of the actions (rounded up) of the plan for one
hypothesis, pinned to their time steps, one instance per hypothesis of each
problem. Limits as in the recognition table: {limits(runs)} per run.
{stop_rule_text(runs)} Each recognition method has three columns (solved, s, P(true)), and
so does d4 (compiled, s, MB).""", [
        ("solved", "recognition runs that finished (status ok), of all the "
                   f"{pct}%-evidence instances at that size (the goals of the "
                   "problems with a recognition problem); runs that were killed "
                   "or never started count as not solved."),
        ("s", "mean wall-clock seconds of a whole `recognize.sh` run, over the "
              "solved runs."),
        ("P(true)", "mean posterior of the true hypothesis, over the solved "
                    "runs."),
        ("d4 compiled", "problems whose evidence-free recognition theory d4 "
                        "compiled, of the problems at that size. One circuit "
                        f"serves all of a problem's evidence files, {pct}% "
                        "included, so d4 is counted per problem, not per "
                        "instance."),
        ("d4 s", "mean seconds of d4 itself, over the compiled problems."),
        ("d4 MB", "mean size of the saved circuit file, in MiB."),
        ("-", "no solved runs, so no mean."),
    ])


if __name__ == "__main__":
    print(f"# {FAM.name} results\n")
    print(f"Generated by scripts/summarize.py on {C.now()[:10]}.\n")
    originals()
    single_goal()
    recognition()
    d4()
    for pct in C.EVIDENCE_FRACTIONS:
        if pct < 100:
            summary(pct)
