"""Make isolated copies for a native AEDT read-only audit."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CASES = {"main": "Sym_p9_final", "reflector15": "Sym_p9_final_refl15", "round": "Sym_g4_round"}
manifest = {}
for label, name in CASES.items():
    source = ROOT / "_sym_work" / (name + ".aedt")
    folder = ROOT / "_sym_work" / ("a27_" + label)
    folder.mkdir(exist_ok=True)
    target = folder / source.name
    if target.exists():
        raise RuntimeError("Audit copy already exists; inspect before reusing: " + str(target))
    shutil.copy2(source, target)
    src_results = source.with_suffix(".aedtresults")
    dst_results = target.with_suffix(".aedtresults")
    shutil.copytree(src_results, dst_results)
    manifest[label] = {
        "source": str(source), "copy": str(target),
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_results_files": {
            str(p.relative_to(src_results)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in src_results.rglob("*") if p.is_file()
        },
    }
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({k: {"copy": v["copy"], "result_files": len(v["source_results_files"])} for k, v in manifest.items()}, indent=2))
