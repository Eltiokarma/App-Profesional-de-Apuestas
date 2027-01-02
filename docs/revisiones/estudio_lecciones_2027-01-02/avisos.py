import json,glob,re,collections as C
import sys
S=sys.argv[1].rstrip("/")+"/"  # carpeta con pru/ (los partes), duda/fx.json (los resultados) y lecc/
fx=json.load(open(S+"duda/fx.json")); N=C.Counter(); E=C.defaultdict(list); tot=0
def tx(v): return v if isinstance(v,str) else json.dumps(v,ensure_ascii=False) if v else ""
RAC=r"racha|seguid[ao]s|no gana (de|hace)|perdi[óo] (cuatro|tres|las|dos)|ventajas? perdidas?|perdi[óo] .{0,20}ventaja|gan[óo] (las|los|sus)|antecedente|históric"
for f in glob.glob(S+"pru/1*.json"):
    d=json.load(open(f)); i=str(d["fixtureId"]); x=fx.get(i)
    if not x or x["fecha"][:10]<"2026-12-09": continue
    tot+=1
    def hit(k,e): N[k]+=1; E[k].append(i+":"+e[:170])
    for b in (d.get("tde") or {}).get("bloques") or []:
        s=b.get("equipo"); r=b.get("reasignacion") or {}; N["_tde"]+=1
        for k in("siIguala","siLeEmpatan"):
            q=r.get(k) or {}; n=tx(q.get("nota"))+" "+tx(q.get("porqueDesenlace"))
            if q and "ECHADA" in tx(q.get("tipologia")) and re.search(r"le sirve|penales|cuida el punto|conforma",n): hit("1 empate le sirve",k+" "+n)
        q=r.get("siExpulsion") or {}
        if q:
            N["_exp"]+=1
            if not re.search(r"(?i)empat|igual|0-0",tx(q.get("nota"))): hit("3 expulsion sin empatando",tx(q.get("nota")))
        dt=[y for y in (d.get("dtp") or {}).get("bloques") or [] if y.get("foco")==s or y.get("equipo")==s]
        vr=((dt[0].get("apertura") or dt[0]).get("m2") or {}).get("veredictoRamas") if dt else None
        q=r.get("siRecibePrimero") or {}
        if vr and q.get("desenlace")=="abierto" and "DESFAV" in tx((vr.get("persiguiendo") or {})).upper()[:400] and (q.get("sob1") or 0)>=1: hit("2 abierto con DESFAV",tx(q.get("porqueDesenlace")))
    m=d.get("matriz") or {}; fa=tx((d.get("pronostico") or {}).get("falsador")); ma=tx((d.get("pronostico") or {}).get("marcador"))
    rompe=[b.get("equipo") for b in (d.get("tde") or {}).get("bloques") or [] if any((v or {}).get("desenlace")=="se_rompe" for v in (b.get("reasignacion") or {}).values() if isinstance(v,dict))]
    if rompe:
        N["_rompe"]+=1
        if not re.search(r"golead|tres o más|3 o más|por tres|cuatro|0-3|3-0|1-3|3-1|dos o más",fa+ma): hit("4 se_rompe sin goleada",ma)
    for s in"ab":
        g=tx(((m.get(s) or {}).get("perder") or {}).get("gatillo")); N["_mat"]+=1
        if re.search(r"(l[ií]nea|pareja|zaga|pivote)[^.;]{0,30}(nuev|debut|se estrena|sin partidos)|EJE-DEB",g): hit("6 linea nueva de gatillo",g)
    for y in (d.get("dtp") or {}).get("bloques") or []:
        m2=(y.get("apertura") or y).get("m2") or {}; vr=m2.get("veredictoRamas") or {}; N["_dtp"]+=1
        for k,v in vr.items():
            z=tx((v or {}).get("razon") if isinstance(v,dict) else v); N["_ramas"]+=1
            if re.search(RAC,z,re.I): hit("5 rama apoyada en racha",k+" "+z)
            if isinstance(v,dict) and "FAV"==tx(v.get("veredicto"))[:3].upper():
                N["_fav"]+=1
                if not re.search(r"conced|deja|regala",z): hit("8 FAV sin conceder",k+" "+z)
        al=tx(vr)
        if re.search("expuls",tx(m2)):
            N["_vexp"]+=1
            if not re.search(r"con diez|uno menos|expuls|con 10",al): hit("7 expulsion sin linea",al)
print(tot,dict(N))
for k in sorted(E): print("\n##",k,len(E[k]),"partidos",len({e.split(':')[0] for e in E[k]})); print("\n".join(E[k][4:16]))
