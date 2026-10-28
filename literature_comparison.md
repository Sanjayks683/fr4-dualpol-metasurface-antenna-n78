# Literature Comparison: Iteration 1 (FR4)

> **Final design (18 October 2026).** The "This work" values in this document are for the base design. The released final design (passive mirror cable, 0.45 mm patch offset, 6.0 mm port-1 stub) gives S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–56.2 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated; its comparison with the same literature is in [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md), Section 8.

A wider prior-art search (410 papers) and the resulting novelty analysis are in [novelty_assessment.md](novelty_assessment.md). A literature review written from verified references only is in [literature_review.md](literature_review.md).

This document compares the final FR4 design (`final_design_report.md`) with the literature. Section 1 checks the six papers cited in the Review 1 literature review; Section 2 compares against them as presented. Section 3 compares against published designs that were verified, and Section 4 summarizes where the design stands.

Every number for "this work" is simulated (HFSS, converged); every number for a published design is quoted from that paper's abstract, which reports measurements unless stated otherwise. Checked October 2026.

---

## 1. Verification of the Review 1 Citations

The Review 1 report (`review_1_report.md`, Sections 1.2–1.3) and slides (`review_1_presentation.md`, Slides 3–4) cite six papers. Each was searched by title and author in **Crossref**, which assigns the DOIs for every IEEE TAP and AWPL article, and in **OpenAlex**.

| Citation as given in Review 1 | Search result | Status |
| :--- | :--- | :--- |
| D. M. Pozar (1985), "A Microstrip Antenna Aperture-Coupled to a Microstripline" | Exists: *Electronics Letters*, vol. 21, no. 2, pp. 49–50, 17 Jan 1985, doi:10.1049/el:19850034 | **Real**, but published in Electronics Letters (not IEEE), and it describes a **single-port** antenna. The isolation, F/B and efficiency values attributed to it cannot come from it. |
| J. S. Row et al., IEEE TAP 2005, "Dual-Polarized Aperture-Coupled Microstrip Antennas" | No match. J.-S. Row's IEEE TAP papers from 2005–2006 are "Design of aperture-coupled annular-ring microstrip antennas for circular polarization" (2005) and "Aperture-coupled microstrip antennas with switchable polarization" (2006). | **Not found** |
| S. L. Cui et al., IEEE TAP 2014, "Decoupling of Dual-Polarized Patch Antennas Using Defected Ground Structures" | No match | **Not found** |
| X. Ding et al., IEEE TAP 2017, "Metasurface-Based High-Isolation Dual-Polarized Array" | No match | **Not found** |
| Y. Li et al., IEEE AWPL 2020, "Decoupling of Dual-Polarized Antennas Using Compact Defected Ground Resonators" | No match | **Not found** |
| K. Yang et al., IEEE TAP 2022, "Hybrid Decoupling Method for Dual-Polarized Base Station Antennas" | No match. A real 2024 AWPL paper uses a similar idea ([7] below). | **Not found** |

The project documents also disagree with each other about these papers. For example, "Cui et al." is described as:

| Source | Bandwidth | Isolation | Technique |
| :--- | :---: | :---: | :--- |
| `review_1_report.md` | 8.5% | 36 dB | DGS |
| `expected_results_and_benchmarks.md` | 22% | 42 dB | 4-port differential feed with hybrid rings |
| The original final report | 8.5% | 38.5 dB peak | DGS |

**Recommendation:** do not cite these five papers again, and replace the Review 1 literature table with verified references, such as those in Section 3, in the next review. Pozar (1985) can stay, cited correctly as the origin of aperture coupling.

---

## 2. This Work vs the Review 1 Table (as presented; unverified)

Values below are as printed in `review_1_report.md`, Table 1.3. Because five of the six sources could not be found, this table shows how the design compares with what was presented, **not** with established results.

