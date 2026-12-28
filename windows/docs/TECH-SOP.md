# KirraBackup for Windows — Tech SOP (sample)

## Architecture
- `app/kirrabackup_service.py` — scheduler thread (20s tick, due-job
  check), localhost dashboard/API `127.0.0.1:8766`, KirraNAS heartbeat.
- `app/engine.py` — job model, schedule maths, rclone command builder
  (`copy` incremental/full, `sync` mirror-only-with-confirm), built-in
  local copy engine (size/mtime or SHA-256 compare, no deletes).
- `app/dashboard.py` — single-page dashboard, 5 themes, progress bars,
  Agent Actions. `demo/index.html` is the same page + sample fetch stub;
  rebuild demo after any dashboard change (demo = real portal rule).
- `app/KirraBackupTray.ps1` — NotifyIcon; service keeps running on exit.
- `app/install-service.ps1` — `sc.exe create KirraBackup start=auto`,
  failure restart ×3, description. Run as admin.

## State
- Config `%ProgramData%\KirraBackup\config.json` (mode, jobs, NAS URL;
  token stored plain in sample — DPAPI planned, restrict folder ACL).
- State `state.json` (per-job status/progress/last/next, Agent Actions
  capped 200). Atomic write via tmp+replace.
- Usernames case-insensitive where applicable; passwords never in config.

## Build / release
- `windows-installer\Build-All.cmd` on Rasel's desktop: winget deps,
  PyInstaller onefile, Inno Setup EXE, WiX **5.0.2 pinned** MSI,
  `SHA256SUMS.txt`. Unsigned — SmartScreen note in README.
- Update SOP: every change updates README, demo, guides, screenshot,
  changelog, tests; honest built/planned; deploy state stated.

## Verify
```
python tests\test_engine.py        # dry-run, no-delete, mirror guard
python app\kirrabackup_service.py --open
Get-Service KirraBackup            # Running, StartType Automatic
```
Check: dry-run copies nothing; incremental second run skips unchanged;
mirror without confirm is refused; dashboard only on 127.0.0.1.

## Planned
Portal-side KirraNAS receiving, restore wizard, VSS, DPAPI, dashboard
login, bandwidth/transfers UI, missed-run catch-up report.

Concept, idea and project management — Rasel Mahmud. MIT © Rasel Mahmud.

**Browse picker:** 📁 Browse picker everywhere: source/destination folder or file picker in dashboard (drives, network shares, up/new-folder), rclone remotes still typed.
