# Lets Word fill in the page numbers of the "Contents" page of Eden_Design_Diagrams.docx, and saves the file.
# Optional: also writes a PDF copy.
# Usage:  powershell -ExecutionPolicy Bypass -File update_toc.ps1 [-Doc ..\Eden_Design_Diagrams.docx] [-Pdf out.pdf]
param([string]$Doc = (Join-Path $PSScriptRoot "..\Eden_Design_Diagrams.docx"), [string]$Pdf = "")
$Doc = (Resolve-Path $Doc).Path
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  $d = $word.Documents.Open($Doc, $false, $false)
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  $d.Fields.Update() | Out-Null
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.UpdatePageNumbers() }
  "pages: " + $d.ComputeStatistics(2)
  $d.Save()
  if ($Pdf) { $d.ExportAsFixedFormat($Pdf, 17) }
  $d.Close($false)
} finally { $word.Quit() }
