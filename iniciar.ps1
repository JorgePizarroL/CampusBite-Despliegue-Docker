$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".env")) {
    $password = [Guid]::NewGuid().ToString("N")

    $config = Get-Content ".env.example" -Raw

    $config = $config -replace '(?m)^POSTGRES_PASSWORD=.*$', "POSTGRES_PASSWORD=$password"

    Set-Content -Path ".env" -Value $config -Encoding ASCII

    Write-Host "Archivo .env generado correctamente."
}
else {
    Write-Host "Utilizando configuracion existente."
}

docker compose up -d --build --wait --wait-timeout 300

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$linea = Get-Content ".env" | Where-Object { $_ -match '^PROXY_PORT=' }

$puerto = 8080

if ($linea) {
    $puerto = ($linea -split '=', 2)[1]
}

Write-Host ""
Write-Host "CampusBite iniciado correctamente." -ForegroundColor Green
Write-Host "Acceso: http://localhost:$puerto" -ForegroundColor Cyan

docker compose ps