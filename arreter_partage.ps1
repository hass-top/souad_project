$ErrorActionPreference = "SilentlyContinue"
$procs = Get-Process cloudflared
if ($procs) {
    $procs | Stop-Process -Force
    Write-Host "[NADA] Partage public arrete (le site local reste actif)." -ForegroundColor Yellow
} else {
    Write-Host "[NADA] Aucun partage public actif." -ForegroundColor Gray
}
$urlFile = Join-Path $env:LOCALAPPDATA "nada_tools\public_url.txt"
if (Test-Path $urlFile) { Remove-Item $urlFile -Force }
