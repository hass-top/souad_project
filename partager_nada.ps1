param([switch]$NoBrowser)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

# 1) Demarrer le site s'il ne tourne pas deja
$listening = Get-NetTCPConnection -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    & (Join-Path $root "start_nada.ps1") -NoBrowser
}

# 2) Verifier cloudflared
$dir = Join-Path $env:LOCALAPPDATA "nada_tools"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$exe = Join-Path $dir "cloudflared.exe"
if (-not (Test-Path $exe)) {
    Write-Host "[NADA] Telechargement de cloudflared..." -ForegroundColor Cyan
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile $exe -UseBasicParsing
}

# 3) (Re)demarrer le tunnel public
Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500
$log = Join-Path $dir "tunnel.log"
Remove-Item $log -Force -ErrorAction SilentlyContinue
Start-Process -FilePath $exe `
    -ArgumentList @("tunnel", "--url", "http://127.0.0.1:5000", "--no-autoupdate", "--logfile", $log, "--loglevel", "info") `
    -WindowStyle Hidden | Out-Null

# 4) Attendre le lien public
$url = $null
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $log) {
        $m = Select-String -Path $log -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -AllMatches | Select-Object -First 1
        if ($m) { $url = $m.Matches[0].Value; break }
    }
}

if (-not $url) {
    Write-Host "[NADA] Impossible d'obtenir le lien public. Verifiez la connexion Internet." -ForegroundColor Red
    if (Test-Path $log) { Get-Content $log -Tail 15 }
    exit 1
}

Set-Content -Path (Join-Path $dir "public_url.txt") -Value $url -Encoding ASCII
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  LIEN PUBLIC (a partager) :" -ForegroundColor Green
Write-Host "  $url" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  Ce lien fonctionne tant que ce PC et le tunnel restent allumes."
Write-Host "  Pour arreter le partage : .\arreter_partage.ps1"
Write-Host ""
if (-not $NoBrowser) { Start-Process $url }
