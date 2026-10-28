"""Open stage1.docx in a private, hidden Word instance and finish the layout-dependent fixes:
  6. where Table 3.2 breaks across pages, split it there, add "Table 3.2 (continued)" and repeat its header row;
  then refresh the TOC page numbers and every PAGEREF (lists of figures/tables), save the final DOCX and export the PDF.
The user's own Word windows are never touched: a process that already existed is refused."""
import json
import shutil
import sys
import time
from pathlib import Path

import pythoncom
import win32com.client
import win32process

HERE = Path(__file__).resolve().parent
SRC = HERE / "stage1.docx"
DOCX = HERE.parents[1] / "BECE305L_Antenna_Course_Project_Report_Final.docx"
PDF = DOCX.with_suffix(".pdf")
existing = {int(v) for v in sys.argv[1].split(",") if v} if len(sys.argv) > 1 else set()
log = {"steps": []}


def note(msg, **kw):
    log["steps"].append(dict(msg=msg, **kw))
    print(msg, kw or "", flush=True)


WD_PAGE = 3  # wdActiveEndPageNumber
pythoncom.CoInitialize()
shutil.copyfile(SRC, DOCX)
app = win32com.client.DispatchEx("Word.Application")
assert app.Documents.Count == 0, "Word instance is not private."
app.Visible = False
app.DisplayAlerts = 0
doc = None
try:
    doc = app.Documents.Open(str(DOCX), ConfirmConversions=False, ReadOnly=False, AddToRecentFiles=False, Visible=False)
    pid = win32process.GetWindowThreadProcessId(doc.Windows.Item(1).Hwnd)[1]
    assert pid not in existing, "Word reused an existing process; stopping without changes."
    note("opened in private Word", pid=pid)

    tbl = next(doc.Tables(i) for i in range(1, doc.Tables.Count + 1)
               if doc.Tables(i).Cell(1, 1).Range.Text.startswith("Part or parameter"))
    doc.Repaginate()
    pages = [tbl.Rows(i).Range.Information(WD_PAGE) for i in range(1, tbl.Rows.Count + 1)]
    note("Table 3.2 rows by page", pages=pages)
    if len(set(pages)) > 1:
        split_at = pages.index(pages[-1]) + 1  # first row on the following page (1-based)
        header = [tbl.Cell(1, c).Range for c in range(1, tbl.Columns.Count + 1)]
        caption = tbl.Range.Paragraphs(1).Previous()  # "Table 3.2  Released antenna dimensions"
        assert caption.Range.Text.startswith("Table 3.2"), caption.Range.Text
        cap_style = caption.Style
        tbl.Rows(1).HeadingFormat = False
        second = tbl.Split(split_at)
        gap = second.Range.Paragraphs(1).Previous()  # the empty paragraph Word inserts between the halves
        gap.Style = cap_style
        gap.Range.InsertBefore("Table 3.2  (continued)")
        gap.Format.KeepWithNext = True
        gap.Format.PageBreakBefore = False
        # replicate the header row (text, bold, shading) at the top of the continued table
        second.Rows.Add(second.Rows(1))
        for c, src in enumerate(header, start=1):
            dst = second.Cell(1, c)
            r = src.Duplicate
            r.MoveEnd(1, -1)  # drop the end-of-cell marker
            d = dst.Range.Duplicate
            d.MoveEnd(1, -1)
            d.FormattedText = r.FormattedText
            dst.Shading.BackgroundPatternColor = tbl.Cell(1, c).Shading.BackgroundPatternColor
        # match caption-to-table spacing: copy the first caption's paragraph format exactly
        gap.Format = caption.Format
        doc.Repaginate()
        note("split Table 3.2", first_row_on_next_page=split_at,
             caption_page=gap.Range.Information(WD_PAGE), continued_rows=second.Rows.Count,
             first_part_page=tbl.Range.Information(WD_PAGE))
    else:
        note("Table 3.2 fits on one page; no split needed")

    doc.Repaginate()
    n = 0
    for i in range(1, doc.Fields.Count + 1):
        f = doc.Fields(i)
        if f.Type == 37:  # wdFieldPageRef: list-of-figures/tables entries and TOC page numbers
            f.Update()
            n += 1
    doc.TablesOfContents(1).UpdatePageNumbers()
    note("refreshed page references", pageref_fields=n)
    doc.Save()
    doc.ExportAsFixedFormat(str(PDF), 17, OpenAfterExport=False, OptimizeFor=0, Range=0, Item=0, IncludeDocProps=True,
                            KeepIRM=True, CreateBookmarks=0, DocStructureTags=True, BitmapMissingFonts=True,
                            UseISO19005_1=False)
    note("exported", pdf=str(PDF), pages=int(doc.ComputeStatistics(2)))
finally:
    if doc is not None:
        doc.Close(SaveChanges=0)
    app.Quit(SaveChanges=0)
    (HERE / "finish_in_word.json").write_text(json.dumps(log, indent=2, default=str))
