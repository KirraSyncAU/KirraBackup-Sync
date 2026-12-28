import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
os.environ["KIRRABACKUP_HOME"] = tempfile.mkdtemp()
from engine import Store, build_rclone_cmd, is_due, next_run, run_job

def main():
    tmp = Path(tempfile.mkdtemp()); src, dst = tmp/"src", tmp/"dst"
    (src/"sub").mkdir(parents=True); (src/"a.txt").write_text("hello")
    (src/"sub"/"b.txt").write_text("world!")
    dst.mkdir(); (dst/"keep.txt").write_text("do not delete")
    store = Store(tmp/"home")
    job = {"id":"1","name":"t","source":str(src),"destination":str(dst),
           "mode":"incremental","schedule":"daily","time":"02:00","use_rclone":"never"}
    seen=[]; r=run_job(store,job,True,lambda p,m="",d="":seen.append(p))
    assert r["files_copied"]==2 and not (dst/"a.txt").exists(), "dry-run copies nothing"
    r=run_job(store,job,False)
    assert (dst/"a.txt").read_text()=="hello" and (dst/"keep.txt").exists(), "incremental, no delete"
    r=run_job(store,job,False); assert r["files_skipped"]==2, "second run skips unchanged"
    # mirror guard
    try:
        build_rclone_cmd({**job,"mode":"mirror"}, exe="rclone"); assert False
    except ValueError: pass
    cmd=build_rclone_cmd({**job,"mode":"mirror","confirm_mirror":True,
                          "destination":"remote:bucket/pc"}, exe="rclone")
    assert cmd[1]=="sync" and "--progress" in cmd
    cmd=build_rclone_cmd({**job,"destination":"remote:bucket/pc"}, exe="rclone")
    assert cmd[1]=="copy", "incremental rclone = copy, never sync/delete"
    assert next_run(job) is not None and is_due(job,{})
    assert not is_due({**job,"schedule":"manual"}, {})
    print("3/3 pass: dry-run, incremental no-delete+skip, mirror guard + schedule")

if __name__=="__main__": main()
