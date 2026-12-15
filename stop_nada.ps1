$ErrorActionPreference = "Continue"
$ProjectRoot = $PSScriptRoot
$PgRoot = Join-Path $env:LOCALAPPDATA "nada_pg"
$PgBin = Join-Path $PgRoot "pgserver\pgserver\pginstall\bin"
$PgData = Join-Path $PgRoot "data"
$PidFile = Join-Path $ProjectRoot ".nada.pid"

if (Test-Path $PidFile) {
    $appPid = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    if ($appPid -and (Get-Process -Id $appPid -ErrorAction SilentlyContinue)) {
        taskkill /PID $appPid /T /F | Out-Null
        Write-Host "[NADA] Site web arrete." -ForegroundColor Green
    }
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
} else {
    Write-Host "[NADA] Aucun PID enregistre (le site n'a peut-etre pas ete lance par start_nada.ps1)." -ForegroundColor Yellow
}

if (Test-Path (Join-Path $PgBin "pg_ctl.exe")) {
    & (Join-Path $PgBin "pg_ctl.exe") -D $PgData stop -m fast *> $null
    Write-Host "[NADA] PostgreSQL arrete (les donnees sont conservees)." -ForegroundColor Green
}
