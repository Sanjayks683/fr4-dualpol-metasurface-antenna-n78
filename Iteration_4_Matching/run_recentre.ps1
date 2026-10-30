# Runs run_recentre.sh while asking Windows to keep the system awake (per-process request, released on exit;
# no power setting is changed). A closed lid still sleeps the laptop.
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$null = [W.P]::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
try { & "C:\Program Files\Git\usr\bin\bash.exe" --login "C:/Users/Slegion/Documents/Ansoft/Iteration_4_Matching/run_recentre.sh" }
finally { $null = [W.P]::SetThreadExecutionState([uint32]2147483648) }   # ES_CONTINUOUS: release
