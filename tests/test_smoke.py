#!/usr/bin/env python3
"""KirraBackup & Sync 0.3.8 smoke tests (stdlib unittest).

Run: python3 -m unittest discover -s tests -v
"""
import base64
import hashlib
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("KIRRABACKUP_HOME", tempfile.mkdtemp(prefix="kirrabackup-test-"))


class TestVersion(unittest.TestCase):
    def test_version_file(self):
        self.assertEqual((ROOT / "VERSION").read_text().strip(), "0.3.8")

    def test_engine_version(self):
        import engine
        self.assertEqual(engine.VERSION, "0.3.8")

    def test_manifest(self):
        m = json.loads((ROOT / "manifest.json").read_text())
        self.assertEqual(m["version"], "0.3.8")
        self.assertEqual(m["name"], "KirraBackup & Sync")
        self.assertFalse(m["default_install"])
        self.assertIn("Rasel Mahmud", m["credit"])
        self.assertIn("KirraSyncAU@gmail.com", m["credit"])


class TestImports(unittest.TestCase):
    def test_modules_import(self):
        import agent_tokens  # noqa: F401
        import dashboard
        import engine  # noqa: F401
        import help_images
        import kirrabackup_service  # noqa: F401
        import migration  # noqa: F401
        self.assertIn("KirraBackup", dashboard.HTML)
        self.assertTrue(help_images.HELP_IMAGES)


class TestDashboardStandard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import dashboard
        cls.html = dashboard.HTML

    def test_help_about(self):
        self.assertIn('data-tab="help" data-sub="About"', self.html)
        self.assertNotIn('data-tab="settings" data-sub="About"', self.html)

    def test_token_panel_standard(self):
        self.assertIn("Installing another agent? Use the existing token", self.html)
        self.assertIn("Generate NEW token", self.html)
        self.assertIn("auto-hide", self.html.lower())

    def test_engines_and_e8(self):
        for word in ("Duplicati", "UrBackup", "Essential Eight",
                     "Connected servers"):
            self.assertIn(word, self.html)

    def test_icon_exact_bytes(self):
        m = re.search(r"data:image/png;base64,([A-Za-z0-9+/=]{1000,})", self.html)
        self.assertIsNotNone(m)
        digest = hashlib.sha256(base64.b64decode(m.group(1))).hexdigest()
        self.assertTrue(digest.startswith("0b169b6d"), digest)
        svg = (ROOT / "assets" / "icon.svg").read_text()
        self.assertIn(m.group(1), svg)


class TestMigration(unittest.TestCase):
    def test_migrate_keeps_jobs(self):
        from migration import migrate_config
        old = {"jobs": [{"name": "Photos", "source": "/a", "destination": "/b"}]}
        new = migrate_config(old)
        self.assertEqual(len(new.get("jobs", [])), 1)


if __name__ == "__main__":
    unittest.main()
