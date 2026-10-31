#!/usr/bin/env bash
# Fabrication / boundary / mesh checks of the Iteration 4 design (batch_i4i, 31 Oct, after the external review):
# feed-board thickness, etch bias, solder launch, a 40 mm air box and a finer mesh. Results in results/i4i; the
# summary (fab_check_summary.py) is appended to the log at the end.
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
while tasklist | grep -qi ansysedt; do sleep 30; done
say "fab check: batch_i4i (8 runs)"
SYM_BATCH=batch_i4i "$EDT" -ng -RunScriptAndExit "$DIR/run_batch_i4.py"
say "batch_i4i done"
py -3.11 fab_check_summary.py 2>&1 | tee -a "$LOG"
