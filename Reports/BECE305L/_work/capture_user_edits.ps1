$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$targetPath = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\BECE305L_Antenna_Course_Project_Report_Formatted.docx'
$reviewPath = 'C:\Users\Slegion\Documents\Ansoft\Reports\BECE305L\_work\two_students_20261024'
New-Item -ItemType Directory -Path $reviewPath -Force | Out-Null
$wordSession = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
$reportDocument = $null
foreach ($candidateDocument in $wordSession.Documents) {
    if ($candidateDocument.FullName -eq $targetPath) { $reportDocument = $candidateDocument; break }
}
if ($null -eq $reportDocument) { throw 'The intended report is not open in Word.' }
$reportDocument.Save()
$backupPath = Join-Path $reviewPath 'user_edited_before_completion.docx'
if (-not (Test-Path -LiteralPath $backupPath)) { Copy-Item -LiteralPath $targetPath -Destination $backupPath }
$reportDocument.ExportAsFixedFormat((Join-Path $reviewPath 'before.pdf'),17)
$paragraphRecords = @()
for ($paragraphIndex=1; $paragraphIndex -le [Math]::Min(40,$reportDocument.Paragraphs.Count); $paragraphIndex++) {
    $paragraph = $reportDocument.Paragraphs.Item($paragraphIndex)
    $paragraphRecords += [ordered]@{index=$paragraphIndex;text=$paragraph.Range.Text.Trim([char]13,[char]7);style=[string]$paragraph.Style.NameLocal;alignment=$paragraph.Alignment}
}
$snapshot = [ordered]@{path=$targetPath;pages=$reportDocument.ComputeStatistics(2);paragraphs=$paragraphRecords;math_objects=$reportDocument.OMaths.Count}
$snapshot | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $reviewPath 'user_edits.json') -Encoding UTF8
Write-Output ('Saved and backed up your edits; current pages: '+$snapshot.pages+'; native equations: '+$snapshot.math_objects)
