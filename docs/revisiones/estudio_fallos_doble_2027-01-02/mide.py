import json,os,sys,math,collections as C
S="/tmp/claude-0/s/831423590650/scratchpad/"; sys.path.insert(0,S+"duda"); import mide
V={v["id"]:v for v in mide.V if not v["copa"]}; X=[]
ROJA={1557537,1552263,1550240,1557519,1655702,1653977,1654321,1639843,1557500,1505584,1645558,1575232}
for i,v in V.items():
    f=S+f"falla/p/{i}.json"
    if not os.path.exists(f) or v["eleg"] is None: continue
    p=json.load(open(f)); q=p["pronostico"]; pr=q["probabilidades"]; e="a" if pr["local"]>pr["visita"] else "b"; r="b" if e=="a" else "a"
    lado={"a":"local","b":"visita"}; F=set(); E=lambda s:F.add(s)
    for a in p["alertas"] or []:
        l=a.get("equipo"); E(("E:" if l==e else "R:" if l==r else "·")+str(a["codigo"]))
    L=p.get("lecturaSad") or {}; es=L.get("espina") or {}
    for l,n in((e,"E"),(r,"R")):
        x=es.get(l) or {}; E(f"{n}:espina {x.get('lectura')}")
        rc=((L.get("reventonCalculado") or {}).get(l) or {}); a=rc.get("actual") or {}; E(f"{n}:racha {a.get('signo')} riesgo {(rc.get('riesgo') or {}).get('nivel')}")
        eq=p["equipos"][l]; m=(eq.get("dt") or {}).get("meses")
        if m is not None and m<2: E(f"{n}:DT menos de 2 meses")
        if (eq.get("porcentaje") or 99)<45: E(f"{n}:formación floja (<45)")
        ip=((eq.get("disponibilidad") or {}).get("ipNivel"))
        E(f"{n}:bajas {ip}")
    ea,er=(p["equipos"][e].get("porcentaje"),p["equipos"][r].get("porcentaje"))
    if ea is not None and er is not None: E("formación: elegido "+("arriba por 15+" if ea-er>=15 else "abajo por 15+" if er-ea>=15 else "parejo"))
    c=p.get("ciego") or {}
    if c.get("elegido"): 
        E("ciego "+("coincide" if c["elegido"]==lado[e] else "elige otro")); d=pr[lado[e]]-c.get(lado[e],0); E("ciego "+("5+ por debajo del publicado" if d>=5 else "5+ por encima" if d<=-5 else "parecido"))
    if (p.get("desconfianza") or {}).get("alerta",{}).get("activa"): E("DESCONFIAR")
    E("elegido "+lado[e])
    import re; z=re.search(r"(\d+[.,]?\d*) ?/ ?(\d+[.,]?\d*) ?/ ?(\d+[.,]?\d*)",str(q.get("motor") or "")); mo={"local":float(z[1].replace(",",".")),"visita":float(z[3].replace(",","."))} if z else {}
    if mo.get("local") is not None: E("motor "+("coincide" if max(("local","visita"),key=lambda k:mo[k])==lado[e] else "elige al rival"))
    for b in (p.get("dtp") or {}).get("bloques") or []:
        n="E" if b["equipo"]==e else "R"; k=((b.get("calculado") or {}).get("bloqueRival") or {}).get("clase")
        if k: E(f"{n}:juega contra bloque {k}")
    for m in v["mot"]: E("motivo "+m)
    ms=((p.get("vsMercado") or {}).get("seleccion") or {}); v["cr"]=(ms.get(lado[r]) or {}).get("mercado"); v["ce"]=(ms.get(lado[e]) or {}).get("mercado")
    X.append((v,F))
CUOTA="cuota" in sys.argv
if CUOTA:
    X=[x for x in X if x[0]["cr"]]
    for v,_ in X: v["p"]=v["ce"]
n=len(X); fp=[v for v,_ in X if not v["doble"]]; print("partidos",n,"fallos",len(fp))
# esperado de perder: la prob del rival
def loss(v): 
    return v["ri"]
P={json.loads(l)["id"]:json.loads(l)["prob"] for l in open(S+"duda/partes.jsonl")}
for v,_ in X: pr=P[v["id"]]; v["ri"]=(v["cr"]/100 if CUOTA else min(pr["local"],pr["visita"])/100); v["nr"]=(not v["doble"]) and v["id"] not in ROJA
T=C.Counter(f for _,F in X for f in F); out=[]
for f,k in T.items():
    a=[v for v,F in X if f in F]; b=[v for v,F in X if f not in F]
    if k<12 or n-k<12: continue
    pi=sum(not v["doble"] for v in a); es=sum(v["ri"] for v in a); sd=math.sqrt(sum(v["ri"]*(1-v["ri"]) for v in a))
    g=sum(v["eleg"] for v in a); ge=sum(v["p"] for v in a)/100
    out.append(((pi-es)/sd,f,k,pi,es,100*pi/k,100*sum(not v["doble"] for v in b)/len(b),g,ge,sum(v["nr"] for v in a)))
