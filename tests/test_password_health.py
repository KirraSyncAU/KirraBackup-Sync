#!/usr/bin/env python3
"""Password health (Rasel, 30 Dec 2026): live meter wherever a
password is SET/CHANGED — in this app that is the first-run setup
wizard's own-login creation (app.py). dashboard.py/engine.py have no
user/admin create/reset; their password fields hold existing
remote/backup-server credentials, and login/token fields are
excluded, so no meter there. Server blocks very weak (min 8 /
common / = username) with a plain reason and warns on Weak/Fair;
plaintext is never logged or stored.
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app


class PasswordHealthScoring(unittest.TestCase):
    def test_blocked_too_short(self):
        h = app.password_health("short", "rasel")
        self.assertTrue(h["blocked"])
        self.assertEqual(h["label"], "Weak")
        self.assertIn("at least 8", " ".join(h["reasons"]))

    def test_blocked_common_and_common_with_tail(self):
        for pw in ("password", "password123", "Welcome2026!",
                   "qwerty123", "kirrabackup1"):
            h = app.password_health(pw, "rasel")
            self.assertTrue(h["blocked"], pw)
            self.assertIn("common", " ".join(h["reasons"]), pw)

    def test_blocked_equals_username_case_insensitive(self):
        h = app.password_health("RaselMahmud", "raselmahmud")
        self.assertTrue(h["blocked"])
        self.assertIn("same as the username", " ".join(h["reasons"]))

    def test_labels_and_warnings(self):
        self.assertEqual(app.password_health("BlueRiver9", "rasel")
                         ["label"], "Fair")
        self.assertTrue(app.password_health("BlueRiver9", "rasel")
                        ["warnings"])
        self.assertEqual(
            app.password_health("BlueRiverStone9!", "rasel")["label"],
            "Strong")
        self.assertEqual(
            app.password_health(
                "Correct Horse Battery Staple 2026!", "rasel")["label"],
            "Excellent")
        weak = app.password_health("longpassword", "rasel")
        self.assertEqual(weak["label"], "Weak")
        self.assertFalse(weak["blocked"])   # warned, not blocked
        self.assertTrue(weak["warnings"])

    def test_checks_length_mix_username(self):
        h = app.password_health("rasel-Blue-River-9!", "rasel")
        self.assertTrue(h["checks"]["passphrase"])
        self.assertEqual(h["checks"]["classes"], 4)
        self.assertTrue(h["checks"]["contains_username"])


class SetupWizardPasswordHealth(unittest.TestCase):
    def setUp(self):
        self.orig = (app.CFG, app.CFG_PATH, app.DEMO)
        self.td = tempfile.TemporaryDirectory()
        app.CFG = {"jobs": [], "settings": {}}
        app.CFG_PATH = Path(self.td.name) / "config.json"
        app.DEMO = False

    def tearDown(self):
        app.CFG, app.CFG_PATH, app.DEMO = self.orig
        self.td.cleanup()

    def test_server_blocks_very_weak(self):
        for pw in ("short", "password123"):
            r = app.setup_own_login("rasel", pw, pw)
            self.assertFalse(r["ok"], pw)
            self.assertTrue(r["error"], pw)
        self.assertFalse(app.setup_done())

    def test_confirm_mismatch_blocked(self):
        r = app.setup_own_login("rasel", "BlueRiverStone9!",
                                "BlueRiverStone9?")
        self.assertFalse(r["ok"])
        self.assertIn("do not match", r["error"])

    def test_fair_allowed_with_warning_strong_clean(self):
        r = app.setup_own_login("rasel", "BlueRiver9", "BlueRiver9")
        self.assertTrue(r["ok"])
        self.assertIn("Fair", r["warning"])
        self.assertNotIn("BlueRiver9", str(app.CFG))  # hash only
        self.assertTrue(app.check_own_login("RASEL", "BlueRiver9"))
        self.assertFalse(app.check_own_login("rasel", "blueriver9"))

    def test_setup_page_has_live_meter_login_page_does_not(self):
        setup = app._auth_page("setup")
        for tok in ("pwfill", "Password strength", "toggleEye",
                    "Confirm new password", "Essential Eight",
                    "passphrase (14+", "password manager", "MFA",
                    "never reuse or share", "ck-common", "ck-user",
                    "ck-match", "addEventListener('input',renderPw)"):
            self.assertIn(tok, setup, tok)
        login = app._auth_page("login")
        self.assertNotIn('id=pwfill', login)
        self.assertNotIn("Password strength", login)


if __name__ == "__main__":
    unittest.main()
