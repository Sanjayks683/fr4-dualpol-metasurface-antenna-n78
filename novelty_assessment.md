# Novelty Assessment: Iteration 1 FR4 Dual-Polarized Antenna

> **Final design (18 October 2026).** The "This work" values in this document are for the base design. The released final design (passive mirror cable, 0.45 mm patch offset, 6.0 mm port-1 stub) gives S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–55.1 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated; its comparison with the same literature is in [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md), Section 8.

What can and cannot be claimed as new, based on a prior-art search of the published literature (October 2026).

**Bottom line.** The headline numbers alone are not new: over 40 dB isolation at n78 with a metasurface has already been published and measured. What may be new is high isolation with **single-ended microstrip feeds** (no differential feeding, baluns or hybrids), on **all-FR4**, with over 80% radiation efficiency, plus a predictive circuit explanation.

**Update, 18 October 2026.** The simulated isolation of the hardware model is 43–48 dB across solver settings; the most refined solution gives 48.4 dB (see `Iteration_3_Symmetry/README.md`, "Release validation"). The "about 36 dB" noted on 17 October came from a solver-setup error and is withdrawn. A claim of "over 40 dB" is supported in simulation and still needs the measurement.

That claim stands only if two things hold:
- the prototype measures roughly 38 dB isolation or better (40 dB or better for "over 40 dB");
- the full texts of the four closest papers confirm their feed types and substrates (abstracts only were read).

---

## 1. Method

- **Search:** 22 keyword queries on OpenAlex covered dual-polarized aperture- and slot-coupled patches, metasurface antennas, n78 and 3.5 GHz designs, isolation techniques, FR4 designs and equivalent-circuit modelling.
- **Screening:** the 410 unique works were ranked by relevance; the abstracts of the closest 25 were read.
- **Verification:** every paper below exists with the DOI given.
- **Limitation:** numbers are quoted from the abstracts, which usually report measurements. Substrates and feed details are often missing from abstracts.

## 2. Closest prior art

| # | Paper | Architecture and feed | Band | Isolation | Other | Result type |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A | Ta et al., IEEE AWPL 2020 | Metasurface antenna; **differential-fed**, using its symmetry | 2.93–3.90 GHz (28.4%) | **> 43 dB** | Realized gain > 8.0 dBi, cross-pol < −30 dB, 0.078 λ profile | Measured |
| B | Liu S. et al., IEEE TAP 2020 | 4×4 metasurface, mode optimization by characteristic mode analysis; **differential** Y-shaped feeds through two slots | 36% bandwidth | **53 dB** | XPD < −40 dB broadside, 0.05 λ0 profile | Measured |
| C | Cen et al., IEEE IWS 2023 | Dual-band, dual-layer metasurface | 3.22–3.72 GHz (14.4%) and 2.46–2.83 GHz | **> 40 dB** | 9.1–11.9 dBi | Not stated in abstract |
| D | Zhang et al., IEEE AWPL 2026 | 3×3 metasurface, cross-shaped slot, orthogonal microstrip feeds, **single-ended**; filtering | 3.30–4.05 GHz (20.4%) | > 32 dB | XPD > 25 dB, 0.045 λ0 profile | Measured |
| E | Liu S., Wang, Dong, APMC 2020 | Metasurface-inspired cavity, orthogonal slot-coupled feed lines; **equivalent circuit extracted** | 3.18–4.16 GHz (27.6%) | "high" (value not given) | Efficiency > 84%, gain > 5.2 dBi | Measured |
| F | Guo et al., PIER Letters 2023 | Patch with 5×5 metasurface cover; hybrid feed (electromagnetic coupling plus slit coupling) | 3.24–3.66 GHz (12%) | > 35 dB | 5.3 dBi | Measured |
| G | Ha et al., PIER M 2022 | Crossed dipoles; one single-ended and one **differential** port | 3.0–4.0 GHz (28.6%) | > 40 dB | Wide beam (150°/168°) | Measured |
| H | Chen J. H. et al., IEEE AWPL 2023 | Dual-polarized patch, slot feed plus balun, several decoupling techniques | n78 | 45 dB (52 dB simulated) | 0.08 λ0 profile | Measured |
| I | Wu D.-L. et al., IEEE AWPL 2024 | Dual-polarized dipole, hybrid decoupling | 1.73–2.73 GHz (44.8%) | > 48.3 dB | 8.6–8.7 dBi, 86.2% efficiency | Measured |
| J | Youn et al., JKIEES 2020 | Aperture-coupled patch, **dumbbell slots in a T formation** | 2.6–3.3 GHz (21–23.5%) | 34.6–40 dB | 9.0–9.3 dBi | Measured |
| K | Chen J.-X. et al., IEEE AWPL 2024 | Metal plus dielectric stacked patch, ±45° | n78 at |S11| < −15 dB (14.1%) | — | **Efficiency > 90%** | Measured |
| L | Gao S.-P. et al., IEEE TAP 2003 | Aperture-coupled stacked patches, H-shaped aperture | 24.4% | > 30 dB | F/B > 22 dB | Measured |
| M | Liang, Zhong, Wang, MOTL 2005 | Slot-coupled stacked patch, orthogonal H-slots | 8.8–9.8 GHz | > 40.5 dB | — | Measured |
| N | Rostan & Wiesbeck, IEEE APS 1995 | Design study: isolation falls as bandwidth rises | — | > 45 dB (subarray) | — | Study |
| O | Huang, Li, Liu, IEEE TAP 2020 | Patch with four triangular slots on three substrates; two crosswise coupled lines for symmetry; **single-ended**, no differential network | 5G NR | "high" (value not given) | 0.06 λ0 profile, 1 × 2 subarray also tested | Measured |
| — | **This work (hardware model)** | 3×3 metasurface, symmetric T-slots, **single-ended microstrip**, all FR4 | 3.135–3.985 / 3.175–4.110 GHz (23.9% / 25.7%) | **43–48 dB** (across solver settings) | 7.7–8.8 dBi, **86–90% on FR4**, XPD ≥ 38 dB | Simulated |

