import json,math,collections as C
import glob
import sys
S=sys.argv[1].rstrip("/")+"/"  # carpeta con pru/ y duda/fx.json
fx=json.load(open(S+"duda/fx.json")); E=[];A=[]
for f in glob.glob(S+"pru/1*.json"):
    d=json.load(open(f)); x=fx.get(str(d["fixtureId"])); 
    if not x or x.get("golesLocal") is None: continue
    L=d.get("lecturaSad") or {}; rc=L.get("reventonCalculado") or {}; es=L.get("espina") or {}
    pr=(d.get("pronostico") or {}).get("probabilidades") or {}
    if not pr.get("local"): continue
    sel=(d.get("vsMercado") or {}).get("seleccion") or {}
    df=x["golesLocal"]-x["golesVisitante"]; el="a" if pr["local"]>pr["visita"] else "b"
    for s in "ab":
        r=rc.get(s) or {}; t=(r.get("actual") or {}).get("signo"); c=((r.get("condicion") or {}).get("actual") or {}).get("signo")
        e=es.get(s) or {}; e=e if isinstance(e,dict) else {}
        res=df if s=="a" else -df
        m=lambda k:(sel.get(k) or {}).get("mercado") or pr[k]
        q=dict(id=d["fixtureId"],t=t or "0",c=c or "0",g=e.get("guia"),l=e.get("lectura"),res=(res>0)-(res<0),el=s==el,
          G=m("local" if s=="a" else "visita")/100,P=m("visita" if s=="a" else "local")/100,tc="cuota" if sel else "nuestra",
          por=e.get("porque") or "",kt=abs((r.get("actual") or {}).get("k") or 0),kc=abs(((r.get("condicion") or {}).get("actual") or {}).get("k") or 0))
        A.append(q)
def t(n,v):
    k=len(v)
    if not k: return print(n,0)
    P=sum(r["P"] for r in v);G=sum(r["G"] for r in v);p=sum(r["res"]<0 for r in v);g=sum(r["res"]>0 for r in v); print(f"{n:46s} {k:3d} perdió {p} (esp {P:.1f}, {(p-P)/math.sqrt(sum(r['P']*(1-r['P']) for r in v)):+.1f}) ganó {g} (esp {G:.1f})")
op=lambda r:{r["t"],r["c"]}=={"+","-"}
print(len(A),C.Counter((r["t"]+r["c"]) for r in A),C.Counter(r["tc"] for r in A))
for n,z in(("ELEGIDO",True),("RIVAL",False)):
    print(n)
    for k in("++","--","+-","-+"): t("  total,condición "+k,[r for r in A if r["el"]==z and r["t"]+r["c"]==k])
    t("  se contradicen",[r for r in A if r["el"]==z and op(r)])
    t("  otra",[r for r in A if r["el"]==z and not op(r)])
X=[r for r in A if op(r)]
print("contradicción: lados",len(X),"partidos",len({r["id"] for r in X}),C.Counter(r["g"] for r in X))
print("la nombra",sum(("local" in r["por"] or "visita" in r["por"]) for r in X))
sg={"+":1,"-":-1}; lec={"positiva":1,"cero":0,"negativa":-1}
for g in("total","condicion","pronostico"):
    v=[r for r in X if r["g"]==g and r["l"] in lec]
    if v: print(g,len(v),"lectura acertó",sum(lec[r["l"]]==r["res"] for r in v)); t("   elegidos",[r for r in v if r["el"]])
print("todas las demás: lectura acertó",sum(lec[r["l"]]==r["res"] for r in A if not op(r) and r["l"] in lec),sum(1 for r in A if not op(r) and r["l"] in lec))
print("resultado del lado de la total",sum(sg[r["t"]]==r["res"] for r in X),"de la condición",sum(sg[r["c"]]==r["res"] for r in X),"empate",sum(r["res"]==0 for r in X))
