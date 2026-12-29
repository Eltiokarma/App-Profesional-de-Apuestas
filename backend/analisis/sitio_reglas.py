"""El sitio en el parte de las reglas del DTP y del TDE que más se aplicaban mal.

DEUDA 51, etapa 3: «una regla sin sitio en el parte no se cumple, y su ausencia no
se ve». Este módulo junta los campos nuevos (todos opcionales) y sus avisos, para
no tocar más que unas pocas líneas de `parte.py` y `dtp_cowork.py`:

1. `m2.viasGol` por renglón (DTP, decisión 18): cada vía puede llegar como texto
   (la forma vieja) o como `{renglon: 1..11, texto, jugadores?}`. Se guarda el
   texto en `foco`/`rival` —lo leen el penal, el banco, el rehacer y la pantalla—
   y los objetos en `viasGol.renglones.{foco, rival}`. El recibo avisa los
   renglones obligatorios que faltan (VIAS-RENGLON-FALTA) y la vía que solo trae
   la categoría (VIA-SOLO-CATEGORIA). VIAS-SIN-BANCO mira además las vías que el
   DTP escribe para el RIVAL contra el banco del rival.
2. `m3Fases[].quienQuedaAtras` por rama (DTP-M3-rearme).
3. `m2.veredictoRamas.arriba` (decisión 17): se acepta en `dtp_cowork`, el
   veredicto lo juzga cuando el foco pasó más minutos arriba que igualado
   (`subrama_del_foco`) y el recibo avisa si falta (M2-RAMA-ARRIBA-FALTA).
4. `tde.bloques[].vias[].falsador` (TDE-PLA-A-falsador-por-via) y su aviso de
   presencia por vía (TDE-VIA-SIN-FALSADOR).
5. La caja de sensibilidad del TDE vive en `tde.caja_sensibilidad` (calculada).
6. `reasignacion.<rama>.relevoPieza` (TDE-D63-relevo-pieza) contra
   `bancoProbable`, con TDE-RELEVO-FUERA-DEL-BANCO.

Todo aviso es del recibo (`faltan`) o una alerta de tipo dato: nada se rechaza
por faltar, y lo mal formado va a `rechazos` sin tirar el parte.
"""
from __future__ import annotations

import re

from backend import identidad as _identidad

LADOS = ("a", "b")

# ── 1. viasGol por renglón ─────────────────────────────────────────────────
# Los once renglones de la lista de salida (DTP-M2-viasGol-renglon1 y sus hermanas
# en .claude/skills/diagnostico-tactico/reglas.yaml).
RENGLONES = {
    1: "lo aéreo, por centro y por pelota parada",
    2: "la pelota parada por zona y por origen",
    3: "la transición",
    4: "el error en la salida bajo presión",
    5: "el balón largo a la espalda",
    6: "lado débil y segunda línea",
    7: "la media distancia",
    8: "la pelota sucia del área",
    9: "el banco ofensivo",
    10: "el ejecutor de penales",
    11: "la vía de expulsión",
}
# Los que las fichas piden SIEMPRE y de los dos lados (renglon1, -2-origen, -3,
# -6, -9 y -10). El 4, 5, 7, 8 y 11 dependen del partido (bloque replegado,
# línea alta, arquero suplente, tarjetas): esos los decide quien analiza.
RENGLONES_OBLIGATORIOS = (1, 2, 3, 6, 9, 10)
_NO_APLICA = re.compile(r"^\s*(no aplica|n/?a\b|sin\s+(dato|v[ií]a))", re.I)


def _txt(v) -> str:
    return (v or "").strip() if isinstance(v, str) else ""


def _dict(v) -> dict:
    return v if isinstance(v, dict) else {}


def _plano(t: str) -> str:
    return " ".join(_identidad.plano(t or "").split())


def _renglon(v) -> int | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)) and float(v).is_integer():
        n = int(v)
    elif isinstance(v, str) and re.fullmatch(r"\s*(?:r|renglón|renglon)?\s*(\d{1,2})\s*", v, re.I):
        n = int(re.fullmatch(r"\s*(?:r|renglón|renglon)?\s*(\d{1,2})\s*", v, re.I).group(1))
    else:
        return None
    return n if n in RENGLONES else None


