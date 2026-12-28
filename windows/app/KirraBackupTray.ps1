# KirraBackup tray icon — dashboard lives in the service; tray just opens it.
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$port = 8766
$notify = New-Object System.Windows.Forms.NotifyIcon
$notify.Icon = [System.Drawing.SystemIcons]::Shield
$notify.Text = "KirraBackup"
$notify.Visible = $true
$menu = New-Object System.Windows.Forms.ContextMenuStrip
$open = $menu.Items.Add("Open dashboard")
$open.Add_Click({ Start-Process "http://127.0.0.1:$port/" })
$svc = $menu.Items.Add("Service status")
$svc.Add_Click({
  $s = Get-Service KirraBackup -ErrorAction SilentlyContinue
  [System.Windows.Forms.MessageBox]::Show(
    $(if ($s) { "KirraBackup service: $($s.Status)" } else { "Service not installed — run install-service.ps1 as admin, or start the app." }),
    "KirraBackup") })
$exit = $menu.Items.Add("Exit tray (service keeps running)")
$exit.Add_Click({ $notify.Visible = $false; [System.Windows.Forms.Application]::Exit() })
$notify.ContextMenuStrip = $menu
$notify.Add_DoubleClick({ Start-Process "http://127.0.0.1:$port/" })
[System.Windows.Forms.Application]::Run()
