<p align="center"><img src="assets/icon.svg" width="96" alt="KirraBackup &amp; Sync icon"></p>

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

![KirraBackup & Sync Overview — real 0.3.8 dashboard, demo data: backup jobs, sync pairs, connected servers and shares, Essential Eight backup checklist](docs/screenshots/01-overview.svg)

*All screenshots on this page are the real 0.3.8 app running with
demo data (`python3 app.py --demo`) — no credentials or private data.*


<!-- kirra-e8-security -->
## 🛡 Security first — Essential Eight aligned

![Security first](https://img.shields.io/badge/Security-first-6d28d9) ![Essential Eight aligned](https://img.shields.io/badge/Essential%20Eight-aligned-0f766e) ![Password recovery](https://img.shields.io/badge/Password-recovery%20added-16a34a) ![No backdoor](https://img.shields.io/badge/No-backdoor%20%2F%20no%20default%20password-b91c1c)

**KirraBackup & Sync is built security-first, following the Australian Cyber Security Centre (ACSC) Essential Eight.** Security is not an add-on: it is part of the KirraSyncAU Build SOP applied to every project — secure sign-in, least-privilege access, patching, backups, audit logging, and plain-English guidance for normal users. *(Essential Eight aligned/followed — this is a design and build standard, not a formal ACSC certification.)*

- **Secure sign-in by default** — password show/hide (👁) on every password field, live password-strength meter, confirm-password on setup/reset, and an Essential Eight recommendation card on the login and setup screens.
- **Password recovery added** — one-use recovery codes shown once at setup in an in-app modal (copy / download / print, with a “saved securely” tick before you continue), TOTP two-factor authentication with backup codes, KirraNAS SSO admin reset where connected, and local console/SSH or timed one-use USB/share reset-file recovery for the owner. **No backdoor and no default/master password.**
- **Account protection** — failed-login lockout, sessions cleared on reset, and every recovery attempt audit-logged in the Log Viewer / Agent Actions journal.
- **Essential Eight in practice** — application control and patching guidance, restricted admin privileges, multi-factor authentication, regular backups with restore testing, and hardening defaults are built into setup, Pre-Install/Post-Install and Help guidance across KirraSyncAU apps.

![KirraBackup & Sync secure sign-in — password eye, strength meter, Essential Eight card and password recovery](docs/screenshots/login-essential-eight.svg)

📖 Full guide: [docs/ACCOUNT-RECOVERY.md](docs/ACCOUNT-RECOVERY.md) — recovery codes, 2FA, SSO/console reset, and what to do if you are locked out.
<!-- /kirra-e8-security -->

## Features at a glance

- **Jobs + sync pairs:** any source → destination (local folders,
  SMB/NFS shares, rclone remotes), edited in place. Incremental
  (never deletes, default), Full (dated snapshot) and Mirror modes;
  hourly/daily/weekly/custom-cron schedules with missed-run catch-up,
  run-now, dry-run, pause, live progress and shell log.
- **Connected servers tree:** connected remotes, network shares,
  Duplicati/UrBackup servers and KirraNAS servers show in the
  left panel and on Overview — select any one to configure backup in
  the same window. Multiple KirraNAS servers, each with its own
  secret key, test-before-connect and status light.
- **Essential Eight:** regular-backup checklist and evidence
  (regular, versioned/encrypted, offline/immutable copy, tested
  restores) plus 3-2-1 checks — evidence seen, not a maturity score.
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
  Settings → 👥 Users labels every account by Source — **KirraNAS SSO** (managed in KirraNAS, not editable here), **App-only** (editable here) or **Host-PAM** (none) — with counts and a filter.
- Python standard library only — no dependencies.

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

## Screenshots

![Backup jobs — demo jobs with schedule, progress, Run now, Dry-run, Edit, Pause](docs/screenshots/02-backup-jobs.svg)

![Sync pairs — PC folders to a destination](docs/screenshots/03-sync-pairs.svg)

![Cloud & Shares — rclone cloud remotes, connect a share, backup servers](docs/screenshots/04-cloud-shares.svg)

![Connect a backup server — Duplicati / UrBackup, test before connect](docs/screenshots/10-backup-servers.svg)

![My KirraNAS servers — multiple servers, each with its own secret key](docs/screenshots/05-kirranas-servers.svg)

![Agent Actions — plain-English visual log of every job and agent task](docs/screenshots/07-agent-actions.svg)

![Settings → Security — TOTP 2FA, Confirm it's you for privileged actions](docs/screenshots/12-settings-security.svg)

![Help → About — version, repository, credit, licence, contact](docs/screenshots/08-help-about.svg)

Full step-by-step installation with screenshots:
[docs/INSTALLATION.md](docs/INSTALLATION.md).

## Installation

Same Kirra pattern everywhere: **Native / Docker / Proxmox LXC /
Windows EXE+MSI (agent + server)**, then the first-run wizard, then
connect agents with the standard token panel. In KirraNAS it is an
App Store **Default-section app — installing is the user's choice,
it is not installed by default.**

### 1. Native (Debian/Ubuntu)

One command — installs Python + rclone, downloads KirraBackup & Sync
to `/opt/kirrabackup`, creates the systemd service and starts it:

```bash
curl -fsSL https://raw.githubusercontent.com/KirraSyncAU/KirraBackup-Sync/main/install.sh | sudo bash
```

Then open `http://<host>:8766/` on your LAN and complete the
first-run wizard (below).

Options: `--with-docker` / `--no-docker`, `--branch NAME`,
`--dry-run` (print actions, change nothing), `--uninstall`
(add `--purge` to also delete `/opt/kirrabackup`). Re-running the
installer **updates in place and preserves `config.json` and state**.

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

### 2. Docker

```bash
git clone https://github.com/KirraSyncAU/KirraBackup-Sync.git
cd KirraBackup-Sync
docker compose up -d --build
```

Then open `http://<host>:8766/` and complete the first-run wizard.
The image includes the full 0.3.8 module set (`app.py` plus
`engine.py`, `dashboard.py`, `help_images.py`,
`kirrabackup_service.py`, `agent_tokens.py`, `migration.py`,
`manifest.json`, `VERSION` and `assets/`). Config, state and agent
tokens persist in the `kirrabackup-data` volume across rebuilds.
Add your source (read-only) and destination mounts in
`docker-compose.yml` (examples are commented in the file).
Update: `git pull && docker compose up -d --build`.
Uninstall: `docker compose down` (add `-v` only if you also want
the data volume gone; your mounted backup data is untouched either
way). See [docs/INSTALLATION.md](docs/INSTALLATION.md).

### 3. Proxmox LXC

On the Proxmox host, from a clone of this repo (CT 121 by default,
Debian 12 template, DHCP):

```bash
bash lxc/create-proxmox-lxc.sh            # [CTID] [TEMPLATE] [STORAGE]
```

Or inside an existing Debian/Ubuntu container, from the repo folder:

```bash
bash lxc/install-in-lxc.sh
```

Then open `http://<container-ip>:8766/` and complete the first-run
wizard. The `lxc/` scripts copy the full 0.3.8 module set (see
Docker above), not `app.py` alone. Update: re-run
`bash lxc/install-in-lxc.sh` inside the container from a fresh clone
(existing `config.json`/`state.json`/`agent-tokens.json` in
`/opt/kirrabackup` are kept), or copy the new app files over
`/opt/kirrabackup` keeping those three files, then
`systemctl restart kirrabackup`. Uninstall:
`systemctl disable --now kirrabackup` and remove
`/etc/systemd/system/kirrabackup.service`; delete
`/opt/kirrabackup` only if you also want the config/state gone.

### 4. Windows — Setup EXE + MSI only (server + agent)

Silent background service (no console window), dashboard on this
PC only at `http://127.0.0.1:8766/`, tray icon, config/state in
`%ProgramData%\KirraBackup\` (kept on upgrade/uninstall).
**End users download only the Setup EXE or the MSI** —
`KirraBackup-Setup-0.3.8.exe` (recommended) or
`KirraBackup-0.3.8.msi` — from Integrations → Agent download
(version, size, SHA-256 shown) or the GitHub release. No kit,
portable or script download is offered; build scripts in
`windows/` are developer-only and no EXE/MSI binary is committed
in this repo.

1. Download the Setup EXE (or MSI) and verify its SHA-256
   (`Get-FileHash .\KirraBackup-Setup-0.3.8.exe`).
2. Install as admin (Setup EXE or MSI — same app): the old version
   is stopped/removed, the silent background service installs and
   starts, and the dashboard opens in your browser. Closing the
   browser never stops backups. Unsigned installers: SmartScreen →
   More info → Run anyway, only when the SHA-256 matches.
3. Add a job, Dry-run first, then Run now.

Update: install the newer Setup EXE/MSI over the top — config and
state in `%ProgramData%\KirraBackup\` are kept. Uninstall: Windows
Settings → Apps → KirraBackup (config/state kept; delete
`%ProgramData%\KirraBackup\` yourself only if you want them gone).

For another Windows PC, install the same Setup EXE or MSI and
connect it with its own token.

### 5. KirraNAS App Store (user's choice)

KirraBackup & Sync 0.3.8 is embedded in KirraNAS OS as a
**Default-section app: installing is the user's choice, it is not
installed by default.** Install it from the KirraNAS App Store
(Default section), native or Docker, data under
`/srv/kirra-apps/kirrabackup`, HTTPS through the KirraNAS Gatekeeper
front door (port 8478), uninstallable with keep/remove-data choice.
Existing jobs/settings migrate losslessly (old configs are kept once
as `config.json.pre-migration.bak`). See [manifest.json](manifest.json).

### First-run wizard

Every install route ends at the same first-run wizard — create this
app's own admin login (recommended), or continue without one on a
trusted LAN. Inside KirraNAS, Continue with KirraNAS Gatekeeper SSO
is offered as well; existing jobs and settings are kept as they are.

![First-run wizard — create the app's own admin login, or continue without one on a trusted LAN](docs/screenshots/09-first-run-wizard.svg)

### Download the agent — Setup EXE / MSI only

In the app: **Integrations → Agent download** (beside the token
panel — same standard in every Kirra app with an agent; also linked
from Cloud & Shares → Windows agent). It lists **only** the
Windows **Setup EXE** `KirraBackup-Setup-0.3.8.exe` (recommended)
and **MSI** `KirraBackup-0.3.8.msi`, each with version, size,
SHA-256 and install steps in one place (`GET /api/agent-downloads`).
**No kit, portable or script download is offered to end users**;
build scripts in `windows/` are developer-only.

**No fake binaries:** no EXE/MSI is committed to GitHub. A file is
downloadable from the app only when that exact file has been
placed in the server's `agent-downloads/` folder (or
`$KIRRABACKUP_AGENT_DOWNLOAD_DIR`, e.g. your Final Apps share
mounted there) **and its bytes match the published size/SHA-256**;
otherwise take the same Setup EXE/MSI from the GitHub release.
Steps: download Setup EXE or MSI → verify SHA-256 → install as
admin (unsigned: SmartScreen → More info → Run anyway, only when
the hash matches) → connect with Agent URL + the **existing**
token → Dry-run, then Run now.

**KirraNAS-embedded note:** the embedded app subclasses this kit's
service handler and syncs `agent_downloads.py` +
`kirrabackup_service.py` + `dashboard.py` into the KirraNAS
`apps/kirrabackup` embed, giving the embedded app the same
EXE/MSI-only panel and endpoint (hosted files shared with the
KirraNAS panel via `data/agent-downloads/`).

### Connect an agent — standard token panel

Windows Backup PCs and other agents connect with a scoped agent
token — never an admin password. In the app: **Integrations →
⭐ Main settings**. The panel is always visible, KirraWatch
structure:

![Integrations → Main settings — standard agent token panel: Agent URL, use-existing-token warning, Show existing + Copy + Hide, Generate NEW](docs/screenshots/06-integrations-token.svg)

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

### Update / uninstall summary

| Route | Update | Uninstall |
|---|---|---|
| Native | Re-run `install.sh` (config/state preserved) | `install.sh --uninstall` (`--purge` also deletes `/opt/kirrabackup`) |
| Docker | `git pull && docker compose up -d --build` | `docker compose down` |
| Proxmox LXC | Copy new app files over `/opt/kirrabackup`, restart service | Disable/remove the systemd service; delete `/opt/kirrabackup` only to remove data too |
| Windows EXE/MSI | Install newer EXE/MSI over the top (config kept) | Settings → Apps → KirraBackup (config kept in `%ProgramData%\KirraBackup\`) |
| KirraNAS | App Store update | Uninstall with keep-data or remove-data choice |

> **Security:** standalone, the app binds plain HTTP on the LAN
> behind its login (and, in KirraNAS, behind the Gatekeeper HTTPS
> front door). Never port-forward the plain HTTP port. Keep your
> real `config.json`, `state.json` and `agent-tokens.json`
> private — they are git-ignored; see `config.example.json`.

## Icon

`assets/icon.svg` wraps the exact icon PNG bytes
(sha256 `0b169b6d52fe694ac5b7c36487608ac9c2b35a7e9a31cec10853e6ca45b61474`,
the same bytes served as `/kirrabackup-icon.png` in KirraNAS and
embedded in `dashboard.py`) as base64, because binary files cannot
be snapshot-pushed. Screenshots in `docs/screenshots/` are likewise
SVG-wrapped PNG (base64) captures of the real demo UI.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
