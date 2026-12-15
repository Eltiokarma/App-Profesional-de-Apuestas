"""Las condiciones del disparo de las fichas de diagnostico-tactico (DEUDA 51, etapa 3).

Las 24 que nombra `.claude/skills/diagnostico-tactico/condiciones.yaml` y no
estaban en la semilla de `disparo.py`. `disparo._sumar_modulos()` suma este
`CONDICIONES` al catálogo.

Cada condición recibe el `Contexto` de `disparo.py` y devuelve True o False
cuando el dato existe, y **None cuando no hay dato** (la ficha falla hacia
abierto). Leen lo que ya está calculado: `ctx.dtp` (los insumos de
`dtp_cowork.ficha`: partido anterior, cambios del XI, parejas, apertura previa,
casos del bloque) y `ctx.once`. Lo que no está en esos insumos sale de una
consulta chica e indexada (eventos de UN fixture, alineaciones de UN fixture,
los partes de los últimos partidos del equipo, el calendario de ±6 días).

Las «del parte» (`mecanismo_activo`, `bloque_improvisado`, `dtp_favorable`,
`favorable_en_espejo`) leen `ctx.parte`; sin parte, o sin bloques del DTP en
él, devuelven None.

Ninguna lee la cuota ni toca un número del motor. Los umbrales son los de las
fichas: 2 goles recibidos (MECANISMO-ABIERTO), 6 días (DTP-M6-rotacion) y 4
titulares nuevos para `xi_rotado`, que `condiciones.yaml` marca «por validar
con el backtest de las fichas»: NO ESTÁ CALIBRADO (`XI_ROTADO_MIN`).
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta

from backend import db as saddb

LADOS = ("a", "b")

# «el once cambia mucho»: 4 o más titulares nuevos. Umbral de condiciones.yaml
# («por validar con el backtest de las fichas»): NO CALIBRADO.
XI_ROTADO_MIN = 4
# DTP-MEC-activacion: «≥ 2 goles recibidos»
MECANISMO_GOLES_MIN = 2
# DTP-M6-rotacion: «eliminación o copa a ≤ 6 días»
COPA_CERCA_DIAS = 6
# goles «sin fuente»: cuántos partidos del equipo hacia atrás se busca su último parte
CADENA_PARTIDOS = 5


def _alguno(valores) -> bool | None:
    vs = list(valores)
    if any(v is True for v in vs):
        return True
    if vs and all(v is False for v in vs):
        return False
    return None


def _por_lado(fn) -> bool | None:
    return _alguno(fn(l) for l in LADOS)


def _ins(c, l: str) -> dict | None:
    d = (c.dtp or {}).get(l)
    return d if isinstance(d, dict) else None


def _ant(c, l: str) -> dict | None:
    """`partidoAnterior` de los insumos; None si no hay insumos o no hay anterior."""
    return (_ins(c, l) or {}).get("partidoAnterior") or None


def _fecha(c) -> str | None:
    return str((c.fx or {}).get("date") or "") or None


# ── la cadena: apertura previa ───────────────────────────────────────────────
def _sin_apertura_previa(c):
    def lado(l):
        d = _ins(c, l)
        if d is None:
            return None
        return not d.get("partidoAnterior") or not d.get("aperturaPrevia")
    return _por_lado(lado)


def _con_apertura_previa(c):
    def lado(l):
        d = _ins(c, l)
        if d is None:
            return None
        ap = d.get("aperturaPrevia") or {}
        return bool(d.get("partidoAnterior")) and bool(ap)
    return _por_lado(lado)


# ── el partido que se cierra ─────────────────────────────────────────────────
def _anterior_amistoso(c):
    def lado(l):
        a = _ant(c, l)
        return None if a is None or "amistoso" not in a else bool(a["amistoso"])
    return _por_lado(lado)


_COPA_O_INTER = re.compile(r"^el último partido fue (de copa|internacional)")


def _anterior_otra_competicion(c):
    """El último partido fue de otra competición: `ultimoOnceDeLiga` porque fue
    de copa o internacional, o su competición no es la de hoy."""
    def lado(l):
        d, a = _ins(c, l), _ant(c, l)
        if a is None:
            return None
        u = (d or {}).get("ultimoOnceDeLiga") or {}
        if u and _COPA_O_INTER.match(u.get("nota") or ""):
            return True
        hoy, antes = ((c.fx or {}).get("liga") or "").strip(), (a.get("competicion") or "").strip()
        if not hoy or not antes:
            return None
        return hoy.lower() != antes.lower()
    return _por_lado(lado)


def _marcador(a: dict) -> tuple[int, int] | None:
    m = a.get("marcador") or {}
    gf, gc = m.get("favor"), m.get("contra")
    return (int(gf), int(gc)) if isinstance(gf, (int, float)) and isinstance(gc, (int, float)) else None


def _anterior_con_goles(c):
    def lado(l):
        a = _ant(c, l)
        if a is None:
            return None
        if a.get("goles"):
            return True
        m = _marcador(a)
        return None if m is None else sum(m) > 0
    return _por_lado(lado)


_STATS = ("tiros", "tirosAlArco", "xg", "pases")


def _con_stats(c, l: str) -> bool | None:
    a = _ant(c, l)
    if a is None or not isinstance(a.get("stats"), dict):
        return None
    return any(str(a["stats"].get(k) or "").strip() for k in _STATS)


def _anterior_con_stats(c):
    return _por_lado(lambda l: _con_stats(c, l))


def _anterior_sin_stats(c):
    def lado(l):
        v = _con_stats(c, l)
        return None if v is None else not v
    return _por_lado(lado)


def _eventos(c, fixture_id) -> list[dict] | None:
    """Los eventos de UN fixture (índice por fixture); None si la ficha no trae ninguno."""
    def leer():
        filas = saddb.query("sad", "SELECT minuto, tipo, detalle, equipo_id, jugador_id, asistente_id "
                                   "FROM fixture_eventos WHERE fixture_id=?", (fixture_id,))
        return [dict(f) for f in filas] or None
    return c._una_vez(f"dtp_eventos_{fixture_id}", leer) if fixture_id else None


def _anterior_con_penal(c):
    """Un penal convertido o errado (`Goal` con «Penalty» en el detalle; la
    tanda va como `Shootout` y no cuenta) en el partido que se cierra."""
    def lado(l):
        a = _ant(c, l)
        ev = _eventos(c, (a or {}).get("fixtureId"))
        if ev is None:
            return None
        return any((e.get("tipo") or "") == "Goal" and "penalty" in (e.get("detalle") or "").lower() for e in ev)
    return _por_lado(lado)


def _cambio_atras_anterior(c):
    """Salió por cambio un defensor titular (posición D de la hoja) del
    partido que se cierra. En el evento `subst` la API pone al que sale en
    cualquiera de los dos campos: el titular es el que salió."""
    def lado(l):
        a, tid = _ant(c, l), c.equipo(l)
        if a is None or not tid:
            return None
        ev = _eventos(c, a.get("fixtureId"))
        if ev is None:
            return None
        defensores = {f["player_id"] for f in saddb.query(
            "sad", "SELECT player_id FROM alineaciones WHERE fixture_id=? AND team_id=? AND titular=1 "
                   "AND upper(substr(posicion,1,1))='D'", (a["fixtureId"], tid)) if f["player_id"]}
        if not defensores:
            return None
        return any((e.get("tipo") or "").lower() == "subst" and e.get("equipo_id") == tid
                   and ({e.get("jugador_id"), e.get("asistente_id")} & defensores) for e in ev)
    return _por_lado(lado)


def _gol_recibido_igualado(c):
    """Recorre los goles del partido que se cierra en orden: uno en contra con
    el marcador igualado. Con eventos que no cuadran con el marcador, sin dato."""
    def lado(l):
        a = _ant(c, l)
        if a is None:
            return None
        goles = a.get("goles") or []
        if not goles:
            m = _marcador(a)
            return None if m is None or m[1] > 0 else False
        if not a.get("golesCuadran"):
            return None
        dif = 0
        for g in sorted(goles, key=lambda g: ((g.get("minuto") or 0), (g.get("extra") or 0))):
            if not g.get("aFavor") and dif == 0:
                return True
            dif += 1 if g.get("aFavor") else -1
        return False
    return _por_lado(lado)


def _mecanismo_candidato(c):
    """Dos o más goles recibidos en el partido que se cierra (el corte de
    `mecanismoAbiertoCandidato`; con el marcador si faltan los eventos)."""
    def lado(l):
        a = _ant(c, l)
        if a is None:
            return None
        if a.get("mecanismoAbiertoCandidato"):
            return True
        m = _marcador(a)
        return None if m is None else m[1] >= MECANISMO_GOLES_MIN
    return _por_lado(lado)


def _recibio_en_dos_seguidos(c):
    """Gol en contra en cada uno de los dos últimos partidos terminados."""
    from backend.analisis.dtp_cowork import _anteriores
    fecha = _fecha(c)
    def lado(l):
        tid = c.equipo(l)
        if not tid or not fecha:
            return None
        ants = c._una_vez(f"dtp_ant2_{l}", lambda: [dict(f) for f in _anteriores(tid, fecha, 2)])
        if not ants or len(ants) < 2:
            return None
        contra = []
        for f in ants:
            gc = f["ga"] if f["home_team_id"] == tid else f["gh"]
            if gc is None:
                return None
            contra.append(gc)
        return all(g > 0 for g in contra)
    return _por_lado(lado)


# ── el once ──────────────────────────────────────────────────────────────────
def _tactica_hoy(c) -> dict | None:
    def leer():
        from backend.ficha_tactica import tactica_de
        fx = c.fx
        return tactica_de(c.fixture_id, fx["home_team_id"], fx["away_team_id"]) if fx else None
    return c._una_vez("dtp_tactica_hoy", leer)


def _ali_hoy(c, l: str) -> dict:
    return ((_tactica_hoy(c) or {}).get("alineaciones") or {}).get("local" if l == "a" else "visitante") or {}


def _onces_para_parejas(c, l: str) -> bool | None:
    """¿Hay los onces previos que `_parejas_nuevas` pide para juzgar? Sin
    ellos devuelve [] y ese vacío no es un «no»."""
    from backend.analisis import dtp_cowork as _dtp
    tid, fecha = c.equipo(l), _fecha(c)
    if not tid or not fecha:
        return None
    def leer():
        ids = [f["id"] for f in _dtp._anteriores(tid, fecha, _dtp.PARTIDOS_PAREJAS)]
        if not ids:
            return 0
        marcas = ",".join("?" * len(ids))
        f = saddb.query_one("sad", f"SELECT COUNT(DISTINCT fixture_id) AS n FROM alineaciones WHERE team_id=? "
                                   f"AND titular=1 AND fixture_id IN ({marcas})", (tid, *ids))
        return (f["n"] if f else 0) or 0
    return c._una_vez(f"dtp_onces_parejas_{l}", leer) >= _dtp.ONCES_PAREJAS_MIN


def _parejas_nuevas(c):
    """Parejas de la misma línea con ≤ 1 titularidad juntas (`_parejas_nuevas`
    de dtp_cowork, la misma del EFE): sobre el once oficial si ya está, si no
    las de los insumos (XI de referencia)."""
    from backend.analisis import dtp_cowork as _dtp
    def lado(l):
        xi = _ali_hoy(c, l).get("titulares") or []
        if len(xi) >= 11:
            if not _onces_para_parejas(c, l):
                return None
            return bool(_dtp._parejas_nuevas(c.equipo(l), _fecha(c), xi))
        d, a = _ins(c, l), _ant(c, l)
        if d is None or a is None or not ((a.get("xi") or {}).get("titulares")):
            return None
        if d.get("parejasNuevas"):
            return True
        return False if _onces_para_parejas(c, l) else None
    return _por_lado(lado)


def _xi_rotado(c):
    """4 o más titulares nuevos (umbral NO CALIBRADO, `XI_ROTADO_MIN`). Con
    once oficial: sus titulares fuera del once de referencia (el último de
    liga si viaja `ultimoOnceDeLiga`, si no el del partido anterior), por id y
    con `identidad.ids_equivalentes`. Sin once: `cambiosXi.entraron`."""
    from backend import identidad as _identidad
    from backend.analisis import dtp_cowork as _dtp
    def lado(l):
        d, tid = _ins(c, l), c.equipo(l)
        if c.once(l) and tid and d:
            ref_id = ((d.get("ultimoOnceDeLiga") or {}).get("fixtureId")
                      or ((d.get("partidoAnterior") or {}).get("fixtureId")))
            if ref_id:
                hoy = {j["player_id"]: j.get("jugador") for j in _dtp._titulares(c.fixture_id, tid) if j["player_id"]}
                ref = {j["player_id"]: j.get("jugador") for j in _dtp._titulares(ref_id, tid) if j["player_id"]}
                if len(hoy) >= 7 and len(ref) >= 7:
                    equiv = _identidad.ids_equivalentes(ref, hoy)
                    ref_ids = {equiv.get(i, i) for i in ref}
                    return sum(1 for i in hoy if i not in ref_ids) >= XI_ROTADO_MIN
        cx = (d or {}).get("cambiosXi")
        if not isinstance(cx, dict):
            return None
        return len(cx.get("entraron") or []) >= XI_ROTADO_MIN
    return _por_lado(lado)


def _cambio_de_dibujo(c):
    """Con once oficial: su formación contra la del partido anterior. Sin
    once: `cambiosXi.formacionAntes` contra `formacionAhora`. Sin las dos
    formaciones, sin dato."""
    def norm(f):
        return re.sub(r"\s+", "", str(f or ""))
    def lado(l):
        a = _ant(c, l)
        hoy = norm(_ali_hoy(c, l).get("formacion")) if c.once(l) else ""
        antes = norm(((a or {}).get("xi") or {}).get("formacion"))
        if hoy and antes:
            return hoy != antes
        cx = (_ins(c, l) or {}).get("cambiosXi") or {}
        x, y = norm(cx.get("formacionAntes")), norm(cx.get("formacionAhora"))
        return None if not x or not y else x != y
    return _por_lado(lado)


def _once_de_un_lado(c):
    if not c.fx:
        return None
    con = [bool(c.once(l)) for l in LADOS]
    return con[0] != con[1]


# ── el calendario ────────────────────────────────────────────────────────────
def _copa_o_eliminacion_cerca(c):
    """Otro partido del equipo de copa o de eliminación a ≤ 6 días de hoy,
    antes o después (fixtures de la base; mismas reglas que el calendario:
    `escala.es_copa` y `eliminatoria.es_eliminatoria`)."""
    from backend import eliminatoria as elim
    from backend.analisis import escala
    fecha = _fecha(c)
    try:
        dia = datetime.strptime(fecha[:10], "%Y-%m-%d") if fecha else None
    except ValueError:
        dia = None
    if dia is None:
        return None
    desde = (dia - timedelta(days=COPA_CERCA_DIAS)).strftime("%Y-%m-%d")
    hasta = (dia + timedelta(days=COPA_CERCA_DIAS)).strftime("%Y-%m-%d")
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        filas = saddb.query(
            "sad", "SELECT f.id, f.league_id, f.league_round, l.name AS liga FROM fixtures f "
                   "LEFT JOIN leagues l ON l.id=f.league_id "
                   "WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.id<>? "
                   "AND substr(f.date,1,10) BETWEEN ? AND ?", (tid, tid, c.fixture_id, desde, hasta))
        return any(escala.es_copa(f["league_id"], f["liga"] or "") or elim.es_eliminatoria(f["league_round"])
                   for f in filas)
    return _por_lado(lado)


# ── la cadena: casos del bloque y cierres de partes anteriores ───────────────
def _casos_bloque_mixtos(c):
    def lado(l):
        d = _ins(c, l)
        if d is None or "casosBloque" not in d:
            return None
        signos = {x.get("sostuvo") for x in d.get("casosBloque") or [] if isinstance(x, dict)}
        return True in signos and False in signos
    return _por_lado(lado)


def _bloque_de(parte: dict | None, lado: str) -> dict | None:
    for b in ((parte or {}).get("dtp") or {}).get("bloques") or []:
        if isinstance(b, dict) and b.get("equipo") == lado:
            return b
    return None


def _cierre_previo(c, l: str) -> dict | None:
    """El cierre del DTP de este equipo en su último parte anterior a hoy
    (el que cerró su partido previo): partes de sus últimos CADENA_PARTIDOS
    partidos, por fixture_id. Sin ningún cierre lleno, None."""
    def leer():
        from backend.analisis import parte as _parte
        from backend.analisis.dtp_cowork import _anteriores
        tid, fecha = c.equipo(l), _fecha(c)
        if not tid or not fecha:
            return None
        ants = [dict(f) for f in _anteriores(tid, fecha, CADENA_PARTIDOS)]
        if not ants:
            return None
        marcas = ",".join("?" * len(ants))
        with _parte._conectar() as con:
            filas = {f["fixture_id"]: f["parte_json"] for f in con.execute(
                f"SELECT fixture_id, parte_json FROM parte_cowork WHERE fixture_id IN ({marcas})",
                tuple(f["id"] for f in ants)).fetchall()}
        for f in ants:                                   # del más reciente hacia atrás
            if f["id"] not in filas:
                continue
            try:
                p = json.loads(filas[f["id"]])
            except (ValueError, TypeError):
                continue
            b = _bloque_de(p, "a" if f["home_team_id"] == tid else "b")
            ci = (b or {}).get("cierre")
            if ci and _parte._cierre_lleno(ci):
                return ci
        return None
    return c._una_vez(f"dtp_cierre_previo_{l}", leer)


_SIN_FUENTE = re.compile(r"sin fuente", re.I)


def _goles_sin_fuente_en_cadena(c):
    """El último cierre de la cadena del equipo trae goles sin vía
    («sin fuente»): el cierre de hoy los vuelve a buscar (DTP-M4-reclasificar)."""
    def lado(l):
        ci = _cierre_previo(c, l)
        if ci is None:
            return None
        goles = [g for g in ci.get("m4Goles") or [] if isinstance(g, dict)]
        return any(not (g.get("via") or "").strip() or _SIN_FUENTE.search(json.dumps(g, ensure_ascii=False))
                   for g in goles)
    return _por_lado(lado)


def _mecanismo_abierto_rival(c):
    """El último cierre del rival declara un mecanismo abierto activo: el de
    este parte si ya lo cerró, si no el de su parte anterior."""
    def lado(l):
        rival = "b" if l == "a" else "a"
        ci = ((_bloque_de(c.parte, rival) or {}).get("cierre")) if c.parte else None
        if not ci:
            ci = _cierre_previo(c, rival)
        else:
            from backend.analisis.parte import _cierre_lleno
            if not _cierre_lleno(ci):
                ci = _cierre_previo(c, rival)
        if ci is None:
            return None
        return bool((ci.get("mecanismoAbierto") or {}).get("activo"))
    return _por_lado(lado)


# ── del parte ────────────────────────────────────────────────────────────────
def _bloques_parte(c) -> list[dict] | None:
    if not c.parte:
        return None
    bs = [b for b in ((c.parte.get("dtp") or {}).get("bloques") or []) if isinstance(b, dict)]
    return bs or None


def _mecanismo_activo(c):
    bs = _bloques_parte(c)
    if bs is None:
        return None
    return any(((b.get("cierre") or {}).get("mecanismoAbierto") or {}).get("activo") is True for b in bs)


def _bloque_improvisado(c):
    """La clase del bloque que calcula `dtp_cowork.clasificar_bloque` (lo que
    el GET pone en `calculado.bloqueRival`; no se guarda con el parte)."""
    from backend.analisis.dtp_cowork import clasificar_bloque
    bs = _bloques_parte(c)
    if bs is None:
        return None
    clases = []
    for b in bs:
        calc = ((b.get("calculado") or {}).get("bloqueRival") or {}).get("clase")
        if calc is None:
            chk = (((b.get("apertura") or {}).get("m2") or {}).get("checklistBloqueRival"))
            calc = clasificar_bloque(chk)["clase"] if isinstance(chk, dict) else None
        clases.append(calc or None)                     # checklist sin responder: sin clase, sin dato
    if "improvisado" in clases:
        return True
    return None if all(x is None for x in clases) else False


def _veredictos(b: dict) -> dict[str, str]:
    """{rama: veredicto} del M2 de un bloque; «_global» es el veredicto suelto."""
    m2 = ((b.get("apertura") or {}).get("m2")) or {}
    out = {"_global": str(m2.get("veredicto") or "").upper()}
    for rama, v in (m2.get("veredictoRamas") or {}).items():
        if isinstance(v, dict):
            out[rama] = str(v.get("veredicto") or "").upper()
    return out


def _dtp_favorable(c):
    bs = _bloques_parte(c)
    if bs is None:
        return None
    return any("FAVORABLE" in _veredictos(b).values() for b in bs)


def _favorable_en_espejo(c):
    a, b = _bloque_de(c.parte, "a"), _bloque_de(c.parte, "b")
    if _bloques_parte(c) is None:
        return None
    if a is None or b is None:
        return False
    va, vb = _veredictos(a), _veredictos(b)
    return any(r != "_global" and v == "FAVORABLE" and vb.get(r) == "FAVORABLE" for r, v in va.items())


CONDICIONES = {
    # la cadena
    "sin_apertura_previa": _sin_apertura_previa,
    "con_apertura_previa": _con_apertura_previa,
    "casos_bloque_mixtos": _casos_bloque_mixtos,
    "goles_sin_fuente_en_cadena": _goles_sin_fuente_en_cadena,
    "mecanismo_abierto_rival": _mecanismo_abierto_rival,
    # el partido que se cierra
    "anterior_amistoso": _anterior_amistoso,
    "anterior_otra_competicion": _anterior_otra_competicion,
    "anterior_con_goles": _anterior_con_goles,
    "anterior_con_stats": _anterior_con_stats,
    "anterior_sin_stats": _anterior_sin_stats,
    "anterior_con_penal": _anterior_con_penal,
    "cambio_atras_anterior": _cambio_atras_anterior,
    "gol_recibido_igualado": _gol_recibido_igualado,
    "mecanismo_candidato": _mecanismo_candidato,
    "recibio_en_dos_seguidos": _recibio_en_dos_seguidos,
    # el once
    "parejas_nuevas": _parejas_nuevas,
    "xi_rotado": _xi_rotado,
    "cambio_de_dibujo": _cambio_de_dibujo,
    "once_de_un_lado": _once_de_un_lado,
    # calendario
    "copa_o_eliminacion_cerca": _copa_o_eliminacion_cerca,
    # del parte
    "mecanismo_activo": _mecanismo_activo,
    "bloque_improvisado": _bloque_improvisado,
    "dtp_favorable": _dtp_favorable,
    "favorable_en_espejo": _favorable_en_espejo,
}
