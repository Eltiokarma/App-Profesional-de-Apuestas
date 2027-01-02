import json,sys,collections as C
S="/tmp/claude-0/s/831423590650/scratchpad/"
for l,n,cond in(("a","Fiorentina","Local"),("b","Lazio","Visita")):
    c=json.load(open(S+f"falla/const_{l}.json"))[::-1]
    assert all(x["fecha"]<"2027-01-02" for x in c)
    R=lambda x:"G" if x["golesFavor"]>x["golesContra"] else "P" if x["golesFavor"]<x["golesContra"] else "E"
    print("==",n,len(c),c[0]["fecha"][:10])
    def prof(t,X): r=C.Counter(map(R,X)); print(f"  {t}: {len(X)} partidos G{r['G']} E{r['E']} P{r['P']} no pierde {100*(r['G']+r['E'])/len(X):.0f}%")
    K=[x for x in c if x["condicion"]==cond]; prof(cond,K); prof("últimos 20",K[-20:]); prof("esta temporada",[x for x in K if x["fecha"]>="2026-08-01"]); prof("desde 07/09",[x for x in K if x["fecha"]>="2026-09-07"]); prof("contra rival 3+",[x for x in K if x["nivelRival"]>=3]); prof("contra 3.4+",[x for x in K if x["nivelRival"]>=3.4])
    for t in sorted({x["temporada"] for x in K}): prof(t,[x for x in K if x["temporada"]==t])
    for X,et,keys in((c,"total",["positivo","negativo","golesAnotado","golesRecibido","dc"]),(K,cond,[f"positivo{cond}",f"negativo{cond}",f"goles{cond}Anotado",f"goles{cond}Recibido",f"dc{cond}"])):
        for k in keys:
            v=[x["k"][k] for x in X]; h=v[-1]
            if abs(h)<.01: print("  ",et,k,"cerrada"); continue
            prev=v[:-1]; mx=max(prev,key=abs); pc=100*sum(abs(a)<abs(h) for a in prev)/len(prev)
            # lo que siguió a estar en |K|>=0.9h (mismo signo)
            nx=[(X[i+1],v[i+1],v[i]) for i in range(len(v)-1) if v[i]*h>0 and abs(v[i])>=.9*abs(h)]
            r=C.Counter(R(x) for x,_,_ in nx)
            sube=sum(abs(b)>abs(a) for _,b,a in nx); cero=sum(abs(b)<.01 for _,b,a in nx)
            print("  ",et,k,f"hoy {h:.1f} máx previo {mx:.1f} percentil {pc:.0f}; otras veces desde ahí {len(nx)}: {dict(r)} sube {sube} a cero {cero}")
    print("  últimos 6:",[(x["fecha"][:10],x["condicion"][0],x["rivalNombre"],f"{x['golesFavor']}-{x['golesContra']}") for x in K[-6:]])
