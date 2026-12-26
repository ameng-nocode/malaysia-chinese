"""Fill the skill from the verified data. Only words that passed build.py can enter. -> skill/malaysia-chinese/"""
import json,os,re,sys
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0,"tools"); import build
T=json.load(open("data/terms.json",encoding="utf-8")); by={t["term"]:t for t in T}
H=json.load(open("data/habits.json",encoding="utf-8"))
core=[l.rstrip("\n").split(" | ") for l in open("src/core.list",encoding="utf-8") if " | " in l and not l.startswith("#")]   # section | term (key in the library) | instead of | say | note
miss=[c[1] for c in core if c[1] not in by]
if miss: print("left out, not verified:",", ".join(miss))
def tab(sec,head):
    r=[c for c in core if c[0]==sec and c[1] in by]
    return "\n".join([head,"|:-|:-|:-|"]+[f"| {c[2]} | {c[3]} | {c[4]} |" for c in r])
V=json.load(open("data/versus.json",encoding="utf-8"))
MEANING={"国语 / 马来文","华人","首相","EPF","IC","WhatsApp","TNG","令吉"}   # not a matter of style: the thing itself is different in Malaysia
def count(c):   # the channels' own words; too few of them: with the comments too, marked *
    v=V[c[1]]
    return (v["malaysian"],v["other"],"") if v["malaysian"]+v["other"]>=4 else (v["malaysian_with_comments"],v["other_with_comments"],"*")
def sure(c): a,b,_=count(c) if c[1] in V else (0,1,""); return c[1] in MEANING or a>=3 and a>=2*b
def tab2(ok):
    r=[c for c in core if c[0]=="core" and c[1] in by and sure(c)==ok]
    return "\n".join(["| 原来的字 | 大马讲法 | 频道数（大马讲法 : 原来的字） | 注意 |","|:-|:-|:-|:-|"]+[f"| {c[2]} | {c[3]} | {'{} : {}{}'.format(*count(c))} | {c[4]} |" for c in r])
M=json.load(open("data/mainland.json",encoding="utf-8")); FEW=3
bad=[m for m in M if m["own_words"]<FEW and m["channels"]<=4]; also=[m for m in M if m not in bad]
AVOID="\n".join(["| 避开 | 频道数 | 用这个 | 注意 |","|:-|:-|:-|:-|"]+[f"| {m['word']} | {m['own_words']} | {m['use']} | {m['note']} |" for m in bad])
ALSO="\n".join(["| 原来的字 | 频道数（加上留言） | 大马人也讲 | 注意 |","|:-|:-|:-|:-|"]+[f"| {m['word']} | {m['own_words']}（{m['channels']}） | {m['use']} | {m['note']} |" for m in also])
hab=[p for p in H["pairs"] if p["a"]+p["b"]>=8]
S=open("src/SKILL.template.md",encoding="utf-8").read()
S=S.replace("{{AVOID}}",AVOID).replace("{{ALSO}}",ALSO).replace("{{MUST}}",tab2(True)).replace("{{BOTH}}",tab2(False)).replace("{{PATTERNS}}",tab("pattern","| 原来的讲法 | 大马讲法 | 注意 |")).replace("{{PARTICLES}}",tab("particle","| 语气词 | 什么时候用 | 例子 |"))
pc={x["particle"]:x["per_1000_characters"] for x in H["particles"]}
top=sorted(((k,v) for k,v in pc.items() if v>0),key=lambda x:-x[1])[:8]
S=S.replace("{{HABITS}}","\n".join(["- 每 1000 个字，句尾语气词大约："+"，".join(f"{k.split('|')[0]} {v:.1f} 次" for k,v in top)+"。",f"- 每 1000 个华文字里面，大约有 {H['english_words_per_1000_characters']:.0f} 个英文或马来文的词。"]+[f"- 「{p['malaysia']}」{p['a']} 次，「{p['other']}」{p['b']} 次。" for p in hab]))
os.makedirs("skill/malaysia-chinese/references",exist_ok=True)
open("skill/malaysia-chinese/SKILL.md","w",encoding="utf-8",newline="\n").write(S)
O=["# 大马华语词库","",f"{len(T)} 个词。每个都在至少两个不同的马来西亚频道找到。「频道」= 找到的频道数目，越多越普遍。例句是我们自己写的，出处是真实的影片：「听」= 讲话听到的，「题」= 影片标题，「留」= 公开留言（留言可以是任何国家的人写的，证据比较弱）。","","用途：daily 每天讲，casual 朋友之间，office 公司，formal 正式，rude 粗鲁（卖东西的稿不要用），old 老一辈，online 网上。",""]
for c in dict.fromkeys(t["category"] for t in T):
    O+=[f"## {c}","","| 词 | 意思 | 中国大陆说法 | 来自 | 用途 | 地区 | 例句 | 频道 | 出处 |","|:-|:-|:-|:-|:-|:-|:-|:-|:-|"]
    for t in T:
        if t["category"]==c: O.append("| "+" | ".join(str(x).replace("|","/") for x in(t["term"],t["meaning"],t["mainland"],t["origin"],t["use"],t["region"],t["example"],t["channels"],(f"[{dict(speech='听',title='题',comment='留')[t['proof'][0]['heard_in']]}]({t['proof'][0]['url']})" if t['proof'] else "")))+" |")
    O.append("")
