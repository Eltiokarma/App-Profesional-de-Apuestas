import json,sys,math
S="/tmp/claude-0/s/831423590650/scratchpad/"; sys.path.insert(0,S+"duda"); import mide
X=[]
for v in mide.V:
    if v["copa"]: continue
    p=json.load(open(S+f"falla/p/{v['id']}.json")); pr=p["pronostico"]["probabilidades"]
    e,r,rv=("a","b","visita") if pr["local"]>pr["visita"] else ("b","a","local")
    L=p.get("lecturaSad") or {}; R=L.get("reventonCalculado") or {}; es=L.get("espina") or {}
    t={k:((R.get(s) or {}).get("espinaTarjeta") or {}) for k,s in(("E",e),("R",r))}
    d=dict(per=not v["doble"],gana=v["eleg"],esp=p["vsMercado"]["seleccion"][rv]["mercado"]/100,eg=p["vsMercado"]["seleccion"]["local" if rv=="visita" else "visita"]["mercado"]/100,dec=v["dec"],id=v["id"],partido=v["partido"])
    for k,s in(("E",e),("R",r)):
        d["t"+k]=t[k].get("lectura"); d["f"+k]=t[k].get("fuerza"); d["s"+k]=(es.get(s) or {}).get("lectura")
        x=R.get(s) or {}; d["r"+k]=(x.get("riesgo") or {}).get("nivel"); d["sg"+k]=(x.get("actual") or {}).get("signo")
        d["x"+k]=(x.get("extremo") or {}); o=x.get("otrasFamilias") or {}; d["dc"+k]=(o.get("perfilDc") or {}).get("noPierde"); d["ng"+k]=(o.get("perfilDc") or {}).get("noGana"); d["n"+k]=(o.get("perfilDc") or {}).get("partidos") or 0
        d["rec"+k]=any(f["familia"] in("noPierde","gana","noPierde") and f["valor"] and f["record"]!="no" for f in o.get("familias") or [])
    X.append(d)
def l(n,a,b=None):
    if not a: print(n,"0"); return
    s=f"{n:58} n={len(a):3} perdió {sum(d['per'] for d in a):2} ({100*sum(d['per'] for d in a)/len(a):.0f}%) esp {sum(d['esp'] for d in a):.1f} | ganó {sum(d['gana'] for d in a)}/{sum(d['eg'] for d in a):.0f}"
    z=(sum(d['per'] for d in a)-sum(d['esp'] for d in a))/math.sqrt(sum(d['esp']*(1-d['esp']) for d in a)); print(s,f"z {z:+.1f}", "|",{k:f"{sum(d['per'] for d in a if d['dec']==k)}/{sum(d['dec']==k for d in a)}" for k in("entraria","dudo","noEntraria")})
def g(n,f): l(n,[d for d in X if f(d)])
contra=lambda d:d["tE"] in("negativa","cero") or d["tR"]=="positiva"
fav=lambda d:d["tE"]=="positiva" and d["tR"]!="positiva"
import collections as C; print(C.Counter((d["tE"],d["tR"]) for d in X)); print(C.Counter((d["sE"],d["sR"]) for d in X))
print("-- tarjeta de la app"); g("a favor (elegido sigue ganando, rival no)",fav); g("en contra (alguna)",contra); g("  elegido: sigue perdiendo",lambda d:d["tE"]=="negativa"); g("  elegido: cero",lambda d:d["tE"]=="cero"); g("  rival: sigue ganando",lambda d:d["tR"]=="positiva"); g("  las dos",lambda d:d["tE"]=="negativa" and d["tR"]=="positiva"); g("sin tarjeta clara",lambda d:not contra(d) and not fav(d))
# siguió: la espina del ensayo repite la tarjeta en todo lado que iba en contra
def sig(d):
    a=[]
    if d["tE"] in("negativa","cero"): a.append(d["sE"]==d["tE"])
    if d["tR"]=="positiva": a.append(d["sR"]=="positiva")
    return all(a)
g("en contra y el ensayo la siguió",lambda d:contra(d) and sig(d)); g("en contra y el ensayo NO la siguió",lambda d:contra(d) and not sig(d))
print("-- espina del ensayo"); ce=lambda d:d["sE"] in("negativa","cero") or d["sR"] in("positiva","cero"); g("ensayo: a favor",lambda d:not ce(d)); g("ensayo: en contra",ce); g("  elegido negativa",lambda d:d["sE"]=="negativa"); g("  elegido cero",lambda d:d["sE"]=="cero"); g("  rival positiva",lambda d:d["sR"]=="positiva")
print("-- riesgo / techo"); g("elegido racha + riesgo alto o muy alto",lambda d:d["sgE"]=="+" and d["rE"] in("alto","muy alto")); g("elegido racha + riesgo bajo o medio",lambda d:d["sgE"]=="+" and d["rE"] in("bajo","medio")); g("elegido cerca del techo o en extremo (racha +)",lambda d:d["sgE"]=="+" and (d["xE"].get("cerca") or d["xE"].get("activo"))); g("elegido + techo con riesgo bajo (como Lazio)",lambda d:d["sgE"]=="+" and d["rE"]=="bajo" and (d["xE"].get("cerca") or d["xE"].get("activo")))
print("-- rival que no pierde en su condición (>=30 partidos)")
for a,b in((0,.5),(.5,.6),(.6,.7),(.7,.75),(.75,1.01)): g(f"rival no pierde {a}-{b}",lambda d:d["dcR"] and d["nR"]>=30 and a<=d["dcR"]<b)
g("rival no pierde >=60",lambda d:d["dcR"] and d["nR"]>=30 and d["dcR"]>=.6); g("rival no pierde <60",lambda d:d["dcR"] and d["nR"]>=30 and d["dcR"]<.6)
g("rival LOCAL no pierde >=70",lambda d:d["dcR"] and d["nR"]>=30 and d["dcR"]>=.7 and "x" and d["dcR"]>=.7 and True)
print([ (d["partido"],d["per"],d["gana"],d["dec"]) for d in X if d["dcR"] and d["nR"]>=30 and d["dcR"]>=.75])
print("-- no seguidas por fuerza")
for fz in("fuerte","debil"):
    f=lambda d:(d["tE"]=="negativa" and d["fE"]==fz) or (d["tR"]=="positiva" and d["fR"]==fz)
    g(f"en contra {fz}",f); g(f"   no seguida",lambda d:f(d) and not sig(d)); g(f"   seguida",lambda d:f(d) and sig(d))
ca=[(d["tE"],d["sE"]) for d in X if d["tE"]]+[]; print("elegido",C.Counter(ca)); print("rival",C.Counter((d["tR"],d["sR"]) for d in X if d["tR"]))
from math import comb
a,b,c,e=18,76,5,35; N=b+e;K=a+c; print("Fisher una cola",sum(comb(b,i)*comb(e,K-i) for i in range(a,K+1))/comb(N,K))
a,b,c,e=23,111,19,136; N=b+e;K=a+c; print("contra vs favor",sum(comb(b,i)*comb(e,K-i) for i in range(a,K+1) if K-i<=e)/comb(N,K))
