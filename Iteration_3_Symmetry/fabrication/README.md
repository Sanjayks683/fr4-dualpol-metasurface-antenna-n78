# Side-by-side (A/B) test boards

These boards let one prototype measure the main design and the Iteration 3 changes on the same fixture and cables. The simulations could not settle how much the changes help (see `..\README.md`, "Review response"), so the measurement decides.

The main design's fabrication package in `..\..\Fabrication\` is unchanged and still complete on its own.

These A/B boards retain the **5.5 mm port-1 stub** used by the four-way ablation. The final production board in `..\production\` has the retuned 6.0 mm stub; use that package to build the released design.

## What to order

| Board | Source | Quantity | What differs from the main design |
| :--- | :--- | :---: | :--- |
| **FeedBoard_Dummy** | `FeedBoard_Dummy_gerbers.zip` (this folder) | 5 (fab minimum) | One extra bottom-layer ground strip (3 mm wide) with 6 stitching vias, the exact mirror of port 1's coax strip about x = 0 |
| PatchBoard | `..\..\Fabrication\PatchBoard_gerbers.zip` | 5 | None |
| **PatchBoard_Offset** | `PatchBoard_Offset_gerbers.zip` (this folder) | 5 | Printed patch shifted 0.45 mm toward −x; outline and holes unchanged. Marked "PATCH BOARD B" on top. |
| MetasurfaceBoard | `..\..\Fabrication\MetasurfaceBoard_gerbers.zip` | 5 | None |
| FeedBoard (optional) | `..\..\Fabrication\FeedBoard_gerbers.zip` | 5 | None; a pure baseline, to confirm the unused dummy strip changes nothing |

Use the same order settings as the main package (`..\..\Fabrication\README.md`): 0.8 mm FR4, 1 oz copper, no solder mask on copper.

**Extra part: the dummy coax.** Use a **solid copper rod, 2.2 mm diameter, about 35 mm long**: 24.5 mm along the strip plus 10 mm past the board edge, mirroring port 1's cable as modelled. A piece of the same 0.086 in semi-rigid coax also works, but **only with both ends soldered shut**. An open-ended 35 mm PTFE-filled offcut has an internal half-wave resonance near 3.0 GHz, close to the band.

## Assembly

1. Build exactly as the main design (`..\..\Fabrication\README.md`), using **FeedBoard_Dummy** and leaving its extra strip bare for now.
2. Measure configurations A and C, swapping only the patch board.
3. Solder the dummy along its strip exactly as port 1's coax shield is soldered on the other side: centred on the strip and filleted along its length.
4. Measure configurations B and D.

| Configuration | Feed board | Dummy coax | Patch board | Equivalent simulation |
| :---: | :--- | :---: | :--- | :--- |
| A | FeedBoard_Dummy | off | PatchBoard | main design |
| B | FeedBoard_Dummy | on | PatchBoard | dummy only |
| C | FeedBoard_Dummy | off | PatchBoard_Offset | offset only |
| D | FeedBoard_Dummy | on | PatchBoard_Offset | candidate |

## Measuring isolation fairly

- **Measure the leakage floor first:** with the cables in their measurement positions, terminate both in matched loads and record S21. It must sit at least 15 dB below the isolation you expect to measure (aim for −75 dB or lower), or the result is the floor, not the antenna.
- **Keep everything else fixed:** the same two cables, routed the same way, at the same torque and in the same place in the room. Only the patch board or the dummy changes between A, B, C and D. Photograph the cable routing.
- **Repeat each configuration twice,** disassembling and reassembling in between. The spread between repeats is the assembly uncertainty; a difference between configurations smaller than that spread is not significant.
- Use the main measurement plan (`..\..\Iteration_1_FR4\measurement\README.md`) for match, gain and patterns, and `compare_measured.py` to compare with simulation.

## Files

| File | What it is |
| :--- | :--- |
| `generate_ab_boards.py` | Writes the two boards, reusing the main generator unchanged. Candidate values come from `..\sym_design_values.py` and `..\candidate_design.py`. |
| `verify_ab_boards.py` | Reads the written Gerber and drill files back and compares them with the main boards. Current result: 11/11 checks pass (strip and vias are the exact mirror of port 1's, nothing else changed, patch shifted −0.45 mm, holes unchanged). |
| `ab_boards_preview.png` | The new copper (orange) over the main boards' copper (grey). |
| `ab_geometry.json` | Geometry of the two boards. |
| `FeedBoard_Dummy\`, `PatchBoard_Offset\`, `*_gerbers.zip` | Gerber X2 and Excellon files, ready to upload. |