| Review 1 row | Bandwidth | Peak isolation | Avg. isolation | Gain | Efficiency | F/B |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| "Pozar (1985)" | 4.2% | ~18 dB | ~18 dB | 6.2 dBi | ~85% | ~10 dB |
| "Row et al. (2005)" | 6.8% | 28.0 dB | 24.0 dB | 7.2 dBi | 88% | 13.5 dB |
| "Cui et al. (2014)" | 8.5% | 36.0 dB | 30.0 dB | 7.5 dBi | 90% | 12.0 dB |
| "Ding et al. (2017)" | 11.2% | 38.0 dB | 32.0 dB | 8.2 dBi | 92% | 14.0 dB |
| "Li et al. (2020)" | 12.0% | 42.5 dB | 34.0 dB | 7.8 dBi | 94% | 14.5 dB |
| "Yang et al. (2022)" | 14.0% | 45.0 dB | 38.0 dB | 8.1 dBi | 93% | 15.0 dB |
| Review 1 target for this work | ≥ 14.3% | > 50 dB | > 35 dB | > 8.0 dBi | > 95% | > 15.5 dB |
| **This work, low profile (simulated)** | **23.6% / 25.5%** | **57.2 dB** | **48.9 dB (worst case 46.3 dB)** | **8.07–8.87 dBi realized** | **90.3–93.7%** | **8.7–12.4 dB** |
| **This work, 15 mm reflector (simulated)** | **22.4% / 24.9%** | **44.5 dB** | **42.8 dB (worst case 42.2 dB)** | **8.69–9.49 dBi realized** | **89.8–93.8%** | **16.5–25.7 dB** |
| **This work, hardware model (simulated)** | **23.9% / 25.7%** | **53.0 dB** (first order) | **45.3 dB (worst case 43.3 dB), first order; worst case 48.4 dB on the most refined mesh** | **7.7–8.8 dBi realized** | **86–90%** (second order; 89.0–92.7% first order) | **8.7–12.4 dB** |

Measured against the targets Review 1 set for itself:
- **Met:** bandwidth (≥ 14.3%), average isolation (> 35 dB), peak isolation (> 50 dB: 57.2 dB in the design model, 53.0 dB in the hardware model) and gain (> 8.0 dBi at every n78 frequency in the design model; 7.92 dBi minimum in the hardware model). Worst-case isolation across n78 is also given, since the average hides the weakest frequency.
- **Not met:** efficiency, at 89–94%, falls short of > 95%. That target is not realistic on FR4 (tan δ = 0.02); the coax feed brought it within a few points.
- **F/B:** met only with the reflector.

---

## 3. Comparison with Verified Published Designs

