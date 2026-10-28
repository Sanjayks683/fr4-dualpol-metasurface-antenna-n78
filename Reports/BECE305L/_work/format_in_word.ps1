param(
    [string]$DocumentPath = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\BECE305L_Antenna_Course_Project_Report.docx',
    [string]$AuditDirectory = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\word_v1'
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Path $AuditDirectory -Force | Out-Null
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.ScreenUpdating = $false
    $document = $word.Documents.Open($DocumentPath, $false, $false)
    $document.TrackRevisions = $false
    $document.ShowSpellingErrors = $false
    $document.ShowGrammaticalErrors = $false
    $null = $document.Fields.Update()
    $document.Repaginate()
    foreach ($toc in $document.TablesOfContents) { $toc.Update() }
    foreach ($story in $document.StoryRanges) {
        $range = $story
        while ($null -ne $range) {
            if ($range.Fields.Count -gt 0) { $null = $range.Fields.Update() }
            $range = $range.NextStoryRange
        }
    }
    $document.Repaginate()
    foreach ($toc in $document.TablesOfContents) { $toc.UpdatePageNumbers() }
    $document.Save()
    $document.ExportAsFixedFormat((Join-Path $AuditDirectory 'report.pdf'), 17)
    $records = @()
    foreach ($para in $document.Paragraphs) {
        $text = $para.Range.Text.Trim([char]13, [char]7)
        $style = [string]$para.Style.NameLocal
        if ($style -in @('Heading 1','Heading 2','Caption','Table Caption','Front Heading','Chapter Label')) {
            $records += [ordered]@{ text = $text; style = $style; physical_page = $para.Range.Information(3); displayed_page = $para.Range.Information(1) }
        }
    }
    $summary = [ordered]@{
        word_version = $word.Version
        pages = $document.ComputeStatistics(2)
        words = $document.ComputeStatistics(0)
        sections = $document.Sections.Count
        tables = $document.Tables.Count
        inline_figures_including_logo = $document.InlineShapes.Count
        contents_tables = $document.TablesOfContents.Count
        outline = $records
    }
    $summary | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath (Join-Path $AuditDirectory 'word_layout.json') -Encoding utf8
    Write-Output ('Saved in Microsoft Word ' + $word.Version + ': ' + $summary.pages + ' pages, ' + $summary.words + ' words; TOC count ' + $summary.contents_tables)
} finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($null -ne $word) { $word.Quit() }
}
