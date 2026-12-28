"""KirraBackup Windows service + local dashboard (sample).

Runs with no VM/LXC/KirraNAS: a Windows service (or Scheduled Task)
runs the scheduler; the dashboard is served on 127.0.0.1:8766 only and
the tray/GUI just opens it. Standalone by default; KirraNAS agent mode
additionally sends a sample heartbeat to the KirraNAS portal.
"""
import argparse, json, os, socket, string, subprocess, threading, time, urllib.request, uuid, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from engine import Store, VERSION, is_due, next_run, rclone_path, run_job
from dashboard import HTML

PORT = 8766
store = Store()
running = set()
service_mode = False

def job_state(jid):
    return store.state.setdefault("jobs", {}).setdefault(jid, {"status": "idle", "progress": 0})

def heartbeat():
    cfg = store.config
    if cfg.get("mode") != "kirranas" or not cfg.get("kirranas_url"): return
    payload = json.dumps({"app": "kirrabackup", "version": VERSION,
        "device": cfg.get("device_name"), "jobs": store.state.get("jobs", {})}).encode()
    req = urllib.request.Request(cfg["kirranas_url"].rstrip("/") + "/api/agent/backup-heartbeat",
        data=payload, headers={"Content-Type": "application/json",
        "Authorization": "Bearer " + cfg.get("kirranas_token", "")})
    try: urllib.request.urlopen(req, timeout=5)
    except Exception as e:  # never block a backup on reporting
        store.log("KirraNAS heartbeat failed (backup unaffected)", str(e), "warning")

def execute(job, dry=False):
    jid = job["id"]
    if jid in running: return
    running.add(jid); st = job_state(jid)
    st.update(status="dry-run" if dry else "running", progress=0, current="Starting…")
    store.save_state()
    def progress(pct, msg="", detail=""):
        st.update(progress=pct, current=msg); store.save_state()
    try:
        result = run_job(store, job, dry, progress)
        st.update(status="idle", progress=100, current="Done",
                  last_run=datetime.now().isoformat(timespec="seconds"),
                  result=("Dry-run OK — nothing copied. " if dry else "OK. ") +
                         json.dumps(result)[:300])
        nxt = next_run(job); st["next_run"] = nxt.isoformat(timespec="seconds") if nxt else None
        store.log(f"{'Dry-run' if dry else 'Backup'} finished: {job['name']}",
                  st["result"])
    except Exception as e:
        st.update(status="error", result=str(e))
        store.log(f"Backup needs attention: {job['name']}", str(e), "error")
    finally:
        running.discard(jid); store.save_state(); heartbeat()

def scheduler():
    while True:
        for job in list(store.config.get("jobs", [])):
            st = job_state(job["id"])
            if job["id"] not in running and is_due(job, st):
                threading.Thread(target=execute, args=(job,), daemon=True).start()
        time.sleep(20)

