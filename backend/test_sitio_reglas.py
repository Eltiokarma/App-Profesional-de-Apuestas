"""El sitio en el parte de las reglas del DTP y del TDE (DEUDA 51, etapa 3).

Cada campo nuevo es opcional: un parte viejo se lee igual. Lo que se blinda:

1. `viasGol` por renglón: texto viejo y `{renglon, texto, jugadores}` conviven,
   el eco del GET no duplica, el renglón fuera de 1..11 se rechaza sin perder el
   texto, y el recibo avisa VIAS-RENGLON-FALTA y VIA-SOLO-CATEGORIA. VIAS-SIN-BANCO
   mira también las vías del rival.
2. `m3Fases[].quienQuedaAtras` por rama.
3. `veredictoRamas.arriba` y su juicio en el veredicto (`subRama`).
4. `vias[].falsador` del TDE y TDE-VIA-SIN-FALSADOR.
5. `calculado.caja`: el mínimo y el máximo del IE con la MISMA `indice()`.
6. `relevoPieza` y TDE-RELEVO-FUERA-DEL-BANCO.

    python -m backend.test_sitio_reglas
"""
import os
import sys
import tempfile

os.environ.setdefault("SAD_DATA_DIR", tempfile.mkdtemp(prefix="sad-sitio-"))
os.environ.setdefault("SAD_SIN_HILOS", "1")

from backend.analisis import dtp_cowork as dtp  # noqa: E402
from backend.analisis import parte as pt  # noqa: E402
from backend.analisis import sitio_reglas as sr  # noqa: E402
from backend.analisis import tde  # noqa: E402
from backend.analisis import veredicto as vd  # noqa: E402

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


NOMBRES = {"a": "Local", "b": "Visita"}
XI = "Uno, Dos, Tres, Cuatro, Cinco, Seis, Siete, Ocho, Nueve, Diez, Once"


def _dtp(m2=None, m3=None, lado="a"):
    return {"bloques": [{"equipo": lado, "apertura": {"m1": {"xiReferencia": XI}, "m2": m2 or {},
                                                      "m3Fases": m3 or []}}]}


# ── 1. viasGol por renglón ────────────────────────────────────────────────────
rech: list = []
n = dtp.normalizar_dtp(_dtp({"viasGol": {
    "foco": ["centro al segundo palo de Pérez",
             {"renglon": 2, "texto": "córner cerrado desde la derecha", "jugadores": ["Juan Gómez"]},
             {"renglon": 15, "texto": "una vía con renglón inventado"},
             {"renglon": 3, "texto": ""}],
    "rival": [{"renglon": "R9", "texto": "Ramírez entra por izquierda desde el banco", "jugadores": "Luis Ramírez"}]}}),
    rech)
vias = n["bloques"][0]["apertura"]["m2"]["viasGol"]
check("viasGol: el texto viejo y el objeto conviven; el objeto deja su texto (con el jugador que no nombra)",
      vias["foco"] == ["centro al segundo palo de Pérez", "córner cerrado desde la derecha (Juan Gómez)",
                       "una vía con renglón inventado"], vias)
check("viasGol: los objetos bien formados van a `renglones`, con el renglón como número",
      vias["renglones"]["foco"] == [{"renglon": 2, "texto": "córner cerrado desde la derecha",
                                     "jugadores": ["Juan Gómez"]}]
      and vias["renglones"]["rival"][0]["renglon"] == 9
      and vias["renglones"]["rival"][0]["jugadores"] == ["Luis Ramírez"], vias)
check("viasGol: el jugador que el texto ya nombra no se repite entre paréntesis",
      vias["rival"] == ["Ramírez entra por izquierda desde el banco (Luis Ramírez)"]
      or vias["rival"] == ["Ramírez entra por izquierda desde el banco"], vias["rival"])
donde = {r["donde"] for r in rech}
check("viasGol: renglón fuera de 1..11 y vía sin texto se rechazan con su sitio (el parte entra igual)",
      "dtp.bloques[0].apertura.m2.viasGol.foco[2].renglon" in donde
      and "dtp.bloques[0].apertura.m2.viasGol.foco[3]" in donde, rech)
