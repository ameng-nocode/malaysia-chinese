"""One meaning, several ways to say it. A way that is the same as the China form is not repeated. Reads src/also.list, writes data/also.json.
A way from the library already has its proof. Every other way is counted here in the real text of the Malaysian channels.
It gets in when 2 channels use it in their own speech or titles, or 3 channels when comments count too. No number is typed by hand."""
import json,re,sys
sys.path.insert(0,"tools"); import build
T=json.load(open("data/terms.json",encoding="utf-8"))
bare=lambda w:re.sub(r"（[^（）]*）","",w).strip()
LIB={}
for t in T:
    for k in {t["term"],bare(t["term"])}: LIB.setdefault(k.lower(),t)
AVOID={m["word"] for m in json.load(open("data/mainland.json",encoding="utf-8")) if m["own_words"]<3 and m["channels"]<=4}   # the words the skill tells you to avoid
TXT={}
for c in build.corpus(): TXT.setdefault((c[0],c[2]!="comment"),[]).append(c[4])
TXT={k:"\n".join(v) for k,v in TXT.items()}
def count(p):
    r=re.compile(p,re.I|re.M); hit=[k for k,v in TXT.items() if r.search(v)]
    return len({k[0] for k in hit}),len({k[0] for k in hit if k[1]})
def main():
    out=[]; no=[]; used=set()
    for l in open("src/also.list",encoding="utf-8"):
        l=l.strip()
        if not l or l[0]=="#": continue
        cn,w=l.split(" | ",1); W=[]
        for x in w.split(";"):
            x=x.strip(); say,_,p=x.partition("=") if not x.startswith("=") else (x,"",""); t=None if p else LIB.get(say.lower())
            if "~" in x:   # the same word, another spelling: it stands on the proof of the library word
                say,k=x.split("~"); t=LIB[k.lower()]
                if say not in t["term"]: W.append({"say":say,"library":False,"spelling_of":t["term"],"channels":t["channels"],"own_channels":t["own_channels"]})
                continue
            if t:
                W.append({"say":t["term"],"library":True,"channels":t["channels"],"own_channels":t["own_channels"]}); used.add(t["term"]); continue
            p=p or (rf"(?<![a-z]){re.escape(say)}(?![a-z])" if re.search("[a-z]",say,re.I) else re.escape(say))
            if re.search("[a-z]",say,re.I): p=f"[一-鿿][^一-鿿\\n]{{0,6}}(?:{p})|(?:{p})[^一-鿿\\n]{{0,6}}[一-鿿]"   # an English or Malay word counts only inside Chinese
            a,o=count(p)
            if o>=2 or a>=3: W.append({"say":say,"library":False,"channels":a,"own_channels":o})
            else: no.append(f"{say} {a}/{o}")
        same=set(re.sub("（.*?）","",cn).split("、")); W=[w for w in W if w["say"] not in same and not(w["say"] in AVOID and no.append("avoid list: "+w["say"]) is None)]
        if W: out.append({"china":cn,"ways":W})
    json.dump(out,open("data/also.json","w",encoding="utf-8",newline="\n"),ensure_ascii=False,indent=1)
    print("meanings:",len(out),"| library words in them:",len(used),"of",len(T),"| other ways with proof:",sum(not x["library"] for m in out for x in m["ways"]))
    print("no proof, left out:"," , ".join(no))
    return out
if __name__=="__main__":
    for m in main(): print(m["china"],"→"," ".join(x["say"]+("" if x["library"] else f"[{x['channels']}/{x['own_channels']}]") for x in m["ways"]))
