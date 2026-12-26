"""python tools/fix.py "term" field value : change one field of one term in src/ (fields: term match meaning english mainland origin use region example; "drop" removes the term)"""
import glob,sys
F=["category","term","match","meaning","english","mainland","origin","use","region","example"]
def fix(term,field,value=""):
    for f in sorted(glob.glob("src/*.txt")):
        L=open(f,encoding="utf-8").read().split("\n")
        for i,l in enumerate(L):
            p=l.split(" | ")
            if len(p)==10 and p[1]==term:
                if field=="drop": L.pop(i)
                else: p[F.index(field)]=value; L[i]=" | ".join(p)
                open(f,"w",encoding="utf-8",newline="\n").write("\n".join(L)); return
    print("not found:",term)
if __name__=="__main__": fix(*sys.argv[1:])