rech2: list = []
eco = dtp.normalizar_dtp({"bloques": [{**n["bloques"][0], "apertura": {**n["bloques"][0]["apertura"],
                                       "m1": {"xiReferencia": XI}}}]}, rech2)
check("viasGol: el eco del GET se re-deposita sin duplicar nada",
      eco["bloques"][0]["apertura"]["m2"]["viasGol"] == vias, eco["bloques"][0]["apertura"]["m2"]["viasGol"])
# Hull–Leeds (1557542, incidencia 1628): el rehacer re-deposita cada vía aplanada
# a su modo («texto (todos los jugadores)», que no es la `plana` del servidor
# cuando el texto ya nombra a alguno) junto con el eco `renglones`.
r1 = {"renglon": 1, "texto": "centros de Bogle a Calvert-Lewin", "jugadores": ["J. Bogle", "Calvert-Lewin"]}
r9 = {"renglon": 9, "texto": "banco: Wilson entra por dentro", "jugadores": ["H. Wilson"]}
suyo = [f"{r['texto']} ({', '.join(r['jugadores'])})" for r in (r1, r9)]
cli = dtp.normalizar_dtp(_dtp({"viasGol": {"foco": suyo, "renglones": {"foco": [r1, r9]}}}), [])
vc = cli["bloques"][0]["apertura"]["m2"]["viasGol"]
check("viasGol: el eco con la vía aplanada a otro modo no la duplica (1628) y queda la forma canónica",
      vc["foco"] == [sr.plana(r1), sr.plana(r9)] and vc["renglones"]["foco"] == [r1, r9], vc)
dup = dtp.normalizar_dtp(_dtp({"viasGol": {"foco": suyo + [sr.plana(r1)], "renglones": {"foco": [r1, r9]}}}), [])
vd2 = dup["bloques"][0]["apertura"]["m2"]["viasGol"]
check("viasGol: re-depositar un parte que ya quedó duplicado lo sana (una vía por renglón)",
      vd2["foco"] == [sr.plana(r1), sr.plana(r9)], vd2)
otra = dtp.normalizar_dtp(_dtp({"viasGol": {"foco": [{**r1, "texto": "centros de Justin al segundo palo"}],
                                            "renglones": {"foco": [r1]}}}), [])
vo = otra["bloques"][0]["apertura"]["m2"]["viasGol"]
check("viasGol: el renglón que llega como objeto manda sobre el del eco viejo (no quedan dos renglón 1)",
      len(vo["foco"]) == 1 and [e["renglon"] for e in vo["renglones"]["foco"]] == [1]
      and vo["renglones"]["foco"][0]["texto"].startswith("centros de Justin"), vo)
viejo = dtp.normalizar_dtp(_dtp({"viasGol": {"foco": ["a"], "rival": ["b"]}}), [])
check("viasGol: un parte todo en texto sale como siempre (sin `renglones`)",
      viejo["bloques"][0]["apertura"]["m2"]["viasGol"] == {"foco": ["a"], "rival": ["b"]})

av = sr.avisos_renglones(n, NOMBRES)
check("VIAS-RENGLON-FALTA: un aviso por lado con los renglones obligatorios que faltan",
      [(a["codigo"], a["bloque"]) for a in av] == [("VIAS-RENGLON-FALTA", "dtp.a.m2.viasGol.foco"),
                                                   ("VIAS-RENGLON-FALTA", "dtp.a.m2.viasGol.rival")]
      and av[0]["renglones"] == [1, 3, 6, 9, 10] and av[1]["renglones"] == [1, 2, 3, 6, 10], av)
completo = {"renglones": {k: [{"renglon": r, "texto": "no aplica: sin centros" if r == 1 else f"vía {r} de X"}
                              for r in sr.RENGLONES_OBLIGATORIOS] for k in ("foco", "rival")}}
check("VIAS-RENGLON-FALTA: con los obligatorios escritos («no aplica» con razón cuenta) no avisa",
      sr.avisos_renglones(_dtp({"viasGol": completo}), NOMBRES) == [])
