r"""
Design values of the validated Iteration 4 design, shared by the production scripts in this folder.
Values: every VariableProp of the solved HFSS project ..\hfss\Sym_i4_final_dx085.aedt (copied from
_sym_work\, which git does not track), the geometry that was validated (..\results\phase7\i4_final_dx085, i4g, i4h,
i4i, i4j). Switches (feed model, slot shape, mirror cable, SLOT1_Y): ..\..\Iteration_3_Symmetry\sym_design_values.py
+ candidate_design.py, which the project was built from. On import it checks that the solved values differ from the
released design only by the documented Iteration 4 changes (..\..\Iteration_4_Matching\CHECKPOINT.md, "Iteration 4
design"), so a stale or edited project cannot slip into the artwork.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ANSOFT = os.path.dirname(os.path.dirname(HERE))
PROJECT = os.path.join(os.path.dirname(HERE), "hfss", "Sym_i4_final_dx085.aedt")
RELEASED = os.path.join(ANSOFT, "Iteration_3_Symmetry", "production")
# Iteration 4 against the released design, mm
CHANGES = {"air_gap": 4.75, "ms_len1": 12.0, "ms_len2": 3.25, "pad1_w": 0.57, "pad2_w": 2.53, "patch_dx": -0.85,
           "stub1_l": 9.5, "stub2_l": 3.25}
NEW = {"sec1_w": 0.57, "sec1_l": 5.5, "sec1_x0": 0.0}      # port-1 narrow section at the coax junction


def mm(expr, values):
    """Value in mm of an HFSS expression such as '-ms_len1 + sec1_x0 + sec1_l' or '-6mm - w_feed/2'."""
    py = re.sub(r"(\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)\s*mm\b", r"(\1)", expr)
    if re.search(r"\d\s*[a-zA-Z]", py.replace("e-", "").replace("e+", "")):
        raise ValueError("non-mm unit in %r" % expr)
    return float(eval(py, {"__builtins__": {}}, values))


def project_variables(path=PROJECT):
    """All length variables of the solved project, in mm (the frequency variable is left out)."""
    raw = re.findall(r"VariableProp\('([^']+)', '[^']*', '[^']*', '([^']*)'\)", open(path).read())
    out = {}
    for name, value in raw:
        if not value.endswith("GHz"):
            out[name] = mm(value, out)
    return out


def released_design():
    """Values and switches of the released design (Iteration 3 values files)."""
    ns = {}
    exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "sym_design_values.py")).read().replace("execfile", "#"), ns)
    exec(open(os.path.join(ANSOFT, "Iteration_3_Symmetry", "candidate_design.py")).read(), ns)
    return {k: float(v[:-2]) for k, v in ns["DESIGN_VARS"] + ns["HARDWARE_VARS"] if v.endswith("mm")}, ns


V = project_variables()
REL, NS = released_design()
assert set(V) == set(REL) | set(NEW), "variable set differs: %s" % sorted(set(V) ^ (set(REL) | set(NEW)))
for k, v in V.items():
    want = CHANGES.get(k, NEW.get(k, REL.get(k)))
    assert abs(v - want) < 1e-9, "%s = %g mm in the solved project, expected %g mm" % (k, v, want)
assert NS["FEED_MODEL"] == "coax" and NS["P1_ROUTE"] == "side" and NS["DUMMY_COAX"] and NS["DUMMY_STRIP"] == "none"
SLOT1_Y = NS["SLOT1_Y_MM"]
HALF = V["gnd_size"] / 2
ROD_L = HALF + V["coax_ext"] - (V["ms_len1"] + V["coax_gap"])      # mirror rod: strip start to coax_ext past the edge
STACK_H = V["sub1_h"] + V["air_h1"] + V["sub2_h"] + V["air_gap"] + V["sub3_h"]
