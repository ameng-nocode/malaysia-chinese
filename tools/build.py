"""Find proof for every term in src/*.txt inside the real speech and comments (raw/), then write the public library.
No proof is ever typed by hand. Verified = found in at least 2 different channels.
-> data/terms.json, data/terms.csv, unproven.md, raw/evidence.json (private: the real lines, for checking)"""
import bisect,collections,csv,ctypes,glob,json,os,re,sys
sys.stdout.reconfigure(encoding="utf-8")
def simp(s):   # Traditional -> Simplified, with Windows itself; other systems keep the text as it is
    s="".join(ch for ch in s or "" if ord(ch)<0x10000)   # emoji are not needed here
    if os.name!="nt" or not s: return s
    f=ctypes.windll.kernel32.LCMapStringEx; b=ctypes.create_unicode_buffer(len(s)+1)
    n=f(ctypes.c_wchar_p("zh-CN"),0x02000000,ctypes.c_wchar_p(s),len(s),b,len(s)+1,None,None,None); return (b[:n] if n else s).replace("麽","么")
CJK=re.compile(r"[\u4e00-\u9fff]")
KEYS=["category","term","match","meaning","english","mainland","origin","use","region","example"]
LONG=re.compile(r"[a-z][a-z0-9'’,.&\-]*(?:[ ,.]+[a-z0-9'’,.&\-]+){5,}")
def clean(t):   # links, names and emoji codes are not speech; a whole English or Malay sentence is not a mixed-in word
    t=re.sub(r"https?\S+|www\.\S+|\S+\.(?:com|my|to|ly|be|ee)\b\S*|@\S+|:[a-z0-9_\-]+:"," ",simp(t).lower().replace("\n"," / "))
    t=re.sub(r"(.{1,8}?)\1{5,}",r"\1",t)   # the speech model sometimes repeats one word a hundred times
    return LONG.sub(" ~ ",t)
CANTO=set("唔嘅咗冇喺哋嗰佢㗎啲嚟咁睇嘢乜嗌攞搵揾俾畀噉嘥")   # two or more of these: the line is written Cantonese, not Malaysian Mandarin
FAKE=re.compile("简体中文|中文字幕|amara|请不吝点赞|明镜|订阅.*打赏|由.*社[群区]提供",re.I)   # lines the speech model invents when nobody speaks
def terms():
    out=[]
    for f in sorted(glob.glob("src/*.txt")):
        for n,l in enumerate(open(f,encoding="utf-8"),1):
            l=l.rstrip("\n")
            if not l.strip() or l.startswith("#"): continue
            p=[x.strip() for x in l.split(" | ")]
            if len(p)!=10: sys.exit(f"{f}:{n} has {len(p)} fields, needs 10")
            out.append(dict(zip(KEYS,p)))
    return out
B="(?:(?<![a-z0-9])(?=[a-z0-9])|(?<=[a-z0-9])(?![a-z0-9]))"   # word edge for Latin words that touch Chinese characters
def rx(t):
    m=t["match"]
    if m in("","-"): w=t["term"].lower(); m=re.escape(w) if CJK.search(w) else r"\b"+re.escape(w).replace("\\ "," ?")+r"\b"
    return re.compile(m.replace(r"\b",B),re.M)
def names(f): return [l.strip() for l in open(f,encoding="utf-8") if l.strip() and l[0]!="#"] if os.path.exists(f) else []
SKIP=names("src/not-malaysian.list"); SAME=[x.split(" = ") for x in names("src/same-channel.list")]
def out(ch): return any(ch.strip().lower().startswith(x.lower()) for x in SKIP)
def one(ch):   # one creator with two channels counts once
    c=simp(ch).strip().lower()
    return next((b for a,b in SAME if c.startswith(simp(a).lower())),ch.strip())
RUN=re.compile(r"[a-z0-9'&+.\-]+(?: +[a-z0-9'&+.\-]+)*")
def ok(m,t):   # an English or Malay word counts only as a word inside a Chinese sentence, not inside an English title or a name
    g=m.group(0)
    if CJK.search(g) or not re.search("[a-z]",g): return True
    a=b=0
    for r in RUN.finditer(t):
        if r.start()<=m.start()<r.end(): a,b=r.span(); break
    if len(t[a:b].split())>len(g.split())+2: return False
    L=t[:a].rstrip(" ,，"); R=t[b:].lstrip(" ,，"); return bool((L and CJK.match(L[-1])) or (R and CJK.match(R[0])))
