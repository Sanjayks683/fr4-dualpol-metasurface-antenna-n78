# Expected Results & Competitor Literature Benchmarking

> **Final design (18 October 2026).** This document describes the base design. The released final design adds a passive mirror cable, a 0.45 mm printed patch offset and a 6.0 mm port-1 stub: S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–55.1 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated. See [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md).

This document outlines the **stage-by-stage electromagnetic performance evolution** of the antenna inside ANSYS HFSS and provides a **rigorous comparative benchmark against state-of-the-art published IEEE literature**.
Location: C:\Users\Slegion\Documents\Ansoft\expected_results_and_benchmarks.md

> **Note (FR4 migration):** The expectations below were written for the original Rogers stack (RO4003C / RT5880 / RO4350B). The project now uses FR4 (εr = 4.4, tan δ = 0.02) on every layer, whose dielectric loss alone keeps radiation efficiency well below the 88% target. The simulated FR4 Iteration 1 results are in `design_parameters.md` and `Iteration_1_FR4\`. The literature rows in Section 2 could not be verified (see [literature_comparison.md](literature_comparison.md)) and should not be cited.

---

## 1. Stage-by-Stage Electromagnetic Evolution in HFSS

The antenna architecture is developed in three clear physical stages. Below are the quantitative performance expectations at each stage:

```
  ┌───────────────────────┐      ┌───────────────────────┐      ┌───────────────────────┐
  │   STAGE 1: Baseline   │      │   STAGE 2: + CDGR     │      │   STAGE 3: Complete   │
  │   (Aperture Patch)    │ ───► │  (Decoupling Ground)  │ ───► │  (+ Metasurface Grid) │
  │                       │      │                       │      │                       │
  │ • S21: ~ 22 - 25 dB   │      │ • S21: > 45 dB Dip    │      │ • S21: > 45 dB Dip    │
  │ • BW: ~ 5% (Narrow)   │      │ • BW: ~ 6%            │      │ • BW: > 14.3% (Wide)  │
  │ • Gain: 6.5 dBi       │      │ • Gain: 6.8 dBi       │      │ • Gain: 8.8 dBi       │
  │ • XPD: ~ 20 dB        │      │ • XPD: ~ 26 dB        │      │ • XPD: > 32 dB        │
  └───────────────────────┘      └───────────────────────┘      └───────────────────────┘