def browse(path):
    """Folder/file picker listing (dashboard is 127.0.0.1-only)."""
    if not path:
        entries=[{"name":str(Path.home()),"path":str(Path.home()),"dir":True}]
        for d in string.ascii_uppercase:
            root=f"{d}:\\"
            if os.path.exists(root): entries.append({"name":root,"path":root,"dir":True})
        return {"path":"","parent":None,"entries":entries}
    p=Path(path)
    if p.is_file(): p=p.parent
    if not p.is_dir(): return {"error":f"Not found or no access: {path}"}
    entries=[]
    try:
        for child in sorted(p.iterdir(),key=lambda x:(not x.is_dir(),x.name.lower())):
            try: entries.append({"name":child.name,"path":str(child),"dir":child.is_dir()})
            except OSError: pass
    except OSError as e: return {"error":str(e)}
    parent=str(p.parent) if str(p.parent)!=str(p) else ""
    return {"path":str(p),"parent":parent,"entries":entries[:500]}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/api/state":
            cfg = dict(store.config); cfg["kirranas_token"] = "***" if cfg.get("kirranas_token") else ""
            self.send_json({"config": cfg, "state": store.state,
                            "rclone": rclone_path(), "service": service_mode,
                            "version": VERSION})
        else:
            body = HTML.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path == "/api/jobs":
            job = {"id": uuid.uuid4().hex[:8], "enabled": True, "use_rclone": "auto", **data}
            if job.get("mode") == "mirror" and not job.get("confirm_mirror"):
                return self.send_json({"error": "Mirror needs explicit confirmation."})
            store.config.setdefault("jobs", []).append(job); store.save_config()
            nxt = next_run(job); job_state(job["id"])["next_run"] = \
                nxt.isoformat(timespec="seconds") if nxt else None
            store.log(f"Job added: {job.get('name','job')}",
                      f"{job.get('source')} -> {job.get('destination')}")
        elif self.path == "/api/run":
            job = next((j for j in store.config["jobs"] if j["id"] == data.get("id")), None)
            if job: threading.Thread(target=execute, args=(job, bool(data.get("dry"))),
                                      daemon=True).start()
        elif self.path == "/api/toggle":
            for j in store.config["jobs"]:
                if j["id"] == data.get("id"): j["enabled"] = not j.get("enabled", True)
            store.save_config()
        elif self.path == "/api/browse":
            return self.send_json(browse(data.get("path","")))
        elif self.path == "/api/mkdir":
            parent=Path(data.get("parent","")); name=(data.get("name") or "").strip()
            if not parent.is_dir() or not name or any(c in name for c in '/\\:*?"<>|'):
                return self.send_json({"error":"Invalid folder name or parent."})
            target=parent/name
            try: target.mkdir(exist_ok=False)
            except OSError as e: return self.send_json({"error":str(e)})
            return self.send_json({"ok":True,"path":str(target)})
        elif self.path == "/api/mode":
            store.config["mode"] = data.get("mode", "standalone")
            if data.get("kirranas_url"): store.config["kirranas_url"] = data["kirranas_url"]
            store.save_config(); heartbeat()
            store.log(f"Mode set: {store.config['mode']}")
        self.send_json({"ok": True})

def main():
    global service_mode
    ap = argparse.ArgumentParser(description="KirraBackup Windows (sample)")
    ap.add_argument("--service", action="store_true", help="run scheduler+dashboard (Windows service / Scheduled Task)")
    ap.add_argument("--open", action="store_true", help="open dashboard in browser")
    ap.add_argument("--once", action="store_true", help="run due jobs once and exit")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--port", type=int, default=PORT)
    args = ap.parse_args()
    service_mode = args.service
    if args.once:
        for job in store.config.get("jobs", []):
            if is_due(job, job_state(job["id"])) or args.dry_run: execute(job, args.dry_run)
        return
    if args.open:
        # Dashboard shortcut only: the background service serves the page.
        # Never leave a console/server copy running from a shortcut click.
        url = f"http://127.0.0.1:{args.port}/"
        try:
            with socket.create_connection(("127.0.0.1", args.port), timeout=1): pass
        except OSError:
            # Service not up (e.g. portable run): start it detached, hidden.
            kw = {}
            if os.name == "nt":
                kw["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
            subprocess.Popen([sys.executable, "--service", "--port", str(args.port)]
                             if getattr(sys, "frozen", False) else
                             [sys.executable, os.path.abspath(__file__), "--service", "--port", str(args.port)],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, close_fds=True, **kw)
            for _ in range(30):
                try:
                    with socket.create_connection(("127.0.0.1", args.port), timeout=1): break
                except OSError: time.sleep(0.5)
        webbrowser.open(url); return
    threading.Thread(target=scheduler, daemon=True).start()
    # No print(): the exe is built windowed (--noconsole); logs go to Agent Actions.
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()

if __name__ == "__main__":
    main()
