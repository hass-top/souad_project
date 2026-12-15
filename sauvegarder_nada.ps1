$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$PgBin = Join-Path $env:LOCALAPPDATA "nada_pg\pgserver\pgserver\pginstall\bin"
$BackupDir = Join-Path $ProjectRoot "sauvegardes"

$config = @{}
Get-Content (Join-Path $ProjectRoot ".env") | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z0-9_]+)\s*=\s*(.*)$') {
        $config[$matches[1]] = $matches[2].Trim()
    }
}

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$stamp = Get-Date -Format "yyyy-MM-dd_HH-mm"
$file = Join-Path $BackupDir "nada_$stamp.dump"

$env:PGPASSWORD = $config["DB_PASSWORD"]
try {
    & (Join-Path $PgBin "pg_dump.exe") `
        -h $config["DB_HOST"] -p $config["DB_PORT"] -U $config["DB_USER"] `
        -d $config["DB_NAME"] -F c -f $file
    if ($LASTEXITCODE -ne 0) { throw "pg_dump a echoue." }
} finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
}

if (Test-Path $file) {
    $size = [math]::Round((Get-Item $file).Length / 1KB, 1)
    Write-Host "[NADA] Sauvegarde creee : $file ($size Ko)" -ForegroundColor Green
} else {
    throw "La sauvegarde n'a pas ete creee."
}
