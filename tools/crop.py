import pymupdf as fitz, json, re, os, sys, numpy as np
from PIL import Image
U="papers/"
import glob
PDF={int(os.path.basename(f)[:4]):os.path.basename(f) for f in glob.glob(U+"*-hsc-business-studies.pdf")}
Z=2.0
ANS=re.compile(r"^[_.…\s�]{6,}$")
JUNK=re.compile(r"Office Use Only|Do NOT write|continues on page|\(continued\)|End of Question|Please turn over|^\s*[–-]\s*\d+\s*[–-]\s*$|^\s*\d{8,10}\s*$|©|extra writing space|HIGHER SCHOOL|End of paper|^\s*OR\s*$",re.I)
def lines(page):
    out=[]
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            t=re.sub(r"\s+"," ","".join(s["text"] for s in l["spans"]).replace("\xa0"," ")).strip()
            if t: out.append((l["bbox"],t,l.get("dir",(1,0))))
    out.sort(key=lambda x:(round(x[0][1]),x[0][0]))
    return out
def render(page,y0,y1,white=(),xr=None):
    W=page.rect.width
    x0,x1=xr if xr else (36,W-30)
    clip=fitz.Rect(x0,max(0,y0),x1,min(page.rect.height,y1))
    pm=page.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=clip,colorspace=fitz.csGRAY)
    a=np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.height,pm.width).copy()
    for (x0,ya,x1,yb) in white:
        r0=int((ya-clip.y0)*Z)-1; r1=int((yb-clip.y0)*Z)+2; c0=int((x0-clip.x0)*Z)-1; c1=int((x1-clip.x0)*Z)+2
        a[max(0,r0):max(0,r1),max(0,c0):max(0,c1)]=255
    return a
def squeeze(a,rm_rules=True,maxgap=26):
    ink=a<170
    rows=ink.any(1)
    # bands
    bands=[];i=0;H=len(rows)
    while i<H:
        if rows[i]:
            j=i
            while j<H and rows[j]: j+=1
            cols=np.where(ink[i:j].any(0))[0]
            bands.append([i,j,cols.min(),cols.max()])
            i=j
        else: i+=1
    if not bands: return None
    Wd=a.shape[1]
    rule=[(b[1]-b[0])<=6 and (b[3]-b[2])>0.55*Wd and ink[b[0]:b[1],b[2]:b[3]].any(0).mean()>0.22 for b in bands]
    rem=[False]*len(bands)
    if rm_rules:
        for k,b in enumerate(bands):
            if not rule[k]: continue
            ga=b[0]-bands[k-1][1] if k>0 else 99
            gb=bands[k+1][0]-b[1] if k+1<len(bands) else 99
            pa=k>0 and rule[k-1]; nb=k+1<len(bands) and rule[k+1]
            if (ga>=14 or pa) and (gb>=14 or nb): rem[k]=True
    keep=[b for k,b in enumerate(bands) if not rem[k]]
    if not keep: return None
    parts=[];prev=None
    for b in keep:
        if prev is not None:
            gap=min(b[0]-prev,maxgap); parts.append(np.full((gap,Wd),255,np.uint8))
        parts.append(a[b[0]:b[1]]); prev=b[1]
    out=np.vstack(parts)
    cols=np.where((out<170).any(0))[0]
    return out[:,max(0,cols.min()-8):min(Wd,cols.max()+9)]
def save(arrs,path):
    arrs=[x for x in arrs if x is not None]
    if not arrs: return False
    w=max(x.shape[1] for x in arrs)
    arrs=[np.pad(x,((0,0),(0,w-x.shape[1])),constant_values=255) for x in arrs]
    out=[]
    for i,x in enumerate(arrs):
        if i: out.append(np.full((18,w),255,np.uint8))
        out.append(x)
    im=Image.fromarray(np.pad(np.vstack(out),8,constant_values=255))
    im=im.quantize(16,dither=Image.Dither.NONE); im.save(path,optimize=True); return True
