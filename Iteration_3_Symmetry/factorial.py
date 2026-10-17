"""2 x 2 ablation of the candidate (hardware model, second-order elements, two mesh paths each).

  baseline      main design                      results/v1/v1_hw(_pr18)
  dummy only    + dummy coax                     results/f8/f8_hw_dummy_only(_pr18)
  offset only   + printed patch -0.45 mm          results/f8/f8_hw_offset_only(_pr18)
  both          candidate                        results/f7/f7_hw(_pr18)

Reports the worst isolation over n78 for each, and splits the complex S21 change into the dummy effect, the offset
effect and their interaction, I = S_both - S_dummy - S_offset + S_base (zero if the two effects simply add).
Also predicts the best offset-only trim from the +-0.5 mm offset runs without the dummy (trim_model.knob).

Usage:  py -3.11 factorial.py        (3.5 GHz-only meshes)
        py -3.11 factorial.py mf     (strict 3-frequency meshes)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from summarize import read_s2p, db, band  # noqa: E402

R = os.path.join(HERE, "results")
CASES_MF = {   # strict 3-frequency mesh (batches f10, f11, f13); dummy-only and offset-only on one mesh path
    "baseline": [("f11", "f11_base_mf"), ("f11", "f11_base_mf_pr18")],
    "dummy only": [("f13", "f13_dummy_mf")],
    "offset only": [("f13", "f13_offset_mf")],
    "both": [("f10", "f10_cand_mf"), ("f11", "f11_cand_mf_pr18")],
}
CASES = {
    "baseline": [("v1", "v1_hw"), ("v1", "v1_hw_pr18")],
    "dummy only": [("f8", "f8_hw_dummy_only"), ("f8", "f8_hw_dummy_only_pr18")],
    "offset only": [("f8", "f8_hw_offset_only"), ("f8", "f8_hw_offset_only_pr18")],
    "both": [("f7", "f7_hw"), ("f7", "f7_hw_pr18")],
}


def load(batch, tag):
    p = os.path.join(R, batch, tag + ".s2p")
    return read_s2p(p) if os.path.exists(p) else None


def rms(x):
    return float(np.sqrt(np.mean(np.abs(x) ** 2)))


def main():
    global CASES
    if len(sys.argv) > 1 and sys.argv[1] == "mf":
        CASES = CASES_MF
    data = {}
    print("%-12s %-22s %-22s %s" % ("case", "worst isolation (dB)", "worst S11 / S22 (dB)", "isolation 3.3/3.4/3.5/3.6/3.7/3.8 GHz"))
    for case, runs in CASES.items():
        rows = []
        for b, t in runs:
            d = load(b, t)
            if d is None:
                continue
            f, s11, s21, s22 = d
            n = band(f, 3.3, 3.8)
            rows.append((d, float(-db(s21[n]).max()), float(db(s11[n]).max()), float(db(s22[n]).max())))
        if not rows:
            print("%-12s (not solved yet)" % case)
            continue
        data[case] = [r[0] for r in rows]
        iso = " / ".join("%.1f" % r[1] for r in rows)
        mt = " ; ".join("%.2f/%.2f" % (r[2], r[3]) for r in rows)
        f = rows[0][0][0]
        pts = "  ".join("/".join("%.1f" % -db(r[0][2][np.argmin(abs(f - x))]) for r in rows) for x in (3.3, 3.4, 3.5, 3.6, 3.7, 3.8))
        print("%-12s %-22s %-22s %s" % (case, iso, mt, pts))
    if len(data) == 4 and all(len(v) == 2 for v in data.values()):
        f = data["baseline"][0][0]
        n = band(f, 3.3, 3.8)
        print("\nComplex S21 decomposition over n78 (rms), per mesh path:")
        for k in range(2):
            sb, sd, so, s2 = (data[c][k][2] for c in ("baseline", "dummy only", "offset only", "both"))
            noise = rms(data["baseline"][0][2][n] - data["baseline"][1][2][n])
            print("  mesh %d: |S21| baseline %.2e, dummy effect %.2e, offset effect %.2e, interaction %.2e"
                  " (baseline mesh-to-mesh difference %.2e)" % (k + 1, rms(sb[n]), rms(sd[n] - sb[n]), rms(so[n] - sb[n]),
                                                                 rms(s2[n] - sd[n] - so[n] + sb[n]), noise))
    # best offset-only trim
    pp, pm = load("f8", "f8_hw_nodummy_pa_p05"), load("f8", "f8_hw_nodummy_pa_m05")
    if pp is not None and pm is not None and "baseline" in data and CASES is not CASES_MF:   # same mesh setting only
        f = pp[0]
        n = band(f, 3.3, 3.8)
        s0 = (data["baseline"][0][2] + data["baseline"][1][2]) / 2
        a = (pp[2] - pm[2]) / 1.0
        b = (pp[2] + pm[2] - 2 * s0) / 0.5
        best = max(((float(-db((s0 + a * d + b * d * d)[n]).max()), d) for d in np.arange(-0.75, 0.7501, 0.025)))
        print("\nOffset only, best trim from the +-0.5 mm runs (model): patch %+.3f mm -> worst isolation %.1f dB;"
              " at -0.45 mm the model gives %.1f dB" % (best[1], best[0], float(-db((s0 + a * -0.45 + b * 0.2025)[n]).max())))


if __name__ == "__main__":
    main()
