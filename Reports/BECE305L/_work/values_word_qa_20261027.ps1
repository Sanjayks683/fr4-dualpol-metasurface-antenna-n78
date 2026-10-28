$ErrorActionPreference = 'Stop'
$base = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L'
$qa = Join-Path $base '_work\values_20261027'
$word = $null
$doc = $null
$ownWord = $false
$closeDoc = $false
try {
    try { $word = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application') } catch {
        $word = New-Object -ComObject Word.Application
        $word.Visible = $false
        $ownWord = $true
    }
    $results = @{}
    foreach ($item in @(@{name='before';path=(Join-Path $qa 'before_values.docx')},@{name='after';path=(Join-Path $base 'BECE305L_Antenna_Course_Project_Report_Completed.docx')})) {
        $doc = $null
        $closeDoc = $true
        foreach ($candidate in $word.Documents) {
            if ($candidate.FullName -eq $item.path) { $doc = $candidate; $closeDoc = $false; break }
        }
        if ($null -eq $doc) { $doc = $word.Documents.Open($item.path,$false,$true) }
        $doc.Repaginate()
        $doc.ExportAsFixedFormat((Join-Path $qa ($item.name+'.pdf')),17)
        $outline = @()
        foreach ($para in $doc.Paragraphs) {
            $style = [string]$para.Style.NameLocal
            if ($style -in @('Heading 1','Heading 2','Caption','Table Caption','Front Heading')) {
                $outline += @{text=$para.Range.Text.Trim([char]13,[char]7);style=$style;physical_page=$para.Range.Information(3)}
            }
        }
        $results[$item.name] = @{pages=$doc.ComputeStatistics(2);tables=$doc.Tables.Count;math_objects=$doc.OMaths.Count;outline=$outline}
        if ($closeDoc) { $doc.Close(0) }
        $doc = $null
    }
    $results | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $qa 'word_qa.json') -Encoding utf8
    Write-Output ('Native Word render completed. Before pages: '+$results.before.pages+'; after pages: '+$results.after.pages)
} finally {
    if ($null -ne $doc -and $closeDoc) { $doc.Close(0) }
    if ($null -ne $word -and $ownWord) { $word.Quit() }
}
