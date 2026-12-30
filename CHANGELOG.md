# Changelog — KirraBackup & Sync

Concept, idea and project management — Rasel Mahmud (founder).
Developers: Ashi and Arizrah. Copyright contact: KirraSyncAU@gmail.com.

## Embedded in KirraNAS: this NAS auto-connects — 30 December 2026 (Rasel)

- 🟢 **No more empty Add KirraNAS form inside KirraNAS:** when
  KirraBackup runs embedded, KirraNAS passes its name/address
  (`KIRRABACKUP_EMBEDDED_NAS_NAME/URL`; native falls back to the
  hostname) and **This KirraNAS (<hostname>)** auto-registers in
  Added KirraNAS servers + the left panel, status connected, no
  secret key to paste (local trust, Gatekeeper/SSO in front).
  It cannot be disconnected/edited/deleted; the Add form remains
  for *another* KirraNAS. Standalone Windows is unchanged: add
  KirraNAS manually with its token. Tests:
  `tests/test_embedded_autoconnect.py`.

## Agent download — Setup EXE + MSI only — 30 December 2026 (Rasel)

- ⬇ **Integrations → Agent download** (linked from Cloud & Shares →
  Windows agent): Windows **Setup EXE + MSI only**
  (`KirraBackup-Setup-0.3.8.exe`, `KirraBackup-0.3.8.msi`) with
  version, size, SHA-256 and steps beside the token panel,
  `GET /api/agent-downloads` + allowlisted, hash-verified file
  serving (`agent_downloads.py`, `X-Checksum-Sha256` header). No
  kit, portable or script download is offered to end users; the
  generated .ps1 agent download is removed. No fake binaries: a
  file downloads from the app only when the exact verified file
  is placed in `agent-downloads/` (or
  `$KIRRABACKUP_AGENT_DOWNLOAD_DIR`), otherwise the same Setup
  EXE/MSI comes from the GitHub release. KirraNAS embed syncs
  `agent_downloads.py` + `kirrabackup_service.py` + `dashboard.py`
  into `apps/kirrabackup`. Tests: tests/test_agent_downloads.py.

## User source labelling — 30 December 2026 (Rasel)

- 👥 **Settings → 👥 Users** lists every sign-in account with a
  **Source** badge — **KirraNAS SSO** (recorded from the Gatekeeper
  identity header; managed in KirraNAS, password/role/access not
  editable here), **App-only** (this app's own login, editable here
  incl. change password with strength meter + password-health rules)
  or **Host-PAM** (no PAM sign-in in this app, so none appear) — with
  per-source counts and a Show-source filter; same username may
  appear once per source. Denied local edits of SSO users and
  app-only password changes are audit-logged (`settings.audit`).
  `GET/POST /api/users`. Tests: tests/test_user_source.py.

## Password health — 30 December 2026 (Rasel)

- Live password strength meter wherever a password is set/changed.
  In this app that is the first-run setup wizard's own-login
  creation (`app.py`); `dashboard.py` Settings → 👥 Users change app-only
  password also has the meter; other dashboard/engine password fields hold existing remote /
  backup-server credentials, and login/token/current-password
  fields are excluded, so no meter there.
- As you type: Weak/Fair/Strong/Excellent bar + score checks
  (length, character mix, common/weak, same-as-username, confirm
  match), show/hide eye on both boxes, and Essential Eight tips
  (unique passphrase 14+, password manager, MFA/passkey, never
  share/reuse). Checked locally in the browser only.
- Very weak passwords are blocked on client AND server with a plain
  reason (under 8 characters, common — including common word +
  digit/symbol tail — or equal to the username); Weak/Fair are
  allowed only after a warning/confirm. Confirm-password mismatch
  is blocked both sides. Plaintext is never logged or stored —
  only the existing salted hash is saved.
- Tests: new `tests/test_password_health.py` (9 tests); stale
  `tests/test_setup_wizard.py` rewritten to the real API
  (`setup_done`/`setup_own_login`/`check_own_login`) — it tested
  functions that never existed here and failed at `657ea0d`.
  Full suite 23/23 OK; browser/server scoring verified identical.
