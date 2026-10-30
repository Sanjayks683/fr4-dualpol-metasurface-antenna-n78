#!/usr/bin/env bash
# Resume of the Iteration 4 chain after the laptop slept at 07:40 on 30 Oct (lid closed: the HFSS licence connection
# dropped and run i4d_s950_dx055 was lost). Waits for the running batch, re-runs the lost point, then continues.
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
hfss() { while tasklist | grep -qi ansysedt; do sleep 30; done; "$EDT" -ng -RunScriptAndExit "$1"; }
say "resume: waiting for the running batch (i4d_s950_dx067)"
while tasklist | grep -qi ansysedt; do sleep 30; done
say "step 1b: re-run i4d_s950_dx055";      SYM_BATCH=batch_i4d SYM_ONLY=i4d_s950_dx055 hfss "$DIR/run_batch_i4.py"
say "step 2: pick offset";                 py -3.11 pick_offset.py >> "$LOG" 2>&1 || { say "pick_offset FAILED - stop"; exit 1; }
say "step 3: far-field run";               hfss "$DIR/run_phase7_i4.py"
say "step 4: tolerances (batch_i4e)";       SYM_BATCH=batch_i4e hfss "$DIR/run_batch_i4.py"
say "step 5: mesh paths (batch_i4f)";       SYM_BATCH=batch_i4f hfss "$DIR/run_batch_i4.py"
say "chain done"
