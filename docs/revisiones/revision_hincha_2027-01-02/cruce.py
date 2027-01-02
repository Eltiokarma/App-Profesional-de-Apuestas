import json,collections as C
R=json.load(open("voces.json"));H=json.load(open("historias.json"));M={e["fixtureId"]:e["marcador"] for h in H.values() for e in h["entradas"]}
A=json.load(open("uno/r.json"));B=json.load(open("dos/r.json"))
k=list(A); ig=sum(A[x]["dice"]==B[x]["dice"] for x in k); print("acuerdo dice",ig,"/",len(k),"tipo",sum(A[x]["tipo"]==B[x]["tipo"] for x in k))
def pf(p): print("  ",p)
def t(f,l): 
    d=C.defaultdict(lambda:[0,0])
    for key,gano in l: d[key][1]+=1; d[key][0]+=gano
    for q,v in sorted(d.items(),key=str): print("  ",f,q,f"ganó {v[0]}/{v[1]} = {100*v[0]/v[1]:.0f}%")
V=[]
for r in R:
    g,h=map(int,M[r["id"]].split("-")); pr=r["prob"]
    for e in r["especialistas"]:
        l=e["lado"]; kk=f"{r['id']}{l}"; d=g-h if l=="a" else h-g
        d1=A[kk]["dice"] if A[kk]["dice"]==B[kk]["dice"] else "dudosa"; fz=min(A[kk]["fuerza"],B[kk]["fuerza"])
        V.append(dict(k=kk,id=r["id"],l=l,dice=d1,fz=fz,gano=d>0,p=pr["local" if l=="a" else "visita"],fav=pr["local" if l=="a" else "visita"]>pr["visita" if l=="a" else "local"],tipo=A[kk]["tipo"],cu=A[kk]["sobreCuantas"] and B[kk]["sobreCuantas"],con=A[kk]["contraria"] and B[kk]["contraria"]))
print("todas"); t("",[("todas",v["gano"]) for v in V]); t("dice",[(v["dice"],v["gano"]) for v in V]); t("dice/fz",[((v["dice"],v["fz"]),v["gano"]) for v in V])
print("esperado por nuestro número"); 
for q in ("gana","noGana","nada","dudosa"):
    x=[v for v in V if v["dice"]==q]; x and pf((q,len(x),"media prob",round(sum(v["p"] for v in x)/len(x),1),"ganó",round(100*sum(v["gano"] for v in x)/len(x),1)))
print("solo FAVORITO nuestro"); F=[v for v in V if v["fav"]]; t("",[((v["dice"],v["fz"]),v["gano"]) for v in F]); 
for fz in (0,1,2):
    x=[v for v in F if (v["dice"]=="noGana" and v["fz"]==fz)]
    x and pf((fz,"prob",round(sum(v["p"] for v in x)/len(x),1),"ganó",round(100*sum(v["gano"] for v in x)/len(x),1),len(x)))
x=[v for v in F if v["dice"]!="noGana"]; pf(("fav sin aviso firme","prob",round(sum(v["p"] for v in x)/len(x),1),"ganó",round(100*sum(v["gano"] for v in x)/len(x),1),len(x)))
print("por nivel de prob del propio equipo: % que avisa noGana")
for a,b in ((0,25),(25,40),(40,55),(55,101)):
    x=[v for v in V if a<=v["p"]<b]; pf((a,b,len(x),"avisa",sum(v["dice"]=="noGana" for v in x),"fuerte",sum(v["dice"]=="noGana" and v["fz"]==2 for v in x),"ganó",sum(v["gano"] for v in x)))
print("cruce"); G=C.defaultdict(dict)
for v in V: G[v["id"]][v["l"]]=v
c=C.Counter()
fr=C.defaultdict(list)
for i,g in G.items():
    if len(g)==2:
        g1,h1=map(int,M[i].split("-")); res="empate" if g1==h1 else "gana"
        key=tuple(sorted((g["a"]["dice"],g["b"]["dice"]))); c[key]+=1; fr[key].append(res=="empate")
        f=max(g.values(),key=lambda v:v["p"]);o=min(g.values(),key=lambda v:v["p"])
        fr["FAV avisa fuerte="+str(f["dice"]=="noGana" and f["fz"]==2)+" rival avisa fuerte="+str(o["dice"]=="noGana" and o["fz"]==2)].append(f["gano"])
for q,v in fr.items(): print("  ",q,len(v),sum(v))
print("tipo (favorito)"); t("",[(v["tipo"],v["gano"]) for v in V if v["dice"]=="noGana"])
print("con total dicho/contraria"); t("",[((v["cu"],v["con"]),v["gano"]) for v in V if v["dice"]=="noGana"])
print("aviso noGana por tipo contra lo esperado")
for q in C.Counter(v["tipo"] for v in V if v["dice"]=="noGana"):
    x=[v for v in V if v["dice"]=="noGana" and v["tipo"]==q]; pf((q,len(x),"esperado",round(sum(v["p"] for v in x)/100,1),"ganó",sum(v["gano"] for v in x)))
import os
if os.path.exists("tres/r.json"):
    T=json.load(open("tres/r.json")); print(len(T),C.Counter(x["cumplio"] for x in T.values()))
    for v in V: v["cu3"]=T[v["k"]]["cumplio"]; v["peso"]=T[v["k"]]["pesoEnResultado"]
    print("tipo x cumplio"); d=C.defaultdict(C.Counter)
    for v in V: d[v["tipo"]][v["cu3"]]+=1
    for q,c in d.items(): pf((q,dict(c)))
    N=[v for v in V if v["dice"]=="noGana" and not v["gano"]]; pf(("avisó y no ganó",len(N),"por lo avisado",sum(v["cu3"]=="si" and v["peso"] for v in N),dict(C.Counter(v["cu3"] for v in N))))
    N=[v for v in V if v["dice"]=="noGana" and v["gano"]]; pf(("avisó y ganó",len(N),dict(C.Counter(v["cu3"] for v in N))))
