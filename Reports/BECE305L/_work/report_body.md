# CHAPTER 1 | INTRODUCTION

## 1.1 Background and Motivation

A dual-polarized antenna provides two orthogonal radiation channels within the same physical aperture. This is useful in a 5G base-station element, where space is limited and the two channels should remain well matched without coupling strongly into one another. The present project addresses the 3.3–3.8 GHz n78 band through a two-port, aperture-coupled patch antenna built on standard FR4. The central question is whether a relatively simple single-ended feed can achieve strong isolation while retaining useful bandwidth, gain and efficiency.

Microstrip antennas are attractive because their metal patterns can be manufactured using established printed-circuit processes. Their design nevertheless involves several competing effects. Increasing the separation between a patch and its ground plane can broaden the response, but it also changes the coupling through the slots and increases the height. A metasurface can add useful resonances, but its spacing and cell dimensions introduce further dependencies. FR4 reduces material cost and simplifies sourcing, while its dielectric loss makes long microwave feed lines undesirable [1], [2].

These considerations led to a three-board arrangement with air gaps between the ground, patch and metasurface. The radiating copper faces the air gaps, and semi-rigid coax carries each signal close to its coupling slot. A later refinement adds a passive mirror conductor and a small printed patch offset to reduce residual interport coupling. The report follows that progression from physical reasoning to controlled simulation checks, rather than treating a single favourable response curve as sufficient evidence.

## 1.2 Problem Statement

The design problem is to realize two single-ended 50 Ω feeds that cover the entire n78 band with reflection coefficients below −10 dB, radiate in orthogonal linear polarizations and exhibit low coupling. These requirements must be met using an all-FR4 board stack of practical size, with realistic coax transitions, conductor loss and mechanical supports included in the electromagnetic model.

Isolation is the most demanding part of this problem. A nominally symmetric patch does not ensure a symmetric complete antenna: the coax shields, feed lines, slots, supports and nearby conductors can all contribute to the coupling. Furthermore, when S21 approaches −54 dB, its magnitude is only about 0.002. Changes caused by the numerical mesh can then be comparable with the quantity being predicted. The project must therefore address the physical design and the credibility of the prediction together.

## 1.3 Project Objectives

The objectives are to develop a reproducible antenna model, understand the mechanisms governing matching and isolation, and release a consistent fabrication package. The specific performance aims are full n78 matching at both ports, at least 40 dB nominal simulated isolation, approximately 8 dBi realized gain and radiation efficiency above 80%. The isolation aim is a design objective; it does not imply that a measured result has already been obtained.

The work also seeks to establish whether the passive mirror conductor and patch offset make a measurable difference to the simulated response. This requires comparisons at the same feed-stub length, a check of the mesh dependence and tolerance studies that extend beyond the ideal geometry. Finally, the model must translate into Gerber files, an assembly method and a measurement procedure without changing the intended dimensions.

## 1.4 Scope of the Work

The completed scope covers analytical starting estimates, parametric modelling in Ansys HFSS 2025 R2 Student, full-wave simulation, numerical and manufacturing sensitivity studies, and preparation of the prototype boards. The released design uses a 6.0 mm port-1 open stub, a −0.45 mm patch offset and the passive mirror conductor. Earlier versions are used only where they explain a design decision or provide a clearly identified control.

All antenna performance reported here is simulated. Fabrication, assembly and calibrated measurements remain the next experimental stage. This distinction is especially important for isolation, because the real test cables continue beyond the modelled coax ends and may introduce an additional coupling path. The report therefore presents the design as ready for prototype evaluation, with its remaining uncertainty stated alongside the results.

# CHAPTER 2 | LITERATURE REVIEW

## 2.1 Aperture Coupling and Metasurface Loading

Aperture coupling separates the feed structure from the radiating patch through a slotted ground plane. Energy passes through the aperture rather than through a direct conducting connection to the patch. This arrangement gives useful control over coupling, while allowing the feed and radiating regions to be designed for different purposes. Pozar's original aperture-coupled microstrip work provides the foundation for this approach [2].

The metasurface introduces another set of resonant elements above or within the radiating structure. Its contribution depends on how it is excited and how it interacts with the underlying patch and apertures. Lin and Chen examined these interactions through characteristic-mode analysis, showing why aperture and metasurface resonances need to be considered together [3]. For the present project, that finding motivates full-wave tuning of the complete stack after analytical synthesis has established reasonable starting dimensions.

