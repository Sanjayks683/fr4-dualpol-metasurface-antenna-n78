# Literature Review (Verified References)

> **Final design (18 October 2026).** The "This work" values in this document are for the base design. The released final design (passive mirror cable, 0.45 mm patch offset, 6.0 mm port-1 stub) gives S11 / S22 ≤ −11.71 / −13.85 dB, −10 dB bands 20.1% / 25.9%, isolation 54.0 dB (50.6–56.2 dB over manufacturing tolerances), 7.7–8.8 dBi, 86–90% radiation efficiency, all simulated; its comparison with the same literature is in [DESIGN_REPORT.md](Iteration_3_Symmetry/production/DESIGN_REPORT.md), Section 8.

This review replaces the Review 1 literature section. Five of the six papers cited there could not be found in Crossref or OpenAlex ([literature_comparison.md](literature_comparison.md), Section 1). Every reference below exists, with the DOI given, and each was found through OpenAlex in October 2026. The figures quoted come from the papers' abstracts, which report measured results unless noted otherwise. The method of the search and the claim-by-claim novelty analysis are in [novelty_assessment.md](novelty_assessment.md).

## 1. Aperture-coupled patch antennas

Pozar introduced aperture coupling in 1985 [1]: a microstrip line under the ground plane feeds a patch through a slot. This separates the feed and the radiator onto different layers, so each can use its own substrate and the feed network does not radiate. Bandwidth was later widened by stacking patches and shaping the slot. Gao et al. combined stacked patches with an H-shaped aperture to reach 24.4% bandwidth, more than 30 dB isolation and a front-to-back ratio above 22 dB [12]. Wong et al. bent the arms of H-shaped slots inward to improve dual-polarized isolation to 20 dB [2]. Gao and Sambell reached 22% and 21.3% bandwidth for the two ports with proximity coupling instead of slots, with isolation above 34 dB [3].

## 2. Port isolation in dual-polarized patches

A dual-polarized patch needs two orthogonal feeds, and the coupling between them limits isolation:
- **Bandwidth trade-off.** Rostan and Wiesbeck compared crossed and offset slot layouts and showed that isolation falls as bandwidth rises; a dedicated subarray feed reached more than 45 dB [14].
- **Orthogonal H-slots and T layouts.** Orthogonal H-slots gave more than 40.5 dB at X-band [13]. A "T" arrangement of dumbbell slots gave 34.6–40 dB at 2.9 GHz [10].
- **Mixed feeds.** Combining an aperture feed with a 180°-fed pair of strips gave about 40 dB over 14% bandwidth [15].
- **Decoupling structures at n78.** Chen et al. combined several decoupling techniques in a low-profile patch and measured 45 dB (52 dB simulated) [5]. Wu et al. used a broadband hybrid decoupling network on a dipole and measured more than 48.3 dB [7]. Both papers show a 4–7 dB loss of isolation between simulation and prototype.
- **Differential feeding.** This currently gives the highest isolation, because one port's excitation is balanced while the other's is not. Ha et al. paired one single-ended and one differential port on crossed dipoles for more than 40 dB across n78 [9].

## 3. Metasurface antennas

A metasurface, here a lattice of patches, can serve as the radiator, as a superstrate, or as a reflector:
- **As the radiator.** Lin and Chen used characteristic mode analysis to show that, when a metasurface is fed through resonant apertures, both the metasurface modes and the aperture modes contribute to bandwidth and isolation. Their design reached 25% bandwidth at 5 GHz with |S21| below −34 dB [16].
- **Mode optimization.** Liu et al. moved the current maxima of two degenerate modes of a 4×4 metasurface to its edges and fed each mode differentially through two slots, reaching 53 dB isolation and 36% bandwidth at a 0.05 λ0 profile [17].
- **As a reflector.** Wu et al. used a metasurface as an artificial magnetic conductor under crossed dipoles. This cut the profile to 0.15 λ0 with 68.2% bandwidth and more than 30 dB isolation [6]. Dai et al. loaded a patch with a 4×4 metasurface for about 47% bandwidth at 6.4–10.3 GHz [8].

