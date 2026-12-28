# Changelog

## 0.1.2 — 28 Dec 2026
- Silent background service, no console window: exe built windowed
  (`--noconsole`), background task runs as SYSTEM at startup hidden,
  dashboard shortcut only opens the browser (closing it never stops
  backups), tray autostarts hidden at logon.
- Upgrade removes old client: installer stops old console copy /
  sc.exe service / task before installing; config/jobs in
  %ProgramData%\KirraBackup kept. Uninstall removes task + tray.

## 0.1.1 — 28 Dec 2026
- 📁 Browse picker everywhere: source/destination folder or file picker in dashboard (drives, network shares, up/new-folder), rclone remotes still typed.


## Unreleased — 28 Dec 2026
- Build kit fix: resolve Inno Setup `ISCC.exe` by full path
  (Program Files (x86) / Program Files / LocalAppData) — Inno does
  not add itself to PATH, so bare `iscc` failed on Rasel's desktop.
  Same fix as KirraNAS Agent / KirraWatch kits; compile failures now
  throw instead of continuing.

## 0.1.0 — 28 Dec 2026 (sample)
- KirraBackup for Windows: Windows service scheduler + localhost
  dashboard with progress bars and Agent Actions, no VM/LXC/KirraNAS
  needed standalone; optional KirraNAS agent mode (sample heartbeat).
- rclone engine (copy/sync with mirror confirmation) + built-in safe
  local copy fallback; incremental never deletes; dry-run preview.
- Schedules hourly/daily/weekly/interval/manual, Run now, Pause.
- Themes Purple/White/Kirra/Midnight/Ocean; tray icon.
- EXE (Inno) + MSI (WiX 5.0.2) build kit; demo = real dashboard layout
  with sample data; end-user guide + tech SOP + screenshot.
- Tests 3/3: dry-run copies nothing, incremental no-delete + skip
  unchanged, mirror guard + schedule maths.
