#!/usr/bin/env python3
"""KirraBackup & Sync agent download standard (Rasel, 30 Dec 2026).

One place that says which Windows agent files exist, their version,
where to build/get them, and -- only when a real file has been placed
on this server -- its size and SHA-256.

Honesty rule: no EXE/MSI/BuildKit binary is committed to GitHub and
none is invented here. Until Rasel builds on Windows (BuildKit in
``windows/windows-installer/``) or publishes a release, ``available``
is False, ``sha256`` is None and the dashboard shows the
BuildKit/source route (plus the existing generated .ps1 agent for a
PC without this app) instead of a fake download. When a built file
is copied into the download folder (``agent-downloads/`` beside this
file, or $KIRRABACKUP_AGENT_DOWNLOAD_DIR, e.g. the Final Apps share
mounted there), the app serves exactly that file and reports the
hash computed from its real bytes.

Standalone and KirraNAS-embedded use the same code: the embedded
handler subclasses the kit service handler, so syncing this module +
kirrabackup_service.py + dashboard.py into the KirraNAS embed gives
the embedded app the same download panel.

Concept, idea and project management -- Rasel Mahmud (founder).
Developers: Ashi and Arizrah. Copyright contact: KirraSyncAU@gmail.com
"""
import hashlib
import os
from pathlib import Path

APP = "KirraBackup & Sync"
APP_VERSION = "0.3.8"
AGENT_VERSION = "0.1.2"  # windows/ app + installer version
REPO = "https://github.com/KirraSyncAU/KirraBackup-Sync"
ENV_DIR = "KIRRABACKUP_AGENT_DOWNLOAD_DIR"

FILES = [
    {"name": "KirraBackup-Setup-0.1.2.exe", "kind": "exe",
     "label": "Windows agent/app installer (EXE)",
     "note": "Run as admin on the Windows PC: silent background "
             "service + tray + dashboard at http://127.0.0.1:8766/. "
             "Config/state in %ProgramData%\\KirraBackup is kept on "
             "upgrade/uninstall."},
    {"name": "KirraBackup-0.1.2.msi", "kind": "msi",
     "label": "Windows agent/app installer (MSI)",
     "note": "Same app as the EXE, for managed/silent deployment."},
    {"name": "KirraBackup-BuildKit-0.1.2.zip", "kind": "buildkit",
     "label": "BuildKit (build the EXE/MSI yourself on Windows)",
     "note": "Unzip whole, open windows-installer, double-click "
             "Build-All.cmd; winget auto-installs Python 3.12, "
             "Inno Setup 6, .NET SDK 8, WiX 5.0.2 (pinned)."},
    {"name": "SHA256SUMS.txt", "kind": "checksums",
     "label": "SHA-256 checksums",
     "note": "Produced with the built files in dist\\; verify "
             "before installing."},
]

SOURCE_LINKS = [
    {"label": "Windows app/agent guide (windows/README.md)",
     "url": REPO + "/blob/main/windows/README.md"},
    {"label": "Build-All.cmd (one double-click build)",
     "url": REPO + "/blob/main/windows/windows-installer/Build-All.cmd"},
    {"label": "Installation guide (all routes)",
     "url": REPO + "/blob/main/docs/INSTALLATION.md"},
    {"label": "GitHub releases",
     "url": REPO + "/releases"},
]

STEPS = [
    "Download the Windows EXE or MSI above when this server has the "
    "built file, or build it from the BuildKit/source in windows/ "
    "(no binary is committed to GitHub). For a PC without this app, "
    "the generated .ps1 agent under Cloud & Shares -> Windows agent "
    "still works.",
    "Check the SHA-256 shown here (or in SHA256SUMS.txt) matches "
    "the file you downloaded before running it.",
    "Install as admin (EXE or MSI -- same app). Unsigned build: "
    "SmartScreen -> More info -> Run anyway, only for a build you "
    "made or received from your own share. The silent service "
    "starts and the dashboard opens; closing the browser never "
    "stops backups.",
    "Connect it with the Agent URL + EXISTING agent token from "
    "Integrations -> Main settings (do not generate a new token "
    "for another agent), or add your KirraNAS server in the app.",
    "Add a job, Dry-run first, then Run now, and confirm progress "
    "and the Agent Actions log entry.",
]


def download_dir():
    env = os.environ.get(ENV_DIR, "").strip()
    if env:
        return Path(env)
    return Path(__file__).resolve().parent / "agent-downloads"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(base=None):
    """Download manifest with live availability/size/hash per file."""
    folder = Path(base) if base else download_dir()
    files = []
    for spec in FILES:
        path = folder / spec["name"]
        available = path.is_file()
        files.append({
            **spec,
            "version": AGENT_VERSION,
            "available": available,
            "size": path.stat().st_size if available else None,
            "sha256": _sha256(path) if available else None,
            "download_url": ("/api/agent-downloads/" + spec["name"]
                             if available else None),
        })
    return {
        "app": APP,
        "app_version": APP_VERSION,
        "agent_version": AGENT_VERSION,
        "download_folder": str(folder),
        "files": files,
        "source_links": SOURCE_LINKS,
        "steps": STEPS,
        "note": ("No EXE/MSI binary is committed to GitHub. A file is "
                 "only downloadable here when the real built file has "
                 "been placed in the download folder; its SHA-256 is "
                 "computed from that file. Otherwise use the "
                 "BuildKit/source links."),
    }


def resolve(name, base=None):
    """Return the Path for an allowlisted download, else None.

    Only exact manifest filenames are served -- no directory
    traversal, no arbitrary file read.
    """
    if name not in {f["name"] for f in FILES}:
        return None
    folder = Path(base) if base else download_dir()
    path = folder / name
    return path if path.is_file() else None
