"""Run existing geometry checks up to their plotting sections, without rewriting previews."""
from pathlib import Path
from contextlib import redirect_stdout
import io
import importlib.util
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
cases = {
    "baseline": (ROOT / "Fabrication/verify_and_preview.py", "# --- Previews (top view) ---"),
    "final": (ROOT / "Iteration_3_Symmetry/production/verify_production.py", "fig, axes = plt.subplots"),
    "ab_controls": (ROOT / "Iteration_3_Symmetry/fabrication/verify_ab_boards.py", "# preview: new copper in orange over the main board's copper"),
}
results = {}
for name, (path, marker) in cases.items():
    source = path.read_text()
    assert marker in source
    ns = {"__name__": "__audit__", "__file__": str(path)}
    log = io.StringIO()
    with redirect_stdout(log):
        exec(compile(source.split(marker)[0], str(path), "exec"), ns)
    if name == "baseline":
        passed = bool(ns["ok"])
        count = sum("[OK]" in line for line in log.getvalue().splitlines())
    else:
        passed, count = all(ns["results"]), sum(ns["results"])
    results[name] = {"all_passed": passed, "passed_check_count": count}
    (HERE / (name + "_geometry_checks.txt")).write_text(log.getvalue(), encoding="utf-8")
# Importing the generator defines geometry only. Do not call main(), which writes files.
path = ROOT / "Iteration_3_Symmetry/fabrication/generate_ab_boards.py"
spec = importlib.util.spec_from_file_location("ab_generator_audit", path)
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
assert gen.CV["stub1_l"] == 5.5
gen.feed_board_dummy()
gen.patch_board_offset()
results["ab_generator_dry_run"] = {"all_passed": True, "stub1_mm": gen.CV["stub1_l"]}
(HERE / "geometry_checks.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(results, indent=2))
assert all(r["all_passed"] for r in results.values())