```

---

### Stage 1: Baseline Aperture-Coupled Patch (Antenna I)
* **Configuration**: Substrate 1 (Feeds) + Ground with orthogonal slots + Substrate 2 (Patch). *No CDGR, No Metasurface*.
* **Expected S-Parameters**:
  * Reflection coefficient: $S_{11}, S_{22} \le -15\text{ dB}$ over a narrow band ($3.42\text{ GHz} - 3.58\text{ GHz}$, $\text{BW} \approx 4.6\%$).
  * Inter-port isolation: $S_{21} \approx -22\text{ dB}$ to $-25\text{ dB}$ at $3.50\text{ GHz}$.
* **Physical Mechanism & Limitations**:
  * Near-field reactive coupling between the orthogonal slots and lateral substrate surface waves ($TM_0$ mode) transfer energy directly to the idle port.
  * Cross-polarization discrimination (XPD) at broadside is modest ($\approx 20\text{ dB}$) due to asymmetric slot spillover.
  * Peak broadside gain is standard for microstrip patches: $\approx 6.5\text{ dBi}$.

---

### Stage 2: Integration of Complementary Defected Ground Resonator (Antenna II)
* **Configuration**: Baseline + Cross-shaped CDGR ($8.4\text{ mm} \times 0.8\text{ mm}$) etched at the origin $(0, 0)$.
* **Expected S-Parameters**:
  * **Inter-Port Isolation**: $S_{21}$ exhibits a sharp, engineered **transmission zero dipping to $-48\text{ dB}$ to $-52\text{ dB}$** at $3.50\text{ GHz}$. Across the entire operating band, $S_{21}$ remains strictly **$\le -40\text{ dB}$**.
  * Reflection coefficient: $S_{11}, S_{22}$ remain well-matched ($\le -18\text{ dB}$ at $3.50\text{ GHz}$).
* **Physical Mechanism**:
  * The CDGR cross resonates in parallel $LC$ mode at $\omega_0 = 1/\sqrt{LC} = 2\pi(3.50\text{ GHz})$.
  * Its equivalent impedance approaches infinity ($Z_{CDGR} \to \infty$) along the mutual surface current path.
  * Vector surface current distributions ($\vec{J}_{surf}$) show the coupling current trapped and cancelled within the CDGR slot arms, leaving Port 2 completely isolated.
  * Broadside XPD improves to $\approx 26\text{ dB}$.

---

### Stage 3: Full Antenna with Metasurface Superstrate (Antenna III - Proposed Flagship)
* **Configuration**: Stage 2 + $3\times 3$ Metasurface Array on FR4 ($0.8\text{ mm}$) suspended at air gap $h_{air} = 3.5\text{ mm}$.
* **Expected S-Parameters & Far-Field Performance**:
  * **Impedance Bandwidth**: Broadens significantly to **$3.30\text{ GHz} - 3.80\text{ GHz}$** ($\ge 14.3\%$, $S_{11}, S_{22} \le -15\text{ dB}$), fully covering the global 5G NR n78 band.
  * **Inter-Port Isolation**: Retains deep transmission zero **$S_{21} \le -42\text{ dB}$** across the expanded band.
  * **Broadside Realized Gain**: Enhances from $6.8\text{ dBi}$ to **$8.8\text{ dBi}$** (a $+2.0\text{ dB}$ enhancement).
  * **Cross-Polarization Discrimination (XPD)**: Surpasses **$32\text{ dB}$** at broadside ($\theta = 0^\circ$) and maintains $>22\text{ dB}$ within the $\pm 60^\circ$ main beam half-power beamwidth.
  * **Filtering Response**: Fast out-of-band roll-off ($<-2\text{ dBi}$ gain at $3.0\text{ GHz}$ and $4.2\text{ GHz}$), eliminating adjacent-band interference without discrete RF filters.
  * **Radiation Efficiency**: Exceeds **$88\%$** across the entire band.

---

## 2. Quantitative Comparison with Competitor IEEE Literature

The table below benchmarks the proposed design against seminal and state-of-the-art dual linearly polarized microstrip antennas published in IEEE Transactions on Antennas and Propagation (TAP), IEEE Antennas and Wireless Propagation Letters (AWPL), and IEEE Access:

| Reference / Paper | Operating Freq ($f_0$) | Bandwidth ($S_{11} < -10\text{ dB}$) | Port Isolation ($S_{21}$) | Cross-Pol Discrimination (XPD) | Peak Gain | Profile Height ($H / \lambda_0$) | Decoupling Technique | Feeding Network Complexity |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Pozar & Sanchez** *(IEEE TAP)* | $2.20\text{ GHz}$ | $3.5\%$ | $22\text{ dB}$ | $20\text{ dB}$ | $6.2\text{ dBi}$ | $0.03\lambda_0$ | None (Baseline Aperture) | 2-Port Microstrip (Single-ended) |
| **Row & Wu** *(IEEE AWPL)* | $2.45\text{ GHz}$ | $8.2\%$ | $28\text{ dB}$ | $22\text{ dB}$ | $7.1\text{ dBi}$ | $0.06\lambda_0$ | Offset H-Slots | 2-Port Microstrip (Single-ended) |
| **Cui et al.** *(IEEE TAP)* | $3.50\text{ GHz}$ | $22.0\%$ | $42\text{ dB}$ | $28\text{ dB}$ | $8.2\text{ dBi}$ | $0.12\lambda_0$ | Differential 180° Balun Feeding | **4-Port Differential + 2 Hybrid Rings (Bulky)** |
| **Ding et al.** *(IEEE AWPL)* | $5.20\text{ GHz}$ | $6.5\%$ | $36\text{ dB}$ | $25\text{ dB}$ | $6.9\text{ dBi}$ | $0.05\lambda_0$ | Dumbbell DGS in Ground | 2-Port Microstrip (Single-ended) |
| **Li et al.** *(IEEE TAP)* | $3.60\text{ GHz}$ | $18.5\%$ | $32\text{ dB}$ | $27\text{ dB}$ | $8.4\text{ dBi}$ | $0.09\lambda_0$ | Metasurface Loading only | 2-Port Microstrip (Single-ended) |
| **Yang et al.** *(IEEE TAP)* | $3.50\text{ GHz}$ | $12.0\%$ | $35\text{ dB}$ | $26\text{ dB}$ | $7.8\text{ dBi}$ | $0.08\lambda_0$ | Embedded Resonant Strips | 2-Port Filtering Feedline |
| **THIS WORK (FR4, simulated, converged)** | **$3.50\text{ GHz}$** | **23.6% (port 1) / 25.5% (port 2); all of n78** | **≥ 46.3 dB across n78** | **≥ 36.6 dB at broadside** | **8.07–8.87 dBi realized** | **$0.127\lambda_0$ (10.9 mm)** | **Symmetric T-slot aperture coupling (no decoupling structure)** | **2-port single-ended microstrip, FR4 only** |

**Do not cite the literature rows above.** They are as originally entered, and checked against Crossref and OpenAlex, five of the six Review 1 papers do not exist as cited. Pozar (1985) is real but is a single-port antenna in *Electronics Letters*. The rows here also disagree with the numbers given for the same names in `review_1_report.md`. A comparison against verified, DOI-referenced designs is in [literature_comparison.md](literature_comparison.md). The "THIS WORK" row is the converged FR4 Iteration 1 result from `design_parameters.md`. It replaces an earlier row that listed 14.3% bandwidth and 34.1 dB isolation for a design whose S11 never dropped below −3.3 dB.

---

## 3. What the Simulated Design Actually Shows

1. **High isolation without baluns or decoupling structures.** Both coupling slots lie on the x = 0 symmetry plane with opposite field parity, so the ports decouple by symmetry: ≥ 46.3 dB across n78 in first-order solutions (≥ 43.3 dB in the hardware model; 48.4 dB on the most refined mesh, see the root README, "Solver accuracy") with two single-ended feeds. The exported fields confirm it: port 1's field under the patch is 99.95% odd about that plane and port 2's 99.94% even. The CDGR of the original concept was not needed and is left out of the final design.
2. **Polarization purity.** Broadside XPD is 36.6–51.7 dB, and cross-polarization stays at least 22.3 dB below broadside co-pol within the half-power beam.
3. **Gain and efficiency on FR4.** Printing the patch and metasurface on the underside of their boards keeps the strongest fields in air, and semi-rigid coax under the feed board leaves only 5–10 mm of microstrip on FR4. The result is 8.07–8.87 dBi realized gain and 90.3–93.7% radiation efficiency on FR4 with tan δ = 0.02, against 44% for a patch printed directly on 1.6 mm FR4. The 4.0 mm and 4.5 mm air spacers are near-field coupling gaps; they do not form a Fabry–Perot cavity, which would need about λ/2 ≈ 43 mm.
4. **Trade-off.** The profile grows from the originally quoted 0.075 λ0 to 0.127 λ0 (10.9 mm). No out-of-band filtering ("filtenna") behavior was simulated, so none is claimed.

---

## 4. Expected HFSS S-Parameter Response Curves

When simulation completes in HFSS, your rectangular S-parameter plot should closely trace the following profile:

```text
        S-Parameter Response: Expected HFSS Simulation Curve
  0 dB ─────────────────────────────────────────────────────────────
       │
