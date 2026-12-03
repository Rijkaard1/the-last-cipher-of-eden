# Re-saves the presentation in PowerPoint with its fonts embedded (Orbitron, Chakra Petch,
# JetBrains Mono, Cambria), so it looks the same on a computer that does not have them.
# Usage:  powershell -ExecutionPolicy Bypass -File embed_fonts.ps1 [deck.pptx]
param([string]$Deck = (Join-Path $PSScriptRoot "..\The_Last_Cipher_of_Eden_Design.pptx"))
$Deck = (Resolve-Path $Deck).Path
$tmp = Join-Path $env:TEMP "eden_embed_fonts.pptx"
if (Test-Path $tmp) { Remove-Item $tmp -Force }
$app = New-Object -ComObject PowerPoint.Application
try {
  $p = $app.Presentations.Open($Deck, $false, $false, $false)
  # PowerPoint will not save over the file it has open, so save a copy and replace the original
  $p.SaveAs($tmp, 24, -1)   # 24 = .pptx, -1 = embed TrueType fonts
  $p.Close()
} finally { $app.Quit() }
Copy-Item $tmp $Deck -Force
Remove-Item $tmp -Force
"Fonts embedded: $Deck"
