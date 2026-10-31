#!/usr/bin/env bash
# Re-run the one i4g tolerance case lost at 01:32 on 31 Oct (hf3d exit 259, licence connection dropped).
EDT="/s/ANSYS Inc/ANSYS Student/v252/AnsysEM/ansysedtsv.exe"
DIR="C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching"
LOG="$DIR/results/overnight.log"
cd "$DIR" || exit 1
say() { echo "[$(date '+%m-%d %H:%M')] $*" | tee -a "$LOG"; }
while tasklist | grep -qi ansysedt; do sleep 30; done
say "re-run i4g_h375_pa_short"
SYM_BATCH=batch_i4g SYM_ONLY=i4g_h375_pa_short "$EDT" -ng -RunScriptAndExit "$DIR/run_batch_i4.py"
say "re-run done"
