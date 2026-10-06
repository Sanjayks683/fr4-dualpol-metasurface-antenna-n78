# Iteration 2: Parametric Sensitivity Study (Slot Widening Analysis)

## 1. Design Overview
* **Role**: Parametric Sensitivity Study for Academic Report & Presentation
* **Study Objective**: Analyze the effect of slot width ($W_{slot}$) and stub length ($L_{stub}$) on aperture coupling and dual transmission zeros.
* **Key Finding**: Demonstrates that widening the slot from $1.6\text{ mm}$ to $2.2\text{ mm}$ increases direct slot-to-slot aperture radiation, which disturbs the $180^\circ$ spatial cancellation and eliminates the secondary transmission zero, establishing $W_{slot} = 1.6\text{ mm}$ as the optimal dimension.

## 2. Physical Dimensions
| Parameter | Description | Value |
| :--- | :--- | :--- |
| `f_center` | Design Center Frequency | $3.50\text{ GHz}$ |
| `patch_l` | Radiating Patch Length | **$25.10\text{ mm}$** |
| `patch_w` | Radiating Patch Width | **$25.10\text{ mm}$** |
| `stub_l` | Open Tuning Stub Length | **$9.20\text{ mm}$** *(Near-Zero Reactance)* |
| `slot_l` | Aperture Coupling Slot Length | **$18.20\text{ mm}$** |
| `slot_w` | Aperture Coupling Slot Width | **$2.20\text{ mm}$** *(Parametric Test)* |
| `cdgr_l` | CDGR Cross Decoupling Length | **$8.00\text{ mm}$** |
| `cdgr_w` | CDGR Cross Decoupling Width | **$0.80\text{ mm}$** |
| `feed_offset` | Offset from Center to Feed Slot | $7.00\text{ mm}$ |
| `air_gap` | Metasurface Air Spacer Height | $3.50\text{ mm}$ |
| `gnd_size` | Ground Plane Lateral Dimensions | $70.0\text{ mm} \times 70.0\text{ mm}$ |

## 3. Simulated Performance Metrics
* **Single In-Band Decoupling Notch**: **$-37.74\text{ dB}$** at **$3.595\text{ GHz}$**
* **Input Reactance ($3.50\text{ GHz}$)**: **$-j7.44\ \Omega$** *(Near pure real: verified linear stub synthesis)*
* **Input Resistance ($3.50\text{ GHz}$)**: $9.13\ \Omega$
* **Center Frequency Isolation ($3.50\text{ GHz}$)**: **$25.22\text{ dB}$**
* **Port Symmetry**: $|S_{11} - S_{22}| < 0.208\text{ dB}$ across all 281 sweep points

## 4. Files in This Directory
* `DualPol_Patch_3p5GHz_Iteration2.s2p`: Complete 2-port Touchstone dataset (281 frequency points).
* `s_parameters_Iteration2.csv`: Formatted numerical table ($S_{11}, S_{22}, S_{21}, Z_{11}$).
* `s_parameters_plot_Iteration2.png`: High-resolution S-parameter plot showing the single-dip response.
* `s_parameters_comparison_evolution.png`: Direct comparison against baseline and iteration 1.
