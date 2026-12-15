import json,glob,re,collections as C,os,sys
from datetime import date, datetime
sys.path.insert(0,'/home/user/App-Profesional-de-Apuestas')
from backend.analisis.escala import es_copa_nacional
from backend.ingesta.extractor import LIGAS_INTERNACIONALES
INT=set(LIGAS_INTERNACIONALES)
m=json.load(open('marcas.json')); ids=json.load(open('ids.json')); FX=m['fixtures']
P={i:json.load(open(f'partes/{i}.json')) for i in ids}
N=len(P)
def frac(n,d): return round(n/d,3) if d else None
REH=["DTP-REHACER","DT-VS-BANCO","FUERA-EN-LA-HOJA","ONCE-SIN-FILA-F1","EFE-RECOMPUTO-PENDIENTE","PARTE-OTRA-FECHA","ALERTA-CONDICIONAL-AL-ONCE"]
COND=re.compile(r"condicional|\bsi repite[n]?\b|sin (?:el )?once(?: oficial)?\b", re.I)
RES=re.compile(r"confirmad[ao]|descartad[ao]|sobre el grid|once tard[ií]o", re.I)
def res(f):
    gl,gv=f.get('golesLocal'),f.get('golesVisitante')
    if f.get('estado')!='finalizado' or gl is None or gv is None: return None
    return 'local' if gl>gv else 'visita' if gv>gl else 'empate'
copa={i for i in ids if es_copa_nacional(FX[i]['ligaId'],FX[i]['liga'],INT)}
out={"ventana":{"desde":os.environ.get("DESDE","2026-11-15"),"hasta":os.environ.get("HASTA","2026-12-15"),"criterio":"fecha UTC del partido (fixture)"}}
out['partes']=N
out['conVeredicto']=sum(1 for d in P.values() if d.get('veredicto'))
out['veredictoPoblacion']=dict(C.Counter(f"{d['veredicto']['seleccion']}+{d['veredicto']['modoEvaluacion']}" for d in P.values() if d.get('veredicto')))
out['copasNacionales']=len(copa)
out['partesPorDia']=dict(sorted(C.Counter(FX[i]['fecha'][:10] for i in ids).items()))
out['sinVeredicto']=[{"fixtureId":int(i),"fecha":FX[i]['fecha'][:16],"estado":FX[i]['estado']} for i in ids if not P[i].get('veredicto')]
# alertas
porTipo=C.Counter(); dato=C.Counter(); otros=C.Counter(); datoLados=C.Counter()
reh=C.Counter(); momento=C.Counter(); conReh=0; rehDetalle={}
nAl=[]
for i,d in P.items():
    al=d.get('alertas') or []
    cods=set(); codsO=set()
    for a in al:
        t=a.get('tipo'); porTipo[t]+=1
        if t=='dato': cods.add(a.get('codigo')); datoLados[a.get('codigo')]+=1
        else: codsO.add(f"{a.get('codigo')} ({t})")
    nAl.append(len([a for a in al if a.get('tipo')=='dato']))
    for c in cods: dato[c]+=1
    for c in codsO: otros[c]+=1
    r=set(c for c in cods if c in REH)
    for x in {a.get('momento') or 'sin momento' for a in al if a.get('codigo')=='DTP-REHACER'}: momento[x]+=1
    pf=(d.get('partido') or {}).get('fecha'); ff=FX[i]['fecha'][:10]
    try: dd=(date.fromisoformat(ff)-date.fromisoformat(str(pf)[:10])).days
    except Exception: dd=0
    if abs(dd)>1: r.add('PARTE-OTRA-FECHA')
    xi=d.get('xi') or {}
    lo={l for l in ('a','b') if len(((xi.get(l) or {}).get('once')) or [])>=11}
    for a in al:
        if a.get('tipo')!='dato' and COND.search(a.get('detalle') or '') and not RES.search(a.get('detalle') or ''):
            eq=a.get('equipo')
            if eq in lo or (eq not in ('a','b') and lo): r.add('ALERTA-CONDICIONAL-AL-ONCE')
    for c in r: reh[c]+=1
    if r: conReh+=1; rehDetalle[i]=sorted(r)
out['alertasPorTipo']=dict(porTipo)
out['alertasDatoPorParte']={"media":round(sum(nAl)/N,2),"sinNinguna":sum(1 for x in nAl if x==0)}
out['alertasDato']={c:{"partes":n,"fraccion":frac(n,N),"apariciones":datoLados[c]} for c,n in dato.most_common()}
out['alertasOtrosTipos']={c:{"partes":n,"fraccion":frac(n,N)} for c,n in otros.most_common()}
soloDTP=sum(1 for v in rehDetalle.values() if v==['DTP-REHACER'])
redep=0; conDato=0
for i,d in P.items():
    ud=[a.get('ultimoDepositoPrevio') for a in d.get('alertas') or [] if a.get('codigo')=='DTP-REHACER' and a.get('ultimoDepositoPrevio')]
    if not ud: continue
    conDato+=1
    cr=datetime.fromisoformat(d['creadoEn'].replace(' ','T')+'+00:00'); u=datetime.fromisoformat(max(ud).replace('Z','+00:00'))
    if (u-cr).total_seconds()>1800: redep+=1
