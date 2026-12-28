# KirraBackup for Windows — End-User Guide (sample)

![Dashboard (sample data)](screenshots/01-dashboard.png)

## What it does
Backs up folders on this PC to a NAS, another drive, or a cloud
remote (via rclone), on a schedule, and shows progress in plain
English. It runs by itself as a Windows service — no VM, no LXC,
no KirraNAS needed.

## First run
1. Install `KirraBackup-Setup-0.1.1.exe` (or the MSI) as admin.
   The service installs, starts, and the dashboard opens at
   `http://127.0.0.1:8766/` (this PC only).
2. **Add job:** name, source folder, destination (NAS share like
   `\\NAS\backup\pc`, a drive, or an rclone remote like
   `remote:bucket/pc`).
3. Keep **Incremental** (recommended — never deletes anything at the
   destination), pick a schedule (e.g. Daily 02:00).
4. Click **Dry-run** first — it shows what would copy, copies nothing.
5. **Run now**, watch the progress bar. Result lands in Agent Actions.

## Standalone or KirraNAS agent?
- **Standalone (default):** this PC backs itself up. Nothing else runs.
- **KirraNAS agent:** enter your KirraNAS address and connect — same
  jobs, plus status reports to the KirraNAS portal (sample heartbeat).

## Safety
- Incremental never deletes. Mirror deletes extras and asks first.
- Dashboard is localhost-only; never port-forward it.
- Uninstall removes the service; your config/jobs in
  `%ProgramData%\KirraBackup\` are kept unless you delete that folder.

Concept, idea and project management — Rasel Mahmud. MIT © Rasel Mahmud.

**Browse picker:** 📁 Browse picker everywhere: source/destination folder or file picker in dashboard (drives, network shares, up/new-folder), rclone remotes still typed.
