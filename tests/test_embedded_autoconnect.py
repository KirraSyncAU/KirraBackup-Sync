"""Embedded in KirraNAS: this NAS auto-connects, no secret paste.
Standalone (no env) stays manual. Rasel, 30 Dec 2026."""
import importlib, os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["KIRRABACKUP_HOME"] = tempfile.mkdtemp()
import kirrabackup_service as svc

class EmbeddedAutoConnect(unittest.TestCase):
    def setUp(self):
        svc.store.config = {"servers": [], "jobs": [], "sync_pairs": []}
        svc.store.save_config = lambda: None
        svc.store.log = lambda *a, **k: None
        for k in ("KIRRABACKUP_EMBEDDED_NAS_URL", "KIRRABACKUP_EMBEDDED_NAS_NAME"):
            os.environ.pop(k, None)

    def test_standalone_no_auto_server(self):
        self.assertIsNone(svc.embedded_nas())
        self.assertEqual(svc.servers(), [])

    def test_embedded_auto_registers_connected_no_token(self):
        os.environ["KIRRABACKUP_EMBEDDED_NAS_URL"] = "https://192.168.11.23:8768"
        os.environ["KIRRABACKUP_EMBEDDED_NAS_NAME"] = "kirranas-lxc"
        lst = svc.servers()
        self.assertEqual(len(lst), 1)
        s = lst[0]
        self.assertEqual(s["id"], "this-kirranas")
        self.assertEqual(s["name"], "This KirraNAS (kirranas-lxc)")
        self.assertEqual(s["status"], "connected")
        self.assertTrue(s["embedded"]); self.assertEqual(s["token"], "")
        svc.servers(); svc.servers()  # idempotent, no duplicates
        self.assertEqual(len(svc.store.config["servers"]), 1)
        ok, msg = svc.test_server(s)
        self.assertTrue(ok); self.assertIn("auto-connected", msg)

    def test_manual_other_nas_kept_embedded_first(self):
        svc.store.config["servers"] = [{"id": "abc", "name": "Parents NAS",
            "url": "https://192.168.11.50:8768", "token": "x", "status": "connected"}]
        os.environ["KIRRABACKUP_EMBEDDED_NAS_URL"] = "https://192.168.11.23:8768"
        os.environ["KIRRABACKUP_EMBEDDED_NAS_NAME"] = "kirranas-lxc"
        lst = svc.servers()
        self.assertEqual([s["id"] for s in lst], ["this-kirranas", "abc"])
        # address change refreshes in place
        os.environ["KIRRABACKUP_EMBEDDED_NAS_URL"] = "https://192.168.11.24:8768"
        svc.servers()
        self.assertEqual(lst[0]["url"], "https://192.168.11.24:8768")
        self.assertEqual(len(lst), 2)

    def test_embedded_marker_without_env(self):
        # KirraNAS embed before env provisioning: wrapper config
        # marker + OIDC issuer still auto-connects.
        svc.store.config["kirranas_embedded"] = "0.3.8"
        os.environ["KIRRABACKUP_OIDC_ISSUER"] = "https://192.168.11.23:8768"
        try:
            lst = svc.servers()
        finally:
            os.environ.pop("KIRRABACKUP_OIDC_ISSUER", None)
        self.assertEqual(lst[0]["url"], "https://192.168.11.23:8768")
        self.assertEqual(lst[0]["status"], "connected")

    def test_dashboard_shows_auto_connected(self):
        html = Path(svc.__file__).with_name("dashboard.py").read_text()
        self.assertIn("auto-connected, no secret key needed", html)
        self.assertIn("embeddednote", html)
        self.assertIn("x.embedded?'':", html)  # no disconnect/edit/delete

if __name__ == "__main__":
    unittest.main()
