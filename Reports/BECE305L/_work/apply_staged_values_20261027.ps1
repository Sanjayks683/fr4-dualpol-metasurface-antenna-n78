$ErrorActionPreference = 'Stop'
$path = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\BECE305L_Antenna_Course_Project_Report_Completed.docx'
$staged = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\values_20261027\updated.docx'
$word = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
$doc = $null
foreach ($candidate in $word.Documents) {
    if ($candidate.FullName -eq $path) { $doc = $candidate; break }
}
if ($null -eq $doc) { throw 'Expected report is not open; re-inspect before replacement.' }
if (-not $doc.Saved) { throw 'Report has new unsaved edits; preserve those before replacing the package.' }
$active = $word.ActiveDocument.FullName -eq $path
$position = if ($active) { $word.Selection.Start } else { 0 }
$view = if ($active) { $word.ActiveWindow.View.Type } else { 3 }
$zoom = if ($active) { $word.ActiveWindow.View.Zoom.Percentage } else { 100 }
$doc.Close(0)
$doc = $null
try {
    Copy-Item -LiteralPath $staged -Destination $path -Force
} finally {
    $doc = $word.Documents.Open($path)
    if ($active) {
        $doc.Activate()
        $word.ActiveWindow.View.Type = $view
        $word.ActiveWindow.View.Zoom.Percentage = $zoom
        $restore = $doc.Range([Math]::Min($position,$doc.Content.End-1),[Math]::Min($position,$doc.Content.End-1))
        $restore.Select()
    }
}
Write-Output ('Reopened the same report in Word; pages: '+$doc.ComputeStatistics(2))
