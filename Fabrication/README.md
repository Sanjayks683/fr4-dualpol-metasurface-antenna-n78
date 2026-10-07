# Fabrication Package — Iteration 1 FR4 Dual-Polarized Patch Antenna (5G n78)

Everything needed to order, assemble and inspect the prototype. The board artwork is generated from `fr4_design_values.py`, the same file the HFSS model is built from, so the fabricated copper matches the simulated geometry exactly. It is checked against those values before release (see "Verification" below).

The defaults assume a JLCPCB-style standard 2-layer FR4 process and a generic SMA edge-launch connector. Both are easy to change (see "Adapting the package").

## Files

| File | Contents |
| :--- | :--- |
| `FeedBoard_gerbers.zip` | Feed board: top = ground plane with the two slots, bottom = the two feed lines and SMA ground pads, plus 8 plated vias |
| `PatchBoard_gerbers.zip` | Patch board: bottom = patch (29.25 × 27.00 mm); top copper intentionally empty |
| `MetasurfaceBoard_gerbers.zip` | Metasurface board: bottom = 3×3 cells (9.0 × 9.5 mm, 0.5 mm gaps); top copper intentionally empty |
| `FeedBoard\`, `PatchBoard\`, `MetasurfaceBoard\` | The same files unzipped: `.GTL/.GBL` copper, `.GTS/.GBS` solder mask, `.GTO/.GBO` silkscreen, `.GKO` outline, `-NPTH.DRL` / `-PTH.DRL` drill |
| `bill_of_materials.csv` | Boards, connectors, nylon hardware, shims, optional reflector |
| `assembly_drawing.png` / `.pdf` | Side section, top view and step-by-step assembly |
| `fabrication_preview.png` | All three boards rendered from the Gerber files |
| `fab_geometry.json` | The geometry written to the Gerbers, for reference |
| `generate_fabrication_files.py`, `verify_and_preview.py`, `make_assembly_drawing.py` | Generator, independent checker, drawing |

![Boards rendered from the Gerber files](fabrication_preview.png)

## Ordering

Upload each zip as a separate design. The same settings apply to all three boards:

| Setting | Value | Why |
| :--- | :--- | :--- |
| Base material | FR-4, standard Tg | The design was simulated and tolerance-checked for εr 4.2–4.6 |
| Layers | 2 | Patch and metasurface boards use only the bottom layer; the top copper file is empty on purpose |
| Dimensions | 70 × 70 mm, one 2 mm corner chamfer | The chamfer is the orientation key |
| Thickness | **0.8 mm** | Thickness of all three boards in the simulation |
| Outer copper | 1 oz (35 µm) | As in the hardware model |
| Surface finish | HASL lead-free (ENIG acceptable) | Bare copper is exposed everywhere |
| Solder mask | **None.** The mask files are fully open, so no mask is applied. | The antenna was simulated with bare copper; mask on the patch and cells would load them slightly |
| Silkscreen | White | Board names and port labels, placed away from all copper |
| Quantity | 5 of each | Minimum order; enough for two antennas plus spares |
| Order number | Remove, or print it on the silkscreen side away from copper | Ink on the patch or cells would load them slightly |

Note the εr the manufacturer states for its FR4. The design keeps full n78 coverage across εr 4.2–4.6.

## Assembly

![Assembly drawing](assembly_drawing.png)

In short:
- **Orientation:** feed board ground side up; patch and metasurface boards copper side down; all chamfers on the same corner.
- **Gaps:** 4.0 mm and 4.5 mm nylon spacers, each within ±0.25 mm (checked with calipers).
- **Fasteners:** nylon M3 screws and nuts.
- **Connectors:** SMA edge jacks soldered on the −x edge (port 1, x-polarization) and the +y edge (port 2, y-polarization).

The design was re-tuned on the hardware model so that ordinary spacers are good enough: at ±0.25 mm of ground-to-patch spacer error, port 1 still keeps 1.5 dB of margin (`Iteration_1_FR4\prefab_check\port1_retune\`). **Do not use metal standoffs, screws or nuts.**

## Inspection on receipt

1. Patch: 29.25 × 27.00 mm ± 0.1 mm (calipers).
2. Metasurface cells: 9.0 × 9.5 mm; gaps 0.5 mm (magnifier or microscope; the gaps must be clean through to the FR4).
3. Slots: 1.5 mm wide; slot 1 is 17.25 mm long with 2 mm end arms, slot 2 is 21.5 mm long.
4. Board thickness: 0.8 mm ± 0.08 mm.
5. Feed lines: 1.53 mm wide. A line narrower than about 1.45 mm points to over-etching; note it, because it raises the line impedance slightly.

## How the package differs from the HFSS hardware model

All differences are small and lie outside the strong-field region:
- **Corner chamfer:** a 2 mm chamfer at the (+x, +y) corner.
- **Copper keep-back:** copper is pulled back 0.25 mm from the board edges, a standard fab rule. The SMA pin overlaps 2 mm of the trace, so the launch is unaffected.
- **SMA ground pads:** two 1.5 × 3.5 mm pads per port, 1.0 mm from the trace, each with two vias to the ground plane. The hardware model's connector touched only the top ground.
- **Screw clearance:** 3.8 mm diameter in the ground plane, against 3.2 mm in the model.
- **Silkscreen:** a thin ink layer near the board edges, at least 11 mm from the patch and cells and at least 2.5 mm from any copper.

## Verification

`verify_and_preview.py` parses the Gerber and drill files back, independently of the generator, and checks them against values computed directly from `fr4_design_values.py`:
- **Copper areas:** exact geometric areas of every copper layer, which must agree within 0.05 mm². For example, the patch is 789.75 mm² and the metasurface cells total 769.50 mm².
- **Feature edges:** 0.01 mm either side of every slot, feed-line, stub, patch and cell edge.
- **Drill files:** hole positions and sizes.
- **Solder mask:** fully open on both sides.

Current result: **all 78 checks pass.**

## Adapting the package

- **Connector:** set `SMA_PAD_W`, `SMA_PAD_L` and `SMA_PAD_OFFSET` in `generate_fabrication_files.py` to the chosen connector's recommended footprint.
- **Manufacturer rules:** `EDGE_CLEAR`, `HOLE_CU_CLEAR_D` and `VIA_*` set the copper keep-back, hole clearance and via sizes.
- **Design changes:** after any change to `fr4_design_values.py`, regenerate and re-check:

```cmd
py -3.11 Fabrication\generate_fabrication_files.py
py -3.11 Fabrication\verify_and_preview.py
py -3.11 Fabrication\make_assembly_drawing.py
```
