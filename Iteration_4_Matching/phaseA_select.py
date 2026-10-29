"""Phase A: pick the port-1 section feeds with a chain that matches the copper layout, and write batch_i4a.py.

Layout (port 1, from the coax junction at x = -ms_len1 toward the slot at x = 0):
    [launch pad, pad_l = 1.5 mm, only if pad1_w > sec1_w] [narrow section sec1_w x sec1_l] [50-ohm line] [slot] [stub]
Model chain: launch (Lt, Rt, pad capacitance) -> 1.5 mm 50-ohm lead (with a pad) -> section (Z2, eps_eff scaled from
the fitted 50-ohm value by the Hammerstad-Jensen ratio) -> 50-ohm line -> slot-plane impedance + stub.
Scored at metasurface gap 4.75 mm (g5_gap475) on the nominal case and on the released tolerance cases (their dZs).
Writes results\\phaseA_select.json and batch_i4a.py (8 HFSS variants). Circuit model only.
"""
import json
import math
import os

import numpy as np

import feasibility_screen as fs
from phaseA_candidates import NOMINAL, RES, TOL, zbare

PAD_L = 1.5


def hj(w, h=0.8, er=4.4, t=0.035):
    """Hammerstad-Jensen microstrip impedance and effective permittivity (thickness-corrected)."""
    dw = t / math.pi * (1 + math.log(4 * math.e / math.sqrt((t / h) ** 2 + (1 / math.pi / (w / t + 1.1)) ** 2)))
    u = (w + dw * (1 + 1 / math.cosh(math.sqrt(er - 1))) / 2) / h
    a = 1 + math.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) / 49 + math.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)
    f = 6 + (2 * math.pi - 6) * math.exp(-(30.666 / u) ** 0.7528)
    return 60 / math.sqrt(ee) * math.log(f / u + math.sqrt(1 + (2 / u) ** 2)), ee


Z50, EE50 = hj(1.53)
SECTIONS = {w: (hj(w)[0] * 50 / Z50, fs.EE * hj(w)[1] / EE50) for w in (0.42, 0.57)}   # width -> (Z, eps_eff)


def term(zb, ms_len1, sec_w, sec_l, pad, stub):
    z2, ee2 = SECTIONS[sec_w]
    lead = PAD_L if pad > sec_w else 0.0
    z = fs.line(zb + fs.STUB_Z(stub), fs.lm.Z0, ms_len1 - lead - sec_l)
    z = fs.line(z, z2, sec_l, ee2)
    if lead:
        z = fs.line(z, fs.lm.Z0, lead)
    cap = (fs.C0 + fs.CPM * (pad - 1.53)) * 1e-12
    zj = fs.RT + 1j * fs.W * fs.LT * 1e-9 + 1 / (1j * fs.W * cap + 1 / z)
    return (zj - fs.lm.Z0) / (zj + fs.lm.Z0)


