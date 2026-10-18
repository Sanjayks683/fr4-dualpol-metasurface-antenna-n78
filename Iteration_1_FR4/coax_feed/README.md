# Coax Feed: Short Microstrip, Semi-Rigid Coax Under the Feed Board

> **Solver accuracy (added 17 October 2026, corrected 18 October 2026).** The values in this document come from HFSS solutions with first-order elements and a mesh adapted at 3.5 GHz. With second-order elements and the mesh adapted across n78 (3.3, 3.55 and 3.8 GHz, two converged passes), the hardware model gives 48.4 dB isolation, against 43–47 dB here, so 43–48 dB across solver settings. (The note of 17 October gave about 36 dB; that came from a solver-setup error found by a review on 18 October.) Second-order elements give about 2.5 points less radiation efficiency (86–90% in the hardware model) and 0.1–0.25 dB less gain. Match, bandwidth and patterns agree within about 1 dB. Details: [Iteration_3_Symmetry/README.md](../../Iteration_3_Symmetry/README.md), "Release validation". The prototype measurement decides.

The original feed ran 50 Ω microstrip from the board edges to the slots: 35 mm for port 1 and 26 mm for port 2. On 0.8 mm FR4 (tan δ = 0.02) that line loses about 0.13 dB/cm at 3.5 GHz. The line alone therefore cost 0.45 dB on port 1 and 0.33 dB on port 2, roughly half of all the antenna's loss.

The slots must stay on the x = 0 symmetry plane, because that is what isolates the ports. So the feeds cannot be shortened by moving the slots, and edge connectors cannot sit closer. A vertical SMA does not fit either: the traces are on the underside of the feed board, so the connector's flange would sit on the trace. The other side is the ground plane, facing the patch across a 4 mm gap.

The coax feed keeps the edge connection but replaces most of each line:
- **Coax:** a 0.086 in semi-rigid coax (2.2 mm OD, PTFE) per port, lying flat on the underside of the feed board.
- **Ground strip:** each coax is soldered along a 3.0 mm bottom-layer strip, stitched to the ground plane by vias every 4 mm. The vias carry the coax return current to the ground plane at the junction, and they stop the FR4 between the shield and the ground plane from resonating.
- **Junction:** the shield ends 1 mm before the trace; the bare centre conductor bends up onto the trace start.
- **Microstrip:** only the last 9.5 mm (port 1) and 5 mm (port 2) run on FR4.

## Result (hardware model: copper, nylon standoffs, 10 mm of connector or cable beyond each board edge)

| Hardware model | Edge feed (before) | **Coax feed (adopted)** |
| :--- | :---: | :---: |
| Worst S11 / S22 in n78 | −12.69 / −16.42 dB | −12.13 / −16.87 dB |
| −10 dB band, port 1 / port 2 | 3.070–3.920 / 3.125–4.065 GHz | 3.135–3.985 / 3.175–4.110 GHz |
| Worst port-1 match at a ±0.25 mm spacer error | −11.55 dB | −11.31 dB |
| Minimum isolation | 41.0 dB | **43.3 dB** |
| Radiation efficiency, port 1 / port 2 | 80.7–84.6 / 84.3–86.3% | **89.0–92.2 / 90.2–92.7%** |
| Peak realized gain, port 1 / port 2 | 8.03–8.43 / 8.03–8.79 dBi | **8.29–8.60** / 7.92–8.78 dBi |
| Broadside XPD (worst port) | 33.1 dB | **38.5 dB** |
| Front-to-back ratio | 10.9–13.8 dB | 8.7–12.4 dB |
| With the 15 mm reflector: gain / F/B | 8.16–9.09 dBi / 16.4–35.4 dB | **8.57–9.42 dBi** / 16.5–27.3 dB |

![Edge feed vs coax feed](feed_before_after.png)