## 2.2 High Isolation Through Modal Control and Differential Feeding

Liu et al. used metasurface mode optimization to obtain high isolation and low cross-polarization in a low-profile dual-polarized antenna [4]. Their reported bandwidth of 36% and isolation of 53 dB show what can be achieved when the radiating modes and their excitation are coordinated. The important lesson for this project is that high isolation is a property of the complete excitation scheme, rather than of the patch shape alone.

Ta et al. applied structural symmetry and differential feeding to a metasurface antenna operating around 3.5 GHz [5]. The reported 2.93–3.90 GHz band, isolation above 43 dB and realized gain above 8 dBi provide a relevant n78 benchmark. Differential feeding is effective, but it changes the feed-network requirements. The present design instead retains two single-ended coax ports and investigates how much residual coupling can be reduced through passive geometric compensation.

## 2.3 Decoupling Structures and Alternative Radiators

Chen et al. combined a simple feed arrangement with multiple decoupling techniques in a low-profile dual-polarized patch antenna [6]. The reported isolation around 45 dB illustrates the benefit of treating several coupling paths together. It also highlights a practical trade-off: extra decoupling features can improve isolation, but they introduce additional geometry and tuning requirements.

Le Thi et al. studied a compact broadband dual-polarized antenna using a crossed-slot magnetoelectric arrangement and a high-impedance surface [9]. Its reported 3.02–4.02 GHz bandwidth and 7.9–8.5 dBi gain are useful reference points for broadband n78 elements. Wu et al. used a metasurface in a different role, beneath crossed dipoles, to reduce profile while maintaining wideband operation [8]. These studies show that a metasurface is a design tool whose role must be specified; results from a reflector-backed dipole cannot be transferred directly to a patch with a superstrate.

## 2.4 Single Ended Metasurface Antennas

Guo et al. presented a hybrid-fed patch with a 5 × 5 metasurface cover [7]. Orthogonal feeds on different dielectric layers produced isolation above 35 dB, with a measured 12% impedance bandwidth from 3.24 to 3.66 GHz and gain of about 5.32 dBi at 3.5 GHz. This is a useful comparison because it retains a relatively direct feeding arrangement while using metasurface loading to improve the radiating response.

The present antenna follows a related objective but uses a 3 × 3 metasurface and two slot-coupled single-ended feeds. Its distinguishing design choice is the combined use of a passive mirror conductor and an offset patch to compensate the residual coupling of the complete feed-and-radiator assembly. The value of this combination is assessed by removing each feature in turn at the released 6.0 mm stub length.

[[TABLE literature]]

## 2.5 Research Gap and Project Contribution

The reviewed work establishes that broad bandwidth and high isolation are achievable, but the means of obtaining them differ. Some designs rely on differential excitation, some use several decoupling structures, and others accept lower isolation in exchange for feed simplicity. This project investigates a narrower question: whether a low-cost, air-spaced FR4 patch stack can retain single-ended feeds and improve its residual isolation through two coordinated geometric corrections.

Passive dummy conductors are already present in antenna research, so the mirror conductor alone should not be described as an entirely new principle. Wolosinski, Fusco and Rulikowski, for example, studied symmetry and dummy-cable effects in a different dual-polarized antenna arrangement [10]. The contribution examined here is the specific combination of a compensating conductor, a printed patch offset and the slot-coupled metasurface stack. The simulation supports its usefulness in this geometry; broader novelty or patentability is not established by a performance table.

# CHAPTER 3 | DESIGN AND ANALYSIS

## 3.1 Substrate Selection and Design Requirements

Standard FR4 was selected for all three boards to keep the design compatible with ordinary PCB fabrication. The nominal simulation uses relative permittivity 4.4, loss tangent 0.02 and board thickness 0.8 mm. These are model values, not a characterization of every commercially available FR4 laminate. The tolerance study consequently includes relative permittivity values from 4.2 to 4.6.

The material decision affects the feed architecture. Rather than carrying the signals across long FR4 microstrips, semi-rigid coax is brought close to each aperture. Only 9.5 mm of microstrip remains before the port-1 slot and 5.0 mm before the port-2 slot. The patch and metasurface copper are printed on the undersides of their boards, facing the adjacent air gaps. This places much of the radiating field in air while retaining FR4 as a mechanical carrier.

