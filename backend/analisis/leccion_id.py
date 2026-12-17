"""La lección del veredicto cita su regla por id y dice su clase (DEUDA 51, etapa 3).

El veredicto es el eslabón que fabrica aprendizajes falsos: juzga con el
resultado a la vista. Hasta acá `reglaTocada` era texto libre y solo el DTP
juntó 64 nombres distintos para sus reglas; con eso no se podía juntar las
lecciones de una ficha ni contar contra cuántos partidos se medían. El skill
`veredicto-sad` fija la disciplina (`VER-clase`, `VER-id-exacto`, `VER-C-*`,
`VER-abre-revision`) y este módulo la vuelve campo:

- `reglaId`: el id de una ficha del skill de la lección (`fichas.ids_de`), o
  «nueva» con su `reglaPropuesta`;
- `clase`: una de las siete de `CLASES`.

`reglaTocada` sigue aceptado como texto viejo: no se rompe la rutina.

QUÉ NO HACE: no toca el objetivo del veredicto (acierto, Brier, ventana,
reventón) ni ningún número calibrado. Lo que no cumple va a `rechazos` con su
`comoSeArregla` y el veredicto entra igual (un 422 rompería la corrida). Un id
válido que no disparó en ese partido es un AVISO (`tipo: dato`), no un rechazo:
puede ser una lección de otro skill o un hueco del disparo.
"""
from __future__ import annotations

from backend.analisis import fichas

NUEVA = "nueva"
# el orden del skill veredicto-sad (VER-clase): cada una tiene su ficha VER-C-*
CLASES = ("regla_sostuvo", "mal_aplicada", "regla_fallo", "insumo", "imprevisto", "otro_skill", "no_dice")
FICHA_DE_CLASE = {c: "VER-C-" + c.replace("_", "-") for c in CLASES}
# VER-C-mal-aplicada: la regla era correcta y el parte se apartó. Nunca cambia
# el texto de la ficha: pide un campo, un dato del expediente o un chequeo del
# recibo que impidan repetirla.
ACCION_MAL_APLICADA = "campo|dato|recibo"
DONDE_LISTA = ("la lista cerrada está en `.claude/skills/<skill>/reglas.yaml` (en producción, "
               "`backend/analisis/fichas.json`): los ids de la sección `fichas` y `principios` de ese skill; "
               "la del parte, en `fichasDisparadas` del GET /analisis/cowork/{fixtureId}")


def _txt(x) -> str:
    return x.strip() if isinstance(x, str) else ""


def normalizar_clase(x) -> str:
    """«regla sostuvo», «regla-sostuvo», «VER-C-regla-sostuvo» → `regla_sostuvo`."""
    c = _txt(x).lower()
    if c.startswith("ver-c-"):
        c = c[len("ver-c-"):]
    return c.replace("-", "_").replace(" ", "_")


