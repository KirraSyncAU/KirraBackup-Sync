; KirraBackup Setup (Inno Setup 6) — upgrade keeps %ProgramData%\KirraBackup config/state.
#define MyAppName "KirraBackup"
#define MyAppVersion "0.1.0"
[Setup]
AppId={{7B3E1C2A-4D5F-4A9B-9E21-KIRRABACKUP01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\KirraBackup
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=KirraBackup-Setup-0.1.0
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin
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
Filename: "sc.exe"; Parameters: "stop KirraBackup"; Flags: runhidden; RunOnceId: "StopSvc"
Filename: "sc.exe"; Parameters: "delete KirraBackup"; Flags: runhidden; RunOnceId: "DelSvc"
; Config/state in %ProgramData%\KirraBackup is kept unless the user deletes it.
