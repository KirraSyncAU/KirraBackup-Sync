"""User source labelling standard (Rasel 30 Dec 2026): KirraBackup &
Sync users are labelled KirraNAS SSO / App-only / Host-PAM with a
filter; SSO users (recorded from the Gatekeeper identity header) are
not editable locally (denied edits audited); the app-only password is
editable here with password-health rules. No PAM sign-in in this app."""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app
import dashboard


class UserSourceTests(unittest.TestCase):
    def setUp(self):
        self.orig = (app.CFG, app.CFG_PATH, app.DEMO)
        self.td = tempfile.TemporaryDirectory()
        app.CFG = {"jobs": [], "settings": {}}
        app.CFG_PATH = Path(self.td.name) / "config.json"
        app.DEMO = False
        app.setup_own_login("rasel", "BlueRiverStone9!", "BlueRiverStone9!")
        app.record_sso_user("azmery", ["users"])
        app.record_sso_user("Rasel", ["admin"])  # same name, SSO row too

    def tearDown(self):
        app.CFG, app.CFG_PATH, app.DEMO = self.orig
        self.td.cleanup()

    def test_labels_counts_filter_same_username_per_source(self):
        p = app.users_payload()
        self.assertEqual(p["source_counts"],
                         {"kirranas-sso": 2, "app-only": 1, "host-pam": 0})
        rasel = [u for u in p["users"] if u["username"].lower() == "rasel"]
        self.assertEqual({u["source"] for u in rasel},
                         {"app-only", "kirranas-sso"})
        app_only = [u for u in rasel if u["source"] == "app-only"][0]
        self.assertEqual(app_only["source_label"], "App-only")
        self.assertTrue(app_only["editable"])
        sso = [u for u in p["users"] if u["username"] == "azmery"][0]
        self.assertEqual(sso["source_label"], "KirraNAS SSO")
        self.assertEqual(sso["managed_by"], "KirraNAS")
        self.assertFalse(sso["editable"])
        self.assertIn("Managed in KirraNAS", sso["source_note"])
        only = app.users_payload("kirranas-sso")["users"]
        self.assertTrue(all(u["source"] == "kirranas-sso" for u in only))
        self.assertEqual(app.users_payload("host-pam")["users"], [])
        # no password material in the payload
        self.assertNotIn("password_hash", str(p))
        self.assertNotIn("BlueRiverStone9!", str(p))

    def test_sso_edit_denied_and_audited(self):
        for act in ("update", "delete", "reset_password", "change_password"):
            r = app.user_action({"action": act, "username": "azmery",
                                 "password": "BlueRiver9!",
                                 "current_password": "x"},
                                {"username": "rasel"})
            self.assertFalse(r["ok"], act)
            self.assertIn("KirraNAS SSO", r["error"])
        audit = app._settings().get("audit") or []
        denied = [a for a in audit
                  if a["action"] == "users.edit_denied_source"]
        self.assertEqual(len(denied), 4)
        self.assertTrue(all(a["source"] == "kirranas-sso" for a in denied))

    def test_app_only_password_change_rules_and_audit(self):
        bad = app.user_action({"action": "change_password",
                               "username": "rasel",
                               "current_password": "wrong",
                               "password": "NewRiverStone9!",
                               "confirm": "NewRiverStone9!"})
        self.assertFalse(bad["ok"])
        weak = app.user_action({"action": "change_password",
                                "username": "rasel",
                                "current_password": "BlueRiverStone9!",
                                "password": "password123",
                                "confirm": "password123"})
        self.assertFalse(weak["ok"])  # password-health block
        ok = app.user_action({"action": "change_password",
                              "username": "RASEL",
                              "current_password": "BlueRiverStone9!",
                              "password": "NewRiverStone9!",
                              "confirm": "NewRiverStone9!"},
                             {"username": "rasel"})
        self.assertTrue(ok["ok"], ok)
        self.assertTrue(app.check_own_login("rasel", "NewRiverStone9!"))
        audit = app._settings().get("audit") or []
        changed = [a for a in audit
                   if a["action"] == "users.password_changed"]
        self.assertEqual(changed[-1]["source"], "app-only")

    def test_ui_panel_badges_filter_present(self):
        for tok in ("userSourceFilter", "KirraNAS SSO", "App-only",
                    "Host-PAM", "sourceBadge", "userSourceCounts",
                    "/api/users", "👥 Users"):
            self.assertIn(tok, dashboard.HTML)


if __name__ == "__main__":
    unittest.main()