data=json.load(open("data.json")); os.makedirs("img",exist_ok=True)
only=set(sys.argv[1:])
log=[]
for y in sorted(PDF):
    doc=fitz.open(U+PDF[y]); P=[lines(p) for p in doc]
    # --- Section I positions
    s2=next(i for i,L in enumerate(P) if any(re.match(r"Question 21 \(",t) for _,t,_ in L))
    pos={};use=[]
    n=1
    for pi in range(1,s2+1):
        for bb,t,_ in P[pi]:
            m=re.match(r"^(\d{1,2})(\s|$)",t)
            if m and int(m[1])==n and bb[0]<90: pos[n]=(pi,bb[1]); n+=1
            if re.search(r"(Use the|Refer to).*(to answer|Question)",t): use.append((pi,bb[1]))
        if n>20: break
    def footer(pi,after):
        ys=[bb[1] for bb,t,d in P[pi] if bb[1]>after+5 and JUNK.search(t) and abs(d[0])>0.5]
        return min(ys) if ys else doc[pi].rect.height-45
    def xr(pi):
        hs=[bb for bb,t,d in P[pi] if abs(d[0])>0.5 and not JUNK.search(t)]
        return (max(30,min(b[0] for b in hs)-10),min(doc[pi].rect.width-30,max(b[2] for b in hs)+10)) if hs else None
    def whites(pi):
        H=doc[pi].rect.height
        return [bb for bb,t,d in P[pi] if JUNK.search(t) or ANS.search(t) or abs(d[0])<0.5 or (re.fullmatch(r"\d{4}",t) and (bb[1]>H-80 or bb[1]<60))]
    def mc_region(pi,ya,yb): return squeeze(render(doc[pi],ya-3,yb-2,whites(pi),xr(pi)),rm_rules=False)
    for q in data:
        if q["y"]!=y or not q["fig"]: continue
        if only and q["id"] not in only: continue
        path=f"img/{q['id']}.png"
        if q["sec"]=="I":
            k=q["n"]
            if k not in pos: log.append(("nopos",q["id"])); continue
            pi,ya=pos[k]
            nxt=[v[1] for kk,v in pos.items() if v[0]==pi and v[1]>ya+2]+[u[1] for u in use if u[0]==pi and u[1]>ya+2]
            yb=min(nxt) if nxt else footer(pi,ya)
            arrs=[]
            if q["shared"] and q["shared"][1]>q["shared"][0]:
                a0=q["shared"][0]; p0,y0=pos[a0]
                cand=[u for u in use if u[0]==p0 and u[1]<y0] or [u for u in use if u[0]==p0-1]
                if cand:
                    u=max(cand); ue=y0 if u[0]==p0 else footer(u[0],u[1])
                    if not (k==a0 and u[0]==p0): arrs.append(mc_region(u[0],u[1],ue))
                    elif k==a0: ya=u[1]
                    if k!=a0 and u[0]!=p0 and False: pass
                    if k==a0 and u[0]!=p0: pass
                else: log.append(("nouse",q["id"]))
            arrs.append(mc_region(pi,ya,yb))
            ok=save(arrs,path)
        else:
            k=q["n"]; hdr=re.compile(rf"^Question {k} \(\d+ marks\)"); start=None
            for pi,L in enumerate(P):
                for bb,t,_ in L:
                    if hdr.match(t): start=(pi,bb[3])
            if not start: log.append(("nostart",q["id"])); continue
            stop=re.compile(rf"^Question {k+1} \(\d+ marks\)|^Section (III|IV)\b|^Question {k+1}\b")
            arrs=[];pi,ya=start
            while pi<len(P):
                L=P[pi]; txt=" ".join(t for _,t,_ in L)
                if pi>start[0] and (re.search(r"extra writing space|BLANK PAGE",txt,re.I)): pi+=1; ya=40; 
                else:
                    ends=[bb[1] for bb,t,_ in L if bb[1]>ya+2 and stop.search(t)]
                    eoq=[bb[1] for bb,t,_ in L if bb[1]>ya+2 and re.search(rf"End of Question {k}\b",t)]
                    yb=min(ends+eoq) if ends+eoq else footer(pi,ya)
                    if pi>start[0]:
                        cont=[bb[3] for bb,t,_ in L if re.search(rf"Question {k} \(continued\)",t)]
                        if cont: ya=max(cont)
                        elif not re.search(r"\w",txt): pi+=1; continue
                    arrs.append(squeeze(render(doc[pi],ya,yb,whites(pi),xr(pi))))
                    if ends or eoq: break
                    pi+=1; ya=40
                if pi-start[0]>5: break
            ok=save(arrs,path)
        log.append(("ok" if ok else "empty",q["id"]))
print({k:sum(1 for a,_ in log if a==k) for k in {a for a,_ in log}}); print([x for x in log if x[0]!="ok"])
