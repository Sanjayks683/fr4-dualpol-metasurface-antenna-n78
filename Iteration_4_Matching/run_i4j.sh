#!/usr/bin/env bash
# Follow-up to batch_i4i (31 Oct): the port-1 stub trimmed on the 0.72 mm feed board (8.0 mm; 7.75 mm with
# under-etch) and a 50 mm air box on the dS 0.0025 target. Results in results/i4j; the summary
# (fab_check_summary.py, i4i + i4j) is appended to the log at the end.
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
while tasklist | grep -qi ansysedt; do sleep 30; done
say "fab check: batch_i4j (3 runs: stub trims on the 0.72 mm board, 50 mm air box)"
SYM_BATCH=batch_i4j "$EDT" -ng -RunScriptAndExit "$DIR/run_batch_i4.py"
say "batch_i4j done"
py -3.11 fab_check_summary.py 2>&1 | tee -a "$LOG"
