"""Independent, read-only audit of saved network and far-field exports.

Run with Python 3 + numpy. Only this audit folder's JSON output is written.
No HFSS model is changed or solved by this script.
"""
from pathlib import Path
import csv
import hashlib
import json
import re

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read_s2p(path):
    unit, fmt, resistance = "GHZ", "MA", 50.0
    values = []
    for line in path.read_text().splitlines():
        line = line.split("!", 1)[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            options = line[1:].upper().split()
            unit, parameter, fmt = options[:3]
            if parameter != "S":
                raise ValueError("Not S parameters: " + str(path))
            resistance = float(options[options.index("R") + 1])
        else:
            values.extend(float(v) for v in line.split())
    a = np.array(values).reshape(-1, 9)
    pairs = a[:, 1:].reshape(-1, 4, 2)
    if fmt in ("MA", "DB"):
        mag = pairs[:, :, 0] if fmt == "MA" else 10 ** (pairs[:, :, 0] / 20)
        s = mag * np.exp(1j * np.deg2rad(pairs[:, :, 1]))
    elif fmt == "RI":
        s = pairs[:, :, 0] + 1j * pairs[:, :, 1]
    else:
        raise ValueError(fmt)
    f = a[:, 0] * {"HZ": 1e-9, "KHZ": 1e-6, "MHZ": 1e-3, "GHZ": 1}[unit]
    return f, s, resistance


def db(s):
    return 20 * np.log10(np.maximum(np.abs(s), 1e-300))


def mask(f):
    return (f >= 3.3 - 1e-9) & (f <= 3.8 + 1e-9)


def conv(path):
    if not path.exists():
        return None
    text = path.read_text()
    result = {}
    for key in ("Target", "Current", "Converged"):
        found = re.search(r"^" + key + r"\s*:\s*(.*)$", text, re.M)
        result[key] = found.group(1).strip() if found else None
    rows = [l.split("|") for l in text.splitlines() if re.match(r"\s*\d+\|", l)]
    if rows:
        result["passes"] = int(rows[-1][0])
        result["elements"] = int(rows[-1][1])
    return result


def network_metrics(path):
    f, s, resistance = read_s2p(path)
    n = mask(f)
    # Touchstone order: S11, S21, S12, S22.
    matrix = np.empty((len(f), 2, 2), complex)
    matrix[:, 0, 0], matrix[:, 1, 0] = s[:, 0], s[:, 1]
    matrix[:, 0, 1], matrix[:, 1, 1] = s[:, 2], s[:, 3]
    sigma = np.linalg.svd(matrix, compute_uv=False)[:, 0]
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "points": len(f), "n78_points": int(n.sum()), "reference_ohm": resistance,
        "frequency_strictly_increasing": bool(np.all(np.diff(f) > 0)),
        "finite": bool(np.isfinite(s).all()),
        "s11_worst_n78_db": float(db(s[n, 0]).max()),
        "s22_worst_n78_db": float(db(s[n, 3]).max()),
        "s11_n78_coverage_percent": float(100 * np.mean(db(s[n, 0]) <= -10)),
        "s22_n78_coverage_percent": float(100 * np.mean(db(s[n, 3]) <= -10)),
        "isolation_min_n78_db": float(-db(s[n, 1]).max()),
        "isolation_max_n78_db": float(-db(s[n, 1]).min()),
        "isolation_worst_freq_ghz": float(f[n][np.argmax(db(s[n, 1]))]),
        "reciprocity_max_abs": float(np.max(np.abs(s[:, 1] - s[:, 2]))),
        "passivity_max_singular_value": float(sigma.max()),
        "convergence": conv(path.with_suffix(".conv")),
    }


def compare(a, b):
    fa, sa, _ = read_s2p(a)
    fb, sb, _ = read_s2p(b)
    if not np.allclose(fa, fb):
        raise ValueError("Comparison requires identical grids")
    n = mask(fa)
    delta = sb[n, 1] - sa[n, 1]
    da, dbb = db(sa[n, 1]), db(sb[n, 1])
    return {
        "a": a.relative_to(ROOT).as_posix(), "b": b.relative_to(ROOT).as_posix(),
        "s21_complex_delta_rms": float(np.sqrt(np.mean(np.abs(delta) ** 2))),
        "s21_complex_delta_max": float(np.abs(delta).max()),
        "s21_delta_rms_over_a_rms": float(np.linalg.norm(delta) / np.linalg.norm(sa[n, 1])),
        "isolation_pointwise_difference_max_db": float(np.max(np.abs(da - dbb))),
        "b_isolation_improvement_min_db": float(np.min(da - dbb)),
        "b_isolation_improvement_max_db": float(np.max(da - dbb)),
    }


