"""Use the packaged render_docx.py rasterizer with an existing native Word PDF export.

Microsoft Word supplies pagination and PDF conversion; the managed document renderer
and managed Poppler supply the page PNGs. No LibreOffice conversion or save is used.
"""
import importlib.util
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding="utf-8")
skill = Path(r"C:\Users\Slegion\.codex\plugins\cache\openai-primary-runtime\documents\26.1025.11240\skills\documents\render_docx.py")
spec = importlib.util.spec_from_file_location("managed_render_docx", skill)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)
docx, pdf, out = map(Path, sys.argv[1:4])
assert docx.is_file() and pdf.is_file()


def native_word_pdf(*args, **kwargs):
    return str(pdf.resolve()), "Native Microsoft Word 16 PDF export"


renderer.convert_to_pdf = native_word_pdf
sys.argv = [str(skill), str(docx), "--output_dir", str(out), "--dpi", "110"]
renderer.main()


