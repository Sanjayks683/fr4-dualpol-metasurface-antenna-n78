r"""
Analytical Dimension Calculator & Layout Checker for the Dual-Polarized Patch Antenna (FR4 build)
Target Frequency: 3.50 GHz (5G NR n78 Band, 3.30 - 3.80 GHz)
Location: C:\Users\Slegion\Documents\Ansoft\calculate_dimensions.py

Part 1 derives the analytical starting values; part 2 reads the HFSS-tuned values from
fr4_design_values.py and checks the layout rules the build script relies on.
All boards are FR4 (HFSS "FR4_epoxy": eps_r = 4.4, tan_delta = 0.02). The patch and the
metasurface are printed on the underside of their boards and face air spacers.
"""
import math
import os

C0 = 2.99792458e8   # Speed of light (m/s)
F0 = 3.50e9         # Center frequency (Hz)
LAMBDA0 = C0 / F0   # Free-space wavelength (m)
EPS_FR4 = 4.4
H_FEED = 0.8e-3     # Feed board thickness
H_AIR1 = 4.0e-3     # Ground-to-patch air spacer (starting value)


def microstrip_eps_eff(eps_r, w, h):
    """Quasi-static effective permittivity (Pozar Eq. 3.195)."""
    return (eps_r + 1) / 2 + ((eps_r - 1) / 2) / math.sqrt(1 + 12 * h / w)


def microstrip_z0(eps_r, w, h):
    """Characteristic impedance (Pozar Eq. 3.196)."""
    ee = microstrip_eps_eff(eps_r, w, h)
    wd = w / h
    if wd <= 1:
        return 60 / math.sqrt(ee) * math.log(8 / wd + wd / 4)
    return 120 * math.pi / (math.sqrt(ee) * (wd + 1.393 + 0.667 * math.log(wd + 1.444)))


def microstrip_width(z0, eps_r, h):
    """Width synthesis for a target impedance (Pozar Eq. 3.197)."""
    a = z0 / 60 * math.sqrt((eps_r + 1) / 2) + (eps_r - 1) / (eps_r + 1) * (0.23 + 0.11 / eps_r)
    wd = 8 * math.exp(a) / (math.exp(2 * a) - 2)
    if wd > 2:
        b = 377 * math.pi / (2 * z0 * math.sqrt(eps_r))
        wd = 2 / math.pi * (b - 1 - math.log(2 * b - 1)
                            + (eps_r - 1) / (2 * eps_r) * (math.log(b - 1) + 0.39 - 0.61 / eps_r))
    return wd * h


def patch_dimensions(eps_r, h):
    """Rectangular patch synthesis (Balanis Eq. 14-1, 14-2, 14-4, 14-6)."""
    w = C0 / (2 * F0) * math.sqrt(2 / (eps_r + 1))
    ee = (eps_r + 1) / 2 + (eps_r - 1) / 2 * (1 + 12 * h / w) ** -0.5
    dl = 0.412 * h * ((ee + 0.3) * (w / h + 0.264)) / ((ee - 0.258) * (w / h + 0.8))
    l = C0 / (2 * F0 * math.sqrt(ee)) - 2 * dl
    return w, l, ee, dl


def load_design_values():
    """Execute fr4_design_values.py (shared with the IronPython AEDT scripts) and return its namespace."""
    ns = {}
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fr4_design_values.py")
    with open(src) as f:
        exec(f.read(), ns)
    return ns


def analytical():
    print("=" * 74)
    print(" DUAL-POLARIZED APERTURE-COUPLED PATCH ON FR4 - ANALYTICAL STARTING VALUES")
    print(f" Center Frequency: {F0/1e9:.2f} GHz | Wavelength: {LAMBDA0*1e3:.2f} mm")
    print("=" * 74)

    w_feed = microstrip_width(50.0, EPS_FR4, H_FEED)
    w_r = round(w_feed * 1e3, 2)
    ee_f = microstrip_eps_eff(EPS_FR4, w_r * 1e-3, H_FEED)
    lam_g = LAMBDA0 / math.sqrt(ee_f)
    print(f"\n[1] 50-Ohm Feed (FR4, h = {H_FEED*1e3:.1f} mm)")
    print(f"    Width: {w_feed*1e3:.3f} mm -> {w_r:.2f} mm ({microstrip_z0(EPS_FR4, w_r*1e-3, H_FEED):.2f} Ohm)")
    print(f"    eps_eff = {ee_f:.3f}, lambda_g = {lam_g*1e3:.2f} mm, lambda_g/4 = {lam_g/4*1e3:.2f} mm (open-stub reference)")

    wp, lp, ee_p, dl = patch_dimensions(1.0, H_AIR1)
    print(f"\n[2] Air-Suspended Patch (air spacer h = {H_AIR1*1e3:.1f} mm, isolated patch)")
    print(f"    Width {wp*1e3:.2f} mm, Delta L {dl*1e3:.3f} mm, resonant length {lp*1e3:.2f} mm")
    print("    The FR4 patch board above the patch and the metasurface load it further;")
    print("    HFSS tuning brings the square patch down to the value in fr4_design_values.py.")

    eps_slot = (EPS_FR4 + 1.0) / 2
    slot_half = LAMBDA0 / (2 * math.sqrt(eps_slot))
    print(f"\n[3] Ground Slots (FR4 below, air above, eps_eff ~ {eps_slot:.2f})")
    print(f"    Slot half-wave resonance: {slot_half*1e3:.2f} mm; coupling slots are kept well below it")

    print(f"\n[4] Metasurface: 3x3 cells; overall size ~ patch size ({lp*1e3:.1f} mm isolated estimate)")


