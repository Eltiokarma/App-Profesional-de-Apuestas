import sys,re,json,collections as C; sys.path.insert(0,"/tmp/claude-0/s/831423590650/scratchpad/duda"); import mide
V=[v for v in mide.V if not v["copa"]]
def res(n,x):
    y=[v for v in x if v["eleg"] is not None]; z=[v for v in x if v["ac"] is not None]
    if y: print(f"{n:52} n={len(y):3} ganó {sum(v['eleg'] for v in y):3}={100*sum(v['eleg'] for v in y)/len(y):.0f}% esperado {sum(v['p'] for v in y)/len(y):.0f}% doble {sum(v['doble'] for v in y):3}={100*sum(v['doble'] for v in y)/len(y):.0f}% concl {sum(v['ac'] for v in z)}/{len(z)}")
print("total",len(V),min(v["fecha"] for v in V))
for d in ("entraria","dudo","noEntraria"): res(d,[v for v in V if v["dec"]==d])
D=[v for v in V if v["dec"]!="entraria"]
for m in ("ONCE-INCIERTO","LECTURA-CONTRA-EL-NUMERO","CONTEXTO-RARO","OTRO","NADA-EN-JUEGO","FALTAN-DATOS"):
    res(m,[v for v in D if m in v["mot"]]); res("  sola "+m,[v for v in D if v["mot"]==[m]])
print("-- por periodo, decisión")
for a,b in (("2026-11-21","2026-12-09"),("2026-12-09","2026-12-22"),("2026-12-22","2027-01-09")):
    x=[v for v in V if a<=v["fecha"]<b]; print(a,len(x),C.Counter(v["dec"] for v in x),C.Counter(m for v in x if v["dec"]!="entraria" for m in v["mot"]))
H=re.compile(r"(la|las dos) hojas?|onces? oficial(es)? (ya|cerró|pone)|dos onces oficiales|once oficial ya",re.I)
x=[v for v in V if v["fecha"]>="2026-12-22"]
print("-- desde 22/12 con la hoja nombrada",C.Counter((v["dec"],bool(H.search(v["porque"]))) for v in x))
R=[v for v in x if re.search(r"duda[^.]{0,40}once|respond|contest|resolvi|cerr|confirm",v["porque"]) and H.search(v["porque"])]
print("la hoja respondió:",len(R),C.Counter(v["dec"] for v in R),C.Counter(m for v in R for m in v["mot"])); 
for d in ("entraria","dudo","noEntraria"): res("  tras hoja "+d,[v for v in R if v["dec"]==d])
print("-- once con la hoja puesta y que siguió ONCE",sum("ONCE-INCIERTO" in v["mot"] and v["once"] for v in D))
print("-- mismo tamaño de favorito")
for a,b in ((0,45),(45,55),(55,65),(65,101)):
    for d in ("entraria","dudo","noEntraria"): res(f"{a}-{b} {d}",[v for v in V if v["p"] and a<=v["p"]<b and v["dec"]==d])
    for m in ("ONCE-INCIERTO","LECTURA-CONTRA-EL-NUMERO","CONTEXTO-RARO"): res(f"   {a}-{b} {m}",[v for v in D if v["p"] and a<=v["p"]<b and m in v["mot"]])
