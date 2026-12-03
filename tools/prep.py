import json,re,shutil,os,tags
os.makedirs("../img",exist_ok=True)
D=json.load(open("data.json")); MG=json.load(open("mg.json"))
def norm(t):
    paras=re.split(r"\n\s*\n",t.strip()); out=[]
    for p in paras:
        lines=[]
        for l in p.split("\n"):
            l=re.sub(r"\s+"," ",l).strip()
            if not l: continue
            if l.startswith("•") or re.match(r"^\((i+v?)\)",l) or not lines: lines.append(l)
            else: lines[-1]+=" "+l
        out+=lines
    return "\n".join(out)
LINK={2012:"https://www.boardofstudies.nsw.edu.au/hsc_exams/hsc2012exams/index.html"}
for y in range(2015,max(q['y'] for q in D)+1): LINK[y]=f"https://www.nsw.gov.au/education-and-training/nesa/curriculum/hsc-exam-papers/business-studies/{y}"
out=[]
for q in D:
    y=str(q["y"]); r={"id":q["id"],"y":q["y"],"n":q["n"],"sec":q["sec"],"marks":q["marks"],"tags":q["tags"],"img":bool(q["fig"])}
    if q["sec"]=="I":
        r.update(text=norm(re.sub(r"(Use the|Refer to)[^\n]*Questions?[^\n]*\n?","",q["text"]) if not q["fig"] else q["text"]),opts=q["opts"],ans=q["ans"])
        if q["note"]: r["note"]=q["note"]
        if q["id"]=="2023-20": r["noquiz"]=True
    else:
        r["pre"]=norm(q["pre"]); r["verbs"]=list(dict.fromkeys(q["verbs"]))
        if q["parts"]:
            r["parts"]=[{"p":p["p"],"text":norm(p["text"]),"marks":p["marks"],"tags":p["tags"],"verbs":p["verbs"],"mg":MG[y].get(f'{q["n"]}{p["p"]}',"")} for p in q["parts"]]
        else: r["mg"]=MG[y].get(str(q["n"]),"")
    # skills: derived from tags, verbs, section and wording (shown on the Skills tab)
    tg={t for p in q["parts"] for t in p["tags"]}|set(q["tags"]) if q["sec"]!="I" else set(q["tags"])
    vb=set(r.get("verbs",[]))|{v for p in r.get("parts",[]) for v in p["verbs"]}
    alltext=" ".join([q.get("text",""),q.get("pre","")]+[p["text"] for p in q.get("parts",[])])
    sk=[]
    numeric=sum(bool(re.fullmatch(r"[\$\d\s.,:%–-]+(days?|weeks?|hours?|units?|times|million)?",v.strip())) for v in q.get("opts",{}).values())
    if "Calculate" in vb or re.search(r"\bcalculat",alltext,re.I) or numeric>=3: sk.append("calc")
    if "F3d" in tg: sk.append("ratio")
    if "F3c" in tg: sk.append("stmt")
    if "O3c" in tg: sk.append("seq")
    if q["sec"]=="IV" or re.search(r"business(es)? (that )?you have studied|specific business|case stud",alltext,re.I): sk.append("case")
    if q["sec"]=="III": sk.append("report")
    if vb&{"Evaluate","Assess","Justify","To what extent"}: sk.append("judge")
    if vb&{"Recommend","Propose"}: sk.append("rec")
    r["sk"]=sk
    out.append(r)
    if q["fig"]: shutil.copy(f"img/{q['id']}.png",f"../img/{q['id']}.png")
with open("../data.json","w") as f:
    f.write("[\n"+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in out)+"\n]\n")
os.makedirs("../img",exist_ok=True)
# refresh the syllabus taxonomy and exam-pack links embedded in index.html
h=open("../index.html",encoding="utf8").read()
h=re.sub(r"const TAX=.*?;\nconst LINKS=.*?;\n",lambda m:"const TAX="+json.dumps(tags.TAX,ensure_ascii=False).replace("<","\\u003c")+";\nconst LINKS="+json.dumps(LINK)+";\n",h,count=1,flags=re.S)
open("../index.html","w",encoding="utf8").write(h)
print(len(out),os.path.getsize("../data.json"),len(os.listdir("../img")))
