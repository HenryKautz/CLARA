#!/bin/bash
#SBATCH --partition=cpu
#SBATCH --cpus-per-task=24
#SBATCH --mem=240G
#SBATCH --time=4-00:00:00
#
# run-rerun.sh FAMILY -- recognition reruns for one family, as one Slurm job:
#     sbatch -J rerun-FAMILY -o FAMILY/rerun-run.log scripts/run-rerun.sh FAMILY
# submitted from the CLARA checkout.
#
#   write-evidence.py  evidence for every fraction in common.EVIDENCE_FRACTIONS;
#                      every existing file must come out byte-identical, else stop
#   run-recognize.py   every run not yet settled, $REC_LIMIT seconds each
#                      (default 3600), with no stop rule ($REC_JOBS at once,
#                      default 12).  Resumes from results/runs.jsonl, so a job
#                      that hits Slurm's time limit is simply resubmitted.
# then summarize.py writes FAMILY/tables.md.  No planning and no d4.
set -uo pipefail
FAMILY="${1:?usage: run-rerun.sh FAMILY}"
cd "${CLARA_SCRIPTS:-${SLURM_SUBMIT_DIR:?submit with sbatch from the CLARA checkout}/scripts}" || exit 2
export CLARA_SCRATCH="${TMPDIR:-/tmp}/clara-${SLURM_JOB_ID:-$$}"
mkdir -p "$CLARA_SCRATCH"
D="../$FAMILY"
echo "=== $(date '+%F %T') rerun $FAMILY on $(hostname), scratch $CLARA_SCRATCH"
if ! python3 write-evidence.py --family "$FAMILY"; then
  echo "=== write-evidence.py failed: the evidence on disk and the plans disagree; stopping"
  exit 1
fi
if ! grep -q '"stage": "end"' "$D/results/plans.jsonl"; then
  echo "=== planning has not ended for $FAMILY: run-recognize.py would wait for it forever; stopping"
  exit 1
fi
python3 run-recognize.py --family "$FAMILY" --limit "${REC_LIMIT:-3600}" --no-stop-rule \
  --jobs "${REC_JOBS:-12}" >> "$D/rerun.log" 2>&1
rc=$?
echo "=== $(date '+%F %T') run-recognize exit $rc"
python3 summarize.py --family "$FAMILY" > "$D/tables.md"
echo "=== $(date '+%F %T') done"
rm -rf "$CLARA_SCRATCH"
