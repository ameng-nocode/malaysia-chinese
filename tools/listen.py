"""Listen to the queue, one video at a time: get the audio, turn it into text on this PC, delete the audio, keep comments without names.
Usage: listen.py --until 07:15 [--max-min 15] [--limit 0]   ->  raw/asr/<id>.json, raw/meta/<id>.json, raw/listen.log"""
import argparse,datetime,glob,json,os,subprocess,sys,time,numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ap=argparse.ArgumentParser(); ap.add_argument("--until",required=True); ap.add_argument("--max-min",type=float,default=15); ap.add_argument("--limit",type=int,default=0); ap.add_argument("--threads",type=int,default=8); ap.add_argument("--mask",default="FFFF"); a=ap.parse_args()
if os.name=="nt":
    import ctypes; k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; k.SetProcessAffinityMask(ctypes.c_void_p(k.GetCurrentProcess()),ctypes.c_size_t(int(a.mask,16)))  # stay on the big cores, leave the rest free
from faster_whisper import WhisperModel, BatchedInferencePipeline
end=datetime.datetime.combine(datetime.date.today(),datetime.time.fromisoformat(a.until))
def log(*x):
    s=time.strftime("%H:%M:%S ")+" ".join(map(str,x)); print(s,flush=True); open("raw/listen.log","a",encoding="utf-8").write(s+"\n")
M=BatchedInferencePipeline(WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=a.threads,local_files_only=True))
PROMPT="以下是马来西亚华人的日常对话，用简体中文写。"   # no sample words here: they would leak into the text as false proof
def fetch(v):
    os.makedirs("raw/tmp",exist_ok=True)
    for t in range(3):
        r=subprocess.run(["yt-dlp","-f","ba[ext=m4a]/ba","--no-warnings","--write-info-json","--write-comments","--extractor-args","youtube:max_comments=200,200,0,0;comment_sort=top","-o","raw/tmp/%(id)s.%(ext)s","https://www.youtube.com/watch?v="+v["id"]],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=600)
        f=[x for x in glob.glob(f"raw/tmp/{glob.escape(v['id'])}.*") if x.endswith((".m4a",".webm",".mp4",".opus"))]
        if f: return f[0]
        if "429" in r.stderr: log("429, wait 15 min"); time.sleep(900); continue
        log("skip",v["id"],r.stderr.strip()[-160:]); return None
def clean(v):
    p=f"raw/tmp/{v['id']}.info.json"
    if not os.path.exists(p): return
    d=json.load(open(p,encoding="utf-8")); os.remove(p)
    json.dump({**v,"desc":d.get("description"),"date":d.get("upload_date"),"comments":[{"t":c.get("text"),"likes":c.get("like_count")} for c in d.get("comments") or []]},open(f"raw/meta/{v['id']}.json","w",encoding="utf-8"),ensure_ascii=False)
n=0
while datetime.datetime.now()<end:
    q=[json.loads(l) for l in open("raw/queue.jsonl",encoding="utf-8")]   # read again each time: new videos can be added while running
    bad=set(open("raw/bad.txt").read().split()) if os.path.exists("raw/bad.txt") else set()
    v=next((x for x in q if x["id"] not in bad and not os.path.exists(f"raw/asr/{x['id']}.json")),None)
    if not v or (a.limit and n>=a.limit): break
    t0=time.time()
    try:
        f=fetch(v); clean(v)
        if not f: open("raw/bad.txt","a").write(v["id"]+"\n"); time.sleep(10); continue
        off=60 if v["dur"]>a.max_min*60+90 else 0
        x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(off),"-t",str(a.max_min*60),"-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,"<f4")
        os.remove(f); t1=time.time()
        S,info=M.transcribe(x,language="zh",initial_prompt=PROMPT,beam_size=1,temperature=[0.0,0.4],batch_size=4,without_timestamps=False,vad_filter=True)
        seg=[{"s":round(s.start+off,1),"e":round(s.end+off,1),"t":s.text.strip(),"p":round(float(np.exp(s.avg_logprob)),2)} for s in S]
        json.dump({**v,"heard_s":round(len(x)/16000),"speech_s":round(info.duration_after_vad),"seg":seg},open(f"raw/asr/{v['id']}.json","w",encoding="utf-8"),ensure_ascii=False)
        n+=1; log("ok",v["id"],v["channel"],f"{len(x)/960000:.1f} min audio, listen {time.time()-t1:.0f}s, get {t1-t0:.0f}s,",sum(len(s['t']) for s in seg),"chars")
        time.sleep(8)
    except Exception as e:
        log("error",v["id"],repr(e)[:200]); open("raw/bad.txt","a").write(v["id"]+"\n"); time.sleep(20)
log("stopped, done this run:",n)