[[TABLE specifications]]

## 3.2 Theoretical Design and Formulation

Analytical patch and microstrip expressions provide the first estimates [1]. They are used as a starting point because the final antenna is not an isolated patch on a uniform substrate. The slots, air gaps, overlying FR4 and metasurface all alter its effective loading. At 3.5 GHz, the free-space wavelength is approximately 85.65 mm; the 10.9 mm board stack is therefore about 0.127 λ0 high.

[[EQ lambda0 = c / f0]]

For a rectangular patch over an approximately uniform medium, a conventional width estimate and effective-permittivity expression are:

[[EQ W = c / (2 f0) * sqrt(2 / (er + 1))]]

[[EQ eeff = (er + 1)/2 + [(er - 1)/2] (1 + 12h/W)^(-1/2)]]

Here c is the speed of light, f0 is the design frequency, er is the relative permittivity of the reference medium, h is its thickness and eeff is the effective relative permittivity used in the approximate model.

Fringing fields extend the electrical length beyond the physical patch edge. The usual correction gives the following first approximation:

[[EQ dL/h = 0.412 [(eeff + 0.3)(W/h + 0.264)] /\n                 [(eeff - 0.258)(W/h + 0.8)]]]

[[EQ L = c / [2 f0 sqrt(eeff)] - 2 dL]]

An air-suspended starting estimate gives a patch width near 42.8 mm and length near 37.3 mm. The released patch is smaller, 29.25 × 27.00 mm, because the complete loaded structure is tuned in HFSS. These estimates should therefore not be mistaken for a closed-form prediction of the final geometry. The 1.53 mm feed width is selected for approximately 50 Ω microstrip on the 0.8 mm FR4 feed board.

The network quantities used to evaluate the result are defined consistently for both ports. If Γ is the input reflection coefficient, the following relations connect the plotted S-parameters, voltage standing-wave ratio and matched bandwidth:

[[EQ Sii(dB) = 20 log10 |Gamma|\nVSWR = (1 + |Gamma|)/(1 - |Gamma|)]]

[[EQ FBW(%) = 200 (fH - fL) / (fH + fL)]]

Port isolation is reported as −20 log10|S21|, so a larger positive value indicates lower coupling. Radiation efficiency is radiated power divided by accepted power, whereas total efficiency also includes mismatch and power coupled to the other terminated port. Keeping these definitions separate avoids attributing an input-matching improvement to a reduction in dielectric loss.

## 3.3 Antenna Geometry and Layer Stack

Figure 3.1 shows how the three boards fit together. The feed board carries the ground plane and coupling slots on its top surface. The coax-fed microstrips and their stitched ground strips lie underneath. A 4.0 mm air gap separates the ground from the patch copper; the 0.8 mm patch carrier is followed by a 4.5 mm air gap and the 0.8 mm metasurface carrier. The complete board stack measures 70 × 70 × 10.9 mm.

[[FIG geometry|3.1|Plan view and layer arrangement of the released antenna]]

The two slots share the plane x = 0, but their orientations and feed crossings differ. Port 1 couples through the H-ended slot centred at y = −6 mm. Port 2 couples through the orthogonal slot centred at y = +9 mm. The metasurface comprises nine rectangular cells with 0.5 mm gaps. Its purpose is to load the coupled radiating structure and broaden the useful response; it is not treated as an independent ideal boundary.

[[TABLE dimensions]]

The quoted size describes the boards, not the entire installed assembly. The modelled coax lines and mirror conductor extend 10 mm beyond their board edges, and the connectors, screw heads and nuts add to the physical envelope. This matters when the element is mounted in an enclosure or compared with an antenna whose published dimensions include all feeding hardware.

## 3.4 Feed Transitions and Passive Compensation

Each semi-rigid coax shield is soldered to a 3.0 mm ground strip stitched to the upper ground plane by vias. The shield ends 1 mm before the microstrip junction, where the centre conductor rises to the trace. This transition is electrically significant: its inductance and the local pad capacitance alter the impedance presented to the aperture. Port 2 uses a 2.5 × 1.5 mm pad; port 1 relies primarily on its longer short microstrip and tuned stub.

The idealized slot arrangement supports fields with opposite parity about x = 0. However, the side-entry port-1 coax breaks the symmetry of the full structure. The passive conductor on the opposite side reduces part of that imbalance, while the −0.45 mm printed patch shift supplies a second controlled correction. Because the patch is deliberately offset, the released antenna is not perfectly mirror-symmetric. Its isolation is better understood as a tuned reduction of residual coupling than as exact symmetry restoration.