def _via_renglon(x) -> dict | None:
    """Un objeto `{renglon, texto, jugadores?}` bien formado, o None."""
    x = _dict(x)
    n, texto = _renglon(x.get("renglon")), _txt(x.get("texto"))
    if n is None or not texto:
        return None
    jug = x.get("jugadores")
    if isinstance(jug, str):
        jug = [j for j in re.split(r"[,;]", jug)]
    jugadores = [_txt(j) for j in (jug if isinstance(jug, list) else []) if _txt(j)]
    return {"renglon": n, "texto": texto, **({"jugadores": jugadores} if jugadores else {})}


def plana(v: dict) -> str:
    """El texto que la vía estructurada deja en `foco`/`rival`: el `texto` y, si
    un jugador no aparece en él, su nombre entre paréntesis (el penal, el banco
    y FUERA-EN-LA-HOJA leen los nombres de ahí)."""
    faltan = [j for j in v.get("jugadores") or [] if _plano(j) not in _plano(v["texto"])]
    return v["texto"] + (f" ({', '.join(faltan)})" if faltan else "")


def vias_gol(vias: dict) -> dict:
    """Normaliza `m2.viasGol`. Acepta texto o `{renglon, texto, jugadores?}` en
    cada lista y el eco del GET (`renglones`), sin duplicar."""
    vias = _dict(vias)
    eco = _dict(vias.get("renglones"))
    out: dict = {}
    renglones: dict = {}
    for k in ("foco", "rival"):
        crudo = vias.get(k)
        if isinstance(crudo, (str, dict)):
            crudo = [crudo]
        planas, estructuradas = [], []
        for item in crudo if isinstance(crudo, list) else []:
            if isinstance(item, dict):
                v = _via_renglon(item)
                if v:
                    estructuradas.append(v)
                    t = plana(v)
                elif _txt(item.get("texto")):      # sin renglón válido: queda el texto (y el rechazo)
                    t = _txt(item.get("texto"))
                else:
                    continue
            else:
                t = _txt(item)
            if t and t not in planas:
                planas.append(t)
        # El eco del GET (`renglones`) se reconoce en la lista plana por su texto,
        # no solo por `plana(v)`: el rehacer de Hull–Leeds (1557542, incidencia
        # 1628, 29/12/2026) re-depositó cada vía aplanada a su modo («texto
        # (todos los jugadores)») junto con el eco, y el servidor sumaba su propia
        # `plana(v)` como vía nueva: 11 vías volvían como 12 y 15, y otra vuelta
        # no las sacaba. Ahora la vía del eco queda UNA vez, en su forma canónica
        # y en el sitio de la primera que la nombraba (lo que también sana al
        # re-depositar un parte que ya quedó duplicado), y el renglón que la
        # lista explícita trae como objeto manda sobre el del eco.
        explicitos = {e["renglon"] for e in estructuradas}
        for item in eco.get(k) if isinstance(eco.get(k), list) else []:
            v = _via_renglon(item)
            if not v or v["renglon"] in explicitos:
                continue
            if not any(e["renglon"] == v["renglon"] and e["texto"] == v["texto"] for e in estructuradas):
                estructuradas.append(v)
            canon = plana(v)
            misma = [i for i, t in enumerate(planas)
                     if t == canon or t == v["texto"] or t.startswith(v["texto"] + " (")]
            if misma:
                planas[misma[0]] = canon
                planas = [t for i, t in enumerate(planas) if i not in misma[1:]]
            else:
                planas.append(canon)
        out[k] = planas
        renglones[k] = estructuradas
    if renglones["foco"] or renglones["rival"]:
        out["renglones"] = renglones
    return out


