import json,glob,re,collections as C
import sys
S=sys.argv[1].rstrip("/")+"/"  # carpeta con pru/ (los partes), duda/fx.json (los resultados) y lecc/
fx=json.load(open(S+"duda/fx.json"))
R=[]
for f in sorted(set(glob.glob(S+"pru/1*.json"))):
    d=json.load(open(f)); i=str(d["fixtureId"]); x=fx.get(i)
    if not x or x.get("golesLocal") is None: continue
    L=d.get("lecturaSad") or {}; rc=L.get("reventonCalculado") or {}; es=L.get("espina") or {}
    pr=(d.get("pronostico") or {}).get("probabilidades") or {}
    if not pr.get("local"): continue
    dif=x["golesLocal"]-x["golesVisitante"]
    for s in "ab":
        b=rc.get(s) or {}; e=es.get(s) or {}
        if not isinstance(e,dict): continue
        a=b.get("actual"); 
        g=e.get("guia")
        bb=b
        if g=="condicion" and (b.get("condicion") or {}).get("actual"): bb=b["condicion"]; a=bb["actual"]
        if not a or not a.get("signo"): continue
        r=(bb.get("riesgo") or {}); rv=bb.get("rival") or b.get("rival") or {}
        res=dif if s=="a" else -dif
        sg=1 if a["signo"]=="+" else -1
        sal="sigue" if res*sg>0 else "cero" if res==0 else "cambio"
        lec={"positiva":1,"negativa":-1,"cero":0}.get(e.get("lectura"))
        if lec is None: continue
        le="sigue" if lec==sg else "cero" if lec==0 else "cambio"
        pw=pr["local"] if (s=="a")==(sg==1) else pr["visita"]
        el=max(("local","empate","visita"),key=lambda k:pr[k] or 0)
        R.append(dict(id=i,s=s,fecha=x["fecha"][:10],copa=d.get("copa"),sg=sg,n=a.get("partidos"),am=a.get("amistosos") or 0,niv=r.get("nivel"),
          mov=(r.get("movimiento") or {}).get("sigue"),pw=pw/100,le=le,sal=sal,fav=rv.get("aFavor"),fv=rv.get("favorito"),
          porque=e.get("porque") or "",ex=(bb.get("extremo") or {}).get("activo"),cer=(bb.get("extremo") or {}).get("cerca"),
          elegido=(el=="local" and s=="a") or (el=="visita" and s=="b"),perdio=(0 if el=="local" and dif>0 or el=="visita" and dif<0 or el=="empate" and dif==0 else 1)))
json.dump(R,open(S+"lecc/burb.json","w"),ensure_ascii=False)
def t(n,v):
    if not v: print(n,0); return
    k=len(v); print(f"{n:52s} n={k:3d} siguió {sum(r['sal']=='sigue' for r in v):3d} ({sum(r['sal']=='sigue' for r in v)/k:.0%}) cero {sum(r['sal']=='cero' for r in v)/k:.0%} cambio {sum(r['sal']=='cambio' for r in v)/k:.0%} | tarjeta {sum(r['mov'] or 0 for r in v)/k:.0%} nuestro nº {sum(r['pw'] for r in v)/k:.0%} | partidos {len({r['id'] for r in v})}")
al=[r for r in R if r["niv"] in("alto","muy alto")]; ba=[r for r in R if r["niv"] not in("alto","muy alto")]
print(len(R),C.Counter(r["niv"] for r in R))
for n,v in(("bajo/medio",ba),("alto/muy alto",al)):
    for l in("sigue","cero","cambio"): t(n+" leyó "+l,[r for r in v if r["le"]==l])
    k=sum(r["le"]==r["sal"] for r in v); print("   acierto de la lectura",k,len(v),f"{k/len(v):.0%}")
si=[r for r in al if r["le"]=="sigue"]
p=re.compile; 
nv=lambda r:(r["fav"] or 0)*(1)>0 and re.search(r"nivel|favorito",r["porque"],re.I)
bj=lambda r:re.search(r"\bbaja|sin (su|sus|[A-Z])|fuera|lesion|suspend|ausen",r["porque"])
print("\nSIGUE contra riesgo alto"); t("nombra nivel a favor",[r for r in si if nv(r)]); t("nombra baja",[r for r in si if bj(r)]); t("nivel sin baja",[r for r in si if nv(r) and not bj(r)]);t("baja sin nivel",[r for r in si if bj(r) and not nv(r)]);t("los dos",[r for r in si if bj(r) and nv(r)]);t("ninguno",[r for r in si if not bj(r) and not nv(r)])
for a,b in((0,.5),(.5,1),(1,1.5),(1.5,9)): t(f"sigue, a favor {a}-{b}",[r for r in si if r["fav"] is not None and a<=r["fav"]<b])
t("sigue, amistosos",[r for r in si if r["am"]]);t("sigue +",[r for r in si if r["sg"]>0]);t("sigue -",[r for r in si if r["sg"]<0])
t("sigue, 1 partido",[r for r in si if r["n"]==1]);t("sigue, 2+",[r for r in si if r["n"]>1])
ns=[r for r in al if r["le"]!="sigue"]
print("\nmismo riesgo, no dijo sigue");
for a,b in((-9,0),(0,.5),(.5,1),(1,9)): t(f"a favor {a}-{b} (todos, riesgo alto)",[r for r in al if r["fav"] is not None and a<=r["fav"]<b])
t("nivel>=.5 dijo sigue",[r for r in si if (r["fav"] or 0)>=.5]); t("nivel>=.5 no dijo sigue",[r for r in ns if (r["fav"] or 0)>=.5])