check("VIAS-RENGLON-FALTA: un bloque todo en texto no se mide (el renglón es opcional)",
      sr.avisos_renglones(viejo, NOMBRES) == [])

cat = sr.avisos_via_categoria(_dtp({"viasGol": {"foco": ["Pelota parada", "Renglón 7: media distancia",
                                                         "córner de Gómez al primer palo"],
                                                "rival": ["transición"]}}), NOMBRES)
check("VIA-SOLO-CATEGORIA: «pelota parada», «Renglón 7: media distancia» y «transición» sin zona ni nombre",
      len(cat) == 1 and cat[0]["codigo"] == "VIA-SOLO-CATEGORIA" and cat[0]["costara"].count("«") == 3, cat)
check("VIA-SOLO-CATEGORIA: con jugadores en el renglón, la categoría sola no se cobra",
      sr.avisos_via_categoria(dtp.normalizar_dtp(_dtp({"viasGol": {"foco": [
          {"renglon": 2, "texto": "pelota parada", "jugadores": ["Gómez"]}]}}), []), NOMBRES) == [])

banco = {"a": {"fuente": "hoja", "lista": [{"nombre": "Juan Gómez"}]},
         "b": {"fuente": "probable", "lista": [{"nombre": "Luis Ramírez"}, {"nombre": "Pedro Sosa"}]}}
p_r = {"dtp": dtp.normalizar_dtp(_dtp({"viasGol": {"foco": ["Gómez"], "rival": ["centro de Pérez"]}}), [])}
ar = sr.alertas_vias_rival_sin_banco(p_r, NOMBRES, banco=banco)
check("VIAS-SIN-BANCO (rival): las vías del rival sin nadie del banco del rival avisan, con `vias: rival`",
      [(a["codigo"], a["equipo"], a["vias"], a["bloque"]) for a in ar] == [("VIAS-SIN-BANCO", "b", "rival", "a")], ar)
check("VIAS-SIN-BANCO (rival): un nombre del banco solo en `jugadores` del renglón alcanza",
      sr.alertas_vias_rival_sin_banco({"dtp": n}, NOMBRES, banco=banco) == [])
check("VIAS-SIN-BANCO (rival): sin vías del rival no hace nada (ni busca la lista)",
      sr.alertas_vias_rival_sin_banco({"dtp": viejo | {"bloques": [{"equipo": "a", "apertura": {"m2": {
          "viasGol": {"foco": ["x"], "rival": []}}}}]}}, NOMBRES) == [])

# ── 2. quién queda atrás, por rama ────────────────────────────────────────────
rech = []
m3 = dtp.normalizar_dtp(_dtp(m3=[
    {"tramo": "65-80+", "plan": "doble cambio atrás", "palancas": [],
     "quienQuedaAtras": {"persiguiendo": "queda solo el central Díaz con el lateral fresco", "arriba": "",
                         "ganando": "x"}},
    {"tramo": "25-65", "plan": "p", "quienQuedaAtras": "texto suelto"}]), rech)
fases = m3["bloques"][0]["apertura"]["m3Fases"]
check("quienQuedaAtras: se guarda por rama y solo lo escrito",
      fases[0]["quienQuedaAtras"] == {"persiguiendo": "queda solo el central Díaz con el lateral fresco"}
      and "quienQuedaAtras" not in fases[1], fases)
check("quienQuedaAtras: la rama desconocida y el texto suelto se rechazan",
      {r["donde"] for r in rech} >= {"dtp.bloques[0].apertura.m3Fases[0].quienQuedaAtras.ganando",
                                    "dtp.bloques[0].apertura.m3Fases[1].quienQuedaAtras"}, rech)

# ── 3. la rama «arriba» ───────────────────────────────────────────────────────
ramas = {"igualadoOArriba": {"veredicto": "NEUTRO", "razon": "r1"},
         "persiguiendo": {"veredicto": "DESFAVORABLE", "razon": "r2"}}
