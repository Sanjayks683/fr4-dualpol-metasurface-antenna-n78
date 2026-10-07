# Equivalent-Circuit Model (Iteration 1, FR4)

This folder explains why each port covers all of n78, using a compact circuit fitted to HFSS and then tested against 12 separate HFSS runs. Each run changes one dimension of the **analysis model**: the antenna fed by microstrip from the board edges, with lumped ports there and stubs of 4.5 mm (port 1) and 3.5 mm (port 2). That is the design before the coax feed (`..\coax_feed\`).

The circuit describes the slot-plane impedance, which does not depend on how the microstrip is fed, so it holds for the coax-fed design too. The coax feed changes only what is connected in front of the slot plane: a shorter microstrip, the coax transition and longer stubs (5.5 / 3.75 mm). `circuit_model.py` reads `hfss_runs\c2_ref.s2p` and the c2 perturbations, not the current design files.

## Model

The 50-Ω feed line is removed from the simulated port impedance first: 35 mm for port 1, 26 mm for port 2. This places the reference plane at the slot centre, where the physics is local. The impedance there is modelled as

Z(f) = −j·Z0·cot(β·(l_stub + Δl)) + j·2πf·L0 + Σ R_k / (1 + j·Q_k·(f/f_k − f_k/f)),  k ∈ {patch, slot}

| Element | Meaning |
| :--- | :--- |
| Open-stub term | The open microstrip stub beyond the slot centre, as an exact line (4.5 mm on port 1, 3.5 mm on port 2), with a fitted end correction Δl |
| L0 | Residual series inductance of the aperture junction |
| Patch section (f_p, R_p, Q_p) | The patch mode seen through the aperture (parallel resonance) |
| Slot section (f_s, R_s, Q_s) | The slot's own half-wave resonance, above the band. Only its inductive tail is visible in band, so f_s is weakly constrained. |

## Fitted values (final design, stub 1 = 4.5 mm)

| | Port 1 | Port 2 |
| :--- | :---: | :---: |
| Patch resonance f_p / R_p / Q_p | 3.32 GHz / 72.0 Ω / 8.5 | 3.46 GHz / 60.3 Ω / 6.6 |
| Series resonance (stub capacitance vs aperture inductance) | 3.81 GHz | 3.82 GHz |
| Slot resonance f_s (above band) | 5.52 GHz | 4.74 GHz |
| L0 / Δl | 0.80 nH / 0.50 mm | 3.11 nH / −0.09 mm |
| Fit: max \|Γ_model − Γ_HFSS\| in n78 | 0.042 | 0.020 |
| Worst in-band match, HFSS / model | −11.75 / −11.14 dB | −15.54 / −14.98 dB |

![Fit](circuit_model_fit.png)

**How each port covers n78.** Each port has two in-band resonances:
- the patch's **parallel** resonance (the resistance peak), which comes lower on port 1 because the patch is longer along port 1's direction (29.25 mm against 27.0 mm);
- a **series** resonance a few hundred MHz higher, where the open stub's capacitance cancels the inductive reactance of the aperture.

Between them, the reflection coefficient traces a loop around 50 Ω on the Smith chart. That loop is the broadband match.

**The circuit predicted the port-1 re-tune.** Before the re-tune, with a 5.0 mm stub, the same fit gave the same patch resonance (3.32 GHz) and a series resonance at 3.73 GHz. Shortening the stub to 4.5 mm moved only the series resonance, to 3.81 GHz. That widened the loop and flattened port 1's response (`..\prefab_check\port1_retune\`).

## Validation 1: stub length predicted without refitting

Each stub was changed by ±1 mm in HFSS. The model kept every fitted value and changed only the stub length:

| Run | HFSS change from the design (max \|ΔΓ\|) | Model error (max \|ΔΓ\|) | Worst in-band match, HFSS / model |
| :--- | :---: | :---: | :---: |
| Port 1 stub 3.5 mm | 0.341 | 0.058 | −7.07 / −6.96 dB |
| Port 1 stub 5.5 mm | 0.237 | 0.066 | −11.15 / −9.78 dB |
| Port 2 stub 2.5 mm | 0.373 | 0.107 | −8.00 / −6.21 dB |
| Port 2 stub 4.5 mm | 0.221 | 0.063 | −8.84 / −8.24 dB |

The circuit reproduces 71–83% of each change, including the complete reshaping of the response (see the figure). The runs also show that **the stub sets the loop**:
- a 1 mm shorter stub splits port 1's loop (n78 coverage falls to 8%) and port 2's (25%);
- a 1 mm longer stub narrows port 2 below full coverage, and tightens port 1 into one deep dip (−20.3 dB) with less edge margin.

PCB etching holds the stub to about ±0.05 mm, roughly 20× tighter than these changes.

![Stub prediction](circuit_model_stub_prediction.png)

## Validation 2: which dimension controls which element

Every other run was re-fitted. Sensitivities are central differences over ±0.5 mm:

| Changed dimension (per +1 mm) | Port 1 f_p | Port 1 R_p | Port 2 f_p | Port 2 R_p |
| :--- | :---: | :---: | :---: | :---: |
| Patch length (x, port 1) | **−60 MHz** | −1.2 Ω | −1 MHz | −3.2 Ω |
| Patch width (y, port 2) | +2 MHz | −1.8 Ω | **−51 MHz** | +2.3 Ω |
| Slot 1 length | −44 MHz | **+13.5 Ω** | −4 MHz | −1.2 Ω |
| Slot 2 length | +2 MHz | −0.6 Ω | −38 MHz | **+13.3 Ω** |

**The two ports can be tuned independently:**
- each patch dimension moves only its own port's patch resonance;
- each slot length mainly sets its own port's coupling level (R_p);
- each stub sets its own port's series resonance.

The cross-terms on the patch resonances are 4 MHz/mm at most. This is the classic aperture-coupled design rule (patch sets frequency, slot sets coupling, stub sets reactance), confirmed for both polarizations of this dual-polarized stack. The same validation run on the design before the re-tune gave the same picture: 68–82% of stub changes predicted, cross-terms ≤ 3 MHz/mm. It is kept in the git history.

## Correction to the earlier explanation

Earlier versions of the report identified each port's resonances from resistance peaks of the impedance at the board edge: 3.06/3.69 GHz on port 1 and 3.40/4.06 GHz on port 2. Those peaks shift with the reference plane, because the 26–35 mm feed lines rotate the impedance on the Smith chart. They also placed port 1's patch mode above port 2's, the opposite of what the patch dimensions require. The slot-plane analysis here supersedes that explanation; the geometry and every simulated result are unchanged.

## Files

- `circuit_model.py`: fits the model, predicts the stub runs and computes the sensitivities. Run: `py -3.11 Iteration_1_FR4\circuit_model\circuit_model.py`.
- `circuit_model_results.json`: all fitted values, predictions and sensitivities.
- `hfss_runs\`: the 13 HFSS runs (the design plus one-dimension changes; batch c2). Four runs stopped at ΔS 0.010–0.014 within the 18-pass limit; the rest converged to ≤ 0.01. `c2_batch_summary.txt` lists their coverage, worst match and isolation.