# ── qué fichas dispararon en el parte ────────────────────────────────────────
def disparadas(obj) -> set[str] | None:
    """Los ids de `fichasDisparadas`, sea cual sea su forma, o None si no viene.

    La lista la arma otro tramo de la etapa 3 (el expediente que dice qué
    fichas disparan), así que acá no se supone la forma: se aceptan una lista
    de ids, una lista de objetos con `id`, un objeto por skill o por id. Lo que
    cuenta es cualquier texto que sea un id del catálogo."""
    if not isinstance(obj, dict) or "fichasDisparadas" not in obj or obj["fichasDisparadas"] is None:
        return None
    cat = fichas.catalogo()
    ids: set[str] = set()

    def andar(x) -> None:
        if isinstance(x, str):
            if x in cat:
                ids.add(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and k in cat:
                    ids.add(k)
                andar(v)
        elif isinstance(x, (list, tuple, set)):
            for v in x:
                andar(v)
    andar(obj["fichasDisparadas"])
    return ids


def disparadas_del_parte(fixture_id: int, parte: dict) -> set[str] | None:
    """`fichasDisparadas` del parte guardado o, si no está, del GET del parte,
    más las fichas del CIERRE que disparan con el partido jugado (1584)."""
    d = disparadas(parte)
    if d is None:
        try:
            from backend.analisis import parte as _parte
            d = disparadas(_parte.dto(fixture_id) or {})
        except Exception:  # noqa: BLE001 — sin la lista se valida contra el skill entero; se dice en el aviso
            return None
    if d is None:
        return None
    try:
        from backend.analisis import disparo as _disparo
        d = d | _disparo.de_cierre_que_disparan(fixture_id)
    except Exception as e:  # noqa: BLE001 — sin las del cierre queda el sello solo, como antes de 1584
        print(f"[veredicto] fichas del cierre de {fixture_id}: no se pudieron calcular ({e})", flush=True)
    return d


# ── la validación de cada lección ────────────────────────────────────────────
def validar(x: dict, out: dict, rechazos: list, avisos: list, donde: str,
            disparo: set[str] | None) -> None:
    """Lee `reglaId`, `clase` y `reglaPropuesta` de la lección `x` y deja en
    `out` lo que cumple. Lo que no cumple va a `rechazos`; la lección se
    guarda igual."""
    skill = _txt(x.get("skill"))
    rid = _txt(x.get("reglaId"))
    propuesta = _txt(x.get("reglaPropuesta"))
    clase_cruda = x.get("clase")

    if rid:
        validos = fichas.ids_de(skill) if skill else []
        if rid.lower() == NUEVA:
            if propuesta:
                out["reglaId"] = NUEVA
                out["reglaPropuesta"] = propuesta
            else:
                rechazos.append({
                    "donde": f"{donde}.reglaPropuesta",
                    "porque": "«nueva» sin `reglaPropuesta`: la lección se guardó sin `reglaId`",
                    "esperado": '{"reglaId": "nueva", "reglaPropuesta": "el texto de la regla que falta"}',
                    "comoSeArregla": "escribir en `reglaPropuesta` la regla que el caso enseña (va al "
                                     "candidatos.yaml del skill, VER-id-exacto), o citar el id de una ficha"})
        elif rid in validos:
            out["reglaId"] = rid
            if disparo is not None and rid not in disparo:
                avisos.append({
                    "codigo": "LECCION-ID-NO-DISPARO", "tipo": "dato", "donde": f"{donde}.reglaId",
                    "reglaId": rid, "skill": skill,
                    "detalle": f"«{rid}» es una ficha de {skill}, pero no está en `fichasDisparadas` de este "
                               "parte: puede ser una lección de otro_skill o un hueco del disparo. Se guardó "
                               "igual; si es un hueco, la ficha necesita su `dispara`"})
        else:
            otro = fichas.skill_de(rid)
            parecido = next((i for i in validos if i.lower() == rid.lower()), None)
            if not skill:
                porque = f"«{rid}» no se puede comprobar: la lección no declara `skill`"
            elif not validos:
                porque = f"el skill «{skill}» no tiene fichas: «{rid}» no se puede citar"
            elif otro:
                porque = (f"«{rid}» es una ficha de {otro}, no de {skill}: si el caso enseña de ese skill, "
                          f"va como otra lección con `skill: {otro}` (VER-C-otro-skill)")
            else:
                porque = f"«{rid}» no es un id de las fichas de {skill}"
            rechazos.append({
                "donde": f"{donde}.reglaId", "porque": porque + ": la lección se guardó sin `reglaId`",
                "esperado": "el id exacto de una ficha del skill de la lección, o «nueva» con `reglaPropuesta`",
                "comoSeArregla": (f"¿quisiste decir «{parecido}»? " if parecido else "") + DONDE_LISTA})
    elif propuesta:
        rechazos.append({
            "donde": f"{donde}.reglaPropuesta",
            "porque": "`reglaPropuesta` va solo con `reglaId: \"nueva\"`: no se guardó",
            "esperado": '{"reglaId": "nueva", "reglaPropuesta": "…"}',
            "comoSeArregla": "si la regla ya existe, citar su id en `reglaId`; si no, `reglaId: \"nueva\"`"})

    if clase_cruda not in (None, ""):
        clase = normalizar_clase(clase_cruda)
        if clase in CLASES:
            out["clase"] = clase
        else:
            rechazos.append({
                "donde": f"{donde}.clase",
                "porque": f"«{_txt(clase_cruda) or clase_cruda}» no es una clase de lección: "
                          "la lección se guardó sin `clase`",
                "esperado": " · ".join(CLASES),
                "comoSeArregla": "una de las siete de VER-clase en `.claude/skills/veredicto-sad/reglas.yaml` "
                                 "(fichas VER-C-*): la clase sale de la regla y de la jugada, no del 1X2 del lado"})


# ── la lectura: el id de cada lección y el agrupado por id ──────────────────
def regla_id_de(lv: dict, skill: str) -> str:
    """El `reglaId` de la lección. Un veredicto viejo que escribió el id
    exacto en `reglaTocada` (VER-id-exacto: «mientras no exista el campo, el
    id va en reglaTocada tal cual») cuenta como ese id."""
    rid = _txt(lv.get("reglaId"))
    if rid:
        return rid
    rt = _txt(lv.get("reglaTocada"))
    return rt if rt and skill and rt in fichas.ids_de(skill) else ""


def disparos_de_casos(casos: list[dict]) -> dict:
    """Por id: en cuántos partes cerrados disparó la ficha (todos y los que
    acreditan, ciega + PRE). Solo cuentan los casos que guardaron la lista."""
    por_id: dict[str, dict] = {}
    con_lista = acreditan_con_lista = 0
    for c in casos:
        v = c.get("veredicto") or {}
        d = disparadas(v)
        if d is None:
            d = disparadas(c.get("parte") or {})
        if d is None:
            continue
        acredita = bool(v.get("acredita")) and not c.get("cuarentena") and not c.get("copa")
        con_lista += 1
        acreditan_con_lista += 1 if acredita else 0
        for i in d:
            x = por_id.setdefault(i, {"cerrados": 0, "acreditan": 0, "fixtures": []})
            x["cerrados"] += 1
            x["acreditan"] += 1 if acredita else 0
            x["fixtures"].append(c.get("fixtureId"))
    return {"porId": por_id, "casos": len(casos), "conLista": con_lista,
            "acreditanConLista": acreditan_con_lista}


def por_regla_id(items: list[dict], disparos: dict | None, skill: str = "") -> dict:
    """Las lecciones agrupadas por `reglaId`, contadas por clase.

    VER-abre-revision: «regla_fallo» abre una revisión solo medida sobre TODOS
    los partidos (ciegos PRE) donde la ficha disparó; sin `fichasDisparadas`
    guardadas el denominador es null y se dice por qué. «mal_aplicada» nunca
    propone cambiar el texto: `accion` = campo|dato|recibo."""
    disparos = disparos or {"porId": {}, "casos": 0, "conLista": 0, "acreditanConLista": 0}
    grupos: dict[str, list[dict]] = {}
    sin_id = 0
    for i in items:
        if skill and i.get("skill") != skill:
            continue
        rid = i.get("reglaId") or ""
        if not rid:
            sin_id += 1
            continue
        grupos.setdefault(rid, []).append(i)

    salida = []
    for rid, its in grupos.items():
        cuenta = {c: sum(1 for i in its if i.get("clase") == c) for c in CLASES}
        sin_clase = sum(1 for i in its if not i.get("clase"))
        f = fichas.ficha(rid) if rid != NUEVA else None
        d = disparos["porId"].get(rid)
        if rid == NUEVA:
            denominador, porque = None, ("una regla nueva no es una ficha todavía: no disparó en ningún parte; "
                                         "va al candidatos.yaml del skill y no se vuelve regla por un caso")
        elif not disparos["conLista"]:
            denominador, porque = None, ("ningún parte cerrado guardó `fichasDisparadas`: no se sabe en cuántos "
                                         "partidos disparó la ficha, así que las regla_fallo todavía no se "
                                         "pueden medir contra el total (VER-abre-revision)")
        else:
            denominador = (d or {}).get("acreditan", 0)
            porque = (None if disparos["conLista"] == disparos["casos"] else
                      f"medido sobre los {disparos['conLista']} de {disparos['casos']} partes cerrados que "
                      "guardaron `fichasDisparadas`; los otros no cuentan en el denominador")
        # el numerador se cuenta en la MISMA población que el denominador:
        # ciega + PRE y en un parte donde la ficha disparó
        fx_disparo = set((d or {}).get("fixtures") or [])
        fallo_medible = sum(1 for i in its if i.get("clase") == "regla_fallo" and i.get("puedeMoverNumeros")
                            and i.get("fixtureId") in fx_disparo)
        salida.append({
            "reglaId": rid,
            "skill": (f or {}).get("skill") or (its[0].get("skill") or ""),
            "titulo": (f or {}).get("titulo") or "",
            "lecciones": len(its),
            "porClase": cuenta,
            "sinClase": sin_clase,
            "claves": [i.get("clave") for i in its],
            **({"propuestas": [{"clave": i.get("clave"), "texto": i.get("reglaPropuesta") or ""} for i in its]}
               if rid == NUEVA else {}),
            "disparo": {
                "denominador": denominador,
                "cerradosDondeDisparo": (d or {}).get("cerrados", 0) if disparos["conLista"] else None,
                "poblacion": "ciega + PRE, sin cuarentena ni copa nacional",
                "porque": porque,
            },
            "reglaFallo": {
                "lecciones": cuenta["regla_fallo"],
                "medibles": fallo_medible if denominador is not None else None,
                "sobre": denominador,
                "abreRevision": "medible" if denominador else "no",
                "nota": ("solo regla_fallo, contada sobre todos los partidos ciegos PRE donde la ficha "
                         "disparó, puede abrir la revisión del texto; un número calibrado cambia solo con "
                         "el backtest a la vista (VER-abre-revision)"),
            },
            "malAplicada": {
                "lecciones": cuenta["mal_aplicada"],
                "accion": ACCION_MAL_APLICADA,
                "cambiaTexto": False,
                "nota": "la regla era correcta y el parte se apartó: pide un campo, un dato del expediente "
                        "o un chequeo del recibo, nunca otro texto (VER-C-mal-aplicada)",
            },
        })
    salida.sort(key=lambda g: (-g["lecciones"], g["reglaId"]))
    return {
        "grupos": salida,
        "sinReglaId": sin_id,
        "casos": disparos["casos"],
        "casosConDisparo": disparos["conLista"],
        "clases": list(CLASES),
        "nota": ("las lecciones juntas por la ficha que citan (VER-id-exacto), contadas por clase "
                 "(VER-clase). Las que no traen `reglaId` se cuentan en `sinReglaId` y siguen con su "
                 "`reglaTocada` de texto"),
    }
