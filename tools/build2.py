import json,re,tags
Q=json.load(open("q1.json"))
VERBS="To what extent|Account for|Analyse|Assess|Calculate|Clarify|Compare|Contrast|Define|Demonstrate|Describe|Discuss|Distinguish|Evaluate|Examine|Explain|Identify|Interpret|Justify|Name|Outline|Predict|Propose|Recommend|Summarise|How|Why|What|Which|Is"
vre=re.compile(r"(?:^|(?<=[.?!:]\s)|(?<=\n)|(?<=\)\s))\s*("+VERBS+r")\b|•\s*("+VERBS.lower()+r")\b",re.M)
def verbs(t):
    out=[]
    for m in vre.finditer(t):
        v=(m[1] or m[2]).capitalize()
        if v=="Account for":v="Account for"
        if v not in out: out.append(v)
    return out
END=re.compile(r"\s*(©|\d{4}\s+HIGHER SCHOOL|HIGHER SCHOOL CERTIFIC|End of paper|–\s*\d+\s*–|\n\s*\d{3,5}\s*(\n|$)|Use the (following )?information|Refer to the|Use the following).*",re.S)
def tidy(t,keepuse=False):
    t=re.sub(r"[.…]{5,}\s*\d?","",t)
    e=re.compile(END.pattern.replace("|Use the (following )?information|Refer to the|Use the following",""),re.S) if keepuse else END
    t=e.sub("",t)
    return re.sub(r"\n{3,}","\n\n",t).strip()
SPECIAL={"2017-4":["C","D"],"2019-13":["C","D"],"2022-11":["C","D"],"2023-20":["A","D"],"2025-16":["A","B"]}
NOTE={"2017-4":"NESA accepted both C and D.","2019-13":"NESA accepted both C and D.","2022-11":"NESA accepted both C and D.","2025-16":"NESA accepted both A and B.","2023-20":"NESA lists A and D and notes this question is not suitable for exam preparation."}
tm={y:s.split() for y,s in tags.MC.items()}
tw={y:dict(x.split(" ") for x in s.split(";")) for y,s in tags.W.items()}
out=[];shared={}
prev=None
for q in Q:
    y=q["y"]
    if q.get("sec")=="I":
        n=q["n"]; optraw=q["optraw"]
        opts={k:END.sub("",v).strip() for k,v in q["opts"].items()}
        m=re.search(r"(Use the|Refer to)[^\n]*?Questions?\s+(\d+)\s*(?:[–−-]|and|to)?\s*(\d+)?",optraw)
        if m:
            a=int(m[2]);b=int(m[3] or m[2])
            for k in range(a,b+1): shared[(y,k)]=(a,b)
        m2=re.search(r"(Use the|Refer to)[^\n]*?Questions?\s+(\d+)\s*(?:[–−-]|and|to)?\s*(\d+)?",q["stem"])
        if m2:
            a=int(m2[2]);b=int(m2[3] or m2[2])
            for k in range(a,b+1): shared[(y,k)]=(a,b)
        stem=q["stem"]
        tabular=bool(re.search(r"\S {4,}\S.*\S {4,}\S",stem)) or len(re.findall(r"\d[\d ]{2,}",stem))>3
        fig=bool(re.search(r"\b(table|diagram|graph|chart|shown|extract|[Ww]hich row|advertisement|following information)\b",stem)) or tabular or (y,n) in shared
        if q["id"] in ("2015-15","2015-17","2017-10","2021-15","2022-11","2023-14","2023-18","2026-11") or re.search(r"(?m)^\s*A\.\s+\S.*\S {4,}\S",optraw): fig=True
        if q["id"] in ("2013-3","2017-9"): fig=False
        out.append({"id":q["id"],"y":y,"n":n,"sec":"I","marks":1,"text":stem,"opts":opts,"ans":SPECIAL.get(q["id"],[q["ans"]]),"note":NOTE.get(q["id"],""),"tags":tm[y][n-1].split(","),"grid":q["grid"],"out":q["out"],"fig":fig,"shared":shared.get((y,n))})
    else:
        n=q["n"]; first20=min(x["n"] for x in Q if x["y"]==y and x.get("marks")==20 and "parts" in x)
        sec="II" if q["marks"]<20 else ("III" if n==first20 else "IV")
        d={"id":q["id"],"y":y,"n":n,"sec":sec,"marks":q["marks"],"pre":tidy(q["pre"],True),"parts":[],"grid":q["grid"],"out":q["out"]}
        if q["parts"]:
            for p in q["parts"]:
                t=tidy(p["text"],True); mk=p["gmarks"] or p["marks"]
                d["parts"].append({"p":p["p"],"text":t,"marks":mk,"tags":tw[y][f'{n}{p["p"]}'].split(","),"verbs":verbs(t),"grid":p["grid"]})
            d["tags"]=sorted({t for p in d["parts"] for t in p["tags"]})
            d["verbs"]=[v for p in d["parts"] for v in p["verbs"]]
        else:
            d["tags"]=tw[y][str(n)].split(","); d["verbs"]=verbs(d["pre"])
        alltext=d["pre"]+"\n".join(p["text"] for p in d["parts"])
        d["fig"]=bool(re.search(r"\S {5,}\S.*\S {5,}\S",alltext)) or bool(re.search(r"\b(table|diagram|graph|chart|advertisement|balance sheet|extract|shown)\b",alltext,re.I))
        if sec=="III" or q["id"] in ("2020-24","2022-21","2022-23","2024-21"): d["fig"]=True
        if not d["verbs"] or any(not p["verbs"] for p in d["parts"]):
            lv=re.compile(r"\b("+VERBS.lower().replace("|is","").replace("|which","").replace("|what","").replace("|how","").replace("|why","")+r"|recommending)\b")
            for p in d["parts"]:
                if not p["verbs"]: p["verbs"]=[m.capitalize() for m in dict.fromkeys(lv.findall(p["text"]))]
            if not d["parts"] and not d["verbs"]: d["verbs"]=[m.capitalize().replace("Recommending","Recommend") for m in dict.fromkeys(lv.findall(d["pre"]))]
            if d["parts"]: d["verbs"]=[v for p in d["parts"] for v in p["verbs"]]
        if q["id"]=="2024-24":
            d["parts"][0]["marks"]=6; d["parts"][0]["tags"]=["F3d","F2d"]; d["parts"][1]["tags"]=["F4a","F4b"]; d["tags"]=["F2d","F3d","F4a","F4b"]
        out.append(d)