## 3. Claim by claim

| Candidate claim | Verdict | Why |
| :--- | :--- | :--- |
| Isolation > 40 dB at n78 with a metasurface | **Not new** | A (> 43 dB), B (53 dB) and C (> 40 dB) already report it, A and B measured |
| Symmetric T-slot arrangement for isolation | **Not new** | J uses a T formation; orthogonal-slot symmetry is classic (L, M, N) |
| Equivalent-circuit model of a metasurface dual-pol n78 antenna | **Not new on its own** | E extracts one. What this work adds is a validated predictive model, described in the next row. |
| Two-resonance (parallel + series) circuit that **predicts** the stub-length response without refitting, with a measured dimension-to-element map | **Supporting contribution** | Validated against 12 one-dimension HFSS runs: patch length and width move only their own port's patch resonance (−60 and −51 MHz/mm, cross-terms ≤ 4 MHz/mm), and each slot sets its own port's coupling. This turns the design into a method and suits a paper's analysis section rather than its title. |
| **> 40 dB isolation with single-ended feeds** (no differential feed, balun or hybrid) | **Possibly new, if measured** | The simulated isolation (43–48 dB) supports > 40 dB; the measurement must confirm it. The closest single-ended metasurface design (D) reaches > 32 dB; the > 40 dB designs (A, B, G) use differential feeding. Needs confirmation from C's full text, whose feed type is unknown, and from O's: O is single-ended, targets 5G NR and reports "high isolation" without a value in its abstract. |
| > 80% radiation efficiency on all-FR4 | **Possibly new, unconfirmed** | E reports > 84% and K > 90%, but their abstracts don't name the substrate. This work's 44% → 81–86% → 89–93% progression on FR4 is a strong supporting figure. |
| Isolation robust to assembly misalignment | **Not established** | The first-order result (≤ 1.5 dB loss for 0.5 mm offsets) is smaller than the solver uncertainty at this isolation level. Measure it instead. |

## 4. Recommended framing

**Title direction:** *"A Single-Ended, All-FR4 Dual-Polarized Metasurface Antenna with High Port Isolation for 5G n78."* Put a number in the title only after measuring it.

**Contribution statements, in order:**
1. **Isolation without differential feeding:** two single-ended microstrip feeds decoupled by the parity of a symmetric T-slot layout, with no baluns, hybrids or decoupling structures. State the measured level; simulation gives 43–48 dB.
2. **Efficiency on FR4:** 86–90% radiation efficiency (hardware model, second-order elements; 89–93% with first-order elements) on standard FR4. The patch and metasurface are printed on the air-facing sides of their boards (44% when the patch is printed on 1.6 mm FR4), and semi-rigid coax under the feed board leaves only 5–10 mm of lossy microstrip (81–86% with microstrip from the board edges).
3. **Design method:** an equivalent circuit explains each port's broadband match as a patch parallel resonance plus a stub-controlled series resonance. It predicts the effect of stub length without refitting.
4. **Robustness:** the coax transition, copper loss and nylon standoffs are modelled before fabrication, and the feed was tuned on that model, so port 1 keeps about 1.1 dB of match margin with ordinary ±0.25 mm spacers. Isolation robustness is left to the measurement (see the update above).

