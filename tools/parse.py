import re,glob,json,os,sys
T="txt"
def clean(lines):
    out=[]
    for l in lines:
        s=l.rstrip()
        if re.fullmatch(r"\s*[–-]\s*\d+\s*[–-]\s*",s): continue
        if "Office Use Only" in s or "Do NOT write in this area" in s: continue
        if re.fullmatch(r"\s*[.…\s]{8,}",s): continue
        if re.search(r"continues on page|\(continued\)|End of Question|Please turn over|BLANK PAGE|© \d{4}|extra writing space",s): continue
        out.append(s)
    txt="\n".join(out)
    return re.sub(r"\n{3,}","\n\n",txt).strip("\n")
res={}
for f in sorted(glob.glob(T+"/*.txt")):
    b=os.path.basename(f); y=int(b[:4])
    ismg=bool(re.search(r"mg|answers",b,re.I))
    L=open(f,encoding="utf8").read().replace("\f","\n").split("\n")
    r=res.setdefault(y,{"mc":[],"key":{},"written":[],"mg":{}})
    if ismg:
        for l in L[:80]:
            m=re.fullmatch(r"\s*(\d{1,2})\s+([ABCD])\s*",l)
            if m: r["key"][int(m[1])]=m[2]
        continue
    # Section I
    s=next(i for i,l in enumerate(L) if l.strip()=="Section I")
    e=next(i for i,l in enumerate(L) if i>s and re.search(r"Section II\b",l))
    cur=None
    for l in L[s:e]:
        m=re.match(r"^\s{0,3}(\d{1,2})\s{2,}(\S.*)$",l)
        if m and int(m[1])==len(r["mc"])+1:
            cur={"n":int(m[1]),"lines":[m[2]]}; r["mc"].append(cur)
        elif cur: cur["lines"].append(l)
    for q in r["mc"]:
        t=clean(q.pop("lines")); q["raw"]=t
        q["opts"]=re.findall(r"(?m)^\s*([ABCD])\.\s+",t)
    # written
    idx=[(i,int(m[1]),int(m[2])) for i,l in enumerate(L) for m in [re.match(r"^\s*Question (\d{2}) \((\d+) marks\)\s*$",l)] if m]
    seen={}
    for k,(i,n,mk) in enumerate(idx):
        j=idx[k+1][0] if k+1<len(idx) else len(L)
        body=clean(L[i+1:j])
        if n not in seen or len(body)>len(seen[n]["raw"]): seen[n]={"n":n,"marks":mk,"raw":body}
    r["written"]=[seen[n] for n in sorted(seen)]
for y in sorted(res):
    r=res[y]
    bad=[q["n"] for q in r["mc"] if q["opts"]!=list("ABCD")]
    print(y,"mc",len(r["mc"]),"key",len(r["key"]),"written",[(w["n"],w["marks"],len(w["raw"])) for w in r["written"]],"mc-nonstd-options",bad)
json.dump(res,open("raw.json","w"),indent=1,ensure_ascii=False)
