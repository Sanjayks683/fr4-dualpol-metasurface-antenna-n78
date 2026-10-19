# Paper checks on the released design (single Student seat: one AEDT run at a time).
#   1. export_discrete_p9.py: S-parameters of p9_final's discrete sweep (no solve)
#   2. batch_g6: mesh-path study of the nominal isolation + four-way ablation at the 6.0 mm stub
$EDT = "S:\ANSYS Inc\ANSYS Student\v252\AnsysEM\ansysedtsv.exe"
$HERE = "C:\Users\Slegion\Documents\Ansoft\Iteration_3_Symmetry"
& $EDT -ng -RunScriptAndExit "$HERE\export_discrete_p9.py" | Out-Null
$env:SYM_ONLY = ""; $env:SYM_BATCH = "batch_g6"
& $EDT -ng -RunScriptAndExit "$HERE\run_batch.py" | Out-Null
"PAPER CHECKS DONE $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
