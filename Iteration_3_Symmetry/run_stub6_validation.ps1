# Release validation of the final design after the port-1 stub retune (stub1_l 6.0 mm), corrected setup.
# One AEDT instance at a time (single Student seat). g3 already holds nominal, thin spacer, er 4.2 and both together.
$EDT = "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe"
$HERE = "C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry"
function Run-Phase7($name) { $env:SYM_ONLY = $name; & $EDT -ng -RunScriptAndExit "$HERE\run_phase7.py" | Out-Null }
function Run-Batch($batch) { $env:SYM_ONLY = ""; $env:SYM_BATCH = $batch; & $EDT -ng -RunScriptAndExit "$HERE\run_batch.py" | Out-Null }
Run-Phase7 "p9_final"
Run-Batch "batch_g4"
Run-Phase7 "p9_final_refl15"
Run-Phase7 "p9_final_refl10"
"STUB6 VALIDATION DONE $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
