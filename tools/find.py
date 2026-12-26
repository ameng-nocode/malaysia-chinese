"""Search YouTube, list the channels behind the results. Text only, nothing is downloaded. -> raw/search.jsonl"""
import subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8")
Q=sys.argv[1:]
def go(q):
    r=subprocess.run(["yt-dlp",f"ytsearch15:{q}","--flat-playlist","--no-warnings","-j"],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=50)
    return q,[json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
ch={}
with open("raw/search.jsonl","a",encoding="utf-8") as o, ThreadPoolExecutor(3) as p:
    for q,v in p.map(go,Q):
        for d in v:
            e={k:d.get(k) for k in("id","title","channel","channel_id","duration","view_count")}; e["q"]=q
            o.write(json.dumps(e,ensure_ascii=False)+"\n"); ch.setdefault(e["channel"],[]).append(e)
for c,v in sorted(ch.items(),key=lambda x:-len(x[1])): print(f"{c} | {len(v)} | {v[0]['channel_id']} | "+" / ".join(f"{(x['title'] or '')[:26]}" for x in v[:2]))
