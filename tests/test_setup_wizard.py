import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app

class SetupWizardTests(unittest.TestCase):
    """First-run wizard: create own admin login, then sign in.

    (Rewritten 30 Dec 2026 to this app's real API —
    setup_done/setup_own_login/check_own_login; the previous file
    tested setup_state/create_own_admin/_check_pw, which never
    existed here, so it failed at head 657ea0d.)
    """
    def setUp(self):
        self.orig = (app.CFG, app.CFG_PATH, app.DEMO)
        self.td = tempfile.TemporaryDirectory()
        app.CFG = {"jobs": [], "settings": {}}
        app.CFG_PATH = Path(self.td.name) / "config.json"
        app.DEMO = False
    def tearDown(self):
        app.CFG, app.CFG_PATH, app.DEMO = self.orig
        self.td.cleanup()
    def test_wizard_create_admin_then_login(self):
        self.assertFalse(app.setup_done())
        self.assertFalse(app.setup_own_login("rasel", "short", "short")["ok"])
        self.assertTrue(app.setup_own_login(
            "rasel", "BlueRiverStone9!", "BlueRiverStone9!")["ok"])
        self.assertTrue(app.setup_done())
        rec = app.auth_record()
        self.assertNotIn("BlueRiverStone9!", str(rec))
        self.assertTrue(app.check_own_login("Rasel", "BlueRiverStone9!"))
        self.assertFalse(app.check_own_login("rasel", "wrongpassword"))
    def test_pages(self):
        setup = app._auth_page("setup")
        for tok in ("first-run setup", "Create own login",
                    "Continue without own login"):
            self.assertIn(tok, setup)
        self.assertIn("Sign in", app._auth_page("login"))

if __name__ == "__main__":
    unittest.main()
