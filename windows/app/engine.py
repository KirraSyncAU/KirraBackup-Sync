"""KirraBackup Windows — backup engine (sample, real local copy + rclone).

Safe defaults: incremental copy never deletes at the destination.
Mirror (rclone sync / delete extras) only when a job explicitly sets
mode="mirror" AND confirm_mirror=true.
"""
import hashlib, json, os, re, shutil, subprocess, time
from datetime import datetime, timedelta
from pathlib import Path

VERSION = "0.1.1"

def home_dir():
    env = os.environ.get("KIRRABACKUP_HOME")
    if env: return Path(env)
    if os.name == "nt":
        return Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "KirraBackup"
    return Path.home() / ".kirrabackup"

def default_config():
    return {"mode": "standalone",  # standalone | kirranas
            "device_name": os.environ.get("COMPUTERNAME", "this-pc"),
            "kirranas_url": "", "kirranas_token": "",
            "theme": "purple", "jobs": []}

def load_json(path, fallback):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception: return fallback

def save_json(path, data):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(p)

class Store:
    def __init__(self, root=None):
        self.root = Path(root) if root else home_dir()
        self.config_path = self.root / "config.json"
        self.state_path = self.root / "state.json"
        self.config = {**default_config(), **load_json(self.config_path, {})}
        self.state = load_json(self.state_path, {"jobs": {}, "agent_actions": []})
    def save_config(self): save_json(self.config_path, self.config)
    def save_state(self): save_json(self.state_path, self.state)
    def log(self, headline, detail="", status="done"):
        self.state.setdefault("agent_actions", []).insert(0, {
            "time": datetime.now().isoformat(timespec="seconds"),
            "headline": headline, "detail": detail, "status": status})
        self.state["agent_actions"] = self.state["agent_actions"][:200]
        self.save_state()

def next_run(job, after=None):
    after = after or datetime.now()
    sched = job.get("schedule", "manual")
    if sched == "manual" or not job.get("enabled", True): return None
    if sched == "interval":
        return after + timedelta(minutes=max(5, int(job.get("interval_minutes", 60))))
    hh, mm = (job.get("time", "02:00").split(":") + ["0"])[:2]
    cand = after.replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
    if sched == "daily":
        return cand if cand > after else cand + timedelta(days=1)
    if sched == "weekly":
        cand += timedelta(days=(int(job.get("weekday", 6)) - cand.weekday()) % 7)
        return cand if cand > after else cand + timedelta(days=7)
    if sched == "hourly":
        return after.replace(minute=int(mm), second=0, microsecond=0) + timedelta(hours=1)
    return None

def is_due(job, job_state, now=None):
    now = now or datetime.now()
    if not job.get("enabled", True) or job.get("schedule", "manual") == "manual": return False
    nxt = job_state.get("next_run")
    if nxt:
        try: return datetime.fromisoformat(nxt) <= now
        except Exception: return False
    return True  # enabled scheduled job never ran: run once, then schedule

def rclone_path():
    return shutil.which("rclone") or shutil.which("rclone.exe")

def build_rclone_cmd(job, dry_run=False, exe=None):
    exe = exe or rclone_path() or "rclone"
    mode = job.get("mode", "incremental")
    dest = job["destination"]
    if mode == "full":
        dest = dest.rstrip("/\\") + "/" + datetime.now().strftime("%Y-%m-%d_%H%M")
    if mode == "mirror":
        if not job.get("confirm_mirror"):
            raise ValueError("Mirror deletes extras at destination — tick confirm_mirror first.")
        verb = "sync"
    else:
        verb = "copy"  # never deletes
    cmd = [exe, verb, job["source"], dest, "--progress", "--stats=1s",
           "--stats-one-line", "--transfers", str(job.get("transfers", 4))]
    if job.get("bwlimit"): cmd += ["--bwlimit", str(job["bwlimit"])]
    if job.get("checksum"): cmd += ["--checksum"]
    for pat in job.get("exclude", []): cmd += ["--exclude", pat]
    if dry_run: cmd += ["--dry-run"]
    return cmd

_PCT = re.compile(r"(\d{1,3})%")
def run_rclone(job, dry_run, progress):
    cmd = build_rclone_cmd(job, dry_run)
    progress(0, "Starting rclone…", " ".join(cmd))
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    tail = []
    for line in proc.stdout:
        line = line.strip(); tail.append(line); tail = tail[-20:]
        m = _PCT.search(line)
        if m: progress(min(99, int(m.group(1))), line[:160])
    rc = proc.wait()
    if rc != 0: raise RuntimeError(f"rclone exited {rc}: " + " | ".join(tail[-3:]))
    return {"engine": "rclone", "command": " ".join(cmd)}

def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def run_builtin(job, dry_run, progress):
    """Local-folder engine when rclone is absent. Incremental, no deletes."""
    src, dst = Path(job["source"]), Path(job["destination"])
    if job.get("mode") == "full":
        dst = dst / datetime.now().strftime("%Y-%m-%d_%H%M")
    if job.get("mode") == "mirror" and not job.get("confirm_mirror"):
        raise ValueError("Mirror deletes extras at destination — tick confirm_mirror first.")
    if not src.exists(): raise FileNotFoundError(f"Source not found: {src}")
    files = [p for p in src.rglob("*") if p.is_file()] if src.is_dir() else [src]
    copied = skipped = nbytes = 0
    for i, p in enumerate(files, 1):
        rel = p.relative_to(src) if src.is_dir() else Path(p.name)
        target = dst / rel
        same = target.exists() and target.stat().st_size == p.stat().st_size and (
            _sha256(p) == _sha256(target) if job.get("checksum")
            else abs(target.stat().st_mtime - p.stat().st_mtime) < 2)
        if same: skipped += 1
        else:
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, target)
            copied += 1; nbytes += p.stat().st_size
        progress(int(i * 100 / max(1, len(files))), str(rel))
    deleted = 0
    if job.get("mode") == "mirror" and src.is_dir() and dst.exists():
        keep = {(p.relative_to(src)).as_posix() for p in files}
        for p in sorted(dst.rglob("*"), reverse=True):
            if p.is_file() and p.relative_to(dst).as_posix() not in keep:
                if not dry_run: p.unlink()
                deleted += 1
    return {"engine": "builtin", "files_copied": copied, "files_skipped": skipped,
            "bytes": nbytes, "deleted": deleted}

def is_remote(path):
    return bool(re.match(r"^[A-Za-z0-9_-]+:", str(path))) and not re.match(r"^[A-Za-z]:[\\/]", str(path))

def run_job(store, job, dry_run=False, progress=None):
    progress = progress or (lambda pct, msg="", detail="": None)
    use = job.get("use_rclone", "auto")
    if use == "always" or (use == "auto" and (rclone_path() and (
            is_remote(job["source"]) or is_remote(job["destination"])))):
        result = run_rclone(job, dry_run, progress)
    elif use == "auto" and rclone_path() and job.get("prefer_rclone"):
        result = run_rclone(job, dry_run, progress)
    else:
        result = run_builtin(job, dry_run, progress)
    progress(100, "Done")
    return result
