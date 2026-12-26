"""The finish line. Exit 0 only when every point of the goal is really true. Do not edit the numbers to pass."""
import glob,json,os,re,sys
sys.path.insert(0,"tools"); import build
sys.stdout.reconfigure(encoding="utf-8")
NEED=dict(channels=25,videos=60,hours=15.0,terms=300)
R=[]
def ck(name,ok,note=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(" | "+str(note) if note!="" else ""))
A=[json.load(open(f,encoding="utf-8")) for f in glob.glob("raw/asr/*.json")]
# stricter than before: names are matched from the start, and two channels of one creator count once
A=[a for a in A if not build.out(a["channel"]) and sum(len(s["t"]) for s in a["seg"])>100]
ch={build.one(a["channel"]) for a in A}; hrs=sum(a["heard_s"] for a in A)/3600
good,weak=build.main()
ck("channels listened",len(ch)>=NEED["channels"],f"{len(ch)} of {NEED['channels']}")
ck("videos listened",len(A)>=NEED["videos"],f"{len(A)} of {NEED['videos']}")
ck("hours listened",hrs>=NEED["hours"],f"{hrs:.1f} of {NEED['hours']}")
ck("verified terms (2+ channels)",len(good)>=NEED["terms"],f"{len(good)} of {NEED['terms']}")
empty=[t["term"] for t in good if any(not str(t[k]).strip() for k in("category","term","meaning","english","mainland","origin","use","region","example"))]
ck("every term has all fields",not empty,empty[:5])
bad=[l.split(" | ")[0].strip() for l in open("src/avoid.list",encoding="utf-8") if " | " in l and not l.startswith("#")]
hit=[(t["term"],b) for t in good for b in bad if re.search(r"(?<![a-z])"+re.escape(b)+r"(?![a-z])",(t["term"]+t["example"]).lower())]
hit+=[(w["say"],b) for m in json.load(open("data/also.json",encoding="utf-8")) for w in m["ways"] for b in bad if b==w["say"].lower()]
ck("no insult inside the library",not hit,hit[:5])
pub=[f for f in glob.glob("**/*",recursive=True) if os.path.isfile(f) and not f.startswith("raw") and f.endswith((".md",".json",".txt",".csv",".list"))]
dash=[f for f in pub if re.search("—|–",open(f,encoding="utf-8",errors="replace").read())]
ck("no long dash in public files",not dash,dash[:5])
S="skill/malaysia-chinese/SKILL.md"
ck("skill exists",os.path.exists(S) and len(open(S,encoding="utf-8").read())>3000)
for f in("README.md","README.en.md","ABOUT.md","AGENTS.md","LICENSE"): ck(f,os.path.exists(f))
W=json.load(open("data/words.json",encoding="utf-8")); rd=open("README.md",encoding="utf-8").read()
ck("every meaning is in the README list",W and all(f"| {o['china']} | {' / '.join(o['malaysia'])} |" in rd for o in W),f"{len(W)} lines")
T="tests/result.json"; ok=os.path.exists(T) and json.load(open(T,encoding="utf-8"))
ck("10 test scripts passed by a separate checker",ok and len(ok["scripts"])>=10 and all(s["pass"] for s in ok["scripts"]),(f"{sum(s['pass'] for s in ok['scripts'])} of {len(ok['scripts'])}" if ok else "not run yet"))
print(f"\n{sum(R)} of {len(R)} pass"); sys.exit(0 if all(R) else 1)