- Note: KirraNAS embeds a copy under `apps/kirrabackup` — sync it
  from this repo; not deployed/released here.

## Help → About standard — 30 December 2026 (Rasel)

- Help → About completed: version/build, GitHub repo + KirraSyncAU org,
  releases/updates, changelog, credit Rasel Mahmud
  founder/concept/project management + Ashi/Arizrah developers, MIT,
  KirraSyncAU@gmail.com, issue link, Copy system info (no
  passwords/tokens/secrets). Small version in the header clicks to it.
- Windows tray source added (`windows-agent/KirraBackupTray.ps1`) with
  About + Copy system info; installer/kit must ship + auto-start it.

## Docker/LXC/installer fix — 30 December 2026

- `Dockerfile`, `docker-compose.yml`, `lxc/create-proxmox-lxc.sh`,
  `lxc/install-in-lxc.sh` and `install.sh` now include the full
  0.3.8 module set (`engine.py`, `dashboard.py`, `help_images.py`,
  `kirrabackup_service.py`, `agent_tokens.py`, `migration.py`,
  `manifest.json`, `VERSION`, `assets/`) beside `app.py` — the old
  `app.py`-only copies crashed with
  `ModuleNotFoundError: No module named 'engine'`. The broken-path
  warning in the docs is removed.
- Docker: config/state/agent tokens persist in the
  `kirrabackup-data` volume (`/app/data`); `.dockerignore` keeps
  local config/state/tokens out of the image.
- `install.sh` points at the canonical
  `KirraSyncAU/KirraBackup-Sync` repo, verifies the module set
  before/after installing, and preserves `agent-tokens.json` as
  well as `config.json`/`state.json` on update.
- LXC create script no longer pushes a non-existent `scripts/`
  folder.

## Docs — 30 December 2026

- Rasel docs standard: small centred icon (width 96, no big logo
  hero), screenshots throughout — 12 real 0.3.8 demo-UI captures in
  `docs/screenshots/` (SVG-wrapped PNG, demo data only).
- Installation in the same Kirra pattern everywhere (Native /
  Docker / Proxmox LXC / Windows EXE+MSI agent+server, first-run
  wizard, standard token panel, update/uninstall, KirraNAS App
  Store Default-section choice): README + `docs/INSTALLATION.md`.
  (The `Dockerfile`/`lxc/` module-split note it carried is fixed
  by the entry above.)

## 0.3.8 — 30 December 2026

Ashi's KirraBackup & Sync 0.3.8 kit, as embedded in KirraNAS
(main `0c293da`/`ecf50f6`), brought into this repository as the main
app. Kit sha256
`4089072157ed4695b12d965bd1e41bf04095f050f2e96a9ec700b2f7df507920`.

- Backup jobs + sync pairs with selectable rclone option flags;
  edit jobs/sync pairs in place.
- UTF-8-safe shell output: Bengali/Unicode filenames and stray bytes
  no longer crash a run.
- Left-panel connected-servers tree: remotes, shares, Duplicati /
  UrBackup servers and KirraNAS servers; select one for the same
  Configure backup window.
- Duplicati (encrypted deduplicated) and UrBackup (PC file + image)
  servers connectable inside the app via their real API login —
  upstream, credited, never forked.
- Essential Eight regular-backup checklist and 3-2-1 checks.
- Agent token panel to the Kirra standard: always visible
  (Integrations → ⭐ Main settings), KirraWatch structure, Agent URL,
  "use existing token, do not generate new" warning, admin/TOTP
  reveal, Show existing + Copy + Hide, auto-hide 60s, Generate NEW
  replaces existing.
- Help → About (no separate About tab); in-app help guide with
  screenshots.
- KirraNAS embedded mode: Default-section app (user's choice, not
  default-installed), Gatekeeper SSO or own login, first-run wizard,
  lossless config migration, Windows agent connection via scoped
  Integration agent token.
- Exact app icon embedded as base64 (`assets/icon.svg`, PNG sha256
  `0b169b6d…`) — binary files cannot be snapshot-pushed.

## Windows 0.1.2 — 28 December 2026

Silent background service, no console; upgrade removes old client.

## Windows 0.1.1 — 28 December 2026

Browse folder/file picker everywhere.
