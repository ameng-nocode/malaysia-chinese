"""How often do real speakers use A and not B? Counts from the real speech only. -> data/habits.json"""
import glob,json,re,sys
sys.path.insert(0,"tools"); import build
sys.stdout.reconfigure(encoding="utf-8")
PAIRS=[("讲","说",r"讲(?!座|究|师|解|义)",r"(?<![小传听据])说(?!明|法|服|实)"),("这样(+形容词)","这么",r"(?:这样|酱)(?=多|贵|大|快|久|难|远|早|迟|便宜|好|少|小|高|简单|夸张|重|热)",r"这么"),
("怎样","怎么",r"怎样(?!子)",r"怎么(?!样)"),("几时","什么时候",r"几时",r"什么时候"),("没有(+动作)","没(+动作)",r"没有(?=去|看|吃|讲|听|买|做|来|想|用|办)",r"没(?=去|看|吃|讲|说|听|买|做|来|想|用|办)"),
("不要","别",r"(?<!要)不要(?!紧)",r"(?<![特分区告差个级])别(?!人|的|墅|处)"),("跟","和",r"跟",r"和(?!平|谐|尚)"),("礼拜","星期/周",r"礼拜",r"星期|周[一二三四五六日末]"),("蛮","挺",r"蛮(?=[好多不大])",r"挺(?=[好多不大])"),
("等下","待会/一会",r"等下|等一下",r"待会|一会"),("刚刚","刚才",r"刚刚(?!好)",r"刚才"),("驾车","开车",r"驾车|驾去|驾到",r"开车"),("塞车","堵车",r"塞车",r"堵车"),("冷气","空调",r"冷气",r"空调"),("做工","上班",r"做工(?!程)",r"上班"),("放工","下班",r"放工",r"下班"),
("便宜","实惠",r"便宜",r"实惠"),("厉害","牛",r"厉害",r"牛[逼啊]"),("打包","外卖/外带",r"打包",r"外带"),("电话","手机",r"电话",r"手机"),("老婆","媳妇",r"老婆",r"媳妇"),("痛","疼",r"痛",r"疼(?!爱)"),("丢","扔",r"丢",r"扔"),("屋子","房子",r"屋子",r"房子"),("华语","普通话/中文",r"华语",r"普通话")]
PART=["啦","咯","啊","哦","嘛","咩","呢","吗","吧","叻|咧|leh","吼|hor","耶","哈"]
def main():
    L=[]; chars=0; other=set(build.names("src/not-mandarin.list"))
    for f in glob.glob("raw/asr/*.json"):
        d=json.load(open(f,encoding="utf-8"))
        if build.out(d["channel"]) or d["id"] in other or re.search(r"[华華][语語]|台[湾灣]|taiwan|mandarin",d.get("title","").lower()): continue   # videos ABOUT the language give unnatural counts
        for s in d["seg"]:
            if build.FAKE.search(s["t"]): continue
            t=build.clean(s["t"])
            if build.CJK.search(t): L.append(t); chars+=len(build.CJK.findall(t))
    out={"lines":len(L),"chinese_characters":chars,"pairs":[],"particles":[]}
    if not L: print("no speech yet"); return
    T="\n".join(L)
    for a,b,ra,rb in PAIRS:
        x,y=len(re.findall(ra,T)),len(re.findall(rb,T)); out["pairs"].append({"malaysia":a,"other":b,"a":x,"b":y}); print(f"{a:12} {x:5}  |  {b:10} {y:5}")
    for p in PART:
        n=len(re.findall(rf"(?:{p})(?=[，。！？,.!? ]|$)",T,re.M)); out["particles"].append({"particle":p,"end_of_phrase":n,"per_1000_characters":round(n*1000/chars,2)})
    out["english_words_per_1000_characters"]=round(len(re.findall(r"[a-z]{2,}",T))*1000/chars,1)
    print("particles at the end, per 1000 characters:",{x["particle"]:x["per_1000_characters"] for x in out["particles"]},"| English words per 1000 characters",out["english_words_per_1000_characters"],"| characters",chars)
    json.dump(out,open("data/habits.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__": main()
