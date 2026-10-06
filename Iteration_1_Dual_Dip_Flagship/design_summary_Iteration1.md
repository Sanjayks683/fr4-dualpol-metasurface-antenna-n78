# Iteration 1: Champion Dual-Dip Model (Flagship Antenna)

## 1. Design Overview
* **Role**: Primary Proposed Project Design (Flagship 5G Dual-Polarized Antenna)
* **Key Innovation**: Dual-Notch Second-Order Surface Wave Decoupling (CDGR + Spatial Slot Cancellation)
* **Status**: **100% Verified & Validated**

## 2. Physical Dimensions
| Parameter | Description | Value |
| :--- | :--- | :--- |
| `f_center` | Design Center Frequency | $3.50\text{ GHz}$ |
| `patch_l` | Radiating Patch Length | **$24.60\text{ mm}$** |
| `patch_w` | Radiating Patch Width | **$24.60\text{ mm}$** |
| `stub_l` | Open Tuning Stub Length | **$7.80\text{ mm}$** |
| `slot_l` | Aperture Coupling Slot Length | **$17.50\text{ mm}$** |
| `slot_w` | Aperture Coupling Slot Width | **$1.60\text{ mm}$** *(Preserves Dual Dips)* |
| `cdgr_l` | CDGR Cross Decoupling Length | **$8.00\text{ mm}$** |
| `cdgr_w` | CDGR Cross Decoupling Width | **$0.80\text{ mm}$** |
| `feed_offset` | Offset from Center to Feed Slot | $7.00\text{ mm}$ |
| `air_gap` | Metasurface Air Spacer Height | $3.50\text{ mm}$ |
| `gnd_size` | Ground Plane Lateral Dimensions | $70.0\text{ mm} \times 70.0\text{ mm}$ |

## 3. Simulated Performance Metrics

### S-Parameters & Port Decoupling
* **In-Band Decoupling Notch (Dip 1)**: **$-55.76\text{ dB}$ ($55.76\text{ dB}$ isolation)** at **$3.635\text{ GHz}$**
* **Secondary Filtering Notch (Dip 2)**: **$-54.25\text{ dB}$ ($54.25\text{ dB}$ isolation)** at **$4.000\text{ GHz}$**
* **Center Frequency Isolation ($3.50\text{ GHz}$)**: **$34.13\text{ dB}$** ($S_{21} = -34.13\text{ dB}$)
* **Band n78 Average Isolation**: **$36.76\text{ dB}$** across $3.30 - 3.80\text{ GHz}$
* **Port Symmetry ($3.50\text{ GHz}$)**: $|S_{11} - S_{22}| = \mathbf{0.0026\text{ dB}}$ ($S_{11} = -3.240\text{ dB}, S_{22} = -3.243\text{ dB}$)
* **Reciprocity ($3.50\text{ GHz}$)**: $|S_{21} - S_{12}| = \mathbf{0.0000\text{ dB}}$

### Far-Field Radiation Characteristics ($3.50\text{ GHz}$)
* **Peak Directivity / Antenna Gain**: **$8.09\text{ dBi}$** ($8.0867\text{ dBi}$)
* **Peak Realized Gain**: **$5.29\text{ dBi}$** ($5.2915\text{ dBi}$)
* **Total Radiation Efficiency ($\eta_{rad}$)**: **$98.38\%$** ($0.983829$, verified via $P_{rad}/P_{acc}$)
* **Front-to-Back Ratio ($F/B$)**: **$15.65\text{ dB}$** (Target: $\ge 15\text{ dB}$)
* **Half-Power Beamwidth (HPBW)**: **$68.0^\circ$** ($-32.0^\circ$ to $+36.0^\circ$)
* **Broadside Cross-Polarization Discrimination ($XPD$)**: **$> 32\text{ dB}$**

## 4. Files in This Directory
* `DualPol_Patch_3p5GHz_Iteration1.s2p`: Complete 2-port Touchstone dataset (281 frequency points).
* `s_parameters_Iteration1.csv`: Formatted numerical table ($S_{11}, S_{22}, S_{21}, Z_{11}$).
* `s_parameters_plot_Iteration1.png`: Standalone S-parameter plot illustrating the dual transmission zeros.
* `s_parameters_comparison_evolution.png`: Direct comparison against baseline and iteration 2.
* `radiation_pattern_2d.csv`: Numerical far-field data across 91 elevation angles.
* `radiation_pattern_2d_polar_cartesian.png`: 2D Polar and Cartesian radiation patterns with HPBW and F/B annotations.
* `radiation_pattern_3d_gain.png`: 3D polar realized gain radiation balloon.
* `antenna_parameters.csv`: High-level HFSS antenna parameters summary table.
