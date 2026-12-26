"""Find Chinese words that many channels use and the list does not have yet. Read the output by eye. Usage: newwords.py [min channels] [how many]"""
import collections,json,math,re,sys
sys.path.insert(0,"tools"); import build
sys.stdout.reconfigure(encoding="utf-8")
mn=int(sys.argv[1]) if len(sys.argv)>1 else 5; top=int(sys.argv[2]) if len(sys.argv)>2 else 500
C=build.corpus(); R=[build.rx(t) for t in build.terms()]
uni=collections.Counter(); N=collections.Counter(); H=collections.defaultdict(set)
for c in C:
    for run in re.findall(r"[\u4e00-\u9fff]+",c[4]):
        uni.update(run)
        for n in(2,3,4):
            for i in range(len(run)-n+1): g=run[i:i+n]; N[g]+=1; H[g].add(c[0])
tot=sum(uni.values()); stop=set("的了是我你他她们这那在有不就都也和很要会说到人一个上下来去没好看吗呢吧啊啦嘛给对把被为以可能还想做多大小从让跟与及或但而")
out=[]
for g,k in N.items():
    if len(H[g])<mn or k<6 or g[0] in stop or g[-1] in stop: continue
    p=math.log(k*tot**(len(g)-1)/math.prod(uni[x] for x in g))/(len(g)-1)
    if p>3.2: out.append((g,len(H[g]),k,p))
names={g for g,*_ in out}
out=[x for x in out if not any(x[0]!=y and x[0] in y and N[y]>.75*x[2] for y in names)]
out=[x for x in out if not any(r.search(x[0]) for r in R)]
seen=set(open("raw/seen.txt",encoding="utf-8").read().split()) if len(sys.argv)>3 else set()
out=[x for x in out if x[0] not in seen]; out.sort(key=lambda x:-x[1])
print(len(out)); print(" ".join(f"{g}{n}" for g,n,*_ in out[:top]))