def rechazos_vias(y: dict, i) -> list[dict]:
    """Lo mal formado de `viasGol` por renglón: se guarda el texto y se dice."""
    vias = _dict(_dict(_dict(y.get("apertura")).get("m2")).get("viasGol"))
    out = []
    for k in ("foco", "rival"):
        crudo = vias.get(k)
        for j, item in enumerate(crudo if isinstance(crudo, list) else [crudo] if isinstance(crudo, dict) else []):
            if not isinstance(item, dict):
                continue
            donde = f"dtp.bloques[{i}].apertura.m2.viasGol.{k}[{j}]"
            if not _txt(item.get("texto")):
                out.append({"donde": donde, "porque": "una vía por renglón sin `texto`: no se guardó",
                            "esperado": '{"renglon": 1..11, "texto": "…", "jugadores": ["…"]}'})
            elif _renglon(item.get("renglon")) is None:
                out.append({"donde": f"{donde}.renglon",
                            "porque": f"renglón {item.get('renglon')!r} fuera de la lista (1 a 11): se guardó "
                                      "solo el texto, sin renglón",
                            "esperado": "; ".join(f"{n} {t}" for n, t in RENGLONES.items())})
            jug = item.get("jugadores")
            if jug is not None and not isinstance(jug, (list, str)):
                out.append({"donde": f"{donde}.jugadores", "porque": "`jugadores` es una lista de nombres: no se "
                                                                     "guardó", "esperado": '["Nombre Apellido", …]'})
    return out


def avisos_renglones(dtp: dict, nombres: dict) -> list[dict]:
    """VIAS-RENGLON-FALTA: un bloque que ya escribe `viasGol` por renglón y no
    trae, en un lado, un renglón de los que las fichas piden siempre. «No aplica»
    con su razón cuenta como escrito. Un bloque todo en texto no se mide: el
    renglón es opcional hasta que el prompt lo pida."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        lado = b.get("equipo") or ""
        ren = _dict(_dict(_dict(_dict(b.get("apertura")).get("m2")).get("viasGol")).get("renglones"))
        if not (ren.get("foco") or ren.get("rival")):
            continue
        for k, quien in (("foco", "las propias"), ("rival", "las del rival")):
            hay = {v.get("renglon") for v in ren.get(k) or []}
            faltan = [n for n in RENGLONES_OBLIGATORIOS if n not in hay]
            if not faltan:
                continue
            out.append({"bloque": f"dtp.{lado}.m2.viasGol.{k}", "codigo": "VIAS-RENGLON-FALTA", "tipo": "dato",
                        "renglones": faltan,
                        "costara": (f"{nombres.get(lado, lado)}: en {quien} faltan los renglones "
                                    + ", ".join(f"{n} ({RENGLONES[n]})" for n in faltan)
                                    + ": son de los que la lista de salida pide siempre y de los dos lados"),
                        "comoSeArregla": ('cada renglón con zona o intérprete: {"renglon": n, "texto": "…", '
                                          '"jugadores": ["…"]}, o «no aplica: <razón>» (DTP-M2-viasGol-forma)')})
    return out


# Lo que, solo, nombra la categoría y no la vía (DTP-M2-viasGol-forma).
_CATEGORIAS = {
    "pelota parada", "balon parado", "pelota detenida", "corner", "corners", "tiro libre", "tiros libres",
    "media distancia", "remate de media distancia", "remates de media distancia", "transicion", "transiciones",
    "contra", "contras", "contragolpe", "contraataque", "centro", "centros", "juego aereo", "aereo", "balon aereo",
    "balon largo", "pelotazo", "penal", "penales", "banco", "banco ofensivo", "segunda jugada", "segundo palo",
    "rebote", "rebotes", "pelota sucia", "error en salida", "error en la salida", "presion alta", "expulsion",
    "juego abierto", "ataque elaborado", "desborde", "llegada de segunda linea",
}
_PREFIJO_RENGLON = re.compile(r"^(?:r|renglon)?\s*\d{1,2}\s+")   # sobre el texto ya plano


def solo_categoria(texto: str, jugadores=None) -> bool:
    if jugadores:
        return False
    t = _PREFIJO_RENGLON.sub("", _plano(texto)).strip()
    return t in _CATEGORIAS


def avisos_via_categoria(dtp: dict, nombres: dict) -> list[dict]:
    """VIA-SOLO-CATEGORIA: una vía que dice solo «pelota parada» o «media
    distancia», sin zona ni intérprete, no cuenta como vía en el cierre."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        lado = b.get("equipo") or ""
        vias = _dict(_dict(_dict(b.get("apertura")).get("m2")).get("viasGol"))
        ren = _dict(vias.get("renglones"))
        malas = []
        for k in ("foco", "rival"):
            con_jug = {plana(v) for v in ren.get(k) or [] if v.get("jugadores")}
            malas += [f"{k}: «{t}»" for t in vias.get(k) or [] if t not in con_jug and solo_categoria(t)]
        if malas:
            out.append({"bloque": f"dtp.{lado}.m2.viasGol", "codigo": "VIA-SOLO-CATEGORIA", "tipo": "dato",
                        "costara": (f"{nombres.get(lado, lado)}: {'; '.join(malas[:6])} dice la categoría y no la "
                                    "vía: en el cierre no cuenta como vía declarada"),
                        "comoSeArregla": "cada vía nombra la zona o el intérprete (DTP-M2-viasGol-forma)"})
    return out


