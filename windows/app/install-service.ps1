# Install KirraBackup background service (run as Administrator).
# Silent background: a Scheduled Task running as SYSTEM at startup,
# hidden, no console ever. The dashboard shortcut only opens the
# browser; closing browser/console never stops backups.
# Upgrade-safe: stops/removes old console copy, old sc.exe service
# and old task first. Config in %ProgramData%\KirraBackup is kept.
param([string]$Exe = "$PSScriptRoot\KirraBackup.exe", [switch]$Remove)
$ErrorActionPreference = "Continue"
function Remove-OldKirraBackup {
  Stop-ScheduledTask -TaskName "KirraBackup" -ErrorAction SilentlyContinue
  Unregister-ScheduledTask -TaskName "KirraBackup" -Confirm:$false -ErrorAction SilentlyContinue
  if (Get-Service KirraBackup -ErrorAction SilentlyContinue) {
    Stop-Service KirraBackup -Force -ErrorAction SilentlyContinue
    sc.exe delete KirraBackup | Out-Null
  }
  Get-Process KirraBackup -ErrorAction SilentlyContinue |
    Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep 1
}
Remove-OldKirraBackup
if ($Remove) {
  Remove-ItemProperty "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run" -Name KirraBackupTray -ErrorAction SilentlyContinue
  Write-Host "KirraBackup background service removed. Config kept in $env:ProgramData\KirraBackup\"
  exit 0
}
$action = New-ScheduledTaskAction -Execute $Exe -Argument "--service" -WorkingDirectory (Split-Path $Exe -Parent)
$trigger = New-ScheduledTaskTrigger -AtStartup
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName "KirraBackup" -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force -Description "KirraBackup scheduled backup service + local dashboard (127.0.0.1:8766)" | Out-Null
Start-ScheduledTask -TaskName "KirraBackup"
$tray = Join-Path (Split-Path $Exe -Parent) "KirraBackupTray.ps1"
if (Test-Path $tray) {
  Set-ItemProperty "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run" -Name KirraBackupTray -Value "powershell.exe -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$tray`""
}
$ok = $false
foreach ($i in 1..20) {
  try { $r = Invoke-WebRequest "http://127.0.0.1:8766/api/state" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { $ok = $true; break } }
  catch { Start-Sleep 1 }
}
if ($ok) { Write-Host "KirraBackup running silently in background. Dashboard: http://127.0.0.1:8766/" }
else { Write-Warning "KirraBackup task registered but dashboard did not answer yet - check Task Scheduler > KirraBackup." }
Write-Host "Config/state: $env:ProgramData\KirraBackup\ (kept on upgrade/uninstall)"
