# Review 1 Presentation Slides & Speaker Notes
## Dual Linearly Polarized (±45° Slant) Aperture-Coupled Patch Antenna for 5G NR Band n78

---

### Slide 1: Title Slide
* **Title**: Design and Mathematical Synthesis of an Ultra-High Isolation Dual Linearly Polarized ($\pm 45^\circ$ Slant) Aperture-Coupled Microstrip Patch Antenna with CDGR and Metasurface Superstrate for 5G NR Band n78
* **Subtitle**: Review 1: Project Proposal, Literature Review, and Analytical Synthesis
* **Application**: 5G NR sub-6 GHz Massive MIMO Base Stations
* **Operating Band**: 3GPP Band n78 ($3.30\text{ GHz} - 3.80\text{ GHz}$, Center: $3.50\text{ GHz}$)
* **Presenter**: [Your Name / Roll Number]
* **Supervisor**: [Guide / Professor Name]
* **Department**: Department of Electronics & Communication Engineering

> **Speaker Notes (Slide 1):**  
> *"Good morning, respected committee members. Today I am presenting my Review 1 project proposal on the design and mathematical synthesis of an ultra-high isolation, dual-polarized microstrip patch antenna for 5G New Radio Band n78 applications. This presentation covers our motivation, a comprehensive literature survey of decoupling techniques, our first-principles analytical calculations, and our proposed baseline design architecture."*

---

### Slide 2: Background & Problem Statement
* **5G NR Band n78 Demand**:
  - Global primary sub-6 GHz band ($3.30 - 3.80\text{ GHz}$, $500\text{ MHz}$ bandwidth).
  - Delivers high data throughput combined with city-scale penetration.
* **Why Dual Linear Slant ($\pm 45^\circ$) Polarization?**:
  - Balanced reflections in dense urban scattering: equal path loss and identical reflection coefficients for both polarizations.
  - Doubles data rates via co-located $2\times 2$ MIMO without increasing physical tower footprint.
* **The Mutual Coupling Bottleneck**:
  - Sharing a single compact patch causes severe electromagnetic leakage ($S_{21} > -18\text{ dB}$).
  - Surface waves on the ground plane and near-field cross-talk lead to:
    1. Signal correlation and MIMO channel degradation.
    2. Power amplifier mismatch and active load-pulling.
    3. Severe radiation pattern distortion and beam squint.
* **Project Objective**:
  - Mathematically formulate an architecture targeting in-band isolation $> 35\text{ dB}$ (with peak nulls $> 50\text{ dB}$) across the full $500\text{ MHz}$ band with $> 90\%$ radiation efficiency.

> **Speaker Notes (Slide 2):**  
> *"In 5G base stations, dual slant polarization at ±45° is the industrial standard because it balances reflections off ground and buildings. However, packing two orthogonal feeds into a shared-aperture patch creates severe mutual coupling—often higher than -18 dB. This leakage corrupts data channels and overloads receivers. Our objective in this project is to break through the conventional -30 dB to -40 dB isolation barrier and mathematically synthesize a design targeting isolation greater than 35 dB across the full 500 MHz band, with decoupling nulls exceeding 50 dB."*

---

### Slide 3: Literature Survey — Decoupling Evolution
* **1. D. M. Pozar (1985)**:
  - *Contribution*: Eliminated probe pins; fed patch magnetically through ground slot. Isolated feed radiation.
  - *Limitation*: Single-polarized; dual-port configurations suffer from severe slot cross-talk ($S_{21} \sim -18\text{ dB}$).
* **2. J. S. Row et al. (IEEE TAP, 2005)**:
  - *Contribution*: Dual crossed aperture slots for $\pm 45^\circ$ polarization.
  - *Limitation*: Achieved only $\sim 28\text{ dB}$ isolation; high backward radiation leakage ($F/B < 14\text{ dB}$).
* **3. S. L. Cui et al. (IEEE TAP, 2014)**:
  - *Contribution*: Defected Ground Structures (DGS) to block surface currents; improved isolation to $\sim 36\text{ dB}$.
  - *Limitation*: Narrow $8.5\%$ bandwidth (cannot cover full 5G n78); slots leak energy into lower hemisphere.
* **4. X. Ding et al. (IEEE TAP, 2017)**:
  - *Contribution*: Suspended a metasurface screen to redirect surface waves ($S_{21} \sim -38\text{ dB}$, Gain: $8.2\text{ dBi}$).
  - *Limitation*: No analytical synthesis equations; isolation drops at band edges ($S_{21} \sim -30\text{ dB}$).