def layout_checks():
    ns = load_design_values()
    v = {k: float(val[:-2]) for k, val in ns["DESIGN_VARS"] if val.endswith("mm")}
    y1 = ns["SLOT1_Y_MM"]
    print("\n" + "=" * 74)
    print(" HFSS-TUNED VALUES (fr4_design_values.py) & LAYOUT CHECKS")
    print("=" * 74)
    for k, val in ns["DESIGN_VARS"]:
        print(f"    {k:<12} = {val}")
    print(f"    {'SLOT1_Y':<12} = {y1}mm (literal)")

    ok = True

    def check(cond, text, hard=True):
        """Hard checks are geometry conflicts the build cannot tolerate; soft ones are design guidance."""
        nonlocal ok
        if hard:
            ok &= cond
        print(f"    [{'OK' if cond else ('FAIL' if hard else 'NOTE')}] {text}")

    s1_top = y1 + v["slot1_l"] / 2 + v["slot1_w"] / 2
    s1_bot = y1 - v["slot1_l"] / 2 - v["slot1_w"] / 2
    feed2_end = v["slot2_y"] - v["stub2_l"]
    print()
    check(feed2_end - s1_top >= 1.0, f"Feed 2 ends {feed2_end - s1_top:.2f} mm above slot 1 (>= 1 mm, no overlap)")
    check(v["slot2_y"] - v["slot2_w"] / 2 - s1_top >= 1.0, f"Slot 2 is {v['slot2_y'] - v['slot2_w']/2 - s1_top:.2f} mm above slot 1")
    check(abs(y1) + v["w_feed"] / 2 < v["gnd_size"] / 2, "Feed 1 lies inside the board")
    check(v["stub1_l"] + v["w_feed"] / 2 < v["gnd_size"] / 2, "Feed 1 stub stays inside the board")
    check(s1_bot >= -v["patch_w"] / 2 - 1.0,
          f"Slot 1 bottom ({s1_bot:.2f} mm) within 1 mm of the patch edge ({-v['patch_w']/2:.2f} mm)", hard=False)
    check(v["slot2_y"] + v["slot2_w"] / 2 <= v["patch_w"] / 2, "Slot 2 lies under the patch", hard=False)
    check(v["slot2_l"] / 2 <= v["patch_l"] / 2, "Slot 2 ends lie under the patch", hard=False)
    ms_span = 3 * max(v["ms_wx"], v["ms_wy"]) + 2 * v["ms_gap"]
    check(ms_span < v["gnd_size"], f"Metasurface span {ms_span:.1f} mm fits on the board")

    # Hardware model (connectors and standoffs)
    hw = {k: float(val[:-2]) for k, val in ns["HARDWARE_VARS"] if val.endswith("mm")}
    corner = v["gnd_size"] / 2 - hw["spacer_inset"]
    outer = max(hw["spacer_d"], hw["screw_head_d"]) / 2
    check(corner + outer <= v["gnd_size"] / 2, f"Standoffs, heads and nuts stay on the board (edge at {corner + outer:.2f} mm)")
    radiator = max(v["patch_l"] / 2 + abs(hw["patch_dx"]), v["patch_w"] / 2 + abs(hw["patch_dy"]), ms_span / 2)
    check(corner - outer - radiator >= 5.0, f"Standoffs clear the patch / metasurface by {corner - outer - radiator:.1f} mm (>= 5 mm)")
    check(corner - outer - (abs(y1) + v["w_feed"] / 2) >= 5.0 and corner - outer - v["w_feed"] / 2 >= 5.0,
          "Nuts clear both feed lines by >= 5 mm")
    check(hw["sma_pin_d"] <= v["w_feed"], f"SMA pin ({hw['sma_pin_d']} mm) is no wider than the trace ({v['w_feed']} mm)", hard=False)
    z_coax = 59.958 / math.sqrt(ns["SMA_PTFE_EPS_R"]) * math.log(hw["sma_diel_d"] / hw["sma_pin_d"])
    check(abs(z_coax - 50.0) <= 1.0, f"Connector coax impedance {z_coax:.1f} Ohm (round-coax formula)", hard=False)
    height =v["sub1_h"] + v["air_h1"] + v["sub2_h"] + v["air_gap"] + v["sub3_h"]
    print(f"\n    Total height: {height:.2f} mm ({height*1e-3/LAMBDA0:.3f} lambda0)")
    print("    Port 1 slot + feed 2 are mirror-symmetric about x = 0 (odd / even modes -> isolation)")
    print("=" * 74)
    print(" ALL LAYOUT CHECKS PASSED" if ok else " LAYOUT CHECK FAILURES - fix before building")
    return ok


if __name__ == "__main__":
    analytical()
    layout_checks()
