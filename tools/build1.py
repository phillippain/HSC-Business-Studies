import json,re,glob,os,textwrap
r=json.load(open("raw.json"))
# ---------- mapping grids
grid={}
for f in sorted(glob.glob("txt/*.txt")):
    b=os.path.basename(f)
    if not re.search(r"mg|nswers",b,re.I): continue
    y=b[:4]; L=open(f,encoding="utf8").read().replace("\f","\n").split("\n")
    s=max(i for i,l in enumerate(L) if re.search(r"mapping grid",l,re.I) ) 
    s=min(i for i,l in enumerate(L) if re.search(r"mapping grid",l,re.I))
    rows=[];G=L[s:]
    pat=re.compile(r"^\s*(\d{1,2})\s*((?:\([a-e]\))?)\s*((?:\(i+v?\))?)\s{2,}(\d{1,2})(?:\s{2,}(.*?))?\s*$")
    isrow=[bool(pat.match(l)) for l in G]
    for i,l in enumerate(G):
        m=pat.match(l)
        if not m: continue
        rest=m[5] or ""
        mo=re.search(r"(H\d+(?:\s*,\s*H\d+)*)\s*$",rest)
        out=mo[1] if mo else ""; content=rest[:mo.start()].strip() if mo else rest.strip()
        if not content:
            parts=[]
            for j in (i-1,i+1):
                if 0<=j<len(G) and not isrow[j]:
                    t=G[j].strip()
                    if t and not re.search(r"Question|Section|Page \d|Marking|outcomes|^–",t): parts.append(re.sub(r"\s{2,}H\d.*$","",t))
            content=" ".join(parts)
        rows.append({"n":int(m[1]),"p":m[2].strip("()"),"s":m[3].strip("()"),"marks":int(m[4]),"content":re.sub(r"\s+"," ",content),"out":out})
    grid[y]=rows
# ---------- clean text
JUNK=re.compile(r"^[\s�_.…]*$|^\s*\d{10}\s*$|^\s*OR\s*$|If you use this space|^\s*Section II [Ee]xtra|Marks\s*$")
def dedent(t):
    ls=t.split("\n")
    out=[]
    for l in ls:
        out.append(re.sub(r"\s{6,}\d{1,2}\s*$","",l))
    t=textwrap.dedent("\n".join(out))
    return re.sub(r"\n{3,}","\n\n",t).strip()
def cut(raw):
    ls=[]
    for l in raw.split("\n"):
        if re.match(r"^\s*Section (III|IV|II)\b",l) or re.search(r"Your answer will be assessed|Answer the question in",l): break
        if JUNK.search(l) and l.strip(): continue
        ls.append(l.replace("�",""))
    return "\n".join(ls)
Q=[]
for y in sorted(r):
    key=r[y]["key"]; g=grid.get(y,[])
    gm={(x["n"],x["p"],x["s"]):x for x in g}
    for q in r[y]["mc"]:
        t=q["raw"]; t=re.sub(r"(?m)^(\s*)\(([ABCD])\)\s+",r"\1\2.  ",t)
        m=re.search(r"(?m)^\s*A\.\s",t)
        stem=dedent(t[:m.start()]) if m else dedent(t); opt=t[m.start():] if m else ""
        os_=re.split(r"(?m)^\s*([ABCD])\.\s+",opt)
        opts={os_[i]:re.sub(r"\s+"," ",os_[i+1]).strip() for i in range(1,len(os_)-1,2)}
        gg=gm.get((q["n"],"",""),{})
        Q.append({"id":f"{y}-{q['n']}","y":int(y),"n":q["n"],"sec":"I","marks":1,"stem":stem,"opts":opts,"optraw":opt,"ans":key.get(str(q["n"])),"grid":gg.get("content",""),"out":gg.get("out","")})
    for w in r[y]["written"]:
        t=cut(w["raw"]); n=w["n"]
        sp=re.split(r"(?m)^\s*\(([a-e])\)\s+",t)
        pre=dedent(sp[0]); parts=[]
        for i in range(1,len(sp)-1,2):
            body=sp[i+1]; mk=re.search(r"\s{6,}(\d{1,2})\s*$",body.split("\n")[0]) or re.search(r"(?m)\s{6,}(\d{1,2})\s*$",body)
            parts.append((sp[i],dedent(body),int(mk[1]) if mk else None))
        sec="II" if w["marks"]<20 else None
        Q.append({"id":f"{y}-{n}","y":int(y),"n":n,"marks":w["marks"],"pre":pre,"parts":[{"p":p,"text":b,"marks":m,"grid":" | ".join(x["content"] for x in g if x["n"]==n and x["p"]==p),"gmarks":sum(x["marks"] for x in g if x["n"]==n and x["p"]==p)} for p,b,m in parts],"grid":gm.get((n,"",""),{}).get("content",""),"out":gm.get((n,"",""),{}).get("out","")})
json.dump(Q,open("q1.json","w"),indent=1,ensure_ascii=False); json.dump(grid,open("grid.json","w"),indent=1)
# QA
for y in sorted(r):
    ws=[q for q in Q if q["y"]==int(y) and "parts" in q]
    tot20=[q["n"] for q in ws if q["marks"]==20]
    s2=sum(q["marks"] for q in ws if q["marks"]<20)
    bad=[(q["n"],p["p"],p["marks"],p["gmarks"]) for q in ws for p in q["parts"] if p["marks"]!=p["gmarks"]]
    psum=[(q["n"],q["marks"],sum(p["marks"] or 0 for p in q["parts"])) for q in ws if q["parts"] and q["marks"]!=sum(p["marks"] or 0 for p in q["parts"])]
    mcbad=[q["n"] for q in Q if q["y"]==int(y) and q.get("sec")=="I" and (len(q["opts"])!=4 or not q["ans"])]
    print(y,"S2 marks",s2,"20-markers",tot20,"grid rows",len(grid.get(y,[])),"part-mark mismatches",bad,"sum mismatch",psum,"mc issues",mcbad)
