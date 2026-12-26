"""The simple word list: how China says it, and all the ways Malaysia says it. -> data/words.json and the list in README.md
Reads data/terms.json and data/also.json, so run build.py first. tools/skill.py runs this file too."""
import json,os,re,sys
KEEP={"供（车、屋）","火箭（行动党）","叫（点菜）","几个字（时间）","起（盖、涨）","MCO（行管令）"}   # the note in brackets stays, the word is not clear without it
CN={"WhatsApp":"微信（另一个 app）","国产车":"马来西亚国产车","肉骨茶":"一样叫肉骨茶","美禄":"一样叫美禄"}
NAME={"常用讲法":"常用的词","语气词":"啦、咯、咩","句型":"讲话的方式","政府社会":"政府和社会","英文夹杂":"会夹着讲的英文","马来借词":"从马来话来的","福建借词":"从福建话来的","广东借词":"从广东话来的"}
ORDER=["常用的词","啦、咯、咩","讲话的方式","生活","吃喝","交通","地方","工作","钱","政府和社会","会夹着讲的英文","从马来话来的","从福建话来的","从广东话来的"]
NONE="中国没有"
def word(w):
    if w not in KEEP: w=re.sub(r"（[^（）]*）","",w)
    w=re.sub(r" \+ (?:动作|形容词|名词)","……",w); w=re.sub(r"(?:动作|形容词|名词) \+ ","……",w)
    return w.strip()
def china(t):
    if t["term"] in CN: return CN[t["term"]]
    if t["mainland"].startswith("无"): return NONE
    return t["mainland"].replace(", ","、")
def rows():
    T=json.load(open("data/terms.json",encoding="utf-8")); T.sort(key=lambda t:-t["channels"]); BY={t["term"]:t for t in T}
    A=json.load(open("data/also.json",encoding="utf-8")); IN={}; out=[]
    for m in A:
        for w in m["ways"]:
            if w["library"]: IN.setdefault(w["say"],[]).append(m)
    SHOWN={p for m in A if len(m["ways"])>1 for w in m["ways"] for p in word(w["say"]).split(" / ")}   # already on a line with its sisters
    def row(first,cn,says,mean):
        b=list(dict.fromkeys(p for w in says for p in word(w).split(" / ")))   # each way once
        o={"group":NAME.get(first["category"],first["category"]),"china":cn.replace("; ","、"),"malaysia":b,"meaning":mean}
        if first["category"] in("语气词","句型") or "量词" in first["term"]: o["example"]=first["example"]
        out.append(o)
    done=set()
    for t in T:
        if t["term"] not in IN:
            if not all(p in SHOWN for p in word(t["term"]).split(" / ")): row(t,china(t),[t["term"]],t["meaning"])
        for m in IN.get(t["term"],[]):
            if m["china"] in done: continue
            done.add(m["china"]); lib=[BY[w["say"]] for w in m["ways"] if w["library"]]
            row(lib[0],re.sub("（.*?）","",m["china"]),[w["say"] for w in m["ways"]]," ".join(x["meaning"]+" "+x["mainland"] for x in lib))
    assert len(done)==len(A),[m["china"] for m in A if m["china"] not in done]
    have={p for o in out for p in o["malaysia"]}; miss=[t["term"] for t in T if not all(p in have for p in word(t["term"]).split(" / "))]
    odd=[(o["china"],o["malaysia"]) for o in out if o["china"] in o["malaysia"] or "" in o["malaysia"] or "+" in "".join(o["malaysia"])]
    assert not miss and not odd,(miss,odd)
    return out
def markdown(R):
    g={}
    for o in R: g.setdefault(o["group"],[]).append(o)
    assert set(g)==set(ORDER),set(g)^set(ORDER)
    cell=lambda s:s.replace("|","/")
    O=["　".join(f"[{n}](#{n.replace('、','')})" for n in ORDER),""]
    for n in ORDER:
        L=sorted(g[n],key=lambda o:o["china"]==NONE or o["china"].startswith("一样叫")); ex=sum("example" in o for o in L)>len(L)/2   # the most common first, the words China does not have last
        O+=[f"### {n}","","| 中国 | 大马 | 例子 |" if ex else "| 中国 | 大马 |","|:-|:-|:-|" if ex else "|:-|:-|"]
        O+=[f"| {cell(o['china'])} | {cell(' / '.join(o['malaysia']))} |"+(f" {cell(o.get('example',''))} |" if ex else "") for o in L]+[""]
    return "\n".join(O).rstrip()
def main():
    R=rows(); w=lambda f,o:open(f,"w",encoding="utf-8",newline="\n").write("[\n"+",\n".join(json.dumps(x,ensure_ascii=False,separators=(",",":")) for x in o)+"\n]\n")
    w("data/words.json",[{k:v for k,v in o.items() if k!="meaning"} for o in R])
    if os.path.isdir("page"): w("page/words.json",[{"g":o["group"],"a":o["china"],"b":o["malaysia"],"m":o["meaning"],**({"x":o["example"]} if "example" in o else {})} for o in R])   # the search page
    print("word list:",len(R),"meanings,",sum(len(o["malaysia"]) for o in R),"ways,",sum(len(o["malaysia"])>1 for o in R),"with more than one")
    return R
if __name__=="__main__": sys.stdout.reconfigure(encoding="utf-8"); print(markdown(main())[:600])
