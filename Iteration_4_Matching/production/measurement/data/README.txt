Put the measured files here (only antenna.s2p is required), then run
  py -3.11 Iteration_4_Matching\production\measurement\compare_measured.py
  antenna.s2p              2-port Touchstone from the VNA, 50 ohm, 3.0-4.1 GHz, at least 201 points
  gain_P1.csv, gain_P2.csv columns freq_GHz, gain_dBi (optional)
  pattern_P1_E_3.5.csv ... columns angle_deg, co_dB, cross_dB (optional)
The comparison plots and comparison_summary.txt / .json are written to this folder. See ..\..\README.md, "Measurement".