def alertas_vias_rival_sin_banco(parte: dict, nombres: dict, banco: dict | None = None,
                                 fixture_id: int | None = None) -> list[dict]:
    """VIAS-SIN-BANCO del lado RIVAL: las vías que el DTP con foco en X escribe
    para el rival (`viasGol.rival`) tienen que nombrar a alguien de
    `bancoProbable` del rival (DTP-M2-viasGol-renglon9: el banco ofensivo es vía
    de los dos lados). Misma alerta que la del foco, con `vias: rival`. `banco`:
    la lista ya calculada (tests); si no, `banco.banco_probable(fixture_id)`."""
    if not any(_dict(_dict(_dict(b.get("apertura")).get("m2")).get("viasGol")).get("rival")
               for b in (parte.get("dtp") or {}).get("bloques") or []):
        return []
    if banco is None:
        try:
            from backend.analisis.banco import banco_probable
            banco = banco_probable(fixture_id) or {}
        except Exception:  # noqa: BLE001 — sin la lista no hay nada que cruzar
            return []
    out = []
    for b in (parte.get("dtp") or {}).get("bloques") or []:
        foco = b.get("equipo")
        if foco not in LADOS:
            continue
        rival = "b" if foco == "a" else "a"
        vias = _dict(_dict(_dict(b.get("apertura")).get("m2")).get("viasGol"))
        textos = list(vias.get("rival") or [])
        if not textos:
            continue
        textos += [j for v in _dict(vias.get("renglones")).get("rival") or [] for j in v.get("jugadores") or []]
        lista = [x.get("nombre") or "" for x in (banco.get(rival) or {}).get("lista") or [] if x.get("nombre")]
        if not lista:
            continue
        texto = " ".join(_txt(t) for t in textos)
        if any(_identidad.menciona(n, texto, nombre_suelto=True) for n in lista):
            continue
        fuente = (banco.get(rival) or {}).get("fuente") or "probable"
        out.append({
            "codigo": "VIAS-SIN-BANCO", "equipo": rival, "tipo": "dato", "vias": "rival", "bloque": foco,
            "detalle": f"{nombres.get(rival, rival)}: las vías que el DTP de {nombres.get(foco, foco)} le escribe "
                       f"al rival no nombran a nadie de su banco ({'la hoja' if fuente == 'hoja' else 'banco probable'}"
                       f": {', '.join(lista[:6])}{'…' if len(lista) > 6 else ''}). El banco ofensivo es vía de los "
                       "dos lados y en todas las ramas (DTP-M2-viasGol-renglon9).",
            "banco": lista[:6],
        })
    return out


# ── 2. quién queda atrás, por rama (DTP-M3-rearme) ─────────────────────────
RAMAS_ATRAS = ("igualadoOArriba", "arriba", "persiguiendo")


def quien_queda_atras(x) -> dict:
    """`m3Fases[].quienQuedaAtras`: {igualadoOArriba?, arriba?, persiguiendo?},
    cada una el texto de quién queda atrás o de seguro después de los cambios."""
    x = _dict(x)
    limpio = {r: _txt(x.get(r)) for r in RAMAS_ATRAS if _txt(x.get(r))}
    return {"quienQuedaAtras": limpio} if limpio else {}