out['rehacer']={"redepositoAntesDelPitazo":{"partesConDtpRehacerYFecha":conDato,"ultimoDepositoPrevioMasDe30minDespuesDelPrimero":redep},"codigos":REH,"partesConAlguno":conReh,"fraccion":frac(conReh,N),
  "porCodigo":{c:{"partes":reh.get(c,0),"fraccion":frac(reh.get(c,0),N)} for c in REH},
  "dtpRehacerPorMomento":dict(momento),"soloDtpRehacer":soloDTP}
# depositos: re-deposito antes del pitazo (evidencia de rehacer) via ultimoDepositoPrevio en DTP-REHACER
# recibo sellado (cadena)
cad={}
for f in glob.glob('cadenas/*.json'):
    for e in json.load(open(f)) or []:
        fid=str(e.get('fixtureId'))
        if fid in P and e.get('apertura'): cad.setdefault(fid,[]).append(e['apertura'])
conAp=len(cad); conUnion=0; union=C.Counter(); conRec=0; marcas=C.Counter(); corr=C.Counter(); conCorr=0; marcaPartes=C.Counter(); rech=C.Counter(); conRech=0; faltaCod=C.Counter(); conFaltan=0; sinMarcas=0; reemp=0
def norm_rech(d):
    d=re.sub(r"\[\d+\]","[]",d); d=re.sub(r"^equipos\.(a|b)\.","equipos.{lado}.",d); d=re.sub(r"espina\.(a|b)","espina.{lado}",d)
    return d
def clave_faltan(mk):
    _,bloque,cod=mk.split(':',2)
    if cod: return cod
    b=re.sub(r"\.(a|b)(\.|$)",r".{lado}\2",bloque); b=re.sub(r"\[\d+\]","[]",b)
    b=re.sub(r"\(lado [ab]\)","",b).strip()
    return "sin código: "+b
for fid,aps in cad.items():
    sel=[a for a in aps if a.get('reciboAlCongelar')]
    if not sel: continue
    conRec+=1
    ms=set(); cs=set()
    for a in sel:
        ms|=set(a['reciboAlCongelar'].get('marcas') or [])
        mot=a.get('aperturaCorregidaMotivo') or ''
        if mot:
            reemp+=1
            for x in mot.split('(1120): ',1)[-1].split(', '): cs.add(x.strip())
    if cs: conCorr+=1
    for x in {clave_faltan(x) if x.startswith('faltan:') else 'rechazo: '+norm_rech(x[8:]) for x in cs}: corr[x]+=1
    if not ms: sinMarcas+=1
    F={clave_faltan(x) for x in ms if x.startswith('faltan:')}
    R={norm_rech(x[8:]) for x in ms if x.startswith('rechazo:')}
    if F: conFaltan+=1
    if R: conRech+=1
    for x in F: faltaCod[x]+=1
    U={clave_faltan(x) if x.startswith('faltan:') else 'rechazo: '+norm_rech(x[8:]) for x in ms}|{clave_faltan(x) if x.startswith('faltan:') else 'rechazo: '+norm_rech(x[8:]) for x in cs}
    if U: conUnion+=1
    for x in U: union[x]+=1
    for x in R: rech[x]+=1
out['reciboSellado']={"fuente":"GET /equipos/{id}/cadena → apertura.reciboAlCongelar.marcas (por equipo foco del DTP)",
 "partesConApertura":conAp,"partesConReciboSellado":conRec,"fraccionDelTotal":frac(conRec,N),
 "sinNingunaMarca":sinMarcas,"conFaltan":conFaltan,"conRechazos":conRech,
 "faltan":{c:{"partes":n,"fraccion":frac(n,conRec)} for c,n in faltaCod.most_common()},
 "rechazos":{c:{"partes":n,"fraccion":frac(n,conRec)} for c,n in rech.most_common()},
 "algunaVezEnUnReciboSellado":{"partes":conUnion,"fraccion":frac(conUnion,conRec),"porMarca":{c:{"partes":n,"fraccion":frac(n,conRec)} for c,n in union.most_common()}},
 "corregidasAntesDelPitazo":{"partes":conCorr,"marcas":dict(corr.most_common())}}
