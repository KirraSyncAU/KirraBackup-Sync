"""Local dashboard page (127.0.0.1 only). Same layout in demo/index.html."""
HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KirraBackup</title><style>
:root{--bg:#17102b;--card:#241845;--text:#f4f0ff;--muted:#bdb2e8;--accent:#a78bfa;--ok:#4ade80;--warn:#fbbf24}
body[data-theme=white]{--bg:#f6f6fb;--card:#fff;--text:#1c1830;--muted:#5b5570;--accent:#7c3aed}
body[data-theme=kirra]{--bg:#faf9ff;--card:#fff;--text:#211a3d;--muted:#655d85;--accent:#7c3aed}
body[data-theme=midnight]{--bg:#070b16;--card:#101a2e;--text:#e8eefc;--muted:#93a4c4;--accent:#60a5fa}
body[data-theme=ocean]{--bg:#04202b;--card:#0a3442;--text:#e6fbff;--muted:#9fd3de;--accent:#22d3ee}
*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,system-ui,sans-serif;background:var(--bg);color:var(--text)}
header{display:flex;gap:12px;align-items:center;padding:14px 20px;flex-wrap:wrap}
h1{font-size:22px;margin:0}.sub{color:var(--muted);font-size:13px}
main{padding:0 20px 90px;display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.card{background:var(--card);border-radius:14px;padding:16px}
.bar{height:12px;background:#0004;border-radius:8px;overflow:hidden}.bar i{display:block;height:100%;background:var(--accent);transition:width .4s}
button,select,input{background:#0003;color:var(--text);border:1px solid var(--accent);border-radius:8px;padding:7px 10px;margin:2px}
input{width:100%}label{font-size:12px;color:var(--muted)}
.pathrow{display:flex;gap:4px}.pathrow input{flex:1}.pathrow button{white-space:nowrap}
#picker{position:fixed;inset:0;background:#000a;display:none;align-items:center;justify-content:center;z-index:99}
#picker .box{background:var(--card);color:var(--text);border:1px solid var(--accent);border-radius:14px;width:min(680px,94vw);max-height:86vh;overflow:auto;padding:16px}
.entry{display:block;width:100%;text-align:left;margin:2px 0}
.ok{color:var(--ok)}.warn{color:var(--warn)}.muted{color:var(--muted);font-size:13px}
#dock{position:fixed;right:16px;bottom:16px;background:var(--card);border:1px solid var(--accent);
border-radius:999px;padding:8px 14px;display:flex;gap:10px}
</style></head><body>
<header><div><h1>💾 KirraBackup</h1><div class="sub" id="mode">Standalone on this PC — no VM, LXC or KirraNAS needed</div></div>
<span style="flex:1"></span><label>Theme <select id="theme">
<option value="purple">🟣 Purple</option><option value="white">⚪ White</option>
<option value="kirra">◻ Kirra</option><option value="midnight">🌙 Midnight</option>
<option value="ocean">🌊 Ocean</option></select></label></header>
<main>
<section class="card"><h2>Backup jobs</h2><div id="jobs">Loading…</div></section>
<section class="card"><h2>Add job</h2>
<label>Name<input id="jname" placeholder="Documents to NAS"></label>
<label>Source folder / file / rclone remote</label><div class="pathrow"><input id="jsrc" placeholder="C:\Users\Me\Documents"><button type="button" onclick="openBrowse('jsrc')">📁 Browse…</button></div>
<label>Destination folder / rclone remote</label><div class="pathrow"><input id="jdst" placeholder="\\NAS\backup\pc  or  remote:bucket/pc"><button type="button" onclick="openBrowse('jdst')">📁 Browse…</button></div>
<p class="muted">Browse picks a folder or file on this PC / network share. rclone remotes (remote:path) can still be typed.</p>
<label>Mode <select id="jmode"><option value="incremental">Incremental — never deletes (recommended)</option>
<option value="full">Full dated snapshot</option><option value="mirror">Mirror — deletes extras (confirm)</option></select></label>
<label>Schedule <select id="jsched"><option value="daily">Daily</option><option value="hourly">Hourly</option>
<option value="weekly">Weekly</option><option value="interval">Every N minutes</option>
<option value="manual">Manual only</option></select></label>
<label>Time<input id="jtime" type="time" value="02:00"></label>
<button onclick="addJob()">＋ Add job</button>
<p class="muted">Engine: rclone when available (remotes, cloud, SFTP/S3), built-in safe copy for local folders. Incremental never deletes.</p></section>
<section class="card"><h2>Mode: standalone or KirraNAS agent</h2>
<p class="muted">Standalone: this PC backs itself up — service + schedule + this dashboard, nothing else running.
KirraNAS agent: same app, plus it reports jobs/progress to your KirraNAS portal (sample heartbeat).</p>
<label>KirraNAS address<input id="nasurl" placeholder="http://kirranas.local:8768"></label>
<button onclick="setMode('standalone')">Use standalone</button>
<button onclick="setMode('kirranas')">Connect to KirraNAS</button>
<div id="engine" class="muted"></div></section>
<section class="card"><h2>⭐ Agent Actions</h2><div id="actions"></div></section>
</main>
<div id="picker"><div class="box"><h2>📁 Choose folder or file</h2>
<div class="pathrow"><input id="pickpath"><button onclick="loadBrowse(document.getElementById('pickpath').value)">Go</button></div>
<div id="picklist"></div><p><button onclick="pickCurrent()">✔ Use this folder</button>
<button onclick="newFolder()">＋ New folder here</button>
<button onclick="document.getElementById('picker').style.display='none'">Cancel</button></p></div></div>
<div id="dock"><span id="dockstatus">⚠ 0</span><button onclick="scrollTo({top:0,behavior:'smooth'})">↑ Top</button></div>
<script>
const $=id=>document.getElementById(id);
const saved=localStorage.getItem('kirrabackup-theme');if(saved){document.body.dataset.theme=saved;$('theme').value=saved}
$('theme').onchange=e=>{document.body.dataset.theme=e.target.value;localStorage.setItem('kirrabackup-theme',e.target.value)};
async function api(p,body){const r=await fetch(p,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});return r.json()}
async function refresh(){try{const s=await api('/api/state');
 $('mode').textContent=s.config.mode==='kirranas'?'KirraNAS agent mode — reporting to '+(s.config.kirranas_url||'KirraNAS'):'Standalone on this PC — no VM, LXC or KirraNAS needed';
 $('engine').textContent='rclone: '+(s.rclone||'not found — built-in copy engine for local folders')+' · service: '+(s.service?'running':'dashboard only');
 $('jobs').innerHTML=s.config.jobs.length?s.config.jobs.map(j=>{const st=s.state.jobs[j.id]||{};
  return `<div class="card"><b>${j.name}</b> <span class="muted">${j.mode} · ${j.schedule} ${j.time||''}</span>
  <div class="muted">${j.source} → ${j.destination}</div>
  <div class="bar"><i style="width:${st.progress||0}%"></i></div>
  <div class="muted">${st.status||'idle'} ${st.progress||0}% ${st.current||''}<br>Last: ${st.last_run||'never'} ${st.result||''}<br>Next: ${st.next_run||'—'}</div>
  <button onclick="run('${j.id}',0)">▶ Run now</button><button onclick="run('${j.id}',1)">Dry-run</button>
  <button onclick="toggle('${j.id}')">${j.enabled===false?'Resume':'Pause'}</button></div>`}).join(''):'No jobs yet — add one.';
 $('actions').innerHTML=(s.state.agent_actions||[]).slice(0,20).map(a=>`<p><b>${a.headline}</b><br><span class="muted">${a.time} · ${a.status} ${a.detail||''}</span></p>`).join('')||'Nothing yet.';
}catch(e){$('jobs').textContent='Service not reachable — start KirraBackup service.'}}
async function run(id,dry){await api('/api/run',{id,dry:!!dry});refresh()}
async function toggle(id){await api('/api/toggle',{id});refresh()}
async function addJob(){await api('/api/jobs',{name:$('jname').value,source:$('jsrc').value,destination:$('jdst').value,
 mode:$('jmode').value,schedule:$('jsched').value,time:$('jtime').value,confirm_mirror:$('jmode').value==='mirror'&&confirm('Mirror DELETES extras at destination. Continue?')});refresh()}
async function setMode(m){await api('/api/mode',{mode:m,kirranas_url:$('nasurl').value});refresh()}

let pickTarget=null,pickDir='';
async function openBrowse(id){pickTarget=id;$('picker').style.display='flex';
 await loadBrowse($(id).value||'')}
async function loadBrowse(path){const r=await api('/api/browse',{path:path||''});
 if(r.error){$('picklist').innerHTML='<p class="warn">'+r.error+'</p>';return}
 pickDir=r.path||'';$('pickpath').value=pickDir;
 let h=r.parent!==null&&r.parent!==undefined?`<button class="entry" onclick="loadBrowse(${JSON.stringify(r.parent)})">⬆ .. (up)</button>`:'';
 h+=(r.entries||[]).map(e=>e.dir
  ?`<button class="entry" onclick="loadBrowse(${JSON.stringify(e.path)})">📁 ${e.name}</button>`
  :`<button class="entry" onclick="pickFile(${JSON.stringify(e.path)})">📄 ${e.name}</button>`).join('');
 $('picklist').innerHTML=h||'<p class="muted">Empty folder.</p>'}
function pickFile(path){$(pickTarget).value=path;$('picker').style.display='none'}
function pickCurrent(){if(pickDir){$(pickTarget).value=pickDir;$('picker').style.display='none'}}
async function newFolder(){const name=prompt('New folder name');if(!name||!pickDir)return;
 const r=await api('/api/mkdir',{parent:pickDir,name});
 if(r.error)alert(r.error);else loadBrowse(r.path)}
refresh();setInterval(refresh,2000);
</script></body></html>"""
