<p align="center"><img src="assets/icon.svg" width="120" alt="KirraBackup &amp; Sync icon"></p>

# KirraBackup & Sync

**Version 0.3.8** — backup and sync for PCs, servers and
[KirraNAS OS](https://github.com/KirraSyncAU/KirraNAS): backup jobs and
sync pairs, schedules, versioned copies, a left-panel connected-servers
tree, and an Essential Eight regular-backup checklist. Open source,
no subscription, no limitations.

Concept, idea and project management — **Rasel Mahmud** (founder).
Developers: **Ashi and Arizrah**. Copyright contact:
**KirraSyncAU@gmail.com**. MIT licence — see [LICENSE](LICENSE) and
[COPYRIGHT.md](COPYRIGHT.md).

## One app, three upstream engines (credited, never forked)

- **rclone** — cloud sync/mount, crypt encryption, 70+ remotes
  (SFTP, S3, cloud drives, …). Selectable rclone option flags in the
  GUI; UTF-8-safe shell output (Unicode filenames never crash a run).
- **Duplicati** — encrypted, deduplicated, versioned backup. Connect
  an existing Duplicati server (default port 8200) with its real API
  login and manage it from the same Configure backup window.
- **UrBackup** — PC file + whole-disk image client/server backup.
  Connect an existing UrBackup server (default port 55414) the same
  way.

Upstream components remain under their own licences and trademarks;
credit and ownership stay upstream.

## Features

- **Jobs + sync pairs:** any source → destination (local folders,
  SMB/NFS shares, rclone remotes), edited in place. Incremental
  (never deletes, default), Full (dated snapshot) and Mirror modes;
  hourly/daily/weekly/custom-cron schedules with missed-run catch-up,
  run-now, pause, live progress and shell log.
- **Connected servers tree:** connected remotes, network shares,
  Duplicati/UrBackup servers and KirraNAS servers show in the
  left panel and on Overview — select any one to configure backup in
  the same window. Multiple KirraNAS servers, each with its own
  secret key, test-before-connect and status light.
- **Essential Eight:** regular-backup checklist and evidence
  (regular, versioned/encrypted, offline/immutable copy, tested
  restores) plus 3-2-1 checks.
- **Agent token panel (Kirra standard):** always visible in
  Integrations → ⭐ Main settings, KirraWatch structure — Agent URL,
  "Installing another agent? Use the existing token, do not generate
  a new one", admin/TOTP-confirmed reveal, Show existing + Copy +
  Hide, hidden until revealed, auto-hide after 60 seconds, and
  Generate NEW (replaces the existing token) with its warning.
  Each Kirra app mints its own token; KirraNAS mints tokens only for
  agents connecting to KirraNAS.
- **Help → About:** in-app end-user guide (screenshots included) and
  About under Help — version, repository, credit, licence and
  contact. No separate About tab.
- **Login:** first-run wizard and the app's own login (username
  case-insensitive, password case-sensitive), optional TOTP
  "Confirm it's you" for privileged actions; inside KirraNAS,
  Continue with KirraNAS Gatekeeper SSO or the app's own login.
- Python standard library only — no dependencies.

## KirraNAS

KirraBackup & Sync 0.3.8 is embedded in KirraNAS OS as a
**Default-section app: installing is the user's choice, it is not
installed by default.** Native or Docker, data under
`/srv/kirra-apps/kirrabackup`, HTTPS through the KirraNAS Gatekeeper
front door (port 8478), uninstallable with keep/remove-data choice.
Existing jobs/settings migrate losslessly (old configs are kept once
as `config.json.pre-migration.bak`). Windows Backup PCs connect to
KirraNAS with a scoped agent token from Settings → Integration —
never an admin password. See [manifest.json](manifest.json).

## Run standalone

```bash
python3 app.py            # dashboard on the LAN (default port 8766)
python3 app.py --demo     # try it with demo data
```

Requires Python 3.9+ and [rclone](https://rclone.org) for
network/remote destinations (local-path jobs fall back to a built-in
copy engine with the same no-delete semantics).

> **Security:** the app binds plain HTTP on the LAN behind its login
> (and, in KirraNAS, behind the Gatekeeper HTTPS front door). Never
> port-forward the plain HTTP port. Keep your real `config.json`,
> `state.json` and `agent-tokens.json` private — they are
> git-ignored; see `config.example.json`.

## Windows

The Windows app/service and agent live in `windows-agent/` in this
repository (silent background service, dashboard, EXE/MSI build kit).
No EXE/MSI binaries are committed here.

## Icon

`assets/icon.svg` wraps the exact icon PNG bytes
(sha256 `0b169b6d52fe694ac5b7c36487608ac9c2b35a7e9a31cec10853e6ca45b61474`,
the same bytes served as `/kirrabackup-icon.png` in KirraNAS and
embedded in `dashboard.py`) as base64, because binary files cannot
be snapshot-pushed.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
