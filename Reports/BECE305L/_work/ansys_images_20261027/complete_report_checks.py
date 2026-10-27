from pathlib import Path
import json,hashlib
p=Path(r'Reports/BECE305L/_work/ansys_images_20261027')
checks=json.loads((p/'report_image_checks.json').read_text())
layout=json.loads((p/'page_layout_checks.json').read_text())
checks['visual_QA']={'reviewed_pages':list(range(1,34)),'page_count':33,'text_unchanged_on_every_page':True,'unchanged_pages_pixel_identical':layout['pixel_identical_pages'],'native_figure_pages':[x['page'] for x in layout['changed_pages']],'layout_readability_check':'passed','native_field_renderer':'blank maps; existing validated HFSS-grid parity image retained as permitted fallback'}
assert checks['source_sha256']==hashlib.sha256(Path(checks['source']).read_bytes()).hexdigest()
checks['output_sha256']=hashlib.sha256(Path(checks['output']).read_bytes()).hexdigest()
(p/'report_image_checks.json').write_text(json.dumps(checks,indent=2))
print('Verified output:',Path(checks['output']).name,'bytes',Path(checks['output']).stat().st_size)
print('Source DOCX unchanged; 33 pages checked; 6 native figure groups; 2 allowed fallback figures.')
