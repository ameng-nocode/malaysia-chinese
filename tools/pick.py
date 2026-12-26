"""Take a few videos of each chosen channel into the queue. Text only. Usage: pick.py N < lines 'channel_id|name|area|kind' -> raw/queue.jsonl"""
import subprocess,json,sys,os
from concurrent.futures import ThreadPoolExecutor
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8")
N=int(sys.argv[1]); have=set()
if os.path.exists("raw/queue.jsonl"): have={json.loads(l)["id"] for l in open("raw/queue.jsonl",encoding="utf-8")}
rows=[l.strip().split("|") for l in sys.stdin if l.count("|")>=3]
def go(r):
    try: x=subprocess.run(["yt-dlp",f"https://www.youtube.com/channel/{r[0]}/videos","--flat-playlist","--playlist-end","40","--no-warnings","-j"],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=40)
    except subprocess.TimeoutExpired: return r,[]
    return r,[json.loads(l) for l in x.stdout.splitlines() if l.startswith("{")]
out=[]
with ThreadPoolExecutor(3) as p:
    for r,v in p.map(go,rows):
        ok=[d for d in v if 240<=(d.get("duration") or 0)<=6000 and d["id"] not in have]
        ok.sort(key=lambda d:-(d.get("view_count") or 0)); ok=ok[:N]
        print(r[1],"|",len(v),"listed |",len(ok),"picked |"," / ".join((d["title"] or "")[:28] for d in ok))
        for i,d in enumerate(ok): out.append((i,dict(id=d["id"],title=d["title"],dur=d["duration"],views=d.get("view_count"),channel=r[1],channel_id=r[0],area=r[2],kind=r[3])))
out.sort(key=lambda t:t[0])   # first video of every channel first, so an early stop still covers all channels
with open("raw/queue.jsonl","a",encoding="utf-8") as o:
    for _,d in out: o.write(json.dumps(d,ensure_ascii=False)+"\n")
print("added",len(out))