open("skill/malaysia-chinese/references/terms.md","w",encoding="utf-8",newline="\n").write("\n".join(O))
import also; import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): AL=also.main()
W=["# 同一个意思，大马有几种讲法","","括号里 = 找到这个讲法的马来西亚频道数目，越多越普遍。「句型」和「大马人不会讲」的规则在 SKILL.md，那边先算。中国的讲法很多大马人也讲，所以右边没有重复写。","","| 意思（中国讲法） | 大马的讲法 |","|:-|:-|"]
W+=[f"| {m['china']} | "+"、".join(w["say"].replace(" / ","/")+("（同一个词，写法不同）" if "spelling_of" in w else f"（{w['channels']}）") for w in m["ways"])+" |" for m in AL if len(m["ways"])>1]
open("skill/malaysia-chinese/references/ways.md","w",encoding="utf-8",newline="\n").write("\n".join(W)+"\n")
print("skill written:",len(S),"characters,",sum(c[1] in by for c in core),"of",len(core),"core rows")

# README.md with the simple word list
import words
open("README.md","w",encoding="utf-8",newline="\n").write(open("src/README.template.zh",encoding="utf-8").read().replace("{{WORDS}}",words.markdown(words.main())))

# README.en.md and ABOUT.md, with the real numbers (they need raw/)
import collections,glob
A=[json.load(open(f,encoding="utf-8")) for f in glob.glob("raw/asr/*.json")]; A=[a for a in A if not build.out(a["channel"]) and sum(len(x["t"]) for x in a["seg"])>100]
C=[json.load(open(f,encoding="utf-8")) for f in glob.glob("raw/meta/*.json")]; C=[c for c in C if not build.out(c["channel"])]; T1=[json.load(open(f,encoding="utf-8"))["channel"] for f in glob.glob("raw/titles/*.json")]
if A:
    lines=sum(len(c["comments"]) for c in C); allch={build.one(x) for x in [a["channel"] for a in A]+[c["channel"] for c in C]+[x for x in T1 if not build.out(x)]}; eng=sum(t["category"]=="英文夹杂" for t in T)
    n=dict(words=len(T),eng=eng,ch=len(allch),lch=len({build.one(a["channel"]) for a in A}),v=len(A),h=f"{sum(a['heard_s'] for a in A)/3600:.1f}",cm=f"{lines:,}",heard=sum(t["speech_hits"]>0 for t in T),five=sum(t["channels"]>=5 for t in T),own=sum(t["own_channels"]>=2 for t in T),onlyc=sum(t["own_channels"]==0 for t in T))
    json.dump(n,open("data/numbers.json","w",encoding="utf-8"),indent=1)
    en="| | |\n|:-|:-|\n| Verified words and patterns | **{words}** ({eng} of them are English words people mix in) |\n| Found in 5 or more channels | {five} |\n| Heard in real speech (not only read) | {heard} |\n| Used by 2 or more channels in their own speech or titles | {own} |\n| Found only in comments so far (weaker proof) | {onlyc} |\n| Malaysian channels used | {ch} |\n| Videos listened to | {v} videos from {lch} channels, {h} hours |\n| Public comments read | {cm} |".format(**n)
    zh="| | |\n|:-|:-|\n| 有证据的词和句型 | **{words}** 个（其中 {eng} 个是大马人会夹进去的英文） |\n| 在 5 个以上的频道找到 | {five} 个 |\n| 真的有听到（不只是看到） | {heard} 个 |\n| 至少 2 个频道自己讲过或写在标题 | {own} 个 |\n| 目前只在留言找到（证据比较弱） | {onlyc} 个 |\n| 用了多少大马频道 | {ch} 个 |\n| 听了多少影片 | {lch} 个频道，{v} 支影片，{h} 小时 |\n| 看了多少公开留言 | {cm} 则 |".format(**n)
    for a,b,x,y in(("src/README.template.en","README.en.md","{{NUMBERS_EN}}",en),("src/ABOUT.template.zh","ABOUT.md","{{NUMBERS_ZH}}",zh)):
        open(b,"w",encoding="utf-8",newline="\n").write(open(a,encoding="utf-8").read().replace(x,y))
    print("numbers:",n)