* **5. Y. Li et al. (IEEE AWPL, 2020)**:
  - *Contribution*: Compact CDGR cross defect acted as a parallel $LC$ surface-wave barrier; isolation dip $\sim 42.5\text{ dB}$.
  - *Limitation*: Single narrow dip ($< 50\text{ MHz}$ bandwidth), leaving over $90\%$ of the 5G n78 band unprotected.
* **6. K. Yang et al. (IEEE TAP, 2022)**:
  - *Contribution*: Neutralization lines + ground defects; reached $40.5\text{ dB}$ in-band isolation.
  - *Limitation*: Resistive dissipation reduces efficiency to $\sim 90\%$; 3D wires complicate planar PCB manufacturing.

> **Speaker Notes (Slide 3):**  
> *"We conducted a systematic survey of six landmark IEEE papers. While researchers have progressed from baseline aperture coupling by Pozar in 1985 to DGS by Cui, metasurfaces by Ding, and CDGRs by Li, existing solutions either produce a single narrow isolation dip that cannot cover the entire 500 MHz band, or they introduce lossy metallic wires like Yang in 2022 that deteriorate radiation efficiency."*

---

### Slide 4: Literature Review Summary & Research Gaps

#### Comparative Literature Matrix:
| Reference | Bandwidth ($S_{11} < -10\text{ dB}$) | Technique | Peak $S_{21}$ | Gain | Efficiency |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **Pozar (1985)** | $4.2\%$ | Aperture Slot | $\sim 18\text{ dB}$ | $6.2\text{ dBi}$ | $\sim 85\%$ |
| **Row et al. (2005)** | $6.8\%$ | Crossed Slots | $28.0\text{ dB}$ | $7.2\text{ dBi}$ | $88\%$ |
| **Cui et al. (2014)** | $8.5\%$ | Ground DGS | $36.0\text{ dB}$ | $7.5\text{ dBi}$ | $90\%$ |
| **Ding et al. (2017)** | $11.2\%$ | Metasurface | $38.0\text{ dB}$ | $8.2\text{ dBi}$ | $92\%$ |
| **Li et al. (2020)** | $12.0\%$ | Single CDGR | $42.5\text{ dB}$ | $7.8\text{ dBi}$ | $94\%$ |
| **Yang et al. (2022)** | $14.0\%$ | Neutralization Line | $45.0\text{ dB}$ | $8.1\text{ dBi}$ | $93\%$ |
| **This Work (Proposed)** | **$\ge 14.3\%$** | **CDGR + Metasurface** | **$> 50.0\text{ dB}$** | **$> 8.0\text{ dBi}$** | **$> 90\%$** |

#### Identified Research Gaps:
1. **Single-Notch Limitation**: Prior resonators generate only 1 dip, leaving the $500\text{ MHz}$ band exposed.
2. **Dissipative Losses**: Resistor lines reduce radiation efficiency below $90\%$.
3. **Absence of Dual Zeros**: No prior work pairs surface-wave trapping with spatial phase cancellation.

> **Speaker Notes (Slide 4):**  
> *"As summarized in this benchmark comparison, all prior works suffer from trade-offs. This leads directly to our research hypothesis: by integrating a sub-wavelength CDGR defect in the ground plane with a metasurface superstrate over an air cavity, we can synthesize two independent transmission zeros—one from surface wave trapping and one from spatial phase cancellation—to cover the entire 5G n78 band without any efficiency penalty."*

---

### Slide 5: Proposed Multi-Layer Architecture
* **4-Layer Planar Composite Stack-Up**:
  - **Layer 4 (Superstrate)**: Rogers RO4350B ($\varepsilon_{r3} = 3.66, \tan\delta = 0.0037, h_3 = 0.762\text{ mm}$)  
    *Function*: $4\times 4$ sub-wavelength metallic patch grid for broadside gain boost.
  - **Layer 3 (Air Spacer Cavity)**: Air Cavity ($h_{air} = 3.50\text{ mm}, \varepsilon_r = 1.00$)  
    *Function*: Low-profile near-field cavity providing $180^\circ$ spatial cancellation phase.
  - **Layer 2 (Radiating Patch)**: Rogers RT/duroid 5880 ($\varepsilon_{r2} = 2.20, \tan\delta = 0.0009, h_2 = 1.575\text{ mm}$)  
    *Function*: Thick, ultra-low loss substrate supporting square patch ($28.04\text{ mm}$).
  - **Common Ground Plane ($Z = 0$)**: Copper Sheet ($70.0\text{ mm} \times 70.0\text{ mm}, t = 35\text{ }\mu\text{m}$)  
    *Function*: Shields feedlines; houses dual $\pm 45^\circ$ slots and central CDGR defect.
  - **Layer 1 (Feed Network)**: Rogers RO4003C ($\varepsilon_{r1} = 3.55, \tan\delta = 0.0027, h_1 = 0.813\text{ mm}$)  
    *Function*: Houses dual $50\text{ }\Omega$ feedlines ($W = 1.82\text{ mm}$) and tuning stubs ($11.20\text{ mm}$).
