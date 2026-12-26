"""For every row of the core table: how many Malaysian channels use the Malaysian form, and how many use the other form? -> data/versus.json"""
import collections,json,re,sys
sys.path.insert(0,"tools"); import build
sys.stdout.reconfigure(encoding="utf-8")
C=build.corpus(); T={t["term"]:build.rx(t) for t in build.terms()}; out={}
LOOSE={"开车":r"开车(?!位)","说、告诉大家":r"(?<![小传听据])说(?!明|法|服|实)","小时（讲多久）":r"(?<!个)小时|个小时","房子":"房子","挺":r"挺(?=[好多不大喜有])","扔":"扔","别买、别等了":r"(?<![特分区告差个级性])别(?=[买等去说讲看想怪再给让吃做乱])","这么贵、这么多":r"这么(?=多|贵|大|快|久|难|远|早|迟|便宜|好|少|小|高)","怎么用、怎么做":r"怎么(?!样|了|会|能|可能)","没去、没吃":r"(?<!有)没(?=去|看|吃|讲|说|听|买|做|来|想|用|办)","元（马来西亚的钱）":r"\d ?元"}
def own(r): return len({c[0] for c in C if c[2]!="comment" and any(build.ok(m,c[4]) for m in r.finditer(c[4]))})   # the channel's own speech and titles; a comment can come from anyone, also from China or Taiwan
def chan(r): return len({c[0] for c in C if any(build.ok(m,c[4]) for m in r.finditer(c[4]))})
rows=[l.rstrip("\n").split(" | ") for l in open("src/core.list",encoding="utf-8") if " | " in l and not l.startswith("#")]
for p in rows:
    t=p[1].strip(); old=p[2].strip()
    if t not in T: print("no term",t); continue
    if old in LOOSE: r=re.compile(LOOSE[old])
    else:
        w=[x.strip() for x in re.sub(r"（.*?）","",old).split("、")]; w=[x for x in w if x and "……" not in x]
        if not w: continue
        r=re.compile("|".join(map(re.escape,w)))
    out[t]={"malaysian":own(T[t]),"other":own(r),"malaysian_with_comments":chan(T[t]),"other_with_comments":chan(r),"other_form":old}
avoid=[]
for l in open("src/mainland.list",encoding="utf-8"):   # words that sound like mainland China: how many Malaysian channels use them all the same?
    if l[0]=="#" or not l.strip(): continue
    p=[x.strip() for x in l.rstrip("\n").split(" | ")]; r=re.compile(re.escape(p[0]) if p[1]=="-" else p[1]); n=chan(r); o=own(r); avoid.append({"word":p[0],"channels":n,"own_words":o,"use":p[2],"note":p[3] if len(p)>3 else ""})
json.dump(avoid,open("data/mainland.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(out,open("data/versus.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    for t,v in sorted(out.items(),key=lambda x:x[1]["malaysian"]/(x[1]["other"]+.5)): print(f"{v['malaysian']:3} {v['other']:3}  ({v['malaysian_with_comments']}:{v['other_with_comments']})  {t}  <  {v['other_form']}")
    print("mainland:",", ".join(f"{x['word']} {x['channels']}/{x['own_words']}" for x in avoid))