def main():
    z_rel = zbare("port1", fs.REL)
    dz = [zbare("port1", os.path.join(RES, v)) - z_rel for v in TOL.values()]
    zn = zbare("port1", NOMINAL["gap4.75"])
    rows = []
    for sec_w in SECTIONS:
        for pad in (sec_w, 2.0, 2.5):
            for sec_l in np.arange(4.0, 12.01, 0.5):
                for ms_len1 in np.arange(10.0, 17.01, 0.5):
                    lead = PAD_L if pad > sec_w else 0.0
                    if ms_len1 - lead - sec_l < 2.0:
                        continue
                    for stub in np.arange(8.0, 11.51, 0.25):
                        if stub > ms_len1 - 1.5:      # stub end stays >= 2.5 mm from the mirror-cable strip
                            continue
                        w, dip = fs.score(term(zn, ms_len1, sec_w, sec_l, pad, stub))
                        if dip > -21.0 or w > -11.5:
                            continue
                        wt = max(fs.score(term(zn + d, ms_len1, sec_w, sec_l, pad, stub))[0] for d in dz)
                        rows.append(dict(sec_w=sec_w, sec_Z=round(SECTIONS[sec_w][0], 1), pad=round(pad, 2),
                                         sec_l=float(sec_l), ms_len1=float(ms_len1), stub=float(stub), dip=dip,
                                         worst_nominal=w, worst_tol=wt))
    rows.sort(key=lambda r: r["worst_tol"])
    nopad = [r for r in rows if r["pad"] == r["sec_w"]]
    withpad = [r for r in rows if r["pad"] > r["sec_w"]]
    A = nopad[0]
    B = withpad[0]
    C = next(r for r in nopad if r["sec_w"] != A["sec_w"])
    pick = {"A": A, "B": B, "C": C}
    json.dump({"n_candidates": len(rows), "sections": {str(k): v for k, v in SECTIONS.items()}, "picked": pick,
               "top_nopad": nopad[:8], "top_withpad": withpad[:8]},
              open(os.path.join(fs.HERE, "results", "phaseA_select.json"), "w"), indent=1)
    print("%d feeds pass (dip <= -21, nominal <= -11.5); section Z/eps: %s" % (len(rows), SECTIONS))
    for k, r in pick.items():
        print(" %s: w %.2f (%.0f ohm) l %.1f ms_len1 %.1f stub %.2f pad %.2f | dip %.2f nominal %.2f tolerances %.2f"
              % (k, r["sec_w"], r["sec_Z"], r["sec_l"], r["ms_len1"], r["stub"], r["pad"], r["dip"], r["worst_nominal"],
                 r["worst_tol"]))


    # ---------------------------------------------------------------- batch file for HFSS (Phase A)
    def mm(v):
        return "%gmm" % v


    def p1(r, stub=None):
        x0 = PAD_L if r["pad"] > r["sec_w"] else 0.0
        return dict(ms_len1=mm(r["ms_len1"]), stub1_l=mm(stub if stub is not None else r["stub"]), pad1_w=mm(r["pad"])), \
            ('DESIGN_VARS = DESIGN_VARS + [("sec1_w", "%s"), ("sec1_l", "%s"), ("sec1_x0", "%s")]\nP1_SECTION_L_MM = %g\n'
             % (mm(r["sec_w"]), mm(r["sec_l"]), mm(x0), r["sec_l"]))


    P2 = dict(ms_len2="3.25mm", stub2_l="3.375mm", pad2_w="2.78mm")
    variants = [("i4_p2_g45", dict(P2), "", "-0.45mm"), ("i4_p2_g475", dict(P2, air_gap="4.75mm"), "", "-0.45mm")]
    for tag, r, dx, stub in (("A", A, "-0.45mm", None), ("A", A, "-0.25mm", None), ("A", A, "-0.65mm", None),
                             ("B", B, "-0.45mm", None), ("C", C, "-0.45mm", None), ("A", A, "-0.45mm", A["stub"] - 0.25)):
        d, extra = p1(r, stub)
        name = "i4_%s_dx%s%s" % (tag, dx.strip("-mm").replace(".", ""), "" if stub is None else "_s%g" % stub)
        variants.append((name.replace(".", "p"), dict(P2, air_gap="4.75mm", **d), extra, dx))
    lines = ['# Batch i4a (written by phaseA_select.py): Phase A of Iteration 4, the -20 dB-dip target.',
             '# Settings exactly as the release runs (batch_g3 BASE) plus candidate_design.py; port-2 retune in every run;',
             '# A/B/C = port-1 section feeds picked by phaseA_select.py (see results/phaseA_select.json).',
             'BATCH_NAME = "i4a"',
             'CAND = \'execfile(r"C:\\\\Users\\\\Slegion\\\\Documents\\\\Ansoft\\\\Iteration_3_Symmetry\\\\candidate_design.py")\\n\'',
             "BASE = ('SETUP_BASIS_ORDER = 2\\nSETUP_MAX_DELTA_S = 0.005\\nMETAL_MODEL = \"copper\"\\nINCLUDE_SPACERS = True\\n'",
             "        'SETUP_ADAPT_FREQS = [\"3.3GHz\", \"3.55GHz\", \"3.8GHz\"]\\nSETUP_MIN_CONVERGED = 2\\nSETUP_MAX_PASSES = 16\\n'",
             "        'SETUP_MAX_TET_INCREASE = 3200\\n' + CAND)",
             "",
             "",
             "def dv(**kw):",
             '    return "DESIGN_VARS = [(k, %r.get(k, v)) for k, v in DESIGN_VARS]\\n" % dict(kw)',
             "",
             "",
             "def dx(v):",
             '    return "HARDWARE_VARS = [(k, {\\"patch_dx\\": %r}.get(k, v)) for k, v in HARDWARE_VARS]\\n" % v',
             "",
             "",
             "VARIANTS = ["]
    order = ["i4_A_dx045", "i4_p2_g475", "i4_A_dx025", "i4_A_dx065", "i4_B_dx045", "i4_C_dx045", "i4_A_dx045_s11", "i4_p2_g45"]
    variants.sort(key=lambda v: order.index(v[0]))   # the main candidate first, so the new geometry is checked early
    for name, d, extra, ddx in variants:
        lines.append("    (%r, BASE + dv(**%r) + %r + dx(%r))," % (name, d, extra, ddx))
    lines.append("]")
    open(os.path.join(fs.HERE, "batch_i4a.py"), "w").write("\n".join(lines) + "\n")
    print("wrote batch_i4a.py:", ", ".join(v[0] for v in variants))


if __name__ == "__main__":
    main()
