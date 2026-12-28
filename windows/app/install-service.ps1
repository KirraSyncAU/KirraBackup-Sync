# Install KirraBackup as a Windows service (run as Administrator).
# The service runs the scheduler + local dashboard even when nobody is
# logged in, so scheduled backups happen on their own. No VM/LXC/NAS needed.
# Fallback if service creation is blocked: a Scheduled Task at startup.
param([string]$Exe = "$PSScriptRoot\KirraBackup.exe")
$ErrorActionPreference = "Stop"
if (Get-Service KirraBackup -ErrorAction SilentlyContinue) {
  Stop-Service KirraBackup -Force -ErrorAction SilentlyContinue
  sc.exe delete KirraBackup | Out-Null; Start-Sleep 2
}
sc.exe create KirraBackup binPath= "`"$Exe`" --service" start= auto `
  DisplayName= "KirraBackup" | Out-Null
sc.exe description KirraBackup "KirraBackup scheduled backup service + local dashboard (127.0.0.1:8766)" | Out-Null
sc.exe failure KirraBackup reset= 86400 actions= restart/60000/restart/60000/restart/60000 | Out-Null
Start-Service KirraBackup
Write-Host "KirraBackup service installed and started. Dashboard: http://127.0.0.1:8766/"
Write-Host "Config/state: $env:ProgramData\KirraBackup\ (kept on upgrade/uninstall)"