The mirror conductor is a solid 2.2 mm copper rod, 34.5 mm long, resting on its own via-stitched strip. It does not carry an independently driven signal. A hollow coax offcut would require careful termination of its ends because an open internal section can resonate. The production package therefore specifies the solid rod as the straightforward implementation.

## 3.5 Electromagnetic Modelling and Validation Method

The hardware model includes the coax transitions, finite-conductivity printed copper, surface roughness and nylon corner supports. The nominal copper thickness is 35 μm and roughness is 1 μm. The primary coax model uses simplified shield geometry; a separate as-built check replaces it with round copper conductors, explicit strips and solder fillets. Each port is excited separately while the other is terminated, so the reported gain and polarization correspond to a defined embedded-port condition.

Second-order elements are used, with adaptive frequencies of 3.3, 3.55 and 3.8 GHz. The release stopping target is ΔS ≤ 0.005 on two consecutive passes. The saved project is read back to confirm these settings: an earlier automation error had caused HFSS to retain a default broadband setup instead of the intended frequencies. The released results were solved again after that error was corrected, and the faulty runs are excluded from the performance conclusions.

[[FIG workflow|3.2|Design and validation sequence used for the project]]

An interpolating sweep supplies the 2.8–4.2 GHz network response on a 5 MHz output grid. A discrete sweep saves fields from 3.3 to 3.8 GHz in 0.1 GHz steps. Far-field cuts are exported on the principal planes, and a full sphere supports the three-dimensional gain and power checks. The interpolation is checked against directly solved frequencies, and the most sensitive isolation result is examined on additional meshes. Thus, convergence, interpolation and manufacturing sensitivity are treated as different questions.

## 3.6 Fabrication and Assembly Preparation

The final fabrication package contains three board archives, drill files, a bill of materials and an assembly drawing. Geometric verification reads the Gerber and drill files back and compares them with the intended copper regions and holes. The baseline package passes 94 checks, and the final modifications pass a further 18 checks. These checks establish consistency between the artwork and design; the board manufacturer must still confirm its own process clearances and stack-up.

Both air gaps are specified to ±0.1 mm and should be checked after assembly. Nylon supports are retained because conductive hardware can perturb the fields. The patch offset is already in the artwork, so it does not require an assembly adjustment. A separate 6.0 mm-stub control feed board, with no mirror strip, is provided for a fair four-way feature comparison on hardware. It passes seven geometric checks and avoids treating the extra bare strip as electromagnetically invisible.

# CHAPTER 4 | RESULTS AND DISCUSSION

## 4.1 Input Matching and Bandwidth

The released antenna covers all of n78 at both ports. The worst input reflection coefficients over 3.3–3.8 GHz are −11.71 dB for port 1 and −13.85 dB for port 2. Their −10 dB bands are 3.205–3.920 GHz and 3.205–4.160 GHz, corresponding to fractional bandwidths of 20.1% and 25.9%. The two ports therefore meet the same service band without having identical resonant responses.

[[FIG sparameters|4.1|Simulated input matching and interport coupling of the released hardware model]]

Port 1 provides the smaller matching margin and consequently governs the tolerance decisions. Its open stub was lengthened from 5.5 to 6.0 mm after the combination of a 3.75 mm ground–patch gap and εr = 4.2 caused the earlier version to reach −9.43 dB. The released stub brings that same combined case to −10.68 dB. This is a deliberate exchange of some out-of-band bandwidth for a more useful in-band manufacturing margin.

[[TABLE network_samples]]

## 4.2 VSWR Analysis

The VSWR calculated from the exported S-parameters remains below 2 throughout n78. Its maximum is approximately 1.70 for port 1 and 1.51 for port 2. This agrees with the reflection-coefficient results: port 1 is the more sensitive channel, although it still satisfies the chosen matching threshold in the nominal model.

[[FIG vswr|4.2|Voltage standing wave ratio derived from the simulated two-port network]]

VSWR adds an intuitive view of the matching quality, but it is not an independent validation because it is calculated from the same reflection coefficient. The meaningful additional checks are the physical tolerance cases and the agreement between the discrete and interpolated solutions. A well-matched antenna can still have poor efficiency or polarization, which is why those quantities are considered separately below.