CARE=re.compile("性|强奸|裸|淫|色情|屁|屌|妈的|他妈|操|死|杀|尸|毒|骗|诈|案|控|告|庭|罪|狱|警|炸|撞|丑闻|辱|骂|猪|狗|种族|宗教|回教|伊斯兰|穆斯林|清真寺|神庙|拆|元首|苏丹|agong|王室|首相|前首相|安华|纳吉|慕尤丁|马哈迪|哈迪|阿克玛|巫统|伊党|伊斯兰党|行动党|火箭|公正党|土团|马华|国阵|希盟|国盟|选举|大选|政治|政府|议员|部长|反对党|抵制|中国人|台独|支那|外劳|yb")   # such a line may prove a word, but it is not a link to show the public
CACHE="raw/lines.cache.json"
def read(f,kind):   # one raw file -> [channel, id, where, second, text]; kept in one cache file, so a new run opens only new files
    d=json.load(open(f,encoding="utf-8")); L=[]
    if kind=="asr":
        for x in d["seg"]:
            if not FAKE.search(x["t"]): L.append([d["channel"],d["id"],"speech",int(x["s"]),clean(x["t"])])
    elif kind=="meta":
        L.append([d["channel"],d["id"],"title",0,clean(d.get("title"))])
        for c in d["comments"]: L.append([d["channel"],d["id"],"comment",0,clean(c.get("t"))])
    else:   # titles the channel wrote itself
        for v in d["videos"]: L.append([d["channel"],v["id"],"title",0,clean(v["title"])])
    return [x for x in L if CJK.search(x[4]) and len(set(x[4])&CANTO)<2]   # an English or Malay word counts only inside a Chinese line
def corpus():
    try: K=json.load(open(CACHE,encoding="utf-8"))
    except Exception: K={}
    R=[]; new=False; have=set()
    for kind in("asr","meta","titles"):
        for e in sorted(os.scandir("raw/"+kind),key=lambda e:e.name):
            if not e.name.endswith(".json"): continue
            k=f"{kind}/{e.name}"; m=int(e.stat().st_mtime)
            if k not in K or K[k][0]!=m: K[k]=[m,read(e.path,kind)]; new=True
            for c,v,w,t,x in K[k][1]:
                if out(c): continue
                if w=="title":
                    if (v,x) in have: continue
                    have.add((v,x))
                R.append((one(c),v,w,t,x))
    if new: json.dump(K,open(CACHE+".new","w",encoding="utf-8"),ensure_ascii=False); os.replace(CACHE+".new",CACHE)
    return R
class Hit:
    def __init__(s,g,k): s.g=g; s.k=k
    def group(s,n=0): return s.g
    def start(s): return s.k
def main():
    T=terms(); C=corpus(); names=[t["term"] for t in T]
    dup={n for n in names if names.count(n)>1}
    if dup: sys.exit("same term twice: "+", ".join(sorted(dup)))
    E={}; good=[]; weak=[]; M={}; off=[]; p=0
    for c in C: off.append(p); p+=len(c[4])+1
    big="\n".join(c[4] for c in C)
    for t in T:
        r=rx(t); t.pop("match"); hit=[]; last=-1; mc=collections.Counter()
        for m in r.finditer(big):
            g=m.group(0)
            if "\n" in g: continue
            i=bisect.bisect_right(off,m.start())-1; k=m.start()-off[i]
            if not CJK.search(g) and not ok(Hit(g,k),C[i][4]): continue
            mc[g]+=1
            if i!=last: c=C[i]; hit.append((*c[:4],c[4][max(0,k-28):k+len(g)+28],g)); last=i
        M[t["term"]]=mc.most_common(7)
        ch={h[0] for h in hit}; sp=[h for h in hit if h[2]=="speech"]; seen={}
        for h in sorted(hit,key=lambda h:(bool(CARE.search(h[4])),h[2]!="speech")): seen.setdefault(h[0],h)
        proof=[{"channel":h[0],"heard_in":h[2],"url":f"https://www.youtube.com/watch?v={h[1]}"+(f"&t={h[3]}s" if h[2]=="speech" else "")} for h in sorted(seen.values(),key=lambda h:bool(CARE.search(h[4])))[:3] if t["category"]=="政府社会" or not CARE.search(h[4])]
        t.update(channels=len(ch),own_channels=len({h[0] for h in hit if h[2]!="comment"}),videos=len({h[1] for h in hit}),speech_hits=len(sp),written_hits=len(hit)-len(sp),proof=proof)
        E[t["term"]]=[f"{h[0]} [{h[2]}] {h[4]}" for h in list(seen.values())[:8]]
        (good if len(ch)>=2 else weak).append(t)
    json.dump(M,open("raw/matched.json","w",encoding="utf-8"),ensure_ascii=False)
    json.dump(E,open("raw/evidence.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    good.sort(key=lambda t:(t["category"],-t["channels"])); os.makedirs("data",exist_ok=True)
    json.dump(good,open("data/terms.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    with open("data/terms.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f); w.writerow(["category","term","meaning","english","mainland","origin","use","region","example","channels","videos","proof"])
        for t in good: w.writerow([t[k] for k in("category","term","meaning","english","mainland","origin","use","region","example","channels","videos")]+[t["proof"][0]["url"] if t["proof"] else ""])
    with open("unproven.md","w",encoding="utf-8") as f:
        f.write("# Not proven yet\n\nWe think people say these, but the script found them in fewer than 2 channels. Not part of the library. Help wanted.\n\n| Term | Meaning | Found in |\n|:-|:-|:-|\n")
        for t in weak: f.write(f"| {t['term']} | {t['meaning']} | {t['channels']} channel |\n")
    print("by kind:",dict(collections.Counter(t["category"] for t in good)))
    print("lines of real text",len(C),"| candidates",len(T),"| verified",len(good),"| not proven",len(weak)); return good,weak
if __name__=="__main__": main()