**Before submitting:**
- Measure the prototype. Isolation of about 38 dB or better keeps claim 1 credible against D's 32 dB; any "over 40 dB" wording needs at least 40 dB measured.
- Read the full texts of A, C, D, E and O to confirm their feed types, substrates and isolation values. O (Huang 2020, single-ended, 5G NR) is the most important: found in October 2026, after the first search. If any single-ended design reports over 40 dB at n78, narrow claim 1 to the FR4 and efficiency angle.
- Cite A, B, D and E directly in the paper's comparison table. A reviewer will know them.

## 5. References (verified)

1. S. X. Ta, N. Nguyen-Trong, V. C. Nguyen, K. K. Nguyen, D. N. Chien, "Broadband dual-polarized antenna using metasurface for full-duplex applications," *IEEE Antennas Wireless Propag. Lett.*, 2020. doi:10.1109/LAWP.2020.3047231
2. S. Liu, D. Yang, Y. Chen, X. Zhang, Y. Xiang, "High isolation and low cross-polarization of low-profile dual-polarized antennas via metasurface mode optimization," *IEEE Trans. Antennas Propag.*, 2020. doi:10.1109/TAP.2020.3030107
3. H. Cen, Y. Juan, Y. Chang, Y. Han, "Dual-band and dual-polarized antenna using metasurface for 5G application," *IEEE MTT-S Int. Wireless Symp. (IWS)*, 2023. doi:10.1109/IWS58240.2023.10222813
4. X. Zhang, G. Cheng, L. Yang, Y. Li, X. Du, "A metasurface-based dual-polarized filtering antenna with high isolation and wide out-of-band suppression," *IEEE Antennas Wireless Propag. Lett.*, 2026. doi:10.1109/LAWP.2025.3650577
5. S. Liu, Z. Wang, Y. Dong, "Low-profile metasurface-inspired dual-polarized cavity antenna for 5G NR applications," *Asia-Pacific Microwave Conf. (APMC)*, 2020. doi:10.1109/APMC47863.2020.9331526
6. H. Guo, D. Zhang, Y. Juan, Z. Ding, H. Jin, "A hybrid-fed dual-polarized patch antenna with metasurface coverage for 5G applications," *Progress In Electromagnetics Research Letters*, 2023. doi:10.2528/PIERL23040403
7. L. T. C. Ha, S. X. Ta, N. X. Quyen, N. K. Kiem, D.-N. Chien, "High-isolation wide-beam dual-polarized antenna utilizing symmetrical feeding," *Progress In Electromagnetics Research M*, 2022. doi:10.2528/PIERM22050201
8. J. H. Chen, L. H. Ye, T. Liu, D.-L. Wu, "A low-profile dual-polarized patch antenna with simple feed and multiple decoupling techniques," *IEEE Antennas Wireless Propag. Lett.*, 2023. doi:10.1109/LAWP.2023.3268344
9. D.-L. Wu, W. H. Guo, W. J. Zhu, F. Jiang, "Broadband hybrid decoupling method for a dual-polarized antenna with high isolation," *IEEE Antennas Wireless Propag. Lett.*, 2024. doi:10.1109/LAWP.2024.3383478
10. H. Youn, Y.-W. Kim, Y.-H. Han, J.-Y. Park, B. Lee, "Design of wideband high-isolation dual-polarized aperture coupled microstrip patch antenna," *J. Korean Inst. Electromagn. Eng. Sci.*, 2020. doi:10.5515/KJKIEES.2020.31.5.414
11. J.-X. Chen, T.-Y. Yan, J.-Y. Yang, X.-H. Ding, L.-L. Yang, "Dual-polarized heterogeneous stacked patch antenna with stable radiation performance and high efficiency," *IEEE Antennas Wireless Propag. Lett.*, 2024. doi:10.1109/LAWP.2024.3394831
12. S.-P. Gao, J. L.-W. Li, M. S. Leong, T.-S. Yeo, "A broad-band dual-polarized microstrip patch antenna with aperture coupling," *IEEE Trans. Antennas Propag.*, 2003. doi:10.1109/TAP.2003.811080
13. X. Liang, S.-S. Zhong, W. Wang, "Design of a high isolation dual-polarized slot-coupled microstrip antenna," *Microw. Opt. Technol. Lett.*, vol. 47, pp. 212–215, 2005. doi:10.1002/mop.21126
14. F. Rostan, W. Wiesbeck, "Design considerations for dual polarized aperture-coupled microstrip patch antennas," *IEEE APS Int. Symp.*, 1995. doi:10.1109/APS.1995.531005
15. H. Huang, X. Li, Y. Liu, "A low-profile, single-ended and dual-polarized patch antenna for 5G application," *IEEE Trans. Antennas Propag.*, 2020. doi:10.1109/TAP.2019.2948743