sin_arriba = dtp.normalizar_dtp(_dtp({"veredictoRamas": ramas}), [])
check("arriba: sin la rama, el bloque sale como siempre (dos ramas)",
      set(sin_arriba["bloques"][0]["apertura"]["m2"]["veredictoRamas"]) == {"igualadoOArriba", "persiguiendo"})
con_arriba = dtp.normalizar_dtp(_dtp({"veredictoRamas": {**ramas, "arriba": {"veredicto": "favorable",
                                                                              "razon": "administra"}}}), [])
check("arriba: se guarda con el veredicto normalizado",
      con_arriba["bloques"][0]["apertura"]["m2"]["veredictoRamas"]["arriba"] == {"veredicto": "FAVORABLE",
                                                                                 "razon": "administra"})
fa = sr.avisos_rama_arriba(sin_arriba, NOMBRES)
check("M2-RAMA-ARRIBA-FALTA: con ramas y sin «arriba» avisa; con ella, o sin ramas, no",
      [a["codigo"] for a in fa] == ["M2-RAMA-ARRIBA-FALTA"] and sr.avisos_rama_arriba(con_arriba, NOMBRES) == []
      and sr.avisos_rama_arriba(viejo, NOMBRES) == [], fa)
goles = [{"minuto": 10, "lado": "a"}]
obj = vd.dtp_objetivo(con_arriba, goles)["porBloque"][0]
check("veredicto: el foco arriba desde el 10' juzga la rama «arriba» (subRama), sin cambiar ramaJugada",
      obj["ramaJugada"] == "igualadoOArriba" and obj["subRama"] == "arriba"
      and obj["veredictoDeLaRama"] == "FAVORABLE" and obj["minutosFinos"] == {"igualado": 10, "arriba": 80,
                                                                              "persiguiendo": 0}, obj)
obj = vd.dtp_objetivo(con_arriba, [{"minuto": 85, "lado": "a"}])["porBloque"][0]
check("veredicto: arriba solo al final juzga igualado", obj["subRama"] == "igualado"
      and obj["veredictoDeLaRama"] == "NEUTRO", obj)
obj = vd.dtp_objetivo(sin_arriba, goles)["porBloque"][0]
check("veredicto: sin «arriba» escrito, nada nuevo en el objetivo", "subRama" not in obj
      and obj["veredictoDeLaRama"] == "NEUTRO", obj)

# ── 4. el falsador por vía del TDE ────────────────────────────────────────────
rech = []
t = pt._tde({"bloques": [{"equipo": "a", "tipologia": "", "vias": [
    {"nombre": "ECHADA", "indice": 5, "falsador": "si no retrocede la línea tras el 70'"},
    {"nombre": "SOBREEXPOSICION", "indice": 3}]}]}, rech)
vias_t = t["bloques"][0]["vias"]
check("vias[].falsador: se guarda por vía; la vía sin él no lleva la clave",
      vias_t[0]["falsador"] == "si no retrocede la línea tras el 70'" and "falsador" not in vias_t[1], vias_t)
fv = sr.avisos_falsador_vias(t["bloques"], NOMBRES)
check("TDE-VIA-SIN-FALSADOR: avisa la vía sin falsador, también la de sobreexposición",
      [(a["codigo"], a["vias"]) for a in fv] == [("TDE-VIA-SIN-FALSADOR", ["SOBREEXPOSICION"])], fv)

# ── 5. la caja de sensibilidad ────────────────────────────────────────────────
ind = {"F1": 1, "F2": 0.5, "F3": 0, "C1": 0.5, "C2": 0.5, "C3": 0, "P1a": 1, "P1b": 0.5, "P1c": 0,
       "P2": 0.5, "P3": 0, "P4": 0, "S1": 0.5, "S2": 0.5}
caja = tde.caja_sensibilidad(ind, {"F4": "pide PPDA", "S3": "sin PPDA"})
lo = tde.indice({**ind, "F4": 0, "S3": 0})["ie"]
hi = tde.indice({**ind, "F4": 1, "S3": 1})["ie"]
check("caja: el mínimo y el máximo son los de `indice()` en los extremos de los sin dato",
      caja and caja["min"] == lo and caja["max"] == hi and caja["indicadores"] == ["F4", "S3"]
      and caja["cuentas"] == 9, caja)
