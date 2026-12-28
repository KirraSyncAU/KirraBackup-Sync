; KirraBackup Setup (Inno Setup 6) — upgrade keeps %ProgramData%\KirraBackup config/state.
#define MyAppName "KirraBackup"
#define MyAppVersion "0.1.2"
[Setup]
AppId={{7B3E1C2A-4D5F-4A9B-9E21-KIRRABACKUP01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\KirraBackup
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=KirraBackup-Setup-0.1.2
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin
CloseApplications=yes
RestartApplications=no
[Files]
Source: "..\dist\KirraBackup.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\KirraBackupTray.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\install-service.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\rclone.exe"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
[Icons]
Name: "{autoprograms}\KirraBackup Dashboard"; Filename: "{app}\KirraBackup.exe"; Parameters: "--open"
Name: "{autoprograms}\KirraBackup Tray"; Filename: "powershell.exe"; Parameters: "-WindowStyle Hidden -ExecutionPolicy Bypass -File ""{app}\KirraBackupTray.ps1"""
[Run]
Filename: "powershell.exe"; Parameters: "-ExecutionPolicy Bypass -File ""{app}\install-service.ps1"" -Exe ""{app}\KirraBackup.exe"""; Flags: runhidden waituntilterminated; Description: "Install KirraBackup service"
Filename: "{app}\KirraBackup.exe"; Parameters: "--open"; Flags: nowait postinstall skipifsilent; Description: "Open KirraBackup dashboard"
[UninstallRun]
Filename: "powershell.exe"; Parameters: "-WindowStyle Hidden -ExecutionPolicy Bypass -File ""{app}\install-service.ps1"" -Remove"; Flags: runhidden waituntilterminated; RunOnceId: "RemoveSvc"
; Config/state in %ProgramData%\KirraBackup is kept unless the user deletes it.
[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var ResultCode: Integer;
begin
  { Upgrade: stop old console/service copy so files are not locked and
    no old version keeps running. Config in ProgramData is untouched. }
  Exec('powershell.exe', '-WindowStyle Hidden -ExecutionPolicy Bypass -Command "Stop-ScheduledTask -TaskName KirraBackup -ErrorAction SilentlyContinue; Stop-Service KirraBackup -Force -ErrorAction SilentlyContinue; Get-Process KirraBackup -ErrorAction SilentlyContinue | Stop-Process -Force"', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Result := '';
end;
