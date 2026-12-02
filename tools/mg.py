import re,glob,os,json
MG={}
for f in sorted(glob.glob("txt/*.txt")):
    b=os.path.basename(f)
    if not re.search(r"mg|nswers",b,re.I): continue
    y=b[:4]; L=open(f,encoding="utf8").read().replace("\f","\n").split("\n")
    end=min(i for i,l in enumerate(L) if re.search(r"mapping grid",l,re.I))
    cur=None;d={}
    for l in L[:end]:
        s=l.rstrip()
        if re.search(r"^\s*(Page \d+ of \d+|[–-]\s*\d+\s*[–-])\s*$",s) or re.search(r"^\s*((NESA|BOSTES)\s+)?\d{4} HSC\s+Business\s+Studies\s+Marking Guidelines\s*$",s) or re.match(r"^\s*Section (I|II|III|IV)\s*$",s): continue
        m=re.match(r"^\s*Question (\d{2})\s*(?:\(([a-e])\))?\s*(?:\((i+v?)\))?\s*((?<=\))\s+\S.*)?$",s)
        if m:
            key=(int(m[1]),m[2] or "")
            cur=d.setdefault(key,[])
            if m[3]: cur.append(f"({m[3]})")
            elif cur: cur.append("")
            if m[4]: cur.append(m[4].strip())
            continue
        if cur is not None: cur.append(s)
    out={}
    for (n,p),ls in d.items():
        t="\n".join(ls); t=re.sub(r"\n{3,}","\n\n",t).strip("\n")
        # dedent
        mn=min((len(x)-len(x.lstrip()) for x in t.split("\n") if x.strip()),default=0)
        t="\n".join(x[mn:] for x in t.split("\n"))
        t=re.sub(r"[ ]{6,}(\d{1,2}(?:[–-]\d{1,2})?)\s*$",r"    [\1]",t,flags=re.M)
        t=re.sub(r"[ ]{12,}Marks\s*$","",t,flags=re.M)
        out[f"{n}{p}"]=t
    MG[y]=out
json.dump(MG,open("mg.json","w"),ensure_ascii=False)
D=json.load(open("data.json")); miss=[]
for q in D:
    if q["sec"]=="I": continue
    m=MG.get(str(q["y"]),{})
    keys=[f'{q["n"]}{p["p"]}' for p in q["parts"]] or [str(q["n"])]
    for k in keys:
        if k not in m: miss.append((q["id"],k))
print("missing",miss); print(os.path.getsize("mg.json")); print(MG["2024"]["21a"][:700]); print("----"); print(MG["2013"]["26"][:500])
