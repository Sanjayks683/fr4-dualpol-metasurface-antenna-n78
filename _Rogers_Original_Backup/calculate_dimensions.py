r"""
Analytical Dimension Calculator for Dual Linearly Polarized Patch Antenna
Target Frequency: 3.50 GHz (5G NR n78 Band)
Location: C:\Users\Slegion\Documents\Ansoft\calculate_dimensions.py
"""
import math

def calculate_antenna():
    c0 = 2.99792458e8  # Speed of light (m/s)
    f0 = 3.50e9        # Center frequency (Hz)
    lambda0 = c0 / f0  # Free-space wavelength (m)

    print("=" * 65)
    print(f" DUAL LINEARLY POLARIZED MICROSTRIP PATCH ANTENNA SYNTHESIS")
    print(f" Center Frequency: {f0/1e9:.2f} GHz | Wavelength: {lambda0*1e3:.2f} mm")
    print("=" * 65)

    # --- Substrate 2: Radiating Layer (Rogers RT/duroid 5880) ---
    eps_r2 = 2.20
    h2 = 1.575e-3  # 1.575 mm

    # Physical Width (Balanis Eq. 14-6)
    Wp = (c0 / (2 * f0)) * math.sqrt(2 / (eps_r2 + 1))
    
    # Effective Dielectric Constant (Balanis Eq. 14-1)
    eps_eff = (eps_r2 + 1) / 2 + ((eps_r2 - 1) / 2) * (1 + 12 * (h2 / Wp)) ** (-0.5)

    # Fringing Extension (Balanis Eq. 14-2)
    num = (eps_eff + 0.3) * (Wp / h2 + 0.264)
    den = (eps_eff - 0.258) * (Wp / h2 + 0.8)
    delta_L = 0.412 * h2 * (num / den)

    # Resonant Length (Balanis Eq. 14-4)
    L_eff = c0 / (2 * f0 * math.sqrt(eps_eff))
    Lp = L_eff - 2 * delta_L

    print(f"\n[1] Radiating Square Patch (Rogers RT/duroid 5880)")
    print(f"    Substrate Thickness (h2):      {h2*1e3:.3f} mm")
    print(f"    Permittivity (eps_r):          {eps_r2:.2f}")
    print(f"    Synthesized Width (Wp):        {Wp*1e3:.2f} mm")
    print(f"    Effective Permittivity:        {eps_eff:.3f}")
    print(f"    Fringing Field Ext (Delta L):  {delta_L*1e3:.3f} mm")
    print(f"    Synthesized Length (Lp):       {Lp*1e3:.2f} mm")
    print(f"    --> Nominal HFSS Size:         27.40 mm x 27.40 mm (loaded resonance)")

    # --- Substrate 1: Feed Layer (Rogers RO4003C) ---
    eps_r1 = 3.55
    h1 = 0.813e-3  # 0.813 mm
    W_feed = 1.82e-3  # 1.82 mm for 50 Ohm (Pozar Eq. 3.197)

    eps_eff_feed = (eps_r1 + 1) / 2 + ((eps_r1 - 1) / 2) * (1 + 12 * (h1 / W_feed)) ** (-0.5)
    lambda_g_feed = lambda0 / math.sqrt(eps_eff_feed)
    stub_l = 11.20e-3  # Tuned conjugate matching stub

    # Characteristic Impedance Check (Pozar Eq. 3.196)
    W_d = W_feed / h1
    Z0_calc = (120 * math.pi) / (math.sqrt(eps_eff_feed) * (W_d + 1.393 + 0.667 * math.log(W_d + 1.444)))

    print(f"\n[2] Feed Network & Microstrip Line (Rogers RO4003C)")
    print(f"    Substrate Thickness (h1):      {h1*1e3:.3f} mm")
    print(f"    Permittivity (eps_r):          {eps_r1:.2f}")
    print(f"    50-Ohm Trace Width (W_feed):   {W_feed*1e3:.2f} mm")
    print(f"    Calculated Impedance (Z0):     {Z0_calc:.2f} Ohm")
    print(f"    Feed Effective Permittivity:   {eps_eff_feed:.3f}")
    print(f"    Guided Wavelength (lambda_g):  {lambda_g_feed*1e3:.2f} mm")
    print(f"    Quarter-Wave Stub Length:      {stub_l*1e3:.2f} mm")

    # --- Ground Plane Slots & CDGR ---
    slot_l = 18.0e-3
    slot_w = 1.6e-3
    cdgr_l = 8.4e-3
    cdgr_w = 0.8e-3

    print(f"\n[3] Ground Plane Apertures & CDGR Decoupling Network")
    print(f"    Ground Plane Size:             70.00 mm x 70.00 mm (0.82 lambda0)")
    print(f"    Coupling Slot (L x W):         {slot_l*1e3:.2f} mm x {slot_w*1e3:.2f} mm")
    print(f"    CDGR Cross Resonator (L x W):  {cdgr_l*1e3:.2f} mm x {cdgr_w*1e3:.2f} mm")

    # --- Metasurface Superstrate ---
    air_gap = 3.5e-3
    ms_w = 8.0e-3
    ms_gap = 1.2e-3
    print(f"\n[4] Metasurface Phase Superstrate (Rogers RO4350B)")
    print(f"    Air Gap Spacing:               {air_gap*1e3:.2f} mm")
    print(f"    3x3 Array Unit Width (ms_w):   {ms_w*1e3:.2f} mm")
    print(f"    Inter-Element Gap (ms_gap):    {ms_gap*1e3:.2f} mm")
    print(f"    Array Periodicity:             {(ms_w + ms_gap)*1e3:.2f} mm")
    print("=" * 65)

if __name__ == "__main__":
    calculate_antenna()