# ciego
filas=[]
for i,d in P.items():
    c=d.get('ciego') or {}; r=res(FX[i])
    if not c.get('elegido') or not r: continue
    h=json.load(open(f'cuotas/{i}.json')) if os.path.exists(f'cuotas/{i}.json') else []
    pit=FX[i]['fecha']
    snaps=[x for x in h if x['mercado']=='1x2' and x['capturadoEn']<=pit]
    casa=None
    if snaps:
        last=max(x['capturadoEn'] for x in snaps)
        q={x['seleccion']:x['cuota'] for x in snaps if x['capturadoEn']==last}
        if len(q)==3:
            mp={'1':'local','X':'empate','2':'visita'}; mn=min(q.values())
            favs=[mp[k] for k,v in q.items() if v==mn]
            casa=favs[0] if len(favs)==1 else 'empate-de-cuotas'
    filas.append({"fixtureId":int(i),"copa":i in copa,"elegido":c['elegido'],"resultado":r,"acerto":c['elegido']==r,
                  "casa":casa,"casaAcerto":(casa==r) if casa else None,"leDio":c.get({'local':'local','empate':'empate','visita':'visita'}[c['elegido']])})
def resumen(fs):
    n=len(fs); a=sum(f['acerto'] for f in fs)
    cc=[f for f in fs if f['casa'] and f['casa']!='empate-de-cuotas']
    return {"n":n,"aciertos":a,"tasa":frac(a,n),
            "conCuotaPrepartido":len(cc),"ciegoAciertaEnEsos":sum(f['acerto'] for f in cc),"casaAcierta":sum(f['casaAcerto'] for f in cc),
            "tasaCiego":frac(sum(f['acerto'] for f in cc),len(cc)),"tasaCasa":frac(sum(f['casaAcerto'] for f in cc),len(cc)),
            "mismoElegido":sum(f['elegido']==f['casa'] for f in cc),
            "distintoElegido":{"n":sum(f['elegido']!=f['casa'] for f in cc),"ciegoAcierta":sum(f['acerto'] for f in cc if f['elegido']!=f['casa']),"casaAcierta":sum(f['casaAcerto'] for f in cc if f['elegido']!=f['casa'])},
            "elegidoEmpate":sum(f['elegido']=='empate' for f in fs)}
conCiego=sum(1 for d in P.values() if (d.get('ciego') or {}).get('elegido'))
primerCiego=min((FX[i]['fecha'] for i,d in P.items() if (d.get('ciego') or {}).get('elegido')),default=None)
desde=[i for i in ids if FX[i]['fecha']>=(primerCiego or '9')]
out['ciego']={"partesConCiego":conCiego,"partesDesdeElPrimerCiego":len(desde),"primerPartidoConCiego":primerCiego,
  "todos":resumen(filas),"sinCopasNacionales":resumen([f for f in filas if not f['copa']]),
  "nota":"casa = selección de cuota media 1X2 más baja en la última captura de GET /cuotas/{id}/historial antes del pitazo"}
out['ciegoEspejoApi']={k:v for k,v in json.load(open('espejo.json')).items() if k in ('desde','n','aciertos','empate','texto')}
L=json.load(open('lecciones_resumen_2000.json'))
out['lecciones']={"estudio":"docs/revisiones/estudio_lecciones_2026-12-09/README.md §1 (3.208 lecciones pendientes, 24/11-08/12; sad-analysis 21/11-08/12)",
 "porClaseEstudio":{
  "TDE v0.1.28":{"lecciones":1044,"partidos":311,"regla_sostuvo":811,"mal_aplicada":125,"regla_fallo":58,"insumo":4,"imprevisto":1,"no_dice":43,"otro_skill":2},
  "DTP v1.10":{"lecciones":1258,"partidos":311,"regla_sostuvo":709,"mal_aplicada":328,"regla_fallo":186,"insumo":20,"imprevisto":1,"no_dice":14,"otro_skill":0},
  "EFE v1.12":{"lecciones":531,"partidos":305,"regla_sostuvo":323,"mal_aplicada":104,"regla_fallo":41,"insumo":6,"imprevisto":2,"no_dice":51,"otro_skill":4},
  "sad-analysis v4.8":{"lecciones":375,"partidos":258,"regla_sostuvo":184,"mal_aplicada":67,"regla_fallo":113,"insumo":1,"imprevisto":7,"no_dice":2,"otro_skill":1}},
 "apiHoy":{"endpoint":"GET /analisis/cowork/lecciones?resumen=true&limite=2000","generadoEn":L['generadoEn'],"total":L['total'],
   "porSkill":{s['skill']:{"version":s['versionVigente'],"porEstado":s['lecciones'],"veredictoDelLadoAtribuido":s['atribuidos'],"acreditables":s['acreditables'],"soloRubrica":s['soloRubrica']} for s in L['porSkill']}}}
json.dump(out,open('salida.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in out.items() if k not in('alertasOtrosTipos','sinVeredicto','partesPorDia')},ensure_ascii=False,indent=1))