| Ref. | Antenna | Band | Bandwidth | Port isolation | Gain | Efficiency | Cross-pol | F/B | Height | Result |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [1] Pozar 1985 | Single-port aperture-coupled patch (origin of the technique) | — | — | n/a (1 port) | — | — | — | — | — | Measured |
| [2] Wong et al. 2002 | Dual-pol aperture-coupled patch, modified H-shaped slots | n/s | n/s | ≈ 20 dB | n/s | n/s | n/s | n/s | n/s | Measured |
| [3] Gao & Sambell 2005 | Dual-pol proximity-coupled patch | n/s | 22% / 21.3% | > 34 dB | n/s | n/s | < −21 dB | n/s | n/s | Measured |
| [4] Le Thi et al. 2021 | Dual-pol magneto-electric dipole, aperture-coupled through a crossed slot, high-impedance-surface backed | 3.02–4.02 GHz | 33% (VSWR < 1.5) | > 25 dB | 7.9–8.5 dBi | n/s | < −20 dB | > 18 dB | 12.5 mm (0.125 λ_min) | Measured |
| [5] Chen et al. 2023 | Dual-pol patch; slot feed plus balun, several decoupling techniques | 3.3–3.8 GHz (n78) | covers n78 | 45 dB (52 dB sim.) | n/s | n/s | n/s | n/s | 0.08 λ0 | Measured |
| [6] Wu R. K. et al. 2023 | Crossed dipoles over a metasurface (AMC) | 1.45–2.95 GHz | 68.2% | > 30 dB | 9 ± 1 dBi realized | n/s | n/s | n/s | 0.15 λ0 | Measured |
| [7] Wu D.-L. et al. 2024 | Dual-pol dipole, hybrid decoupling | 1.73–2.73 GHz | 44.8% | > 48.3 dB (52.4 dB sim.) | 8.6 ± 0.7 / 8.7 ± 0.6 dBi realized | 86.2% avg. | n/s | n/s | n/s | Measured |
| [8] Dai et al. 2025 | Dual-pol patch with 4×4 metasurface | 6.38–10.3 GHz | ≈ 47% (computed from the stated band) | > 16 dB | n/s | n/s | n/s | n/s | 3.2 mm | Measured |
| [9] Zhang et al. 2026 | Dual-pol filtering antenna: 3×3 metasurface, cross-shaped ground slot, orthogonal microstrip feeds, **single-ended** (no differential feed); Π-shaped feed stubs | 3.30–4.05 GHz | 20.41% | > 32 dB | n/s | n/s | XPD > 25 dB | n/s | 0.045 λ0 | n/s |
| **This work** | Dual-pol aperture-coupled patch, symmetric T-slots, 3×3 metasurface, coax-fed short microstrips, FR4 only | 3.145–3.985 / 3.185–4.115 GHz | **23.6% / 25.5%** | **≥ 46.3 dB** | **8.07–8.87 dBi realized** | **90.3–93.7%** | **≤ −36.6 dB broadside; ≤ −22.3 dB within HPBW** | 8.7–12.4 dB | 10.9 mm (0.127 λ0) | Simulated |
| **This work + reflector** | As above, plus a PEC reflector 15 mm below | 3.150–3.945 / 3.185–4.090 GHz | 22.4% / 24.9% | ≥ 42.2 dB | 8.69–9.49 dBi realized | 89.8–93.8% | ≤ −32.0 dB broadside; ≤ −16.5 dB within HPBW | **16.5–25.7 dB** | 25.9 mm (0.30 λ0) | Simulated |
| **This work, hardware model** | As "This work", with 35 µm rough copper and nylon standoffs modeled; feed tuned on this model | 3.135–3.985 / 3.175–4.110 GHz | 23.9% / 25.7% | 43–48 dB (across solver settings) | 7.7–8.8 dBi realized | 86–90% (second order) | ≤ −38.5 dB broadside; ≤ −21.6 dB within HPBW | 8.7–12.4 dB | 10.9 mm (0.127 λ0) | Simulated |

"n/s" means not stated in the abstract. Some of those values may be in the full papers. [9]'s abstract does not say whether its results are measured; its full text has not been read yet. λ0 is defined at different frequencies in different papers, so heights are only roughly comparable. At 3.5 GHz, [4]'s 12.5 mm is 0.146 λ0, against 0.127 λ0 for this work.

---

## 4. Where This Design Stands

