# StatePort 0.1.0-alpha.41 — one-line WSL-free native Windows installer
# Usage: irm https://lennertvhoy.github.io/StatePort-Site/download/install-windows.ps1 | iex
$ErrorActionPreference = "Stop"

$Version = "0.1.0-alpha.41"
$Tag = "v$Version"
$BaseUrl = "https://github.com/lennertvhoy/StatePort-Site/releases/download/$Tag"
$Archive = "StatePort-$Version-Windows.zip"
$DistDir = if ($env:STATEPORT_DIST_DIR) { $env:STATEPORT_DIST_DIR } else { Join-Path $env:LOCALAPPDATA "StatePort-dist\$Version" }
$Tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("stateport-" + [System.Guid]::NewGuid().ToString("N"))

try {
    New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
    Write-Host "Downloading StatePort $Version for Windows (WSL-free native Python host mode)..." -ForegroundColor Cyan
    Invoke-WebRequest -Uri "$BaseUrl/$Archive" -OutFile (Join-Path $Tmp $Archive) -UseBasicParsing
    Invoke-WebRequest -Uri "$BaseUrl/SHA256SUMS" -OutFile (Join-Path $Tmp "SHA256SUMS") -UseBasicParsing

    Write-Host "Verifying SHA-256 checksum (unsigned prerelease; integrity only)..."
    $Expected = (Get-Content (Join-Path $Tmp "SHA256SUMS") | Where-Object { $_ -match "  $([regex]::Escape($Archive))$" } | Select-Object -First 1)
    if (-not $Expected) { throw "Could not find checksum entry for $Archive in SHA256SUMS." }
    $ExpectedHash = ($Expected -split '\s+')[0].ToLowerInvariant()
    $ActualHash = (Get-FileHash -Path (Join-Path $Tmp $Archive) -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($ActualHash -ne $ExpectedHash) {
        throw "SHA-256 mismatch for $Archive (expected $ExpectedHash, got $ActualHash)."
    }
    if (Get-Command cosign -ErrorAction SilentlyContinue) {
        Write-Host "Verifying cosign signature (key stateport-alpha-private-2026-08, offline bundle)..."
        Invoke-WebRequest -Uri "$BaseUrl/stateport-alpha-2026-08-cosign.pub" -OutFile (Join-Path $Tmp "cosign.pub") -UseBasicParsing
        Invoke-WebRequest -Uri "$BaseUrl/SHA256SUMS.sigstore.json" -OutFile (Join-Path $Tmp "SHA256SUMS.sigstore.json") -UseBasicParsing
        & cosign verify-blob --key (Join-Path $Tmp "cosign.pub") --bundle (Join-Path $Tmp "SHA256SUMS.sigstore.json") --insecure-ignore-tlog=true (Join-Path $Tmp "SHA256SUMS")
        if ($LASTEXITCODE -ne 0) { throw "cosign signature verification failed for SHA256SUMS." }
    }

    if (Test-Path $DistDir) { Remove-Item -Recurse -Force $DistDir }
    New-Item -ItemType Directory -Force -Path $DistDir | Out-Null
    Expand-Archive -Path (Join-Path $Tmp $Archive) -DestinationPath $DistDir -Force

    $Launcher = Join-Path $DistDir "StatePort-$Version-Windows\StatePort-Native.ps1"
    if (-not (Test-Path $Launcher)) { throw "Missing launcher at $Launcher" }

    Write-Host "Running native Windows host-mode installer (isolationMode=degraded_windows_host)..." -ForegroundColor Yellow
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $Launcher install
    if ($LASTEXITCODE -ne 0) { throw "StatePort install exited with code $LASTEXITCODE" }
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $Launcher start
    if ($LASTEXITCODE -ne 0) { throw "StatePort start exited with code $LASTEXITCODE" }
} finally {
    if (Test-Path $Tmp) { Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue }
}