## 4.3 Realized Gain and Efficiency

The peak realized gain varies from 8.10 to 8.61 dBi for port 1 and from 7.66 to 8.77 dBi for port 2 at the sampled n78 frequencies. The gain includes the effect of mismatch, making it more useful for a link budget than directivity alone. Port 2 has the larger frequency-dependent variation, while port 1 remains relatively flat around the centre of the operating band.

[[FIG gain_efficiency|4.3|Peak realized gain and radiation efficiency across n78]]

Radiation efficiency lies between 86.2% and 90.2% across the two ports. Total efficiency, which also includes input mismatch, spans approximately 80.5–89.0%. The difference is expected and should not be hidden by quoting only the larger number. The result suggests that air-facing radiators and short FR4 feed sections are effective, although it remains dependent on the assumed laminate loss and conductor model.

[[TABLE radiation]]

The power reports provide a useful consistency check. Radiation efficiency agrees with radiated power divided by accepted power, and the accepted power inferred from the network differs from the discrete-field report by less than 0.0034 W for a 1 W excitation. These checks help detect a reporting or excitation error; they do not replace a calibrated gain or efficiency measurement.

## 4.4 Radiation Patterns and Polarization

Both ports produce broadside beams with orthogonal linear polarizations. The principal-plane half-power beamwidths are approximately 52–56° in the E-plane and 68–72° in the H-plane. The front-to-back ratio is 11.1–13.3 dB for port 1 and 9.6–10.6 dB for port 2, so the unbacked element still radiates appreciably behind the ground plane.

[[FIG patterns|4.4|Normalized principal-plane co-polar and cross-polar patterns at 3.5 GHz]]

At broadside, the smallest simulated co-polar to cross-polar ratio is 48.2 dB. That number does not describe the entire useful beam. The local ratio falls to 19.4 dB at the edge of the principal-plane 3 dB beam, with the limiting case occurring for port 2. An application requiring uniform polarization purity over a wide angular sector must therefore use the angular result rather than the broadside value alone.

The field export offers a complementary view of the isolation mechanism. At 3.5 GHz, the sampled vertical electric field in the air gap below the patch is 99.72% odd about x = 0 for port 1 and 99.93% even for port 2. These are parity fractions of the sampled |Ez|² field, not whole-antenna modal-power fractions. Their small departures from pure parity are consistent with the practical feed asymmetry and the intentional patch offset.

[[FIG field_parity|4.5|Electric-field parity of the released design at 3.5 GHz]]

## 4.5 Contribution of the Mirror Conductor and Patch Offset

The most direct test of the added features is a four-way ablation at the same 6.0 mm stub length. With neither feature, the worst simulated isolation is 45.76 dB. Adding only the mirror conductor gives 48.26 dB, and adding only the patch offset gives 47.72 dB. With both present, it reaches 53.96 dB. The combined change is therefore an 8.20 dB improvement in this particular geometry.

[[FIG ablation|4.6|Like-for-like isolation comparison with each compensation feature removed]]

[[TABLE ablation]]

The combined benefit exceeds the improvement from either feature alone. This is consistent with two adjustments acting on the same residual coupling, although it is not by itself a complete causal decomposition of all induced currents. Matching changes by less than 0.25 dB across these controls, so the isolation improvement is not obtained by simply making one port badly matched. The earlier 5.5 mm-stub ablation produced a smaller benefit, showing that the compensation depends on the rest of the feed.

## 4.6 Mesh Accuracy and Sweep Verification

The nominal release converges after 15 adaptive passes at 43,388 elements, with a final ΔS of 0.00214. Since this is comparable with |S21| at −54 dB, further evidence is required before interpreting the isolation to a fraction of a decibel. The same geometry was therefore solved with a tighter ΔS target, an additional converged pass and a different refinement path.

[[TABLE mesh]]

The converged tighter-mesh result gives 53.24 dB isolation. The alternative 30% refinement path gives 55.42 dB but stops at its 12-pass cap with ΔS = 0.00559, so it is a sensitivity result rather than a fully converged release case. Taken together, the mesh paths show a 53.2–55.4 dB range; that range is an observed numerical sensitivity, not a statistical confidence interval or a proven error bound.

Directly solved frequencies agree with the interpolated isolation within 0.03 dB at the checked points. This suggests that the sweep interpolation is not the dominant source of the reported mesh variation. Further refinement is constrained by the Student licence, and a controlled prototype measurement remains the reference for the absolute isolation claim.

