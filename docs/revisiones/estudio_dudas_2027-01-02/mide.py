import json,collections as C
S="/tmp/claude-0/s/831423590650/scratchpad/"
fx=json.load(open(S+"duda/fx.json")); cop=set(map(int,json.load(open(S+"copas.json"))))
it=json.load(open(S+"items.json")); it=it if isinstance(it,list) else it.get("items") or it.get("todos")
cop|={i["fixtureId"] for i in it if i.get("copa")}
P={json.loads(l)["id"]:json.loads(l) for l in open(S+"duda/partes.jsonl")}
L={"local":"a","noVisita":"ax","visita":"b","noLocal":"bx"}
V=[]
for i,p in P.items():
    f=fx.get(str(i)); 
    if not p["entrar"] or not f or f["golesLocal"] is None: continue
    g,h=f["golesLocal"],f["golesVisitante"]; r="a" if g>h else "b" if h>g else "x"
    pr=p["prob"]; 
    if not pr or not isinstance(pr,dict) or pr.get("local") is None: pr=None
    e=None if not pr else ("a" if pr["local"]>pr["visita"] else "b"); mx=max(pr["local"],pr["visita"]) if pr else None
    c=(p["conclusion"] or {}).get("valor"); ac=None if c not in L else r in L[c]
    V.append(dict(id=i,fecha=p["fecha"],copa=i in cop,dec=p["entrar"]["decision"],mot=p["entrar"].get("motivos") or [],porque=p["entrar"].get("porque") or "",r=r,eleg=e and r==e,doble=e and r in e+"x",p=mx,c=c,ac=ac,once=all(p["once"].values()),partido=f"{p['a']}–{p['b']}"))
if __name__=="__main__":
    print("partes",len(P),"con entrar y resultado",len(V),"copas",sum(v["copa"] for v in V),"desde",min(v["fecha"] for v in V))
    def fila(n,x):
        y=[v for v in x if v["eleg"] is not None]; z=[v for v in x if v["ac"] is not None]
        if y: print(f"  {str(n):46} n={len(x):3} elegido {sum(v['eleg'] for v in y)}/{len(y)}={100*sum(v['eleg'] for v in y)/len(y):.0f}% prob {sum(v['p'] for v in y)/len(y):.0f} | doble {100*sum(v['doble'] for v in y)/len(y):.0f}% | concl {sum(v['ac'] for v in z)}/{len(z)}")
    for et,X in (("SIN COPAS",[v for v in V if not v["copa"]]),("COPAS",[v for v in V if v["copa"]])):
        print(et)
        for d in ("entraria","dudo","noEntraria"): fila(d,[v for v in X if v["dec"]==d])
        for m in sorted({m for v in X for m in v["mot"]}): fila(m,[v for v in X if m in v["mot"] and v["dec"]!="entraria"])
        for m in sorted({m for v in X for m in v["mot"]}): fila("solo "+m,[v for v in X if v["mot"]==[m] and v["dec"]!="entraria"])
        for a,b in ((0,40),(40,45),(45,50),(50,60),(60,101)):
            for d in ("entraria","dudo","noEntraria"): fila((a,b,d),[v for v in X if v["p"] and a<=v["p"]<b and v["dec"]==d])
        for o in (True,False):
            for d in ("entraria","dudo","noEntraria"): fila(("once",o,d),[v for v in X if v["once"]==o and v["dec"]==d])
