"""Phase A results: score every HFSS run of batch i4a and compare it with the circuit-model prediction.

For each Touchstone file in results\\i4a: worst S11 / S22 over n78, deepest dip, -10 dB band, worst in-band isolation.
For the section feeds the run is inverted back to its slot-plane impedance with the same layout chain as
phaseA_select.py, and the released tolerance cases (their dZs) are applied to estimate the worst case over tolerances.
Writes results\\phaseA_analysis.json. Circuit model plus HFSS results; no HFSS run.
"""
import glob
import json
import os
import re

import numpy as np

import feasibility_screen as fs
from phaseA_candidates import RES, TOL, zbare
import phaseA_select as sel

import sys

def batch_of(name):
    """Batch of a run tag (i4_* -> i4a, i4b_* -> i4b) or a batch name itself."""
    return "i4a" if name.startswith("i4_") else name.split("_")[0]


BATCH_NAME = batch_of(sys.argv[1]) if len(sys.argv) > 1 else "i4a"
BATCH = os.path.join(fs.HERE, "results", BATCH_NAME)
SRC = open(os.path.join(fs.HERE, "batch_%s.py" % BATCH_NAME)).read()


def variant_vars(tag):
    """Feed variables of one variant, read back from its batch file."""
    src = open(os.path.join(fs.HERE, "batch_%s.py" % batch_of(tag))).read()
    line = next(l for l in src.splitlines() if l.strip().startswith("(%r" % tag))
    d = {k: float(v) for k, v in re.findall(r"'(\w+)': '([-\d.]+)mm'", line)}
    d.update({k: float(v) for k, v in re.findall(r'\("(sec1_\w+)", "([-\d.]+)mm"\)', line)})
    d["patch_dx"] = float(re.search(r"dx\('([-\d.]+)mm'\)", line).group(1))
    return d


def band(f, db, lim=-10.0):
    i = int(np.argmin(np.abs(f - 3.55)))
    if db[i] > lim:
        return None
    lo = i
    while lo > 0 and db[lo - 1] <= lim:
        lo -= 1
    hi = i
    while hi < len(f) - 1 and db[hi + 1] <= lim:
        hi += 1
    return [float(f[lo]), float(f[hi]), float(200 * (f[hi] - f[lo]) / (f[hi] + f[lo]))]


def invert_section(s_junction, ms_len1, sec_w, sec_l, pad, stub):
    """Inverse of phaseA_select.term: slot-plane impedance without the stub."""
    z2, ee2 = sel.SECTIONS[sec_w]
    lead = sel.PAD_L if pad > sec_w else 0.0
    zj = fs.lm.Z0 * (1 + s_junction) / (1 - s_junction)
    z = 1 / (1 / (zj - fs.RT - 1j * fs.W * fs.LT * 1e-9) - 1j * fs.W * (fs.C0 + fs.CPM * (pad - 1.53)) * 1e-12)

    def back(z, zc, length, ee):
        g = fs.lm.A_NP + 1j * fs.W * np.sqrt(ee) / fs.lm.C
        t = np.tanh(g * length * 1e-3)
        return zc * (z - zc * t) / (zc - z * t)
    if lead:
        z = back(z, fs.lm.Z0, lead, fs.EE)
    z = back(z, z2, sec_l, ee2)
    z = back(z, fs.lm.Z0, ms_len1 - lead - sec_l, fs.EE)
    return z - fs.STUB_Z(stub)


def main():
    z_rel = zbare("port1", fs.REL)
    dz = [zbare("port1", os.path.join(RES, v)) - z_rel for v in TOL.values()]
    pred = json.load(open(os.path.join(fs.HERE, "results", "phaseA_select.json")))["picked"]
    out = {}
    for path in sorted(glob.glob(os.path.join(BATCH, "*.s2p"))):
        tag = os.path.splitext(os.path.basename(path))[0]
        d = np.array([[float(v) for v in l.split()] for l in open(path) if l.strip() and l[0] not in "!#"])
        f = d[:, 0]
        s11, s21, s22 = (20 * np.log10(d[:, c]) for c in (1, 3, 7))
        m = (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)
        r = {"worst_S11": float(s11[m].max()), "dip_S11": float(s11[m].min()),
             "dip_S11_f": float(f[m][np.argmin(s11[m])]), "worst_S22": float(s22[m].max()), "dip_S22": float(s22[m].min()),
             "isolation_worst": float(-s21[m].max()), "band_S11": band(f, s11), "band_S22": band(f, s22)}
        v = variant_vars(tag)
        r["vars"] = v
        if "sec1_w" in v:
            s_j, _ = fs.read_s(1, 45 - (v["ms_len1"] + 1), path)
            zb = invert_section(s_j, v["ms_len1"], v["sec1_w"], v["sec1_l"], v["pad1_w"], v["stub1_l"])
            r["S11_worst_over_tolerances_est"] = max(
                fs.score(sel.term(zb + dd, v["ms_len1"], v["sec1_w"], v["sec1_l"], v["pad1_w"], v["stub1_l"]))[0]
                for dd in dz)
            key = tag.split("_")[1]
            if key in pred:
                p = pred[key]
                r["model_prediction"] = {"worst_S11": p["worst_nominal"], "dip_S11": p["dip"], "tol": p["worst_tol"]}
        out[tag] = r
    json.dump(out, open(os.path.join(fs.HERE, "results", "analysis_%s.json" % BATCH_NAME), "w"), indent=1)
    print("%-17s %8s %8s %8s %8s %7s %16s  %s" % ("run", "S11 wst", "S11 dip", "S22 wst", "S22 dip", "iso",
                                                   "S11 tol (est)", "model S11 wst/dip/tol"))
    for tag, r in out.items():
        mp = r.get("model_prediction")
        print("%-17s %8.2f %8.2f %8.2f %8.2f %7.1f %16s  %s" % (
            tag, r["worst_S11"], r["dip_S11"], r["worst_S22"], r["dip_S22"], r["isolation_worst"],
            "%.2f" % r["S11_worst_over_tolerances_est"] if "S11_worst_over_tolerances_est" in r else "-",
            "%.2f / %.2f / %.2f" % (mp["worst_S11"], mp["dip_S11"], mp["tol"]) if mp else ""))


if __name__ == "__main__":
    main()
