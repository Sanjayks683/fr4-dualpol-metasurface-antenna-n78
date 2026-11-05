"""Circuit-model estimate (no HFSS) of how PCB fabrication and the solder launch move port-1 S11 of the Iteration 4
design: feed-board thickness (sub1_h), an etch bias on the feed traces, and the series inductance / shunt capacitance
of the coax-to-microstrip launch. HFSS-calibrated: each solved S11 is inverted to the slot-plane impedance with the
nominal feed (as phaseA_analyze.invert_section), then re-terminated with the perturbed lines and launch, so a zero
perturbation reproduces the HFSS curve exactly. Not modelled: the change of slot coupling with board thickness and
the slot-width change of an etch bias; batch_i4i.py checks both in HFSS.

Also prints the released Iteration 3 feed for comparison, the port-1 stub length that best restores the match in each
etch x board case (the trimming direction), whether a shorter nominal stub would pass all nine etch x board corners
without a trim (stub_recentre), and writes the predictions for the batch_i4i cases and the batch_i4j stub trims to
results/fab_model_i4i.json (read by fab_check_summary.py).
Usage:  py -3.11 fab_sensitivity_model.py
"""
import itertools
import json
import os

import numpy as np

import feasibility_screen as fs
import phaseA_select as sel

HERE = os.path.dirname(os.path.abspath(__file__))
W, C, DL = fs.W, fs.lm.C, fs.lm.DL
MS_LEN1, SEC_W, SEC_L, PAD, STUB = 12.0, 0.57, 5.5, 0.57, 9.5    # Iteration 4 port-1 feed
REL_L, REL_STUB = 9.5, 6.0                                       # released port-1 feed (1.53 mm pad = no pad)
RISER = 1.1                     # bent-up centre conductor (coax_od/2), mm: with the bare length coax_gap it sets LT
RUNS = {"nominal": os.path.join(HERE, "results", "phase7", "i4_final_dx085", "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p"),
        "h425_eps46": os.path.join(HERE, "results", "i4g", "i4g_h425_eps46.s2p"),
        "h375": os.path.join(HERE, "results", "i4g", "i4g_h375.s2p")}
CASES = [("etch -0.05 mm (narrower)", dict(dw=-0.05)), ("etch +0.05 mm (wider)", dict(dw=0.05)),
         ("board 0.72 mm", dict(dh=-0.08)), ("board 0.88 mm", dict(dh=0.08)),
         ("launch C x1.2", dict(kc=1.2)), ("launch C x0.8", dict(kc=0.8)),
         ("launch L x1.2", dict(kl=1.2)), ("launch L x0.8", dict(kl=0.8))]
# the batch_i4i cases; the bare centre-conductor length coax_gap scales the launch inductance as (RISER + gap) / (RISER + 1)
BATCH = {"i4i_h072": dict(dh=-0.08), "i4i_etch_p05": dict(dw=0.05), "i4i_h072_etch_p05": dict(dw=0.05, dh=-0.08),
         "i4i_h088": dict(dh=0.08), "i4i_cgap05": dict(kl=(RISER + 0.5) / (RISER + 1.0)),
         "i4i_cgap15": dict(kl=(RISER + 1.5) / (RISER + 1.0))}
# the batch_i4j cases: the port-1 stub trimmed on the thin board (the planned post-fabrication fix)
BATCH_J = {"i4j_h072_s800": dict(dh=-0.08, stub=8.0), "i4j_h072_etch_s775": dict(dw=0.05, dh=-0.08, stub=7.75)}


def lines(dw, dh, widths=(1.53, SEC_W)):
    """(Z, eps_eff) per width with etch bias dw and board change dh, scaled like sel.SECTIONS so that dw = dh = 0
    gives the calibrated nominal values exactly."""
    out = []
    for w in widths:
        z, e = sel.hj(w + dw, 0.8 + dh)
        out.append((z * 50 / sel.Z50, fs.EE * e / sel.EE50))
    return out


def stub_z(z50, e50, length_mm):
    return -1j * z50 / np.tan(W * np.sqrt(e50) / C * (length_mm * 1e-3 + DL))


def launch(z, pad, kc, kl):
    cap = kc * (fs.C0 + fs.CPM * (pad - 1.53)) * 1e-12
    zj = fs.RT + 1j * W * kl * fs.LT * 1e-9 + 1 / (1j * W * cap + 1 / z)
    return (zj - 50) / (zj + 50)


def invert_i4(s_j):
    """phaseA_analyze.invert_section for this feed (no pad lead: the pad is as wide as the section)."""
    z2, ee2 = sel.SECTIONS[SEC_W]
    zj = fs.lm.Z0 * (1 + s_j) / (1 - s_j)
    z = 1 / (1 / (zj - fs.RT - 1j * W * fs.LT * 1e-9) - 1j * W * (fs.C0 + fs.CPM * (PAD - 1.53)) * 1e-12)

    def back(z, zc, length, ee):
        t = np.tanh((fs.lm.A_NP + 1j * W * np.sqrt(ee) / C) * length * 1e-3)
        return zc * (z - zc * t) / (zc - z * t)
    z = back(z, z2, SEC_L, ee2)
    z = back(z, fs.lm.Z0, MS_LEN1 - SEC_L, fs.EE)
    return z - fs.STUB_Z(STUB)


