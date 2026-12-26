"""Collect public comments (text only, no names) from the most watched videos of every chosen channel. Slow on purpose.
Usage: comments.py --until 07:15 [--per 8]  -> raw/meta/<id>.json, raw/comments.log"""
import argparse,datetime,json,os,subprocess,sys,time,glob
sys.stdout.reconfigure(encoding="utf-8")
ap=argparse.ArgumentParser(); ap.add_argument("--until",required=True); ap.add_argument("--per",type=int,default=8); a=ap.parse_args()
end=datetime.datetime.combine(datetime.date.today(),datetime.time.fromisoformat(a.until))
def log(*x):
    s=time.strftime("%H:%M:%S ")+" ".join(map(str,x)); print(s,flush=True); open("raw/comments.log","a",encoding="utf-8").write(s+"\n")
def quiet():   # one YouTube request at a time: wait while listen.py is fetching
    for _ in range(60):
        if not glob.glob("raw/tmp/*"): return
        time.sleep(5)
def yt(args,to=150):
    quiet(); r=subprocess.run(["yt-dlp","--no-warnings",*args],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=to)
    if "429" in r.stderr: log("429, wait 15 min"); time.sleep(900)
    return r.stdout
ch=[]; seen=set()
for f in ("raw/ch1.txt","raw/ch2.txt","raw/ch3.txt"):
    if os.path.exists(f):
        for l in open(f,encoding="utf-8"):
            r=l.strip().split("|")
            if len(r)>3 and r[1]!="SYOK" and r[0] not in seen: seen.add(r[0]); ch.append(r)
plan=[]
if os.path.exists("raw/plan.json"): plan=json.load(open("raw/plan.json",encoding="utf-8"))
else:
    for r in ch:
        try: v=[json.loads(l) for l in yt([f"https://www.youtube.com/channel/{r[0]}/videos","--flat-playlist","--playlist-end","80","-j"],60).splitlines() if l.startswith("{")]
        except Exception as e: log("list error",r[1],repr(e)[:80]); continue
        v.sort(key=lambda d:-(d.get("view_count") or 0))
        plan+=[(i,dict(id=d["id"],title=d["title"],dur=d.get("duration"),views=d.get("view_count"),channel=r[1],channel_id=r[0],area=r[2],kind=r[3])) for i,d in enumerate(v[:a.per])]; time.sleep(3)
    plan.sort(key=lambda t:t[0]); json.dump(plan,open("raw/plan.json","w",encoding="utf-8"),ensure_ascii=False); log("plan",len(plan))
n=0
for _,v in plan:
    if datetime.datetime.now()>end: break
    p=f"raw/meta/{v['id']}.json"
    if os.path.exists(p): continue
    try:
        o=yt(["--skip-download","--write-comments","--extractor-args","youtube:max_comments=300,200,100,5;comment_sort=top","-J","https://www.youtube.com/watch?v="+v["id"]])
        d=json.loads(o); c=[{"t":x.get("text"),"likes":x.get("like_count")} for x in d.get("comments") or []]
        json.dump({**v,"desc":d.get("description"),"date":d.get("upload_date"),"comments":c},open(p,"w",encoding="utf-8"),ensure_ascii=False); n+=1; log(v["channel"],v["id"],len(c),"comments")
    except Exception as e: log("error",v["id"],repr(e)[:120])
    time.sleep(15)
log("stopped",n)
