"""Read the list of video titles of each channel, one light request per channel. -> raw/titles/<channel_id>.json
Usage: titles.py [--per 400] [--until 07:15]   (channels from raw/ch*.txt: channel_id|name|area|kind)"""
import argparse,datetime,glob,json,os,subprocess,sys,time
sys.stdout.reconfigure(encoding="utf-8")
ap=argparse.ArgumentParser(); ap.add_argument("--per",type=int,default=400); ap.add_argument("--until",default="07:15"); a=ap.parse_args()
end=datetime.datetime.combine(datetime.date.today(),datetime.time.fromisoformat(a.until)); os.makedirs("raw/titles",exist_ok=True)
for f in sorted(glob.glob("raw/ch*.txt")):
    for l in open(f,encoding="utf-8"):
        p=[x.strip() for x in l.split("|")]
        if len(p)<2 or os.path.exists(f"raw/titles/{p[0]}.json"): continue
        if datetime.datetime.now()>end: sys.exit()
        r=subprocess.run(["yt-dlp","--flat-playlist","-I",f"1:{a.per}","--no-warnings","-J",f"https://www.youtube.com/channel/{p[0]}/videos"],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=300)
        if "429" in r.stderr: print("429, wait 15 min",flush=True); time.sleep(900); continue
        try: d=json.loads(r.stdout)
        except Exception: print("skip",p[1],r.stderr.strip()[-120:],flush=True); time.sleep(8); continue
        v=[{"id":e["id"],"title":e.get("title") or ""} for e in d.get("entries") or [] if e]
        json.dump({"channel":d.get("channel") or p[1],"videos":v},open(f"raw/titles/{p[0]}.json","w",encoding="utf-8"),ensure_ascii=False)
        print(time.strftime("%H:%M:%S"),p[1],len(v),"titles",flush=True); time.sleep(8)
