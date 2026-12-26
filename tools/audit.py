"""Helper: after build.py, show what each term's search really matched, to spot loose searches. audit.py [min channels] [file part]"""
import json,sys
sys.stdout.reconfigure(encoding="utf-8")
M=json.load(open("raw/matched.json",encoding="utf-8")); lo=int(sys.argv[1]) if len(sys.argv)>1 else 1
for t in json.load(open("data/terms.json",encoding="utf-8")):
    if t["channels"]>=lo and (len(sys.argv)<3 or sys.argv[2] in t["category"]): print(t["channels"],t["term"],"=",t["mainland"],":",", ".join(f"{k}{n}" for k,n in M[t["term"]]))
