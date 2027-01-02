import json,math
import sys
S=sys.argv[1].rstrip("/")+"/"  # carpeta con pru/ (los partes), duda/fx.json (los resultados) y lecc/
R=json.load(open(S+"lecc/burb.json"))
pr={}
import glob
for f in glob.glob(S+"pru/1*.json"):
    d=json.load(open(f)); p=(d.get("pronostico") or {}).get("probabilidades") or {}
    if p.get("local"): pr[str(d["fixtureId"])]=p
def t(n,v):
    if not v: return print(n,0)
    k=len(v);g=e=p=0;G=E=P=0
    for r in v:
        q=pr[r["id"]]; w=q["local"] if r["s"]=="a" else q["visita"]; l=q["visita"] if r["s"]=="a" else q["local"]
        G+=w/100;E+=q["empate"]/100;P+=l/100
        o=r["sal"]; g+=o=="sigue"; e+=o=="cero"; p+=o=="cambio"
    sd=math.sqrt(G*(1-G/k)); sE=math.sqrt(E*(1-E/k))
    print(f"{n:44s} {k:3d} ganó {g} (esp {G:.1f}, {(g-G)/sd:+.1f}) empató {e} (esp {E:.1f}, {(e-E)/sE:+.1f}) perdió {p} (esp {P:.1f})")
M=[r for r in R if r["sg"]>0]
hi=lambda r:r["niv"] in("alto","muy alto")
t("racha + elegido, riesgo alto, dijo sigue",[r for r in M if r["elegido"] and hi(r) and r["le"]=="sigue"])
t("racha + elegido, riesgo alto, NO sigue",[r for r in M if r["elegido"] and hi(r) and r["le"]!="sigue"])
t("racha + elegido, riesgo bajo/medio, sigue",[r for r in M if r["elegido"] and not hi(r) and r["le"]=="sigue"])
t("racha + no elegido, riesgo alto, sigue",[r for r in M if not r["elegido"] and hi(r) and r["le"]=="sigue"])
v=sorted([r for r in M if r["elegido"] and hi(r) and r["le"]=="sigue"],key=lambda r:r["fecha"])
t(" 1.ª mitad",v[:len(v)//2]);t(" 2.ª mitad",v[len(v)//2:]); print(v[0]["fecha"],v[len(v)//2]["fecha"],v[-1]["fecha"]); print(" ".join(r["id"]+":"+r["sal"][:2] for r in v))
t(" con nivel a favor >=0.5",[r for r in v if (r["fav"] or 0)>=.5]);t(" con nivel <0.5",[r for r in v if (r["fav"] or 0)<.5])
