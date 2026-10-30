#!/usr/bin/env bash
# Iteration 4 re-centred validation (30 Oct 18:10): the offset-long tolerance case of the -0.67 mm design (patch_dx
# -0.82) gave 56.3 dB isolation, and a fit over -0.52/-0.61/-0.67/-0.82 puts the optimum near -0.85 mm. This chain
# validates the -0.85 mm design: far field (results/phase7/i4_final_dx085), the 19 tolerance cases (batch_i4g) and the
# mesh paths (batch_i4h). The -0.67 mm results (i4e, phase7/i4_final) are kept.
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
hfss() { while tasklist | grep -qi ansysedt; do sleep 30; done; "$EDT" -ng -RunScriptAndExit "$1"; }
say "recentre: patch_dx -0.85 mm"
say "step R1: far-field run (i4_final_dx085)"; hfss "$DIR/run_phase7_i4.py"
say "step R2: tolerances (batch_i4g)";          SYM_BATCH=batch_i4g hfss "$DIR/run_batch_i4.py"
say "step R3: mesh paths (batch_i4h)";          SYM_BATCH=batch_i4h hfss "$DIR/run_batch_i4.py"
say "recentre chain done"
