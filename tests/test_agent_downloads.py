#!/usr/bin/env python3
"""Agent download standard (Rasel, 30 Dec 2026) — KirraBackup & Sync.

Integrations -> Agent download shows Windows agent EXE/MSI/BuildKit
with version/hash/steps beside the token panel, standalone and
KirraNAS-embedded (embedded handler subclasses the kit handler).
No fake binaries: downloadable only when the real built file is
placed in agent-downloads/, hash computed from that file.
Run: python3 -m unittest discover -s tests -v
"""
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("KIRRABACKUP_HOME",
                      tempfile.mkdtemp(prefix="kirrabackup-test-"))
import agent_downloads as ad  # noqa: E402


class TestManifestHonesty(unittest.TestCase):
    def test_empty_folder_no_fake_downloads(self):
        with tempfile.TemporaryDirectory() as d:
            m = ad.manifest(d)
        self.assertEqual(m["app_version"], "0.3.8")
        self.assertEqual(m["agent_version"], "0.1.2")
        names = [f["name"] for f in m["files"]]
        self.assertIn("KirraBackup-Setup-0.1.2.exe", names)
        self.assertIn("KirraBackup-0.1.2.msi", names)
        self.assertIn("KirraBackup-BuildKit-0.1.2.zip", names)
        for f in m["files"]:
            self.assertFalse(f["available"], f)
            self.assertIsNone(f["sha256"], f)
            self.assertIsNone(f["download_url"], f)
        self.assertTrue(any("windows/README" in s["url"]
                            for s in m["source_links"]))
        self.assertTrue(any("existing" in s.lower() for s in m["steps"]))

    def test_placed_file_gets_real_hash_and_url(self):
        with tempfile.TemporaryDirectory() as d:
            data = b"real-built-agent-bytes"
            (Path(d) / "KirraBackup-0.1.2.msi").write_bytes(data)
            m = ad.manifest(d)
            msi = [f for f in m["files"] if f["kind"] == "msi"][0]
            self.assertTrue(msi["available"])
            self.assertEqual(msi["sha256"],
                             hashlib.sha256(data).hexdigest())
            self.assertEqual(msi["download_url"],
                             "/api/agent-downloads/KirraBackup-0.1.2.msi")

    def test_resolve_allowlist_only(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "config.json").write_text("{}")
            self.assertIsNone(ad.resolve("config.json", d))
            self.assertIsNone(ad.resolve("../app.py", d))
            self.assertIsNone(ad.resolve("KirraBackup-Setup-0.1.2.exe", d))


class TestDashboardPanel(unittest.TestCase):
    def test_panel_routes_and_ps1_link(self):
        import dashboard
        h = dashboard.HTML
        for s in ['data-tab="integrations" data-sub="Agent download"',
                  "Download the Windows agent",
                  "EXE / MSI / BuildKit (agent v0.1.2, app v0.3.8)",
                  'id="agentdownloads"',
                  "loadAgentDownloads",
                  "No EXE/MSI binary is committed to GitHub",
                  "/api/windows-agent.ps1"]:
            self.assertIn(s, h, s)
        svc = (ROOT / "kirrabackup_service.py").read_text()
        self.assertIn("/api/agent-downloads", svc)
        self.assertIn("X-Checksum-Sha256", svc)


if __name__ == "__main__":
    unittest.main()