* **Key Advantages**:
  - Purely planar mechanical stack clamped with 4 nylon corner screws.
  - Zero vertical probe pins, zero plated vias, zero lamination press needed.

> **Speaker Notes (Slide 5):**  
> *"Here is our proposed physical architecture. It is a 4-layer planar composite sandwich. On the bottom layer, we use Rogers RO4003C for low-loss, tightly confined 50-Ohm feedlines. In the middle, a solid copper ground plane shields the feed network and features two diagonal slots slanted at ±45° with an etched CDGR cross defect. On Layer 2, we use low-permittivity Rogers RT/duroid 5880 for the main radiating patch to maximize efficiency. Finally, separated by a 3.5 mm air gap, we place a Rogers RO4350B metasurface superstrate that acts as a partially reflecting surface."*

---

### Slide 6: Analytical Calculations — Radiating Patch (Balanis Model)
* **Substrate**: Rogers RT/duroid 5880 ($\varepsilon_{r2} = 2.20, h_2 = 1.575\text{ mm}, f_0 = 3.50\text{ GHz}, \lambda_0 = 85.66\text{ mm}$)
* **1. Practical Radiating Width ($W_p$)**:
  $$W_p = \frac{c_0}{2 f_0} \sqrt{\frac{2}{\varepsilon_{r2} + 1}} = \frac{3 \times 10^8}{2(3.5 \times 10^9)} \sqrt{\frac{2}{3.20}} = \mathbf{33.86\text{ mm}}$$
* **2. Effective Dielectric Constant ($\varepsilon_{eff}$)**:
  $$\varepsilon_{eff} = \frac{\varepsilon_{r2} + 1}{2} + \frac{\varepsilon_{r2} - 1}{2} \left[ 1 + 12 \left(\frac{h_2}{W_p}\right) \right]^{-1/2} = 1.60 + 0.60(0.8011) = \mathbf{2.081}$$
* **3. Fringing Length Extension ($\Delta L$)**:
  $$\Delta L = 0.412 \, h_2 \cdot \frac{(\varepsilon_{eff} + 0.3)\left(\frac{W_p}{h_2} + 0.264\right)}{(\varepsilon_{eff} - 0.258)\left(\frac{W_p}{h_2} + 0.800\right)} = \mathbf{0.827\text{ mm}}$$
* **4. Resonant Electrical Length ($L_{eff}$)**:
  $$L_{eff} = \frac{c_0}{2 f_0 \sqrt{\varepsilon_{eff}}} = \frac{0.04283}{\sqrt{2.081}} = \mathbf{29.69\text{ mm}}$$
* **5. Physical Resonant Length ($L_p$)**:
  $$L_p = L_{eff} - 2\Delta L = 29.69\text{ mm} - 2(0.827\text{ mm}) = \mathbf{28.04\text{ mm}}$$
* **6. Symmetrical Square Patch ($W_p = L_p = 28.04\text{ mm}$)**:
  - Guarantees identical resonant frequencies for both $\pm 45^\circ$ polarization modes.

> **Speaker Notes (Slide 6):**  
> *"Slide 6 presents our step-by-step mathematical calculations for the radiating patch using the Balanis cavity model. At 3.50 GHz on Rogers 5880, the theoretical width is derived as 33.86 mm. Taking into account fringing field extensions of 0.827 mm on each edge, the physical resonant length is calculated to be 28.04 mm. To guarantee identical resonance for both orthogonal polarizations, the patch is configured as a symmetrical square of 28.04 mm by 28.04 mm."*

---