def term_i4(zb, dw=0.0, dh=0.0, kc=1.0, kl=1.0, stub=STUB):
    (z50, e50), (zs, es) = lines(dw, dh)
    z = fs.line(zb + stub_z(z50, e50, stub), z50, MS_LEN1 - SEC_L, e50)
    return launch(fs.line(z, zs, SEC_L, es), PAD, kc, kl)


def term_rel(zb, dw=0.0, dh=0.0, kc=1.0, kl=1.0):
    (z50, e50), = lines(dw, dh, (1.53,))
    return launch(fs.line(zb + stub_z(z50, e50, REL_STUB), z50, REL_L, e50), 1.53, kc, kl)


def table(name, hfss_worst, term, zb):
    w0, d0 = fs.score(term(zb))
    print("== %s: HFSS worst %.2f dB | model %.2f (dip %.2f)" % (name, hfss_worst, w0, d0))
    rows = {}
    for label, kw in CASES:
        w, d = fs.score(term(zb, **kw))
        rows[label] = {"worst_dB": round(w, 2), "dip_dB": round(d, 2)}
        print("   %-26s worst %6.2f (%+.2f)  dip %6.2f" % (label, w, w - w0, d))
    grid = [dict(dw=a, dh=b) for a, b in itertools.product((-0.05, 0.0, 0.05), (-0.08, 0.0, 0.08))]
    w, g = max(((fs.score(term(zb, **k))[0], k) for k in grid), key=lambda r: r[0])
    print("   worst etch x board: %.2f dB at %s" % (w, g))
    rows["worst etch x board"] = {"worst_dB": round(w, 2), "at": g}
    return rows


def main():
    out = {"note": "circuit-model estimate, HFSS-calibrated; worst = worst S11 over 3.3-3.8 GHz (dB)",
           "iteration4": {}, "released": {}, "stub_retune": {}, "batch_i4i": {}, "batch_i4j": {}, "stub_recentre": {}}
    zbs = {}
    for name, path in RUNS.items():
        s_j, db = fs.read_s(1, 45 - (MS_LEN1 + 1), path)
        zbs[name] = invert_i4(s_j)
        out["iteration4"][name] = table(name, db[fs.INB].max(), term_i4, zbs[name])
    s, db = fs.read_s(1, 45 - (REL_L + 1))
    out["released"] = table("released (Iteration 3)", db[fs.INB].max(), term_rel, fs.invert(s, REL_L, 1.53, REL_STUB))

    print("\n== stub re-tune (Iteration 4 port 1): stub length that best restores the n78 match")
    for name, zb in zbs.items():
        for dw, dh in itertools.product((-0.05, 0.0, 0.05), (-0.08, 0.0, 0.08)):
            base = fs.score(term_i4(zb, dw, dh))[0]
            best, stub = min(((fs.score(term_i4(zb, dw, dh, stub=s))[0], s) for s in np.arange(7.0, 11.01, 0.125)),
                             key=lambda r: r[0])
            key = "%s etch %+.2f board %.2f" % (name, dw, 0.8 + dh)
            out["stub_retune"][key] = {"worst_9p5_dB": round(base, 2), "best_dB": round(best, 2), "stub_mm": float(stub)}
            print("   %-34s %6.2f with 9.5 mm -> %6.2f with %.3f mm" % (key, base, best, stub))

    print("\n== predictions for batch_i4i and batch_i4j (from the nominal run)")
    for key, batch in (("batch_i4i", BATCH), ("batch_i4j", BATCH_J)):
        for tag, kw in batch.items():
            w, d = fs.score(term_i4(zbs["nominal"], **kw))
            out[key][tag] = {"S11_worst_dB": round(w, 2), "S11_dip_dB": round(d, 2), "perturbation": kw}
            print("   %-20s S11 worst %6.2f  dip %6.2f  %s" % (tag, w, d, kw))

    print("\n== nominal stub re-centre instead of a trim (from the nominal run): worst of the nine etch x board corners")
    for stub in (9.5, 9.25, 9.0, 8.75, 8.5):
        w0, d0 = fs.score(term_i4(zbs["nominal"], stub=stub))
        corners = {(dw, dh): fs.score(term_i4(zbs["nominal"], dw, dh, stub=stub))[0]
                   for dw, dh in itertools.product((-0.05, 0.0, 0.05), (-0.08, 0.0, 0.08))}
        wc = max(corners, key=corners.get)
        out["stub_recentre"]["%.2f mm" % stub] = {
            "nominal_worst_dB": round(w0, 2), "nominal_dip_dB": round(d0, 2), "worst_corner_dB": round(corners[wc], 2),
            "worst_corner": "etch %+.2f board %.2f" % (wc[0], 0.8 + wc[1]),
            "corners_above_-10dB": sum(v > -10 for v in corners.values())}
        print("   stub %.2f mm: nominal worst %6.2f dip %6.2f | worst corner %6.2f (etch %+.2f, board %.2f) | %d of 9 fail" % (
            stub, w0, d0, corners[wc], wc[0], 0.8 + wc[1], sum(v > -10 for v in corners.values())))
    json.dump(out, open(os.path.join(HERE, "results", "fab_model_i4i.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
