# KirraBackup for Windows (sample)

**Safe scheduled backup for this PC — rclone engine, Windows service,
dashboard with progress, plain-English Agent Actions. Works standalone
with no VM, LXC or KirraNAS running; optionally connects to KirraNAS
as its backup agent. LAN-only, no subscription.**

![KirraBackup dashboard (sample data)](docs/screenshots/01-dashboard.png)

▶ Demo (real dashboard layout, sample data): `demo/index.html`

## The idea — how it works on Windows
Your existing rclone does the heavy lifting; KirraBackup wraps it in a
service, schedule and dashboard so you never hand-write commands:

1. **Windows background service** (SYSTEM task at startup, silent, no console window, restart on failure)
   runs the scheduler even when nobody is logged in — scheduled jobs
   just happen.
2. **Dashboard** is served by that service on this PC only:
   `http://127.0.0.1:8766/` — job cards, progress bars, next/last run,
   Run now, Dry-run, Pause, Agent Actions log. Tray icon opens it.
3. **Engine:** rclone when available (NAS/SMB, SFTP, S3, cloud remotes
   you already configured with `rclone config`); built-in safe copy
   engine for local folders if rclone is absent.
4. **No VM/LXC/KirraNAS needed** in standalone mode. In **KirraNAS
   agent mode** the same app also reports jobs/progress to your
   KirraNAS portal (sample heartbeat) — one app, two modes, not two
   different front-ends for the same job. KirraNAS Agent (sync) and
   KirraBackup (scheduled backup/restore jobs) stay separate apps
   because the functions differ: sync keeps folders matched; backup
   keeps dated, never-delete copies you can restore from.

## Features at a glance
- Jobs: any folder or rclone remote → folder/NAS/cloud destination
- Modes: Incremental (default, **never deletes**), Full dated snapshot,
  Mirror (deletes extras — only with explicit confirmation)
- Schedules: hourly / daily / weekly / every N minutes / manual,
  Run now + Dry-run preview + Pause per job
- Progress bar + current file on every run; result in Agent Actions
- Themes: Purple (default), White, Kirra, Midnight, Ocean, saved
- Config/state: `%ProgramData%\KirraBackup\` — kept on upgrade/uninstall
- **Setup EXE + MSI only** for end users (below) — no kit/portable/script download

## Honest maturity (sample)
Local incremental/full/mirror engine and rclone command building are
real and tested; rclone progress parsing is basic. KirraNAS heartbeat
is a sample POST — portal-side receiving/reporting is planned. Restore
wizard, VSS locked files, DPAPI credential store and dashboard login
(localhost-only for now) are planned. Unsigned installers: SmartScreen
→ More info → Run anyway, only for builds you trust.

## Download (end users) — Setup EXE / MSI only

Install from `KirraBackup-Setup-0.3.8.exe` (recommended) or
`KirraBackup-0.3.8.msi` — Integrations → Agent download in the
app (version, size, SHA-256 shown) or the GitHub release. Verify
the SHA-256 before running it. No kit, portable or script
download is offered to end users; the build scripts in
`windows-installer/` are developer-only.

Install (admin) → old version stopped/removed, silent background service installs and starts → dashboard opens in browser. Closing the browser never stops backups.
Add a job, Dry-run first, then Run now.

## Run from source
```
python app\kirrabackup_service.py --open     (dashboard + scheduler)
python app\kirrabackup_service.py --service  (service mode)
python app\kirrabackup_service.py --once --dry-run
python tests\test_engine.py
```

Docs: `docs/END-USER-GUIDE.md`, `docs/TECH-SOP.md`.
Concept, idea and project management — Rasel Mahmud. MIT © Rasel Mahmud.
By Kirra Sync AU.

**Browse picker:** 📁 Browse picker everywhere: source/destination folder or file picker in dashboard (drives, network shares, up/new-folder), rclone remotes still typed.