print("pierde total",len(fp),"esperado",round(sum(v["ri"] for v,_ in X),1),"variables",len(out))
for z,f,k,pi,es,t,u,g,ge,nr in sorted(out,reverse=True): print(f"{z:+.1f} {f:44} n={k:3} pierde {pi:2} esp {es:4.1f} ({t:.0f}% con / {u:.0f}% sin) gana {g}/{ge:.0f} sinRoja {nr}")
print("== mitades"); fs=sorted(v["fecha"] for v,_ in X); corte=fs[len(fs)//2]
def l(n,a):
    if a: print(f"{n:60} n={len(a):3} pierde {sum(not v['doble'] for v in a)} esp {sum(v['ri'] for v in a):.1f} gana {sum(v['eleg'] for v in a)}/{sum(v['p'] for v in a)/100:.1f}")
for f in ("motivo LECTURA-CONTRA-EL-NUMERO","motor elige al rival","motivo ONCE-INCIERTO","motivo CONTEXTO-RARO","E:juega contra bloque improvisado","elegido visita","E:bajas ambar","E:bajas rojo","ciego 5+ por debajo del publicado"):
    for h in (0,1): l(f"{f} mitad {h+1}",[v for v,F in X if f in F and (v["fecha"]>=corte)==bool(h)])
print(corte); D={"motivo LECTURA-CONTRA-EL-NUMERO","motor elige al rival","ciego 5+ por debajo del publicado"}
l("todo mitad1",[v for v,_ in X if v["fecha"]<corte]); l("todo mitad2",[v for v,_ in X if v["fecha"]>=corte])
l("elegido en techo o récord (alguna)",[v for v,F in X if F&{"E:K-CERCA-EXTREMO","E:K-CERCA-EXTREMO-CONDICION","E:FAMILIA-RECORD"}])
l("techo Y récord",[v for v,F in X if "E:FAMILIA-RECORD" in F and F&{"E:K-CERCA-EXTREMO","E:K-CERCA-EXTREMO-CONDICION"}])
l("techo/récord de visita",[v for v,F in X if "elegido visita" in F and F&{"E:K-CERCA-EXTREMO","E:K-CERCA-EXTREMO-CONDICION","E:FAMILIA-RECORD"}])
l("como Lazio: visita y contra defensa improvisada",[v for v,F in X if "elegido visita" in F and "E:juega contra bloque improvisado" in F])
l("entraría con menos de 50",[v for v,F in X if v["dec"]=="entraria" and v["p"]<50])
l("formación arriba 15+ y T.54 en los dos",[v for v,F in X if {"formación: elegido arriba por 15+","E:T.54","R:T.54"}<=F])
print("== azar"); import random; random.seed(1)
vs=[f for _,f,*_ in out]; idx={f:[j for j,(v,F) in enumerate(X) if f in F] for f in vs}
ri=[v["ri"] for v,_ in X]; esc=len(fp)/sum(ri); ri2=[x*esc for x in ri]
real=[]
def zs(y): 
    r=[]
    for f in vs:
        I=idx[f]; r.append(((sum(y[j] for j in I)-sum(ri2[j] for j in I))/math.sqrt(sum(ri2[j]*(1-ri2[j]) for j in I)),f))
    return r
R=sorted(zs([not v["doble"] for v,_ in X])); print("relativo al nivel general de fallos:"); print("menos",[(round(z,1),f) for z,f in R[:8]]); print("mas",[(round(z,1),f) for z,f in R[-8:]])
mx=[];mn=[];g2=[]
for _ in range(2000):
    z=[a for a,_ in zs([random.random()<q for q in ri2])]; mx.append(max(z)); mn.append(min(z)); g2.append(sum(abs(a)>=1.5 for a in z))
mx.sort(); mn.sort(); print("por azar: maximo tipico",round(mx[1000],1),"95%",round(mx[1900],1),"minimo tipico",round(mn[1000],1),"5%",round(mn[100],1),"| reales >=1.5:",sum(abs(z)>=1.5 for z,_ in R),"azar",sum(g2)/2000)
print("P(53 o menos)",sum(sum(random.random()<q for q in ri)<=53 for _ in range(4000))/4000)