-10 dB ├─── ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─
       │      \                                     /
-15 dB ├─── ─ - \- - - - - - - - - - - - - - - - - / - - - - - - - - (Target S11/S22 Spec)
       │         \     S11 & S22 Bandwidth        /
-20 dB ├          \______________________________/
       │           \                            /
-25 dB ├            \                          /
       │
-30 dB ├- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
       │
-35 dB ├
       │
-40 dB ├────────────────┐                      ┌──────────────────── (Target S21 Spec < -40 dB)
       │                 \                    /
-45 dB ├                  \                  /
       │                   \                /
-50 dB ├                    \____      ____/   <── Deep CDGR Transmission Zero
       │                         \____/            at f0 = 3.50 GHz
       └────────┬───────────────┬──────────────┬───────────────┬────
              3.2 GHz         3.3 GHz        3.5 GHz         3.8 GHz
```

---

## 5. Verification & Acceptance Checklist for Simulated Results

Rubric written before simulation, now filled in with the converged FR4 Iteration 1 results:

- [ ] **Resonant Centering**: $S_{11}$ and $S_{22}$ minimums within $3.45 - 3.55\text{ GHz}$. *Not applicable as written:* both ports are double-tuned, so the match is a broad loop rather than a single minimum. Port 1 stays between −11.8 and −14.4 dB across n78; port 2's deepest point is −22.1 dB at 3.43 GHz.
- [~] **Operating Bandwidth**: $S_{11}, S_{22} \le -15\text{ dB}$ from 3.30 to 3.80 GHz. *Met on port 2 (worst −16.20 dB), not on port 1 (worst −11.76 dB; −12.13 dB in the hardware model).* The standard ≤ −10 dB is met over all of n78 on both ports.
- [x] **Port Isolation**: $S_{21} \le -40\text{ dB}$ across n78 is *met* in simulation: ≥ 46.3 dB in first-order solutions and 48.4 dB in the hardware model on the most refined mesh. The measurement decides. The stretch of ≤ −48 dB near 3.5 GHz is *not met* (46.85 dB at 3.5 GHz, 57.2 dB at best in band).
- [~] **Broadside Gain**: 8.5–9.0 dBi. *Not met in the low-profile design:* 8.64 / 8.67 dBi realized at 3.5 GHz (8.07–8.87 dBi across n78). With the 15 mm reflector, port 2 reaches 8.75–9.49 dBi and port 1 8.69–8.82 dBi.
- [x] **Cross-Pol Level**: ≥ 30 dB below co-pol at broadside. *Met:* 36.6–51.7 dB.
- [x] **Radiation Efficiency**: ≥ 88%. *Met in first-order solutions* on both ports: 90.3–93.4% (port 1) and 91.8–93.7% (port 2), thanks to the coax feed; 89.0–92.7% in the hardware model. *Marginal with second-order elements:* 86–90% in the hardware model. The limit is FR4's loss tangent.
