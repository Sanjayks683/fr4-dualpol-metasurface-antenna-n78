# Port-1 Re-Tune on the Hardware Model

> **Historical.** This re-tune applied to the original edge feed (microstrip from the board edges, edge-launch SMA). The design now uses the coax feed (`..\..\coax_feed\`), which was tuned for the same ±0.25 mm spacer robustness. The study is kept because it set the robustness criterion and showed that the stub is the right lever.

In the hardware model (SMA connectors, copper, nylon standoffs), port 1 had only 1.6 dB of matching margin. A ±0.25 mm error in the ground-to-patch spacer cut that to 0.45–0.53 dB, so the spacers had to be held to ±0.1 mm. This study re-tuned port 1 on the hardware model itself, before the boards are ordered, so that ordinary off-the-shelf spacers are good enough.

## Diagnosis

The port-1 response was too concentrated: −19.7 dB at mid-band but only −12.3 / −11.6 dB at the band edges. A spacer error shifts the response, and one edge or the other drops.

The equivalent circuit (`..\..\circuit_model\`) identifies the remedy. The open stub's capacitance sets the series resonance, so a shorter stub moves it away from the patch resonance and widens the double-tuned loop: it trades depth at mid-band for margin at the edges.

## Round 1: nominal spacer (4.00 mm)

| Change | S11 at 3.3 / 3.8 GHz | Worst in n78 | Deepest | Isolation |
| :--- | :---: | :---: | :---: | :---: |
| Before (stub 5.0 mm) | −12.28 / −11.63 dB | −11.63 dB | −19.71 dB | 41.3 dB |
| Stub 4.7 mm | −13.12 / −12.28 dB | −12.28 dB | −16.86 dB | 42.7 dB |
| **Stub 4.5 mm** | **−12.90 / −12.69 dB** | **−12.69 dB** | −15.14 dB | 41.0 dB |
| Slot 1 17.5 mm | −11.68 / −11.85 dB | −11.68 dB | −19.08 dB | 41.9 dB |
| Slot 1 17.5 mm + stub 4.7 mm | −12.19 / −12.89 dB | −12.19 dB | −16.38 dB | 41.5 dB |
| Slot 1 17.75 mm + stub 4.5 mm | −11.31 / −13.44 dB | −11.30 dB | −14.71 dB | 41.8 dB |
| Patch 29.0 mm + stub 4.7 mm | −12.56 / −13.40 dB | −12.56 dB | −17.50 dB | 42.2 dB |

The stub is the lever, as the circuit predicted. A longer slot, which means more coupling, does not help on its own.

## Round 2: robustness to the spacer (3.75 and 4.25 mm)

| Design | Spacer 3.75 mm | 4.00 mm | 4.25 mm | Worst over ±0.25 mm |
| :--- | :---: | :---: | :---: | :---: |
| Before (stub 5.0 mm) | −10.53 dB | −11.63 dB | −10.45 dB | −10.45 dB |
| **Stub 4.5 mm (adopted)** | **−11.55 dB** | **−12.69 dB** | **−11.75 dB** | **−11.55 dB** |
| Patch 29.0 mm + stub 4.7 mm | −11.08 dB | −12.56 dB | −12.19 dB | −11.08 dB |

Two refinements were also solved at the nominal spacer:
- **Stub 4.4 mm** (−12.76 dB) is no better than 4.5 mm and sits closer to where the two resonances separate.
- **Patch 29.0 mm with stub 4.5 mm** is better at the nominal spacer (−13.13 dB). However, it shifts the response upward, which hurts the 3.75 mm spacer case, already the limiting one (the patch 29.0 mm + stub 4.7 mm pair shows the same effect). The plain 4.5 mm stub is balanced between the two spacer extremes, which is what robustness needs.

![Before and after](retune_before_after.png)

## Decision

**`stub1_l` changes from 5.0 to 4.5 mm; nothing else changes.**
- **Port 1 margin:** the worst case under ±0.25 mm spacer error improves from −10.45 to −11.55 dB (0.45 → 1.55 dB of margin).
- **Spacer tolerance:** ±0.25 mm is now acceptable instead of ±0.1 mm.
- **Unaffected:** port 2 and isolation are essentially unchanged.

After the change, every study was re-run so that all reported results describe the adopted design:
- the design model and its variants;
- the hardware models;
- the assembly-tolerance and manufacturing-tolerance studies;
- the finer-mesh check;
- the circuit-model validation.

The fabrication files were regenerated and re-verified.

## Files

- `runs\`: Touchstone and convergence files of every run; `before_h1_*.s2p` are the pre-re-tune spacer cases from `..\assembly_tolerance\` (stub 5.0 mm).
- `retune_summary.csv`, `retune_before_after.png`: from `make_retune_summary.py`.
