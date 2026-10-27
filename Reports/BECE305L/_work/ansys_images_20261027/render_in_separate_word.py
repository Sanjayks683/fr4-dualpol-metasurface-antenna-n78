import sys,json,time,traceback
from pathlib import Path
import pythoncom,win32com.client,win32process
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();logpath=out.with_suffix('.render.json')
existing={int(v) for v in sys.argv[3].split(',') if v}
state={'input':str(src),'pdf':str(out),'steps':[]}
def record(step,**kw):
 state['steps'].append({'step':step,'time':time.time(),**kw});logpath.write_text(json.dumps(state,indent=2));print(step,kw,flush=True)
app=doc=None;owned=False
try:
 pythoncom.CoInitialize();record('starting_separate_word')
 app=win32com.client.DispatchEx('Word.Application')
 record('new_word_instance',documents=app.Documents.Count)
 if app.Documents.Count!=0:raise RuntimeError('Renderer did not receive an isolated empty Word instance.')
 owned=True;app.Visible=False;app.DisplayAlerts=0;app.AutomationSecurity=3
 record('opening_local_output')
 doc=app.Documents.Open(str(src),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,Visible=False,OpenAndRepair=False)
 pid=win32process.GetWindowThreadProcessId(doc.Windows.Item(1).Hwnd)[1]
 record('isolated_document_opened',pid=pid)
 if pid in existing:
  owned=False;doc.Close(SaveChanges=0);doc=None
  raise RuntimeError('Word reused a pre-existing process; no export was attempted.')
 record('exporting_pdf')
 doc.ExportAsFixedFormat(str(out),17,OpenAfterExport=False,OptimizeFor=0,Range=0,Item=0,IncludeDocProps=True,KeepIRM=True,CreateBookmarks=0,DocStructureTags=True,BitmapMissingFonts=True,UseISO19005_1=False)
 record('pdf_exported',bytes=out.stat().st_size,pages=int(doc.ComputeStatistics(2)))
except:
 state['error']=traceback.format_exc();record('failed');raise
finally:
 if owned:
  if doc is not None:doc.Close(SaveChanges=0)
  app.Quit(SaveChanges=0);record('owned_word_closed')
