#!/usr/bin/env python3
"""Agent download — Setup EXE + MSI only (Rasel, 30 Dec 2026).

Integrations -> Agent download shows only the Windows Setup EXE
and MSI (0.3.8) with version/size/SHA-256/steps beside the token
panel, standalone and KirraNAS-embedded. No kit, portable or
script download. A file downloads from the app only when the
exact verified file is placed in agent-downloads/.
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

EXPECTED = {
    "KirraBackup-Setup-0.3.8.exe":
        ("0fd2555bc6260d263fd97a91cb60f0a1958dbc8d0a3e29664c7cbbfbe7dbedf0",
         11694857),
    "KirraBackup-0.3.8.msi":
        ("7e2c273bb2818991efe9be50fdd6010177199971bbc62e600c1765916a7a641f",
         9596928),
}


class TestManifestExeMsiOnly(unittest.TestCase):
    def test_only_setup_exe_and_msi_with_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            m = ad.manifest(d)
        self.assertEqual(m["app_version"], "0.3.8")
        self.assertEqual(m["agent_version"], "0.3.8")
        got = {f["name"]: (f["sha256"], f["size"]) for f in m["files"]}
        self.assertEqual(got, EXPECTED)
        self.assertEqual([f["kind"] for f in m["files"]], ["exe", "msi"])
        for f in m["files"]:
            self.assertEqual(f["version"], "0.3.8")
            self.assertFalse(f["available"], f)
            self.assertIsNone(f["download_url"], f)
        blob = str(m).lower()
        for banned in ("buildkit", ".ps1", "sha256sums", "'kirrabackup.exe'"):
            self.assertNotIn(banned, blob)
        self.assertTrue(any("existing" in s.lower() for s in m["steps"]))

    def test_placed_exact_file_served_mismatch_refused(self):
        data = b"exact-verified-agent-bytes"
        spec = ad.FILES[1]
        old = (spec["size"], spec["sha256"])
        spec["size"] = len(data)
        spec["sha256"] = hashlib.sha256(data).hexdigest()
        try:
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / spec["name"]).write_bytes(data)
                msi = [f for f in ad.manifest(d)["files"]
                       if f["kind"] == "msi"][0]
                self.assertTrue(msi["available"])
                self.assertEqual(
                    msi["download_url"],
                    "/api/agent-downloads/KirraBackup-0.3.8.msi")
                self.assertIsNotNone(ad.resolve(spec["name"], d))
                (Path(d) / spec["name"]).write_bytes(b"x" * len(data))
                msi2 = [f for f in ad.manifest(d)["files"]
                        if f["kind"] == "msi"][0]
                self.assertFalse(msi2["available"])
                self.assertTrue(msi2["hash_mismatch"])
                self.assertIsNone(ad.resolve(spec["name"], d))
        finally:
            spec["size"], spec["sha256"] = old

    def test_resolve_allowlist_only(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("config.json", "../app.py",
                         "KirraBackup-BuildKit-0.3.8.zip",
                         "KirraBackup.exe", "SHA256SUMS.txt",
                         "KirraBackup-Setup-0.3.8.exe"):
                (Path(d) / Path(name).name).write_bytes(b"x")
                self.assertIsNone(ad.resolve(name, d), name)


class TestDashboardPanel(unittest.TestCase):
    def test_panel_exe_msi_only_no_script(self):
        import dashboard
        h = dashboard.HTML
        for s in ['data-tab="integrations" data-sub="Agent download"',
                  "Download the Windows agent",
                  "Setup EXE / MSI only (v0.3.8)",
                  'id="agentdownloads"',
                  "loadAgentDownloads"]:
            self.assertIn(s, h, s)
        for banned in ("BuildKit", "windows-agent.ps1",
                       "Download Windows agent (.ps1)"):
            self.assertNotIn(banned, h, banned)
        svc = (ROOT / "kirrabackup_service.py").read_text()
        self.assertIn("/api/agent-downloads", svc)
        self.assertIn("X-Checksum-Sha256", svc)
        self.assertNotIn("windows-agent.ps1", svc)
        self.assertNotIn("BuildKit", svc)


if __name__ == "__main__":
    unittest.main()