At 3.5 GHz and n78:
- **Ta et al.** used the symmetry of a metasurface antenna to apply differential feeding: 2.93–3.90 GHz (28.4%), more than 43 dB isolation and above 8 dBi realized gain [18].
- **Liu, Wang and Dong** built a metasurface-inspired cavity antenna fed by orthogonal slot-coupled lines, covering 3.18–4.16 GHz with over 84% radiation efficiency, and extracted an equivalent circuit to explain it [19].
- **Guo et al.** loaded a hybrid-fed patch with a 5×5 metasurface: more than 35 dB isolation over 3.24–3.66 GHz [20].
- **Cen et al.** used a dual-layer metasurface for dual-band operation, with more than 40 dB isolation at 3.22–3.72 GHz [21].
- **Zhang et al.** is architecturally the closest design to this work: a 3×3 metasurface, a slotted ground and orthogonal microstrip feeds, without differential feeding. It reaches more than 32 dB isolation over 3.30–4.05 GHz [22].

## 4. n78 base-station elements

Le Thi et al. fed a magneto-electric dipole through a crossed slot over a high-impedance surface: 3.02–4.02 GHz, more than 25 dB isolation and 7.9–8.5 dBi gain [4]. Chen et al. stacked a dielectric patch over a metal patch to reach over 90% efficiency with |S11| below −15 dB across n78 [11].

## 5. Gap addressed by this work

| Approach | Typical isolation at n78 | Cost |
| :--- | :---: | :--- |
| Single-ended feeds with a metasurface [20], [22] | 32–35 dB | Simple |
| Decoupling networks or structures [5], [7] | 45–48 dB | Extra circuitry and layout area |
| Differential feeding [9], [17], [18] | 40–53 dB | Baluns or 180° hybrids per port |
| **This work: single-ended feeds, symmetric T-slots, 3×3 metasurface, all FR4** | **43–48 dB (simulated, hardware model, across solver settings)** | **Simple; no balun, hybrid or decoupling structure** |

This work keeps the single-ended feed of [22] but uses slot parity to reach the isolation of the differential-fed designs. It also keeps 89–93% radiation efficiency on FR4 by printing the radiators on the air-facing sides of their boards and feeding them through semi-rigid coax that leaves only 5–10 mm of microstrip on the laminate. Whether that combination holds up in hardware is the purpose of the prototype ([Iteration_1_FR4/measurement/README.md](Iteration_1_FR4/measurement/README.md)).

## References