- **Isolation.** *Update, 18 October 2026: the simulated isolation of the hardware model is 43–48 dB across solver settings (48.4 dB on the most refined mesh; see the root README, "Solver accuracy"). The comparison below uses the first-order values; the measurement confirms or corrects them.* At ≥ 46.3 dB (≥ 43.3 dB in the hardware model, first order), this design isolates better than the other aperture- and proximity-coupled designs [2]–[4] and the metasurface designs [6], [8]. It is below the best n78 patch [5] (45 dB measured, 52 dB simulated) and the dedicated hybrid-decoupling dipole [7] (48.3 dB measured, 52.4 dB simulated). The comparison is simulation against measurement, though: [5] lost 7 dB and [7] about 4 dB going from simulation to prototype. Measured from the hardware model, a similar loss would put a prototype near 39–44 dB, still ahead of [2]–[4], [6] and [8]. The hardware model already includes the feed, copper and standoffs. The isolation needs no decoupling structure, because it comes from the symmetric slot layout.
- **Closest architecture [9] (added 28 October 2026).** Zhang et al. is the published design closest to this one: a 3×3 metasurface, a slotted ground plane and orthogonal single-ended microstrip feeds, without differential feeding. It reports > 32 dB isolation over 3.30–4.05 GHz (20.41%). With the same feeding principle, this design reaches 43–48 dB in the hardware model (base design, across solver settings) and **54.0 dB** in the released final design (mirror cable plus 0.45 mm patch offset; 50.6–56.2 dB over 19 tolerance cases), all simulated. [9] keeps two advantages: a much lower profile (0.045 λ0 against 0.127 λ0) and an integrated filtering response (> 23 dB out-of-band suppression up to 2.2 f0), which this design does not attempt. Its port-1 bandwidth is similar (20.41% against 20.1% for the final design's port 1). The isolation advantage can only be claimed on equal terms once this design is measured and [9]'s full text confirms its feed and whether its results are measured.
- **Bandwidth.** It covers n78 on both ports, comparable to the patch designs [3], [5]. It is narrower than the dipole-based [4], [6], [7], which target much wider multi-band base-station coverage.
- **Gain and efficiency.** Realized gain of 8.07–8.87 dBi (8.69–9.49 dBi with the reflector) is comparable to [4] and [7]. The 90.3–93.7% radiation efficiency (first order; 86–90% in the hardware model with second-order elements) is at or above the 86.2% reported in [7], while using only FR4. None of these abstracts state their substrate, so no cost comparison is claimed.
- **Polarization purity.** Broadside cross-polarization of −36.6 dB or better (−38.5 dB in the hardware model), and −22.3 dB or better within the half-power beam, is lower than the levels reported in [3] (< −21 dB) and [4] (< −20 dB). The abstracts don't define their cross-pol measure, so this is indicative.
- **Front-to-back ratio.** Without a reflector it is weaker than [4] (> 18 dB, which uses a high-impedance surface). With the 15 mm reflector it exceeds [4] at a height of 25.9 mm.
- **Profile.** 0.127 λ0 is lower than [4] (0.146 λ0 at 3.5 GHz) and [6] (0.15 λ0), and higher than [5] (0.08 λ0).
- **Maturity.** Every published row except [9] (not stated in its abstract) is a measured prototype. This work is simulation only, and fabrication and measurement are the step needed before these comparisons can be claimed on equal terms.

---

## 5. References (verified)

1. D. M. Pozar, "Microstrip antenna aperture-coupled to a microstripline," *Electronics Letters*, vol. 21, no. 2, pp. 49–50, 1985. doi:10.1049/el:19850034
2. K.-L. Wong, H.-C. Tung, T.-W. Chiou, "Broadband dual-polarized aperture-coupled patch antennas with modified H-shaped coupling slots," *IEEE Trans. Antennas Propag.*, 2002. doi:10.1109/8.997993
3. S. Gao, A. Sambell, "Dual-polarized broad-band microstrip antennas fed by proximity coupling," *IEEE Trans. Antennas Propag.*, vol. 53, no. 1, pp. 526–530, 2005. doi:10.1109/TAP.2004.838763
4. C. H. Le Thi, S. X. Ta, X. Q. Nguyen, K. K. Nguyen, "Design of compact broadband dual-polarized antenna for 5G applications," *Int. J. RF Microw. Comput.-Aided Eng.*, 2021. doi:10.1002/mmce.22615
5. J. H. Chen, L. H. Ye, T. Liu, D.-L. Wu, "A low-profile dual-polarized patch antenna with simple feed and multiple decoupling techniques," *IEEE Antennas Wireless Propag. Lett.*, 2023. doi:10.1109/LAWP.2023.3268344
6. R. K. Wu, S. Cao, Y. Liu, S. Cai, "A wideband low-profile dual-polarized antenna based on a metasurface," *Electronics*, vol. 12, no. 23, 4739, 2023. doi:10.3390/electronics12234739
7. D.-L. Wu, W. H. Guo, W. J. Zhu, F. Jiang, "Broadband hybrid decoupling method for a dual-polarized antenna with high isolation," *IEEE Antennas Wireless Propag. Lett.*, 2024. doi:10.1109/LAWP.2024.3383478
8. X. Dai, J. Zhao, Z. Shen, H. Hu, "A broadband low-profile dual-polarized antenna based on a metasurface," *Radioengineering*, 2025. doi:10.13164/re.2025.0641
9. X. Zhang, G. Cheng, L. Yang, Y. Li, X. Du, L. Li, Z. Huang, "A metasurface-based dual-polarized filtering antenna with high isolation and wide out-of-band suppression," *IEEE Antennas Wireless Propag. Lett.*, vol. 25, no. 3, pp. 1169–1173, 2026. doi:10.1109/LAWP.2025.3650577