def rechazos_m3(y: dict, i) -> list[dict]:
    out = []
    for j, f in enumerate(_dict(y.get("apertura")).get("m3Fases") or []):
        q = _dict(f).get("quienQuedaAtras")
        if q is None:
            continue
        donde = f"dtp.bloques[{i}].apertura.m3Fases[{j}].quienQuedaAtras"
        if not isinstance(q, dict):
            out.append({"donde": donde, "porque": "`quienQuedaAtras` va POR RAMA: un texto suelto no dice en qué "
                                                  "marcador queda ese seguro, no se guardó",
                        "esperado": '{"igualadoOArriba": "…", "arriba": "…", "persiguiendo": "…"} (DTP-M3-rearme)'})
            continue
        for k in q:
            if k not in RAMAS_ATRAS:
                out.append({"donde": f"{donde}.{k}", "porque": f"rama desconocida {k!r}: no se guardó",
                            "esperado": " · ".join(RAMAS_ATRAS)})
    return out


# ── 3. la rama «arriba» del veredicto (decisión 17) ────────────────────────
def avisos_rama_arriba(dtp: dict, nombres: dict) -> list[dict]:
    """M2-RAMA-ARRIBA-FALTA: el bloque escribe los veredictos por rama y no el
    de «arriba» (DTP-M2-veredicto-ramas). Sin ramas no se mide: ese caso ya lo
    dice DTP-INCOMPLETO."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        ramas = _dict(_dict(_dict(b.get("apertura")).get("m2")).get("veredictoRamas"))
        if not any(_dict(ramas.get(r)).get("veredicto") for r in ("igualadoOArriba", "persiguiendo")):
            continue
        if _dict(ramas.get("arriba")).get("veredicto"):
            continue
        lado = b.get("equipo") or ""
        out.append({"bloque": f"dtp.{lado}.m2.veredictoRamas.arriba", "codigo": "M2-RAMA-ARRIBA-FALTA",
                    "tipo": "dato",
                    "costara": (f"{nombres.get(lado, lado)}: el M2 trae los veredictos de igualado y persiguiendo "
                                "pero no el de «arriba»: si el foco pasa el partido ganando, el cierre juzga la "
                                "rama igualado con una lectura que no era para ese marcador"),
                    "comoSeArregla": ('"veredictoRamas": {"arriba": {"veredicto": "FAVORABLE|NEUTRO|DESFAVORABLE", '
                                      '"razon": "…"}} (DTP-M2-veredicto-ramas, decisión 17)')})
    return out


def subrama_del_foco(goles: list[dict], lado: str, inicial: int = 0, empate_pierde: bool = False) -> dict:
    """Los minutos del foco igualado, arriba y persiguiendo (la misma cuenta de
    `veredicto.rama_del_foco`, con la rama igualadoOArriba partida en dos)."""
    t, dif, acc = 0, inicial, {"igualado": 0, "arriba": 0, "persiguiendo": 0}

    def rama(d: int) -> str:
        if d < 0 or (d == 0 and empate_pierde):
            return "persiguiendo"
        return "arriba" if d > 0 else "igualado"
    for g in sorted(goles, key=lambda g: g["minuto"] or 0):
        m = min(max(int(g["minuto"] or 0), t), 90)
        acc[rama(dif)] += m - t
        t, dif = m, dif + (1 if g["lado"] == lado else -1)
    acc[rama(dif)] += 90 - t
    return acc


# ── 4. el falsador por vía del TDE ─────────────────────────────────────────
def avisos_falsador_vias(tde_bloques: list[dict], nombres: dict) -> list[dict]:
    """TDE-VIA-SIN-FALSADOR: cada vía declarada lleva su falsador
    (TDE-PLA-A-falsador-por-via); uno único no dice cuál de los dos índices
    falló. El `falsador` del bloque sigue guardándose, pero no cuenta por vía."""
    out = []
    for b in tde_bloques or []:
        sin = [v.get("nombre") or "?" for v in b.get("vias") or [] if not _txt(v.get("falsador"))]
        if not sin:
            continue
        lado = b.get("equipo") or "?"
        out.append({"bloque": f"tde.{lado}.vias", "codigo": "TDE-VIA-SIN-FALSADOR", "tipo": "dato", "vias": sin,
                    "costara": (f"{nombres.get(lado, lado)}: la(s) vía(s) {', '.join(sin)} sin falsador propio: "
                                "si el tramo falla, no se sabe cuál de los dos índices (IE o ISE) se equivocó"),
                    "comoSeArregla": ('"vias": [{"nombre": "ECHADA", …, "falsador": "…"}, {"nombre": '
                                      '"SOBREEXPOSICION", …, "falsador": "…"}] —el de la sobreexposición también '
                                      'con IE bajo— (TDE-PLA-A-falsador-por-via)')})
    return out


# ── 6. el relevo de la pieza del seguro (TDE-D63-relevo-pieza) ─────────────
_SIN_RELEVO = re.compile(r"sin relevo", re.I)


def relevo_pieza(x, rechazos: list, donde: str) -> list[dict]:
    """`relevoPieza`: [{pieza, amarillas, relevo}] (con doble pivote, dos). Un
    objeto suelto se acepta como lista de uno. `relevo` es el nombre de
    `bancoProbable` que entra en el mismo rol o «sin relevo de rol»."""
    if x is None:
        return []
    items = [x] if isinstance(x, dict) else x if isinstance(x, list) else None
    if items is None:
        rechazos.append({"donde": donde, "porque": f"`relevoPieza` tiene que ser una lista, llegó {type(x).__name__}",
                         "esperado": '[{"pieza": "…", "amarillas": 4, "relevo": "… | sin relevo de rol"}]'})
        return []
    out = []
    for j, it in enumerate(items):
        d = f"{donde}[{j}]"
        if not isinstance(it, dict) or not _txt(it.get("pieza")):
            rechazos.append({"donde": d, "porque": "cada relevo nombra la `pieza` del seguro: no se guardó",
                             "esperado": '{"pieza": "…", "amarillas": 4, "relevo": "…"}'})
            continue
        am = it.get("amarillas")
        if am is not None and (isinstance(am, bool) or not isinstance(am, (int, float)) or am < 0
                               or not float(am).is_integer()):
            rechazos.append({"donde": f"{d}.amarillas", "porque": f"llegó {am!r}: no se guardó",
                             "esperado": "las amarillas de la pieza en la competición (un entero ≥ 0, de "
                                         "`amarillasEnLaCompeticion`)"})
            am = None
        out.append({"pieza": _txt(it["pieza"]), "amarillas": None if am is None else int(am),
                    "relevo": _txt(it.get("relevo"))})
    return out


def avisos_relevo(tde_bloques: list[dict], banco: dict, nombres: dict) -> list[dict]:
    """TDE-RELEVO-FUERA-DEL-BANCO: el relevo de la pieza no está en
    `bancoProbable` de su lado (la lista sale de la app; la regla lo toma de
    ahí). «sin relevo de rol» no se cobra; un lado sin lista tampoco."""
    out = []
    for b in tde_bloques or []:
        lado = b.get("equipo")
        lista = [x.get("nombre") or "" for x in (banco.get(lado) or {}).get("lista") or [] if x.get("nombre")]
        if lado not in LADOS or not lista:
            continue
        malos = []
        for rama, r in (b.get("reasignacion") or {}).items():
            for rel in (r or {}).get("relevoPieza") or []:
                nombre = rel.get("relevo") or ""
                if not nombre or _SIN_RELEVO.search(nombre):
                    continue
                if not any(_identidad.menciona(n, nombre, nombre_suelto=True) or
                           _identidad.mismo_jugador(n, nombre) for n in lista):
                    malos.append(f"{rama}: {nombre} (releva a {rel.get('pieza')})")
        if malos:
            out.append({"bloque": f"tde.{lado}.reasignacion", "codigo": "TDE-RELEVO-FUERA-DEL-BANCO", "tipo": "dato",
                        "relevos": malos,
                        "costara": (f"{nombres.get(lado, lado)}: {'; '.join(malos[:4])} no está en `bancoProbable` "
                                    f"({', '.join(lista[:6])}{'…' if len(lista) > 6 else ''}): el cierre leería un "
                                    "seguro que no puede entrar"),
                        "comoSeArregla": ("el relevo sale de `bancoProbable` de los insumos, en el mismo rol; si "
                                          "no hay, «sin relevo de rol» (TDE-D63-relevo-pieza)")})
    return out
