"""Helper: which English / Malay / dialect-in-Latin-letters words sit inside Chinese lines, in how many channels, not yet covered."""
import re,sys,collections
sys.path.insert(0,"tools"); from build import corpus,terms,rx
T=terms(); R=[rx(t) for t in T]
S=set("the a an to of and in is it for on you i my me we he she this that so no yes com www https http youtube channel video lol haha hahaha ha be are was at with but not have has from your all can do or if by as".split())
W=collections.defaultdict(set); ex={}
for c in corpus():
    c=(*c[:4],re.sub(r':[a-z0-9_-]+:|https?\S+|@\S+',' ',c[4]))
    if "http" in c[4] and c[2]=="title": continue
    for m in re.finditer(r"[a-z][a-z'\-]+",c[4]):
        w=m.group(0)
        if w in S or any(r.search(c[4],max(0,m.start()-1)) and r.search(w) for r in R): continue
        W[w].add(c[0]); ex.setdefault(w,c[4][max(0,m.start()-14):m.end()+14].replace("\n"," "))
mn=int(sys.argv[1]) if len(sys.argv)>1 else 3
print("; ".join(f"{w}:{len(v)} [{ex[w]}]" for w,v in sorted(W.items(),key=lambda x:-len(x[1])) if len(v)>=mn))
