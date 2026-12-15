param(
    [switch]$Lan,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$Port = 5000
$PgRoot = Join-Path $env:LOCALAPPDATA "nada_pg"
$PgBin = Join-Path $PgRoot "pgserver\pgserver\pginstall\bin"
$PgData = Join-Path $PgRoot "data"
$PgLog = Join-Path $PgRoot "server.log"
$PidFile = Join-Path $ProjectRoot ".nada.pid"
$OutLog = Join-Path $ProjectRoot "nada-server.log"
$ErrLog = Join-Path $ProjectRoot "nada-server.err.log"
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Waitress = Join-Path $ProjectRoot ".venv\Scripts\waitress-serve.exe"
$BindHost = if ($Lan) { "0.0.0.0" } else { "127.0.0.1" }
$OpenUrl = "http://127.0.0.1:$Port/fr/"

function Test-Port([int]$p) {
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $client.Connect("127.0.0.1", $p)
        $client.Close()
        return $true
    } catch {
        return $false
    }
}

if (-not (Test-Path $Python)) {
    throw "Environnement Python introuvable. Lancez d'abord : py -m venv .venv puis pip install -r requirements.txt"
}
if (-not (Test-Path (Join-Path $PgBin "pg_ctl.exe"))) {
    throw "PostgreSQL local introuvable dans $PgBin"
}

# ---------------------------------------------------------------- PostgreSQL
& (Join-Path $PgBin "pg_isready.exe") -h 127.0.0.1 -p 5432 *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[NADA] Demarrage de PostgreSQL..." -ForegroundColor Cyan
    $argLine = "-D `"$PgData`" -l `"$PgLog`" -o `"-p 5432 -h 127.0.0.1`" -s start"
    Start-Process -FilePath (Join-Path $PgBin "pg_ctl.exe") -ArgumentList $argLine -WindowStyle Hidden | Out-Null
    $ready = $false
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        & (Join-Path $PgBin "pg_isready.exe") -h 127.0.0.1 -p 5432 *> $null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    }
    if (-not $ready) { throw "PostgreSQL n'a pas demarre. Consultez $PgLog" }
}
Write-Host "[NADA] PostgreSQL : en ligne (port 5432)" -ForegroundColor Green

# ---------------------------------------------------------------- Application
if (Test-Port $Port) {
    Write-Host "[NADA] Le site ecoute deja sur le port $Port." -ForegroundColor Yellow
} else {
    Write-Host "[NADA] Demarrage du site web..." -ForegroundColor Cyan
    $appArgs = @("--listen=$BindHost`:$Port", "--threads=8", "app:app")
    $proc = Start-Process -FilePath $Waitress -ArgumentList $appArgs `
        -WorkingDirectory $ProjectRoot `
        -RedirectStandardOutput $OutLog -RedirectStandardError $ErrLog `
        -WindowStyle Hidden -PassThru
    $proc.Id | Set-Content -Path $PidFile -Encoding ascii

    $up = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 500
        try {
            $r = Invoke-WebRequest -Uri $OpenUrl -UseBasicParsing -TimeoutSec 2
            if ($r.StatusCode -eq 200) { $up = $true; break }
        } catch { }
    }
    if (-not $up) { throw "Le site n'a pas repondu. Consultez $ErrLog" }
}
Write-Host "[NADA] Site pret : $OpenUrl" -ForegroundColor Green
Write-Host "[NADA] Administration : http://127.0.0.1:$Port/fr/login" -ForegroundColor Green

if ($Lan) {
    $ips = Get-NetIPAddress -AddressFamily IPv4 |
        Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" } |
        Select-Object -ExpandProperty IPAddress
    foreach ($ip in $ips) {
        Write-Host "[NADA] Reseau local : http://${ip}:$Port/fr/" -ForegroundColor Green
    }
    Write-Host "[NADA] Autorisez Python/Waitress dans le pare-feu Windows si demande." -ForegroundColor Yellow
}

if (-not $NoBrowser) { Start-Process $OpenUrl }