def csv_data(path):
    rows = list(csv.reader(path.open(newline="")))
    return rows[0], np.array(rows[1:], dtype=float)


def far_fields(folder):
    result = {}
    f, s, _ = read_s2p(folder / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")
    for port, reflection, coupling in (("P1", 0, 1), ("P2", 3, 2)):
        _, a = csv_data(folder / ("antenna_parameters_" + port + ".csv"))
        _, bs = csv_data(folder / ("broadside_" + port + ".csv"))
        gain, peak_gain = a[:, 1], a[:, 2]
        prad, pacc, pinc, eta = a[:, 3], a[:, 4], a[:, 5], a[:, 6]
        eth, eph = bs[:, 3] + 1j * bs[:, 4], bs[:, 5] + 1j * bs[:, 6]
        co, cross = (eth, eph) if port == "P1" else (eph, eth)
        xpd = db(co) - db(cross)
        accepted_net = 1 - np.interp(a[:, 0], f, np.abs(s[:, reflection]) ** 2) - np.interp(a[:, 0], f, np.abs(s[:, coupling]) ** 2)
        _, sphere = csv_data(folder / ("farfield_3d_" + port + ".csv"))
        phi = np.deg2rad(np.arange(0, 361, 5))
        theta = np.deg2rad(sphere[:, 0])
        intensity = 10 ** (sphere[:, 1:] / 10)
        integrated = np.trapezoid(np.trapezoid(intensity, phi, axis=1) * np.sin(theta), theta) / (4 * np.pi)
        center = int(np.argmin(np.abs(a[:, 0] - 3.5)))
        result[port] = {
            "freq_ghz": a[:, 0].tolist(),
            "peak_realized_gain_db": (10 * np.log10(gain)).tolist(),
            "radiation_efficiency_percent": (eta * 100).tolist(),
            "total_efficiency_percent": (100 * prad / pinc).tolist(),
            "broadside_xpd_db": xpd.tolist(),
            "eta_power_identity_max_error": float(np.max(np.abs(eta - prad / pacc))),
            "gain_mismatch_identity_max_error": float(np.max(np.abs(gain / peak_gain - pacc / pinc))),
            "interpolated_network_vs_discrete_accepted_power_max_error": float(np.max(np.abs(accepted_net * pinc - pacc))),
            "sphere_integral_total_efficiency_3p5": float(integrated),
            "power_total_efficiency_3p5": float(prad[center] / pinc[center]),
            "sphere_grid_peak_realized_gain_3p5_db": float(sphere[:, 1:].max()),
        }
    return result


def discrete_checks(name):
    discrete = HERE / ("Sym_" + name + "_discrete.s2p")
    if not discrete.exists():
        return None
    f, si, _ = read_s2p(ROOT / "results" / "phase7" / name / "DualPol_Patch_3p5GHz_Iteration1_FR4.s2p")
    fd, sd, _ = read_s2p(discrete)
    indexes = [int(np.argmin(np.abs(f - x))) for x in fd]
    if not np.allclose(f[indexes], fd):
        raise ValueError("Discrete frequencies not on interpolated grid")
    interp = si[indexes]
    return {
        "freq_ghz": fd.tolist(),
        "discrete_s11_db": db(sd[:, 0]).tolist(),
        "discrete_s22_db": db(sd[:, 3]).tolist(),
        "discrete_isolation_db": (-db(sd[:, 1])).tolist(),
        "interpolated_isolation_db": (-db(interp[:, 1])).tolist(),
        "s21_complex_delta_max": float(np.abs(sd[:, 1] - interp[:, 1]).max()),
        "isolation_pointwise_discrepancy_max_db": float(np.abs(db(sd[:, 1]) - db(interp[:, 1])).max()),
        "s11_pointwise_discrepancy_max_db": float(np.abs(db(sd[:, 0]) - db(interp[:, 0])).max()),
        "s22_pointwise_discrepancy_max_db": float(np.abs(db(sd[:, 3]) - db(interp[:, 3])).max()),
        "note": "Six discrete frequencies on the saved mesh; no independent remeshing and no whole-band bound.",
    }


def beam_xpd(folder):
    out = {}
    for port in ("P1", "P2"):
        hdr, cuts = csv_data(folder / ("farfield_cuts_" + port + ".csv"))
        theta = cuts[:, 0]
        for freq in ("3.3GHz", "3.5GHz", "3.8GHz"):
            for phi in ("0deg", "90deg"):
                def field(quantity):
                    index = next(i for i, h in enumerate(hdr) if h.startswith(quantity + " [") and "Freq='" + freq + "'" in h and "Phi='" + phi + "'" in h)
                    return cuts[:, index]
                eth = field("re(rETheta)") + 1j * field("im(rETheta)")
                eph = field("re(rEPhi)") + 1j * field("im(rEPhi)")
                angle = np.deg2rad(float(phi[:-3]))
                ex, ey = eth * np.cos(angle) - eph * np.sin(angle), eth * np.sin(angle) + eph * np.cos(angle)
                co, cross = (ex, ey) if port == "P1" else (ey, ex)
                peak = int(np.argmax(np.where(np.abs(theta) <= 90, np.abs(co), -np.inf)))
                left = right = peak
                co_db = db(co)
                while left > 0 and co_db[left - 1] >= co_db[peak] - 3:
                    left -= 1
                while right < len(theta) - 1 and co_db[right + 1] >= co_db[peak] - 3:
                    right += 1
                out[port + "_" + freq + "_phi" + phi] = float(np.min((db(co) - db(cross))[left:right + 1]))
    return out


def main():
    paths = sorted((ROOT / "results").rglob("*.s2p"))
    networks = [network_metrics(p) for p in paths]
    cases = {
        "nominal_hardware_meshes": ("f7/f7_hw", "f7/f7_hw_pr18"),
        "baseline_hardware_meshes": ("v1/v1_hw", "v1/v1_hw_pr18"),
        "trim_design_meshes": ("f6/f6_trim1", "f6/f6_trim1_pr18"),
        "dummy_design_meshes": ("f2/f2_dcoax_bo2", "f3/f3_dcoax_pr18"),
        "hardware_improvement_20pct": ("v1/v1_hw", "f7/f7_hw"),
        "hardware_improvement_18pct": ("v1/v1_hw_pr18", "f7/f7_hw_pr18"),
    }
    comparisons = {name: compare(ROOT / "results" / (a + ".s2p"), ROOT / "results" / (b + ".s2p")) for name, (a, b) in cases.items()}
    fields = {name: far_fields(ROOT / "results" / "phase7" / name) for name in ("p7_trim1_hw", "p7_current_hw")}
    discrete = {name: discrete_checks(name) for name in fields}
    beam = {name: beam_xpd(ROOT / "results" / "phase7" / name) for name in fields}
    output = {"scope": "Existing exports only; no new EM solve; mesh differences are not error bounds or confidence intervals.",
              "network_files": networks, "comparisons": comparisons, "far_fields": fields,
              "discrete_vs_interpolated": discrete, "local_xpd_within_copol_3db_beam_db": beam}
    (HERE / "numerical_audit.json").write_text(json.dumps(output, indent=2) + "\n")
    selected = [v for v in networks if v["path"].startswith(("results/f7/", "results/v1/", "results/phase7/"))]
    print(json.dumps({"total_files": len(networks), "unique_file_hashes": len({v["sha256"] for v in networks}),
                      "passivity_max_singular_value": max(v["passivity_max_singular_value"] for v in networks),
                      "unconverged_records": [v["path"] for v in networks if v["convergence"] and v["convergence"]["Converged"] != "Yes"],
                      "selected_networks": selected, "comparisons": comparisons, "far_fields": fields,
                      "discrete_vs_interpolated": discrete, "local_xpd_within_copol_3db_beam_db": beam}, indent=2))


if __name__ == "__main__":
    main()