check("caja: `cruzaBanda` compara las bandas ordinales de los dos extremos",
      caja["cruzaBanda"] == (tde._ordinal(lo)["tramo"] != tde._ordinal(hi)["tramo"]), caja)
check("caja: sin indicadores sin dato no hay caja; F2 no se recorre (disciplina 21)",
      tde.caja_sensibilidad(ind, {}) is None and tde.caja_sensibilidad(ind, ["F2"]) is None
      and tde.caja_sensibilidad(ind, {"F1": "x"}) is None)
check("caja: un bloque entero («S») recorre sus indicadores sin valor",
      tde.caja_sensibilidad({k: v for k, v in ind.items() if not k.startswith("S")}, ["S"])["indicadores"]
      == ["S1", "S2", "S3"])
calc = pt._tde_calculado({"bloques": [{"equipo": "a", "indicadores": ind, "sinDato": {"F4": "PPDA"}}]})
check("caja: viaja en `calculado.caja` del bloque y no toca el IE calculado",
      calc["bloques"][0]["calculado"]["caja"]["indicadores"] == ["F4"]
      and calc["bloques"][0]["calculado"]["ie"] == tde.indice(ind)["ie"], calc["bloques"][0]["calculado"].get("caja"))

# ── 6. el relevo de la pieza ──────────────────────────────────────────────────
rech = []
t = pt._tde({"bloques": [{"equipo": "b", "tipologia": "", "vias": [{"nombre": "ECHADA", "indice": 5}],
                          "reasignacion": {
                              "siMarcaPrimero": {"sob1": 0, "relevoPieza": {"pieza": "Díaz", "amarillas": 4,
                                                                            "relevo": "L. Ramírez"}},
                              "siRecibePrimero": {"sob1": 1, "relevoPieza": [
                                  {"pieza": "Ruiz", "amarillas": "muchas", "relevo": "Carlos Fantasma"},
                                  {"pieza": "Soto", "relevo": "sin relevo de rol"}, {"relevo": "x"}]}}}]}, rech)
re_ = t["bloques"][0]["reasignacion"]
check("relevoPieza: un objeto suelto se guarda como lista de uno",
      re_["siMarcaPrimero"]["relevoPieza"] == [{"pieza": "Díaz", "amarillas": 4, "relevo": "L. Ramírez"}], re_)
check("relevoPieza: amarillas mal y relevo sin pieza se rechazan con su sitio",
      re_["siRecibePrimero"]["relevoPieza"][0]["amarillas"] is None
      and len(re_["siRecibePrimero"]["relevoPieza"]) == 2
      and {r["donde"] for r in rech} >= {"tde.bloques[0].reasignacion.siRecibePrimero.relevoPieza[0].amarillas",
                                        "tde.bloques[0].reasignacion.siRecibePrimero.relevoPieza[2]"}, rech)
rl = sr.avisos_relevo(t["bloques"], banco, NOMBRES)
check("TDE-RELEVO-FUERA-DEL-BANCO: el relevo que no está en bancoProbable avisa; «sin relevo de rol» y el del "
      "banco no", [(a["codigo"], len(a["relevos"])) for a in rl] == [("TDE-RELEVO-FUERA-DEL-BANCO", 1)]
      and "Carlos Fantasma" in rl[0]["relevos"][0], rl)

# ── el recibo junta los avisos nuevos ─────────────────────────────────────────
fx = {"home_name": "Local", "away_name": "Visita", "id": 0}
parte = {"fixtureId": 0, "dtp": n}
cods = {a["codigo"] for a in pt._avisos_sitio(parte, fx, pt._tde({"bloques": [{"equipo": "a", "vias": [
    {"nombre": "ECHADA", "indice": 5}]}]}, [])["bloques"])}
check("recibo: VIAS-RENGLON-FALTA y TDE-VIA-SIN-FALSADOR salen en `faltan`",
      {"VIAS-RENGLON-FALTA", "TDE-VIA-SIN-FALSADOR"} <= cods, cods)

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
