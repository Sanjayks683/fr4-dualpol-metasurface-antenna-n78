# Measurement Plan — Iteration 1 FR4 Prototype

This plan says how to measure the prototype and what result to expect. It also says what to do when a measurement disagrees with the simulation.

Every expected value comes from the **hardware model** (`..\prefab_check\`), which includes the SMA connectors, copper loss and nylon standoffs. Compare measurements with it, not with the idealized design model. Any remaining difference then points to the prototype rather than to simplifications in the simulation.

## 1. Equipment

| Needed for | Item |
| :--- | :--- |
| S-parameters (essential) | 2-port vector network analyser covering at least 2.5–4.5 GHz; SMA calibration kit (SOLT); two phase-stable SMA cables; SMA torque wrench (0.9 N·m) |
| Assembly check | Digital calipers (0.01 mm), the shims from the parts list |
| Gain and patterns | Anechoic chamber with a positioner and a standard gain horn covering 3.3–3.8 GHz, **or** a second prototype for the two-antenna method (section 5) |
| Port termination | 50 Ω SMA load, for the port not being measured during pattern and gain tests |

## 2. Before measuring

1. Inspect the boards and assemble them as in [../../Fabrication/README.md](../../Fabrication/README.md).
2. Measure the gap between the feed board and the patch board at all four corners: 4.00 ± 0.25 mm is acceptable (the design was re-tuned for this tolerance), ±0.1 mm is better. Measure the patch-to-metasurface gap: 4.50 ± 0.25 mm. Record all eight values.
3. Photograph the assembly from the top and from the side, and the solder joints of both connectors. A connector joint that is lopsided or bulky on port 2 breaks the x = 0 symmetry, which costs isolation.

## 3. S-parameters

**Network analyser settings:**
- 2.5–4.5 GHz, 1601 points (1.25 MHz step);
- IF bandwidth 1 kHz;
- source power −5 to 0 dBm;
- 4 averages.

**Calibration:** full 2-port SOLT at the ends of the cables, with the cables already in their measurement positions. Check it with the load: |S11| below −40 dB.

**Setup:**
- Rest the antenna, aperture facing up, on a foam block at least 30 cm above the bench, with nothing metallic within 50 cm.
- Run both cables straight back and away from the aperture. Lay absorber over them if you have it.
- The off-axis cross-polarization in the hardware model is sensitive to metal near the port-1 connector, and a cable there behaves the same way.

**Sequence:**
1. Measure the full 2-port and save Touchstone as `data\antenna.s2p` (MA or RI format).
2. Move each cable about 10 cm and measure again (`antenna_cablemove.s2p`). |S21| changing by more than 2 dB means the cables are part of what you are measuring.
3. Disconnect, reconnect with the torque wrench, and measure again (`antenna_repeat.s2p`) to check repeatability.

**Expected results:**

| Quantity (3.3–3.8 GHz) | Pass | Simulated (hardware model) | Simulated spread under assembly tolerances |
| :--- | :---: | :---: | :---: |
| Worst S11 | ≤ −10 dB | −12.69 dB | −11.55 to −12.89 dB |
| Worst S22 | ≤ −10 dB | −16.42 dB | −14.88 to −18.96 dB |
| Minimum isolation (−S21) | ≥ 30 dB | 41.0 dB | 39.0 to 42.2 dB |
| Port 1 −10 dB band | covers 3.3–3.8 GHz | 3.070–3.920 GHz | lower edge 3.065–3.090 GHz, upper edge 3.900–3.980 GHz |

Port 1's match is deliberately flat (about −12.7 to −15 dB across the band) rather than one deep dip.

Published prototypes typically lose 4–7 dB of isolation between simulation and measurement, so 34–39 dB would be a normal result. Below 30 dB, something is wrong (section 6).

Then run:
```cmd
py -3.11 Iteration_1_FR4\measurement\compare_measured.py
```
It plots the measurement against the simulation and the tolerance spread, checks the pass limits, and estimates how far port 1 has shifted.

## 4. Retuning port 1

Port 1 is the most sensitive port, and the ground-to-patch spacer is its tuning control. A thicker spacer moves port 1's response down by about 16 MHz per 0.1 mm; a thinner one moves it up. `compare_measured.py` measures the shift by overlaying the whole |S11| curve on the simulation and turns it into a suggested spacer change. On simulated test cases it recovered planted spacer errors of ±0.15 and ±0.25 mm to within 0.01 mm.

1. First check that the measured spacer heights explain the shift. If they don't, the FR4 permittivity probably differs from 4.4. Port 2 is the better indicator of that: at εr 4.6 its S22 minimum moved down by about 30 MHz in the tolerance study, and at εr 4.2 it moved up by about 45 MHz. Both ports kept full coverage across εr 4.2–4.6.
2. Shim in steps of 0.1 mm, using the same shim at all four corners, and re-measure after each step.
3. Stop when both band edges are inside −10 dB. Port 2 moves much less, but check it each time.

## 5. Gain and radiation patterns

**In an anechoic chamber:**
- **Distance:** the far-field distance 2D²/λ is about 0.25 m (D ≈ 99 mm, the board diagonal). Use 1 m or more.
- **Termination:** terminate the port not being measured with the 50 Ω load.
- **Gain:** use the comparison (gain-transfer) method against the standard gain horn, at 3.3–3.8 GHz in 0.1 GHz steps: G_AUT = G_horn + P_AUT − P_horn (dB). Save as `data\gain_P1.csv` and `gain_P2.csv` (columns `freq_GHz, gain_dBi`).
- **Patterns:** measure co- and cross-polarization by rotating the source horn 90° between the two, in 2–5° steps, at 3.3, 3.5 and 3.8 GHz.
  - Port 1 (x-pol): E-plane is the x–z plane, H-plane is the y–z plane.
  - Port 2 (y-pol): E-plane is the y–z plane, H-plane is the x–z plane.
  - Save each cut as `data\pattern_P1_E_3.5.csv` and so on (columns `angle_deg, co_dB, cross_dB`).

**Without a chamber (two-antenna method):**
- Build two identical prototypes; the board order covers two.
- Face them boresight to boresight at R ≥ 1 m, co-polarized, in an open area away from walls. Use the network analyser's time gating if it has it.
- With both antennas identical, each one's realized gain is

  G = ½ [ |S21|_dB − 20·log10( λ / (4πR) ) ].

- Repeat per port and per frequency.

**Expected results (hardware model):**

| Frequency (GHz) | 3.3 | 3.4 | 3.5 | 3.6 | 3.7 | 3.8 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| P1 broadside realized gain (dBi) | 8.01 | 8.19 | 8.34 | 8.42 | 8.41 | 8.27 |
| P2 broadside realized gain (dBi) | 7.99 | 8.25 | 8.42 | 8.57 | 8.68 | 8.70 |
| P1 / P2 directivity (dBi) | 9.02 / 8.85 | 9.15 / 9.06 | 9.26 / 9.21 | 9.34 / 9.33 | 9.41 / 9.42 | 9.45 / 9.47 |

| Pattern quantity | Expected value |
| :--- | :--- |
| Half-power beamwidth (E-plane / H-plane) | 52–54° / 70° at 3.5 GHz |
| Front-to-back ratio | 10.9–13.8 dB (16.4–35.4 dB with the reflector) |
| Broadside cross-pol | ≥ 33 dB below co-pol; the chamber's own cross-pol floor is often around 30 dB |

**Efficiency.** Correct the measured gain for mismatch, G = G_realized / (1 − |S_ii|²), and divide by the simulated directivity in the table. Simulated radiation efficiency is 81–86%. A ±1 dB gain uncertainty makes this estimate uncertain by about ±25%, so report it as indicative. The Wheeler-cap method is simplest for single-resonance antennas; this antenna has two resonances per port, so cap results need care.

## 6. Troubleshooting

| Symptom | Likely cause | Check |
| :--- | :--- | :--- |
| Both ports shifted down together | FR4 εr above 4.4, or both gaps too large | Spacer measurements; the board maker's εr |
| Port 1 shifted, port 2 nearly unchanged | Ground-to-patch spacer, or patch length after etching | Calipers on the gaps and the patch (29.25 mm along x) |
| Neither port matched, response narrow | Metasurface board missing or flipped, or a board rotated 90° | Chamfers aligned; patch and cell copper facing down |
| Isolation below 30 dB | Cable coupling; lopsided port-2 solder joint; metal near the antenna; a board misassembled | Move the cables (step 2 of the sequence); inspect the joints; re-check the assembly |
| Ripple on S11 or S22 | Calibration, connector or cable reflections | Re-calibrate; torque the connectors; try other cables |
| Measured gain 2–3 dB low across the band | Measurement setup more likely than the antenna | Horn gain table, cable losses, alignment, polarization |

## 7. What to record

- Analyser model, calibration kit, cable type, date.
- The eight gap measurements and any shims added.
- Photos of the assembly and both connector joints.
- The FR4 permittivity stated by the board maker.
- All `.s2p` and `.csv` files in `data\`, plus the output of `compare_measured.py`.
