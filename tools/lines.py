"""python tools/lines.py [max channels] [part of the category]: the real lines behind the terms with little proof, to read by eye"""
import json,sys
sys.stdout.reconfigure(encoding="utf-8"); n=int(sys.argv[1]); cat=sys.argv[2] if len(sys.argv)>2 else ""
E=json.load(open("raw/evidence.json",encoding="utf-8"))
for t in json.load(open("data/terms.json",encoding="utf-8")):
    if t["channels"]<=n and cat in t["category"]:
        print(f"## {t['term']} [{t['channels']}] "+" // ".join(x.split("] ",1)[1].replace("\n"," ").strip()[9:49] for x in E[t["term"]][:3]))
