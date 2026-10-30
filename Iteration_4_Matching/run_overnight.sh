#!/usr/bin/env bash
# Iteration 4 overnight chain (one HFSS instance at a time, Student licence):
#   1. batch_i4d: patch-offset fine-tune of candidate i4c_s950 (2 runs)
#   2. pick_offset.py: final offset; writes batch_i4e (19 tolerance cases), batch_i4f (mesh paths), far-field variant
#   3. run_phase7_i4.py: far-field run of the final design (gain, efficiency, patterns)
#   4. batch_i4e: tolerance / as-built cases      5. batch_i4f: mesh-path study
# The released design is never opened. Log: results/overnight.log
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
hfss() { while tasklist | grep -qi ansysedt; do sleep 30; done; "$EDT" -ng -RunScriptAndExit "$1"; }
say "chain start"
say "step 1: offset fine-tune (batch_i4d)";  SYM_BATCH=batch_i4d hfss "$DIR/run_batch_i4.py"
say "step 2: pick offset";                   py -3.11 pick_offset.py >> "$LOG" 2>&1 || { say "pick_offset FAILED - stop"; exit 1; }
say "step 3: far-field run";                 hfss "$DIR/run_phase7_i4.py"
say "step 4: tolerances (batch_i4e)";         SYM_BATCH=batch_i4e hfss "$DIR/run_batch_i4.py"
say "step 5: mesh paths (batch_i4f)";         SYM_BATCH=batch_i4f hfss "$DIR/run_batch_i4.py"
say "chain done"
