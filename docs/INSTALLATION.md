<p align="center"><img src="../assets/icon.svg" width="96" alt="KirraBackup &amp; Sync icon"></p>

# KirraBackup & Sync — Installation

Version 0.3.8. Concept, idea and project management —
**Rasel Mahmud** (founder). Developers: **Ashi and Arizrah**.
Copyright contact: **KirraSyncAU@gmail.com**. MIT licence.

Same Kirra pattern everywhere: **Native / Docker / Proxmox LXC /
Windows EXE+MSI (agent + server)**, then the first-run wizard, then
connect agents with the standard token panel. In KirraNAS it is an
App Store **Default-section app — installing is the user's choice,
it is not installed by default.**

All screenshots are the real 0.3.8 app running with demo data
(`python3 app.py --demo`) — no credentials or private data.

![Overview — demo data: backup jobs, sync pairs, connected servers and shares, Essential Eight backup checklist](screenshots/01-overview.svg)

## 1. Native (Debian/Ubuntu)

One command — installs Python + rclone, downloads KirraBackup & Sync
to `/opt/kirrabackup`, creates the systemd service and starts it:

```bash
curl -fsSL https://raw.githubusercontent.com/KirraSyncAU/KirraBackup-Sync/main/install.sh | sudo bash
```

1. Open `http://<host>:8766/` on your LAN.
2. Complete the [first-run wizard](#first-run-wizard).
3. Add a backup job (Backup → Add job), Dry-run first, then Run now.

![Backup jobs — demo jobs with schedule, progress, Run now, Dry-run, Edit, Pause](screenshots/02-backup-jobs.svg)

Options: `--with-docker` / `--no-docker`, `--branch NAME`,
`--dry-run` (print actions, change nothing), `--uninstall`
(add `--purge` to also delete `/opt/kirrabackup`).

**Update:** re-run the installer — it updates in place and preserves
`config.json` and state.
**Uninstall:** `install.sh --uninstall` keeps data/config in
`/opt/kirrabackup`; `--uninstall --purge` deletes it too.

Manual / try it first (Python 3.9+; rclone for network/remote
destinations — local-path jobs fall back to a built-in copy engine
with the same no-delete semantics):

```bash
git clone https://github.com/KirraSyncAU/KirraBackup-Sync.git
cd KirraBackup-Sync
python3 app.py --demo     # demo data, nothing written
cp config.example.json config.json
python3 app.py            # http://<host>:8766/
```

## 2. Docker

```bash
git clone https://github.com/KirraSyncAU/KirraBackup-Sync.git
cd KirraBackup-Sync
docker compose up -d --build
```

1. Edit `docker-compose.yml` first: uncomment/add your source
   (read-only) and destination mounts, e.g.
   `- /mnt/photos:/data/photos:ro` and `- /mnt/backup:/data/backup`.
2. Open `http://<host>:8766/` and complete the first-run wizard.

The image includes the full 0.3.8 module set — `app.py` plus
`engine.py`, `dashboard.py`, `help_images.py`,
`kirrabackup_service.py`, `agent_tokens.py`, `migration.py`,
`manifest.json`, `VERSION` and `assets/` (an `app.py`-only copy
would fail with `ModuleNotFoundError: No module named 'engine'`).
Config, state and agent tokens persist in the `kirrabackup-data`
volume (`/app/data` in the container) across rebuilds; no
`config.json` needs to be created first — the first-run wizard
creates it.

**Update:** `git pull && docker compose up -d --build`.
**Uninstall:** `docker compose down` (add `-v` only if you also
want the data volume gone; mounted backup data is untouched either
way).

## 3. Proxmox LXC

On the Proxmox host, from a clone of this repo (CT 121 by default,
first Debian 12 template found, `local-lvm`, DHCP, unprivileged,
start on boot):

```bash
bash lxc/create-proxmox-lxc.sh            # [CTID] [TEMPLATE] [STORAGE]
```

Or inside an existing Debian/Ubuntu container, from the repo folder:

```bash
bash lxc/install-in-lxc.sh
```

Then open `http://<container-ip>:8766/` and complete the first-run
wizard. The `lxc/` scripts push/copy the full 0.3.8 module set
(see Docker above), not `app.py` alone.

**Update:** re-run `bash lxc/install-in-lxc.sh` inside the container
from a fresh clone (existing `config.json`/`state.json`/
`agent-tokens.json` in `/opt/kirrabackup` are kept), or copy the
new app files over `/opt/kirrabackup` keeping those three files,
then `systemctl restart kirrabackup`.
**Uninstall:** `systemctl disable --now kirrabackup`, remove
`/etc/systemd/system/kirrabackup.service`; delete
`/opt/kirrabackup` only if you also want config/state gone.

## 4. Windows — EXE + MSI (server + agent)

The Windows app/service and agent live in [`../windows/`](../windows/):
silent background service (SYSTEM task at startup, no console
window, restart on failure), dashboard on this PC only at
`http://127.0.0.1:8766/`, tray icon opens it, config/state in
`%ProgramData%\KirraBackup\` (kept on upgrade/uninstall).
**No EXE/MSI binaries are committed in this repo or in a release**
— you build them on your own Windows desktop:

1. Open `windows\windows-installer\` and double-click
   **Build-All.cmd** (normal window, not admin). Winget
   auto-installs Python 3.12, Inno Setup 6, .NET SDK 8 and
   WiX 5.0.2 (pinned) if missing.
2. It builds `KirraBackup-Setup-0.1.2.exe` **and**
   `KirraBackup-0.1.2.msi` in `dist\` with `SHA256SUMS.txt`.
   Optional: drop `rclone.exe` beside the kit to bundle it.
3. Install as admin (EXE or MSI — same app): the old version is
   stopped/removed, the silent background service installs and
   starts, and the dashboard opens in your browser. Closing the
   browser never stops backups. Unsigned installers: SmartScreen →
   More info → Run anyway, only for builds you trust.
4. Add a job, Dry-run first, then Run now. To report to KirraNAS,
   connect it as an agent with the [token panel](#connect-an-agent--standard-token-panel).

**Update:** build/install the newer EXE/MSI over the top — config
and state in `%ProgramData%\KirraBackup\` are kept.
**Uninstall:** Windows Settings → Apps → KirraBackup (config/state
kept; delete `%ProgramData%\KirraBackup\` yourself only if you
want them gone).

For a PC **without** KirraBackup & Sync installed, the dashboard's
Cloud & Shares → Windows agent page generates the rclone `.ps1`
agent script instead — run once as Administrator, Documents backs
up versioned to the NAS share, and a daily Scheduled Task is
created (optional K: drive mount):

![Windows agent (.ps1) — for a PC without KirraBackup & Sync installed](screenshots/11-windows-agent.svg)

## 5. KirraNAS App Store (user's choice)

KirraBackup & Sync 0.3.8 is embedded in KirraNAS OS as a
**Default-section app: installing is the user's choice, it is not
installed by default.**

1. In KirraNAS, open the App Store → Default section →
   KirraBackup & Sync → Install (native or Docker).
2. Open it from the dashboard — HTTPS through the KirraNAS
   Gatekeeper front door (port 8478); Continue with KirraNAS
   Gatekeeper SSO or the app's own login.
3. Data lives under `/srv/kirra-apps/kirrabackup`; existing
   jobs/settings migrate losslessly (old configs are kept once as
   `config.json.pre-migration.bak`). See
   [../manifest.json](../manifest.json).

![My KirraNAS servers — multiple servers, each with its own secret key, test before connect](screenshots/05-kirranas-servers.svg)

**Update:** App Store update. **Uninstall:** from the App Store,
with keep-data or remove-data choice.

## First-run wizard

Every install route ends at the same first-run wizard — create this
app's own admin login (recommended; username case-insensitive,
password case-sensitive), or continue without one on a trusted LAN.
Inside KirraNAS, Continue with KirraNAS Gatekeeper SSO is offered
as well; existing jobs and settings are kept exactly as they are.
Optional TOTP "Confirm it's you" for privileged actions is under
Settings → Security afterwards.

![First-run wizard — create the app's own admin login, or continue without one on a trusted LAN](screenshots/09-first-run-wizard.svg)

![Settings → Security — TOTP 2FA, Confirm it's you for privileged actions](screenshots/12-settings-security.svg)

## Connect an agent — standard token panel

Windows Backup PCs and other agents connect with a scoped agent
token — never an admin password. In the app: **Integrations →
⭐ Main settings**. The panel is always visible, KirraWatch
structure:

![Integrations → Main settings — standard agent token panel: Agent URL, use-existing-token warning, Show existing + Copy + Hide, Generate NEW](screenshots/06-integrations-token.svg)

1. Note the **Agent URL** shown in the panel.
2. **Installing another agent? Use the existing token — do not
   generate a new one.** Reveal it with **Show existing**
   (admin/TOTP confirm where required), **Copy**, then **Hide** —
   it stays hidden until revealed and auto-hides after 60 seconds.
3. Paste the Agent URL + token into the agent's setup.
4. **Generate NEW token** replaces the existing token — every
   agent using the old token must be updated, so use it only when
   a token may have leaked.

Each Kirra app mints its own token; KirraNAS mints tokens only for
agents connecting to KirraNAS (Settings → Integration there).

## More screenshots

![Sync pairs — PC folders to a destination](screenshots/03-sync-pairs.svg)

![Cloud & Shares — rclone cloud remotes, connect a share, backup servers](screenshots/04-cloud-shares.svg)

![Connect a backup server — Duplicati / UrBackup, test before connect](screenshots/10-backup-servers.svg)

![Agent Actions — plain-English visual log of every job and agent task](screenshots/07-agent-actions.svg)

![Help → About — version, repository, credit, licence, contact](screenshots/08-help-about.svg)

## Security

Standalone, the app binds plain HTTP on the LAN behind its login
(and, in KirraNAS, behind the Gatekeeper HTTPS front door). Never
port-forward the plain HTTP port. Keep your real `config.json`,
`state.json` and `agent-tokens.json` private — they are
git-ignored; see `../config.example.json`.