json.dump(out,open("data.json","w"),indent=1,ensure_ascii=False)
mc=[q for q in out if q["sec"]=="I"]; w=[q for q in out if q["sec"]!="I"]
print("mc",len(mc),"fig",sum(q["fig"] for q in mc),"| written",len(w),"parts",sum(len(q["parts"]) for q in w),"fig",sum(q["fig"] for q in w))
print("MC fig:"," ".join(q["id"] for q in mc if q["fig"]))
print("W fig:"," ".join(q["id"] for q in w if q["fig"]))
print("no verb:",[(q["id"],p["p"],p["text"][:50]) for q in w for p in q["parts"] if not p["verbs"]],[q["id"] for q in w if not q["parts"] and not q["verbs"]])
# marks per paper
for y in sorted({q["y"] for q in out}):
    tot=20+sum(q["marks"] for q in w if q["y"]==y and q["sec"]=="II")+20+20
    ps=[(q["n"],q["marks"],sum(p["marks"] for p in q["parts"])) for q in w if q["y"]==y and q["parts"] and q["marks"]!=sum(p["marks"] for p in q["parts"])]
    if tot!=100 or ps: print("MARKS",y,tot,ps)
# topic check vs NESA grid
T={"O":"operation","M":"market","F":"financ","H":"human"}
bad=[]
for q in mc:
    g=q["grid"].lower()
    if g and any(k in g for k in T.values()) and not any(T[t[0]] in g for t in q["tags"]): bad.append((q["id"],q["grid"],q["tags"]))
print("topic disagreements:",bad)