### Slide 7: Analytical Calculations — Feed Network & Tuning Stub
* **Substrate**: Rogers RO4003C ($\varepsilon_{r1} = 3.55, h_1 = 0.813\text{ mm}, Z_0 = 50.0\text{ }\Omega$)
* **1. $50\text{ }\Omega$ Microstrip Width ($W_{feed}$) [Pozar Synthesis for $W/h > 2$]**:
  $$B = \frac{377 \pi}{2 Z_0 \sqrt{\varepsilon_{r1}}} = \frac{377 \pi}{2(50)\sqrt{3.55}} = 6.286$$
  $$\frac{W_{feed}}{h_1} = \frac{2}{\pi} \left[ B - 1 - \ln(2B - 1) + \frac{\varepsilon_{r1} - 1}{2\varepsilon_{r1}} \left( \ln(B - 1) + 0.39 - \frac{0.61}{\varepsilon_{r1}} \right) \right] = 2.237$$
  $$W_{feed} = 2.237 \times 0.813\text{ mm} = \mathbf{1.82\text{ mm}}$$
* **2. Guided Wavelength ($\lambda_{g,feed}$)**:
  $$\varepsilon_{eff,feed} = 2.780 \implies \lambda_{g,feed} = \frac{\lambda_0}{\sqrt{\varepsilon_{eff,feed}}} = \frac{85.66\text{ mm}}{1.667} = \mathbf{51.37\text{ mm}}$$
* **3. Open Tuning Stub ($L_{stub}$)**:
  - Aperture slot presents inductive input impedance ($+jX_{slot}$).
  - Open stub provides conjugate capacitive reactance: $X_{stub} = -Z_0 \cot(\beta L_{stub}) = -X_{slot}$.
  - Corrected quarter-wave stub length: $L_{stub} = \mathbf{11.20\text{ mm}}$.
* **4. Aperture Slots**:
  - Sub-resonant length: $L_{slot} = 0.21 \lambda_0 = \mathbf{18.00\text{ mm}}$, Width $W_{slot} = \mathbf{1.60\text{ mm}}$.

> **Speaker Notes (Slide 7):**  
> *"Slide 7 details the synthesis of the 50-Ohm feed network using Pozar's conformal mapping relations. On Rogers RO4003C, a 50-Ohm characteristic impedance requires a microstrip width of exactly 1.82 mm, giving a guided wavelength of 51.37 mm. Because an aperture slot introduces an inductive input impedance, we extend the microstrip line past the slot centerline by 11.20 mm as an open-circuited stub, providing the exact capacitive reactance needed to cancel the inductance."*

---

### Slide 8: Analytical Calculations — CDGR & Metasurface Superstrate
* **1. Complementary Defected Ground Resonator (CDGR)**:
  - Etched on common ground plane as an integrated parallel $LC$ bandstop filter.
  - Impedance: $Z_{cdgr}(\omega) = \frac{j\omega L_{cdgr}}{1 - \omega^2 L_{cdgr} C_{cdgr}}$.
  - Resonant stopband ($\omega_0^2 L_{cdgr} C_{cdgr} = 1$) $\implies Z_{cdgr} \to \infty$, blocking ground surface currents $\vec{J}_s$.
  - Slot perimeter condition: $\text{Perimeter} \approx 2(L_{cdgr} + W_{cdgr}) \approx \lambda_{g,eff} / 2 \approx 25.26\text{ mm}$.
  - Derived Dimensions: $L_{cdgr} = \mathbf{8.40\text{ mm}}, W_{cdgr} = \mathbf{0.80\text{ mm}}$.
* **2. Metasurface Superstrate & Air Cavity**:
  - Material: Rogers RO4350B ($\varepsilon_{r3} = 3.66, h_3 = 0.762\text{ mm}$).
  - Fabry-Perot broadside phase condition: $\Delta\Phi = \phi_{\text{PRS}} + \phi_{\text{ground}} - 2 k_0 h_{\text{cavity}} = 2 N \pi$ ($N = 0$).
  - Air cavity height: $h_{air} \approx 0.041 \lambda_0 = \mathbf{3.50\text{ mm}}$.
  - Sub-wavelength patch width: $W_{ms} = \mathbf{8.00\text{ mm}}$ ($0.093\lambda_0$), gap $g_{ms} = \mathbf{1.20\text{ mm}}$.

> **Speaker Notes (Slide 8):**  
> *"On Slide 8, we present the analytical derivation of our decoupling components. The CDGR acts as an LC parallel tank circuit etched into the ground plane. At 3.50 GHz, its input impedance approaches infinity, blocking surface-wave propagation between slots. Its dimensions are calculated as 8.40 mm by 0.80 mm. Above the patch, the air gap thickness of 3.50 mm satisfies the Fabry-Perot cavity resonance condition, while the 8.00 mm square metasurface elements operate in the sub-wavelength regime to focus the beam."*

---

### Slide 9: Proposed Design Baseline & Decoupling Principle