- **Efficiency:** up by 6–9 percentage points on both ports, as the line-loss estimate predicted. Most of the remaining loss is in the FR4 under the patch and in the copper.
- **Isolation:** the long port-1 trace was the main break in the x = 0 symmetry. Replacing most of it with a shielded coax raises the design-model isolation from 41.5 to 46.3 dB, and the hardware model's from 41.0 to 43.3 dB.
- **Match:** the lossy line had been hiding about 0.5–0.9 dB of port-1 mismatch. Without it, port 1 is 0.6 dB shallower at the nominal spacer and 0.24 dB shallower in the worst spacer case. It stays inside −10 dB everywhere.
- **Gain:** port 1 gains 0.16–0.28 dB. Port 2 is unchanged within ±0.11 dB, because the coax lies along its E-plane and carries some current behind the ground plane (next section).

## The coax transition and how it was matched

The first coax-fed model (8 mm microstrip on both ports, no other change) confirmed the efficiency gain: 80.7–86.3% → 89.5–92.0%. It also broke port 1's match (worst −8.3 dB). De-embedding the coax showed why: the bent-up centre conductor adds **about 1 nH in series** (+j20 Ω at 3.5 GHz) on both ports.

The tuning then ran on the hardware model (`runs\`, summarized in `tuning_summary.csv`):

| Round | What changed | Best port-1 worst case in n78 |
| :--- | :--- | :---: |
| u1 | 4 / 5 mm microstrips, launch pads 4–6 mm wide, stub 1 4.0–5.0 mm | −10.74 dB |
| u2 | Port-1 junction at 10 mm, stubs 6.0–7.0 mm (first launch fit) | −11.30 dB |
| u3 | Stubs 5.0–5.25 mm, pads 2–3 mm (joint launch fit) | −12.10 dB, but −10.3 dB with a 3.75 mm spacer |
| u4 | 9.5 mm junction, stub 1 5.5 mm, no port-1 pad (robust optimum) | −12.13 dB; −11.35 / −11.31 dB at 3.75 / 4.25 mm |

`launch_model.py` reproduces the tuning. It fits a lumped launch model to all 15 nominal-spacer runs (rms reflection error 0.012). The model is coax → series 1.04 nH + 1.6 Ω → pad capacitance → microstrip → slot-plane impedance, with the stub as an exact line. It then extracts how the slot-plane impedance shifts for a ±0.25 mm spacer error, and searches junction distance, stub and pad for the best worst case over the nominal, thin and thick spacer.

Two findings shaped the design:
- **A launch pad works only on the right side of the inductance.** A pad sits between the transition's inductance and the slot, so it lowers the resistance the coax sees. Port 1's loop was already centred near 30 Ω, so pads made it worse. A longer microstrip (9.5 mm) rotates the loop so that the series inductance brings it back to 50 Ω. Port 2's loop sits higher, and a 2.5 mm pad helps it.
- **The thin spacer is the limiting case.** A 3.75 mm spacer raises the slot-plane resistance near 3.3–3.4 GHz by up to 10 Ω. The robust choice gives up 0.2 dB of nominal match to hold −11.3 dB in all three spacer cases.

## What the coax costs

- **Front-to-back ratio:** the coax lies behind the ground plane, where the slots radiate backwards, and it continues 10 mm past each edge. Port 2's F/B drops by about 2 dB. A run with only 1 mm of coax beyond the edge recovered 0.8 dB of it (`check_runs\diag_ext1*`). The real cable's routing matters as much, so the measurement plan says to keep the cables flat on the underside and lead them away behind the antenna.
- **Directivity:** the edge-launch SMA body (6.35 mm square, at the board edge) acted as a small ground-plane extension and added up to 0.45 dB of directivity in the edge-fed hardware model. The coax adds less, so realized gain rises by less than the efficiency.

## Files

| File | Contents |
| :--- | :--- |
| `runs\u1_*` … `u4_*` | Hardware-model tuning runs (Touchstone + convergence) |
| `check_runs\` | The first coax check (design model with the port at the 8 mm junction; hardware model with 8 mm feeds) and the 1 mm protrusion diagnostic |
| `edge_feed_hardware_model\` | The complete edge-fed hardware-model result, kept as the "before" reference |
| `launch_model.py`, `launch_model_results.json` | Launch fit and robust search |
| `make_feed_summary.py` | `feed_before_after.png`, `feed_summary.csv`, `tuning_summary.csv` |