## 4.7 Manufacturing Tolerances and As Built Geometry

Nineteen cases examine the two air gaps, FR4 permittivity, patch offset, metasurface placement, mirror-rod placement and round conductor geometry. All maintain the −10 dB input-matching criterion over n78. Their minimum isolation values range from 50.6 to 56.2 dB. This range describes changes to the physical model and should not be substituted for the fixed-geometry mesh study.

[[TABLE tolerances]]

The tightest matching case combines a 3.75 mm ground–patch gap, εr = 4.2 and a 4.25 mm patch–metasurface gap. Port 1 reaches −10.24 dB, leaving only 0.24 dB of margin. This is why both production gaps are specified to ±0.1 mm even though individual ±0.25 mm cases pass. The round-conductor model also reduces isolation to about 50.6 dB, which is a more conservative indicator of the hand-built structure than the idealized shield geometry.

The tests support proceeding to fabrication, but they do not represent every combination of laminate variation, solder shape and assembly error. In particular, real test cables can carry currents outside their shields. Cable routing, leakage-floor checks and repeated assembly are therefore part of the measurement method, rather than details to be considered only after an unexpected result appears.

## 4.8 Optional Reflector and Practical Trade Offs

A 70 × 70 mm plate below the feed board improves the front-to-back ratio and can increase gain. At a 15 mm spacing, the simulated gain reaches 9.26 dBi and the front-to-back ratio spans 17.8–30.7 dB. However, isolation falls to 48.1 dB and the worst local polarization ratio inside the beam falls to 13.5 dB. The reflector therefore changes the balance between forward radiation, isolation, profile and polarization purity.

[[TABLE reflector]]

The 10 mm spacing produces a lower profile but a larger isolation penalty. Neither reflector is required to make the released unbacked design functional. The appropriate choice depends on the mounting environment and the permitted back radiation; the report does not combine the best unbacked isolation with the best reflector gain as though they belonged to the same configuration.

## 4.9 Overall Assessment and Measurement Readiness

The simulations meet the intended n78 matching, gain and efficiency objectives, while the feature comparison provides evidence that the combined compensation improves isolation. Against the literature reviewed in Chapter 2, the results are promising for a single-ended all-FR4 implementation. They do not establish superiority over measured published antennas, because the materials, feeding hardware, reference planes and test conditions differ.

The next validation step is a full two-port VNA measurement from 3.0 to 4.1 GHz, followed by gain and principal-plane co/cross-polar measurements. The inactive port must be terminated, and the two cables should leave different board edges before being routed behind the antenna. A leakage floor of −65 dB or better and a cable-movement repeat are specified to help distinguish antenna coupling from the fixture. Any claimed improvement must also exceed the spread produced by repeated assembly.

The comparison program rejects incomplete frequency coverage, malformed data and a non-50 Ω reference. Its default 30 dB isolation check is only a basic functional threshold; passing that check cannot confirm a 50–54 dB claim. The same caution applies to the very small S-parameter-derived envelope-correlation estimate, below 5 × 10⁻⁷: it is an approximation for a lossy antenna, not a measured far-field correlation result.

# CHAPTER 5 | SUSTAINABLE DEVELOPMENT GOALS

## 5.1 Connection to the Sustainable Development Goals

The most direct connection is to SDG 9, Industry Innovation and Infrastructure. The project develops an antenna element for communication infrastructure and examines a design that can be manufactured using familiar PCB processes. Its research and design activity is consistent with the intent of target 9.5, while the use of accessible materials is relevant to the wider goal of affordable communication technology [11]. This is a component-level contribution, not evidence that the project has expanded network access.

Two secondary connections are energy efficiency under SDG 7 and responsible material use under SDG 12 [12], [13]. Reducing microwave feed loss can improve the fraction of accepted RF power that is radiated. A modular stack can also allow an individual board or spacer to be replaced during development. These choices provide a reasonable direction for sustainable engineering, but their system-level benefits require measurements and a lifecycle assessment before they can be quantified.

[[TABLE sdg]]

## 5.2 Responsible Implementation and Limits

