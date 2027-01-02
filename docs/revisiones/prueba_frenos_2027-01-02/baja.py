import sys,json,os,time,gzip
S="/tmp/claude-0/s/831423590650/scratchpad/"; sys.path.insert(0,S); sys.path.insert(0,"/home/user/App-Profesional-de-Apuestas")
from b import get
from backend.backtest_burbuja import padron
P=set(padron()); fx=json.load(open(S+"duda/fx.json"))
T=sorted({f[l]["id"] for f in fx.values() if f["ligaId"] in P for l in("local","visitante")}); print(len(P),"ligas",len(T),"equipos",flush=True)
os.makedirs(S+"falla/v",exist_ok=True); t0=time.time(); malos=0
for n,i in enumerate(T):
    f=S+f"falla/v/{i}.json.gz"
    if os.path.exists(f): continue
    c=get(f"/constantes/{i}?limit=500"); v=get(f"/niveles/{i}?limit=500"); q=get(f"/constantes-cuota/{i}")
    if not isinstance(c,list) or not isinstance(v,list): malos+=1; continue
    q=q if isinstance(q,list) else []
    d=dict(filas=[{**{k:x.get(k) for k in("fixtureId","fecha","condicion","rivalId","rivalNombre","nivelRival","ligaId","esInternacional","temporada","golesFavor","golesContra")},"k":{k:x["k"][k] for k in("positivo","negativo","positivoLocal","negativoLocal","positivoVisita","negativoVisita")},"q":{k:x["q"][k] for k in("local","visita","negativo")}} for x in c],niveles=[{"fecha":x["fecha"],"nivel":x["nivel"]} for x in v],cuota={x["fixtureId"]:[x["cuota"]["victoria"],x["cuota"]["empate"],x["cuota"]["derrota"]] for x in q if x["cuota"]["victoria"]})
    gzip.open(f,"wt").write(json.dumps(d))
    if n%100==0: print(n,round(time.time()-t0),malos,flush=True)
print("fin",malos)
