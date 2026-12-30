# KirraBackup & Sync tray icon - native Windows, no extra deps.
# Menu: Open dashboard / Status / About / Copy system info / Exit tray.
# Help->About standard (Rasel, 30 Dec 2026): tray About mirrors the
# dashboard Help -> About panel. ASCII-only script (Windows PowerShell
# 5.1 misreads UTF-8 without BOM), icon beside this script, periodic
# re-assert. Exiting the tray does not stop the background service.
# NOTE: tray source was not in this repo before 30 Dec 2026; the Windows
# installer/kit must ship + auto-start this script (same pattern as
# KirraWatch tray) - wiring is in the installer, not here.
param(
  [string]$InstallDir = "",
  [string]$DataDir = "$env:ProgramData\KirraBackup",
  [string]$Portal = "http://127.0.0.1:8766/"
)
if (-not $InstallDir) { $InstallDir = Split-Path $PSCommandPath -Parent }
New-Item -ItemType Directory -Force $DataDir | Out-Null
$logFile = Join-Path $DataDir "kirrabackup-tray.log"
trap { "$(Get-Date -Format o) $_" | Add-Content $logFile; continue }
$script:mutex = New-Object System.Threading.Mutex($false, "KirraBackupTray")
if (-not $script:mutex.WaitOne(0)) {
  "$(Get-Date -Format o) tray already running, second launch exits user=$env:USERNAME" | Add-Content $logFile
  exit 0
}
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$Version = "0.3.8"
$iconPath = Join-Path $InstallDir "kirrabackup.ico"
function Get-KirraIcon {
  try {
    if (Test-Path $iconPath) { return New-Object System.Drawing.Icon($iconPath) }
  } catch {
    "$(Get-Date -Format o) icon load failed $iconPath : $_" | Add-Content $logFile
  }
  return [System.Drawing.SystemIcons]::Shield
}
$notify = New-Object System.Windows.Forms.NotifyIcon
$notify.Icon = Get-KirraIcon
$notify.Text = "KirraBackup & Sync"
$notify.Visible = $true
function Show-Msg($title, $text) {
  $notify.BalloonTipTitle = $title; $notify.BalloonTipText = $text
  $notify.ShowBalloonTip(6000)
}
function Health {
  try { $r = Invoke-WebRequest -Uri $Portal -UseBasicParsing -TimeoutSec 5
        return "KirraBackup dashboard is answering ($Portal, HTTP $($r.StatusCode))." }
  catch { return "KirraBackup dashboard is not answering yet: $($_.Exception.Message). Check the background service, then Logs." }
}
function Show-About {
  $text = "KirraBackup & Sync $Version`nBuild: $Version`n`nConcept, idea and project management - Rasel Mahmud (founder).`nDevelopers: Ashi and Arizrah.`nMIT (c) Rasel Mahmud. Copyright contact: KirraSyncAU@gmail.com`n`nGitHub: https://github.com/KirraSyncAU/KirraBackup-Sync`nKirraSyncAU: https://github.com/KirraSyncAU`nReleases / updates: https://github.com/KirraSyncAU/KirraBackup-Sync/releases`nChangelog: https://github.com/KirraSyncAU/KirraBackup-Sync/blob/main/CHANGELOG.md`nReport an issue: https://github.com/KirraSyncAU/KirraBackup-Sync/issues"
  [System.Windows.Forms.MessageBox]::Show($text, "About KirraBackup & Sync") | Out-Null
}
function Copy-SysInfo {
  $info = "KirraBackup & Sync $Version`nBuild: $Version`nComputer: $env:COMPUTERNAME`nWindows: $([System.Environment]::OSVersion.VersionString)`n(no passwords, tokens or secrets included)"
  [System.Windows.Forms.Clipboard]::SetText($info)
  Show-Msg "KirraBackup & Sync" "System info copied (no passwords, tokens or secrets)."
}
$menu = New-Object System.Windows.Forms.ContextMenuStrip
$add = { param($label, $action) $i = $menu.Items.Add($label); $i.Add_Click($action); return $i }
& $add "Open KirraBackup dashboard" { Start-Process $Portal } | Out-Null
& $add "Status" { Show-Msg "KirraBackup status" (Health) } | Out-Null
& $add "About KirraBackup & Sync" { Show-About } | Out-Null
& $add "Copy system info" { Copy-SysInfo } | Out-Null
& $add "Exit tray (service keeps running)" {
  $notify.Visible = $false; $notify.Dispose()
  try { $script:mutex.ReleaseMutex() } catch {}
  [System.Windows.Forms.Application]::Exit()
} | Out-Null
$notify.ContextMenuStrip = $menu
$notify.Add_DoubleClick({ Start-Process $Portal })
"$(Get-Date -Format o) tray started pid=$PID user=$env:USERNAME script=$PSCommandPath icon=$iconPath" | Add-Content $logFile
Show-Msg "KirraBackup & Sync" "Tray icon running. If hidden, click the ^ arrow near the clock and drag KirraBackup out."
$timer = New-Object System.Windows.Forms.Timer; $timer.Interval = 15000
$timer.Add_Tick({
  try { $notify.Icon = Get-KirraIcon; $notify.Visible = $true } catch {}
})
$timer.Start()
[System.Windows.Forms.Application]::Run()
