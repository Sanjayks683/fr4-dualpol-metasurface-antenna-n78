# Release validation of the final design with the corrected multi-frequency adaptive setup (audit_20261018).
# One AEDT instance at a time: the Student licence has a single seat. p8_final (the nominal design with far fields)
# is run first on its own:  $env:SYM_ONLY = 'p8_final'; & $EDT -ng -RunScriptAndExit run_phase7.py
# This script then runs, in order of importance:
#   batch_g1         ablation (base, mirror cable only, offset only) + the three weakest tolerance cases
#   p8_final_refl15  15 mm reflector with far fields
#   batch_g2         round-conductor check + the remaining tolerance cases
#   p8_final_refl10  10 mm reflector with far fields
$EDT = "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe"
$HERE = "C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry"

function Run-Phase7($name) {
    $env:SYM_ONLY = $name
    & $EDT -ng -RunScriptAndExit "$HERE\run_phase7.py" | Out-Null
}
function Run-Batch($batch) {
    $env:SYM_ONLY = ""
    $env:SYM_BATCH = $batch
    & $EDT -ng -RunScriptAndExit "$HERE\run_batch.py" | Out-Null
}

Run-Batch "batch_g1"
Run-Phase7 "p8_final_refl15"
Run-Batch "batch_g2"
Run-Phase7 "p8_final_refl10"
"RELEASE VALIDATION DONE $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
