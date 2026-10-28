"""Finish only the newly styled copy in a separate hidden Word instance."""
from pathlib import Path
import json,sys,time,traceback
import pythoncom,win32com.client,win32process
R=Path(r'C:\Users\Slegion\Documents\Ansoft');O=R/'Reports/BECE305L/_work/professional_20261028';p=R/'Reports/BECE305L/BECE305L_Antenna_Course_Project_Report_Professional.docx';pdf=O/'report.pdf'
existing={int(x) for x in sys.argv[1].split(',') if x};log={'steps':[]};app=doc=None;owned=False
def note(s,**kw):
 log['steps'].append({'step':s,**kw});(O/'word_finish.json').write_text(json.dumps(log,indent=2));print(s,kw,flush=True)
try:
 pythoncom.CoInitialize();app=win32com.client.DispatchEx('Word.Application');assert app.Documents.Count==0
 app.Visible=False;app.DisplayAlerts=0;app.AutomationSecurity=3
 doc=app.Documents.Open(str(p),ConfirmConversions=False,ReadOnly=False,AddToRecentFiles=False,Visible=False)
 pid=win32process.GetWindowThreadProcessId(doc.Windows.Item(1).Hwnd)[1];assert pid not in existing;owned=True;note('opened_private_copy',pid=pid)
 doc.Repaginate();note('initial_pagination',pages=int(doc.ComputeStatistics(2)))
 # Refresh the existing TOC page results without rewriting its headings or entries.
 for i in range(1,doc.TablesOfContents.Count+1):doc.TablesOfContents(i).UpdatePageNumbers()
 count=0
 for i in range(1,doc.Fields.Count+1):
  f=doc.Fields(i)
  if f.Type==37:f.Update();count+=1
 doc.Repaginate()
 for i in range(1,doc.Fields.Count+1):
  f=doc.Fields(i)
  if f.Type==37:f.Update()
 note('page_references_refreshed',count=count)
 # Record table continuity; never introduce new words such as continuation captions.
 pages=[]
 for i in range(1,doc.Tables.Count+1):
  t=doc.Tables(i);rows=[]
  for j in range(1,t.Rows.Count+1):
   rr=t.Rows(j).Range;rows.append([int(rr.Information(3)),len(rr.Text)])
  pages.append(rows)
 log['table_row_pages']=pages
 doc.Save();doc.ExportAsFixedFormat(str(pdf),17,OpenAfterExport=False,OptimizeFor=0,Range=0,Item=0,IncludeDocProps=True,KeepIRM=True,CreateBookmarks=0,DocStructureTags=True,BitmapMissingFonts=True,UseISO19005_1=False)
 note('saved_and_exported',pages=int(doc.ComputeStatistics(2)),bytes=p.stat().st_size)
except:
 log['error']=traceback.format_exc();note('failed');raise
finally:
 if owned:
  if doc is not None:doc.Close(SaveChanges=0)
  app.Quit(SaveChanges=0);note('private_word_closed')