The simulated radiation efficiency of 86–90% is relevant to RF loss, but it does not demonstrate the energy efficiency of a complete base station. Power amplifiers, power supplies, cooling, traffic loading and the propagation environment all affect energy consumption. Likewise, low material cost does not automatically mean low environmental impact: FR4 manufacture, copper processing, solder, nylon hardware and disposal each have their own consequences.

The practical approach is to document the actual laminate and finish, build only the prototypes needed for a controlled comparison, retain usable boards and route damaged electronic assemblies through appropriate collection channels. No reduction in carbon emissions, e-waste or operating energy is claimed without corresponding evidence. The SDG mapping therefore identifies how the engineering choices relate to the goals while keeping the scale of the claim proportional to the work completed.

# CHAPTER 6 | COMPLEX ENGINEERING PROBLEM ATTRIBUTES

## 6.1 Attribute Mapping

The International Engineering Alliance identifies depth of engineering knowledge as the central characteristic of a complex engineering problem, together with some or all of the additional WP2–WP7 attributes [14]. This project is assessed against that framework through the decisions and evidence already presented. The mapping does not assume that every attribute must be fully demonstrated simply because the design uses a full-wave simulator.

[[TABLE cep]]

## 6.2 Engineering Judgement Demonstrated

The strongest evidence lies in the interaction between the feed transition, radiating modes, manufacturing tolerances and numerical model. A change that improved the nominal response could still reduce the matching margin under a thin spacer. Similarly, a reflector could improve forward radiation while reducing isolation and polarization purity. Resolving these conflicts required the complete set of performance measures rather than a single optimized number.

Model verification was also part of the engineering judgement. The silently mis-saved adaptive setup was corrected and checked in the saved project, and the final isolation was tested with additional meshes and directly solved frequencies. The alternative refinement run is explicitly identified as not fully converged. These decisions show the need to distinguish a useful simulation from an unsupported claim of precision.

The stakeholder attribute is less strongly demonstrated than the electromagnetic and analytical attributes. The work considers the needs of a designer, PCB fabricator and measurement laboratory, but it does not yet document a broad industrial consultation or deployment study. Stating that limitation makes the mapping more credible and provides a clear direction for the prototype and future project stages.

# CHAPTER 7 | CONCLUSION AND FUTURE SCOPE

## 7.1 Conclusion

An all-FR4, single-ended, dual-polarized antenna has been developed for the full 3.3–3.8 GHz n78 band. Its three-board aperture-coupled patch and 3 × 3 metasurface occupy a 70 × 70 × 10.9 mm board stack. Short microstrip sections and air-facing radiators allow the model to retain 86.2–90.2% radiation efficiency, while peak realized gain remains between 7.66 and 8.77 dBi.

The released 6.0 mm port-1 stub provides full-band matching with worst nominal reflection coefficients of −11.71 and −13.85 dB. At the same stub length, the mirror conductor and −0.45 mm patch offset together raise the worst simulated isolation from 45.76 to 53.96 dB. The additional mesh checks place the observed fixed-geometry isolation between 53.2 and 55.4 dB, with the nonconverged alternative path identified separately. Nineteen tolerance and as-built cases retain full n78 matching, although the worst combined corner has only 0.24 dB margin.

These results support the proposed combination as a useful design refinement and justify building the released prototype. They also define the limits of the conclusion: the gain, efficiency, polarization and isolation remain simulated quantities, and the fabrication package has been checked geometrically rather than validated through a manufactured antenna. The project is therefore complete as a simulation and prototype-design study, with experimental confirmation still required.

## 7.2 Future Scope

The immediate priority is to assemble the final design and the matched control configurations, measure both air gaps and record the actual board material. Repeated VNA measurements with a controlled leakage floor and fixed cable routing should establish the absolute isolation and the repeatability of the compensation benefit. Gain and co/cross-polar measurements should then confirm that the isolation improvement does not conceal a radiation-performance penalty.

Further work can examine longer external cables, a representative enclosure and array placement, since these conditions change the currents and mutual coupling seen by an installed element. More extensive mesh refinement on an unrestricted solver licence would strengthen the numerical accuracy assessment. Any later effort to reduce profile or add a reflector should preserve the same discipline: compare like-for-like geometries, retain the manufacturing checks and assess the complete radiation and matching response.

The SDG and complex-problem assessments provide a useful context for that work. They connect the antenna to communication infrastructure, RF efficiency and responsible prototyping, while recognizing that system-level sustainability and broad stakeholder outcomes require evidence beyond an antenna simulation.
