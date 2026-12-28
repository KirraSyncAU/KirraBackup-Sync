# Build KirraBackup Setup EXE + MSI. WiX pinned 5.0.2 (no v7 EULA).
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$dist = Join-Path $root "dist"; New-Item -ItemType Directory -Force $dist | Out-Null
function Ensure-Winget($id, $check) {
  if (-not (Get-Command $check -ErrorAction SilentlyContinue)) {
    winget install --id $id -e --accept-source-agreements --accept-package-agreements }
}
Ensure-Winget Python.Python.3.12 python
# Inno Setup does not put ISCC.exe on PATH, so resolve its full path
# (same fix as KirraNAS Agent / KirraWatch kits).
function Find-Iscc {
  $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  foreach ($dir in @("${env:ProgramFiles(x86)}\Inno Setup 6",
                     "$env:ProgramFiles\Inno Setup 6",
                     "$env:LOCALAPPDATA\Programs\Inno Setup 6")) {
    $exe = Join-Path $dir "ISCC.exe"
    if (Test-Path $exe) { return $exe }
  }
  return $null
}
$iscc = Find-Iscc
if (-not $iscc) {
  Write-Host "Installing JRSoftware.InnoSetup ..."
  winget install --id JRSoftware.InnoSetup -e --accept-source-agreements --accept-package-agreements
  $iscc = Find-Iscc
}
if (-not $iscc) { throw "Inno Setup ISCC.exe not found after winget install. Install manually: winget install JRSoftware.InnoSetup" }
Write-Host "Inno Setup: $iscc"
Ensure-Winget Microsoft.DotNet.SDK.8 dotnet
if (-not (Get-Command wix -ErrorAction SilentlyContinue)) {
  dotnet tool install --global wix --version 5.0.2 }
python -m pip install --upgrade pyinstaller
# Bundle app + engine + dashboard into one exe (service + dashboard + tray scripts beside it)
python -m PyInstaller --onefile --noconsole --windowed --name KirraBackup --distpath $dist --workpath "$dist\build" `
  --paths "$root\app" "$root\app\kirrabackup_service.py"
Copy-Item "$root\app\KirraBackupTray.ps1","$root\app\install-service.ps1" $dist -Force
# Optional: bundle rclone if present beside the kit (rclone.exe), else app uses built-in engine
if (Test-Path "$root\rclone.exe") { Copy-Item "$root\rclone.exe" $dist -Force }
& $iscc "$PSScriptRoot\KirraBackup.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup compile failed (exit $LASTEXITCODE)" }
wix build "$PSScriptRoot\KirraBackup.wxs" -o "$dist\KirraBackup-0.1.2.msi"
if ($LASTEXITCODE -ne 0) { throw "WiX MSI build failed (exit $LASTEXITCODE)" }
Get-ChildItem $dist -File | Where-Object Name -match '\.(exe|msi)$' |
  ForEach-Object { "$((Get-FileHash $_.FullName -Algorithm SHA256).Hash)  $($_.Name)" } |
  Set-Content "$dist\SHA256SUMS.txt"
Write-Host "Built in $dist :"; Get-ChildItem $dist
