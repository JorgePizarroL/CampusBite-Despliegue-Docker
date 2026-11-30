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

docker compose up -d --build

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