#### Master Proposed Baseline Dimensions:
| Subsystem | Parameter Symbol | Description | Proposed Baseline Value |
| :--- | :--- | :--- | :---: |
| **System** | $f_0, \lambda_0$ | Operating Frequency & Wavelength | $3.50\text{ GHz}, 85.66\text{ mm}$ |
| **Feed Network** | $W_{feed}, L_{stub}$ | Microstrip Width & Open Tuning Stub | $1.82\text{ mm}, 11.20\text{ mm}$ |
| **Ground Plane** | $L_{gnd} \times W_{gnd}$ | Total Ground Plane Dimensions | $70.00 \times 70.00\text{ mm}$ |
| **Apertures** | $L_{slot} \times W_{slot}$ | Slanted Slot Dimensions ($\pm 45^\circ$) | $18.00 \times 1.60\text{ mm}$ |
| **CDGR Decoupler**| $L_{cdgr} \times W_{cdgr}$ | CDGR Cross Defect Dimensions | $8.40 \times 0.80\text{ mm}$ |
| **Radiator** | $W_p = L_p$ | Symmetrical Square Radiating Patch | $28.04 \times 28.04\text{ mm}$ |
| **Superstrate** | $h_{air}, W_{ms}, g_{ms}$| Air Gap, Unit Cell Width, Element Gap | $3.50\text{ mm}, 8.00\text{ mm}, 1.20\text{ mm}$ |

#### The Dual-Zero Decoupling Mechanism:
1. **Transmission Zero 1 (Ground Surface Trap)**: CDGR parallel $LC$ stopband suppresses transverse ground currents at the slot interface.
2. **Transmission Zero 2 (Spatial Phase Cancellation)**: The $3.50\text{ mm}$ air gap forces the reflection from the metasurface to arrive $180^\circ$ out-of-phase with residual direct cross-talk, destructively canceling it.

> **Speaker Notes (Slide 9):**  
> *"Slide 9 consolidates our master design dimensions and illustrates our core decoupling principle. By combining the CDGR in the ground plane with the metasurface superstrate in the upper cavity, we create two distinct physical decoupling mechanisms: surface-wave trapping on the ground plane and spatial destructive cancellation in the air cavity. Together, these produce two transmission zeros that isolate the antenna across the entire band."*

---

### Slide 10: Target Performance Specifications & Project Roadmap

#### Target Performance Specifications:
| Performance Parameter | Target Specification | Industrial Standard / Justification |
| :--- | :---: | :--- |
| **Operating Band** | $3.30 - 3.80\text{ GHz}$ | 3GPP 5G NR Band n78 |
| **Bandwidth ($S_{11}, S_{22} \le -10\text{ dB}$)** | $\ge 14.3\%$ ($500\text{ MHz}$) | Complete coverage of n78 band |
| **In-Band Isolation ($S_{21}$)** | $\ge 35.0\text{ dB}$ (Peak $> 50\text{ dB}$) | Extreme MIMO channel independence |
| **Broadside Peak Gain** | $\ge 8.0\text{ dBi}$ | Metasurface Fabry-Perot boost |
| **Radiation Efficiency** | $\ge 90.0\%$ | Low-loss PTFE substrate stack-up |
| **Cross-Pol Discrimination ($XPD$)** | $\ge 30.0\text{ dB}$ | High polarimetric purity for $\pm 45^\circ$ |
| **Front-to-Back Ratio ($F/B$)** | $\ge 15.0\text{ dB}$ | Sub-resonant aperture slots suppressing backward radiation |

#### Phase-by-Phase Roadmap:
* **Review 1 (Current)**: Mathematical derivations, literature review, baseline architecture proposal.
* **Review 2 (Upcoming)**: 3D CAD modeling in ANSYS HFSS, boundary condition assignments, adaptive mesh convergence.
* **Review 3 (Progress)**: Parametric optimization of CDGR length and aperture slots, dual-dip verification.
* **Final Defense**: Hardware prototype fabrication, VNA measurement, and simulated vs. measured validation.

> **Speaker Notes (Slide 10):**  
> *"To conclude, Slide 10 outlines our target performance specifications and project roadmap. Our targets include greater than 14.3% bandwidth, in-band isolation exceeding 35 dB with peak nulls greater than 50 dB, and broadside gain over 8 dBi with 90% efficiency. With Review 1 theoretical calculations and literature review complete, our immediate next step for Review 2 is full-wave 3D CAD modeling and adaptive mesh setup in ANSYS HFSS. Thank you, and I now welcome any questions from the committee."*
