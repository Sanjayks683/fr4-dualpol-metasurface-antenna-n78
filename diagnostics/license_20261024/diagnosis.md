# HFSS Student license diagnosis — 24 October 2026

Observed error: "Maximum licensed number of demo users already reached."
Feature denied: elec_solve_hfss at 12:43:12 and 12:46:48.

Cause: the earlier desktop PID 63312 and supervisor PID 35156 had exited, but their MPI solver children and licensing client PID 32660 remained. The licensing client continued heartbeats for the old solver checkout through 12:50:46. The old solve files had stopped updating at 12:41:03.

Action: terminated orphan hf3d PID 37680. Its remaining MPI solver tree and old licensing client then exited automatically. Confirmed only the user's current desktop PID 20528 and its licensing client PID 2752 remained. The current antenna project, unsaved edits, and saved simulation results were not changed.

Verification limit: a standalone ansysli_util checkout test could not initialize its licensing service, so it does not establish whether the embedded Student solver can now check out. The prepared cavity smoke-test script was not executed. A fresh Analyze in the existing desktop is still required to confirm recovery. Historical red messages may remain visible until new analysis messages are generated.

No license files, installation settings, system clock, or antenna geometry were changed.