1. D. M. Pozar, "Microstrip antenna aperture-coupled to a microstripline," *Electron. Lett.*, vol. 21, no. 2, pp. 49–50, 1985. doi:10.1049/el:19850034
2. K.-L. Wong, H.-C. Tung, T.-W. Chiou, "Broadband dual-polarized aperture-coupled patch antennas with modified H-shaped coupling slots," *IEEE Trans. Antennas Propag.*, 2002. doi:10.1109/8.997993
3. S. Gao, A. Sambell, "Dual-polarized broad-band microstrip antennas fed by proximity coupling," *IEEE Trans. Antennas Propag.*, vol. 53, no. 1, pp. 526–530, 2005. doi:10.1109/TAP.2004.838763
4. C. H. Le Thi, S. X. Ta, X. Q. Nguyen, K. K. Nguyen, "Design of compact broadband dual-polarized antenna for 5G applications," *Int. J. RF Microw. Comput.-Aided Eng.*, 2021. doi:10.1002/mmce.22615
5. J. H. Chen, L. H. Ye, T. Liu, D.-L. Wu, "A low-profile dual-polarized patch antenna with simple feed and multiple decoupling techniques," *IEEE Antennas Wireless Propag. Lett.*, 2023. doi:10.1109/LAWP.2023.3268344
6. R. K. Wu, S. Cao, Y. Liu, S. Cai, "A wideband low-profile dual-polarized antenna based on a metasurface," *Electronics*, vol. 12, no. 23, 4739, 2023. doi:10.3390/electronics12234739
7. D.-L. Wu, W. H. Guo, W. J. Zhu, F. Jiang, "Broadband hybrid decoupling method for a dual-polarized antenna with high isolation," *IEEE Antennas Wireless Propag. Lett.*, 2024. doi:10.1109/LAWP.2024.3383478
8. X. Dai, J. Zhao, Z. Shen, H. Hu, "A broadband low-profile dual-polarized antenna based on a metasurface," *Radioengineering*, 2025. doi:10.13164/re.2025.0641
9. L. T. C. Ha, S. X. Ta, N. X. Quyen, N. K. Kiem, D.-N. Chien, "High-isolation wide-beam dual-polarized antenna utilizing symmetrical feeding," *Progress In Electromagnetics Research M*, 2022. doi:10.2528/PIERM22050201
10. H. Youn, Y.-W. Kim, Y.-H. Han, J.-Y. Park, B. Lee, "Design of wideband high-isolation dual-polarized aperture coupled microstrip patch antenna," *J. Korean Inst. Electromagn. Eng. Sci.*, 2020. doi:10.5515/KJKIEES.2020.31.5.414
11. J.-X. Chen, T.-Y. Yan, J.-Y. Yang, X.-H. Ding, L.-L. Yang, "Dual-polarized heterogeneous stacked patch antenna with stable radiation performance and high efficiency," *IEEE Antennas Wireless Propag. Lett.*, 2024. doi:10.1109/LAWP.2024.3394831
12. S.-P. Gao, J. L.-W. Li, M. S. Leong, T.-S. Yeo, "A broad-band dual-polarized microstrip patch antenna with aperture coupling," *IEEE Trans. Antennas Propag.*, 2003. doi:10.1109/TAP.2003.811080
13. X. Liang, S.-S. Zhong, W. Wang, "Design of a high isolation dual-polarized slot-coupled microstrip antenna," *Microw. Opt. Technol. Lett.*, vol. 47, pp. 212–215, 2005. doi:10.1002/mop.21126
14. F. Rostan, W. Wiesbeck, "Design considerations for dual polarized aperture-coupled microstrip patch antennas," *IEEE APS Int. Symp.*, 1995. doi:10.1109/APS.1995.531005
15. C.-Y.-D. Sim, C.-C. Chang, J.-S. Row, "Dual-feed dual-polarized patch antenna with low cross polarization and high isolation," *IEEE Trans. Antennas Propag.*, 2009. doi:10.1109/TAP.2009.2028702
16. F. H. Lin, Z. N. Chen, "Resonant metasurface antennas with resonant apertures: characteristic mode analysis and dual-polarized broadband low-profile design," *IEEE Trans. Antennas Propag.*, 2020. doi:10.1109/TAP.2020.3028246
17. S. Liu, D. Yang, Y. Chen, X. Zhang, Y. Xiang, "High isolation and low cross-polarization of low-profile dual-polarized antennas via metasurface mode optimization," *IEEE Trans. Antennas Propag.*, 2020. doi:10.1109/TAP.2020.3030107
18. S. X. Ta, N. Nguyen-Trong, V. C. Nguyen, K. K. Nguyen, D. N. Chien, "Broadband dual-polarized antenna using metasurface for full-duplex applications," *IEEE Antennas Wireless Propag. Lett.*, 2020. doi:10.1109/LAWP.2020.3047231
19. S. Liu, Z. Wang, Y. Dong, "Low-profile metasurface-inspired dual-polarized cavity antenna for 5G NR applications," *Asia-Pacific Microwave Conf. (APMC)*, 2020. doi:10.1109/APMC47863.2020.9331526
20. H. Guo, D. Zhang, Y. Juan, Z. Ding, H. Jin, "A hybrid-fed dual-polarized patch antenna with metasurface coverage for 5G applications," *Progress In Electromagnetics Research Letters*, 2023. doi:10.2528/PIERL23040403
21. H. Cen, Y. Juan, Y. Chang, Y. Han, "Dual-band and dual-polarized antenna using metasurface for 5G application," *IEEE MTT-S Int. Wireless Symp. (IWS)*, 2023. doi:10.1109/IWS58240.2023.10222813
22. X. Zhang, G. Cheng, L. Yang, Y. Li, X. Du, "A metasurface-based dual-polarized filtering antenna with high isolation and wide out-of-band suppression," *IEEE Antennas Wireless Propag. Lett.*, 2026. doi:10.1109/LAWP.2025.3650577
