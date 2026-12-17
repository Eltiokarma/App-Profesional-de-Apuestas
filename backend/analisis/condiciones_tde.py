"""Las condiciones del disparo que nombra el Teorema del Echado (DEUDA 51, etapa 3).

Las define `.claude/skills/teorema-del-echado/condiciones.yaml`; `disparo.py`
suma este `CONDICIONES` al catálogo semilla. Cada una recibe el `Contexto` del
partido y devuelve True, False o **None cuando no hay dato** (la ficha falla
hacia abierto). Ninguna mueve un número del motor ni un umbral calibrado: los
cortes son los que ya usan sus módulos (`parte.DUAL_TDE`,
`parte.RELEVANCIA_BAJA_MAX`, `tde.ORDINAL`, la clase del bloque de
`dtp_cowork.clasificar_bloque`, la rama jugada de `veredicto.rama_jugada`).

Cuatro familias, por de dónde sale el dato:

- **el partido, antes**: el fixture (llave a partido único), el TDE calculado
  (`ctx.tde`: la rotación de F1), el banco probable (`banco.banco_probable`) y
  el DTP del parte (la clase del bloque).
- **el TDE depositado** (`ctx.parte["tde"]`): sin parte, None.
- **el momento del análisis**: cuándo se depositó el parte contra el pitazo.
- **el cierre**: los eventos del partido (`fixture_eventos`) y el marcador de
  los 90. Un partido sin empezar no tuvo goles ni rojas (False); uno en juego
  solo afirma lo que ya pasó (True o None); uno terminado niega solo si la
  ficha de eventos está capturada y cuadra con el marcador.

Lento no: todo sale de lo que el `Contexto` ya calculó o de una consulta por
`fixture_id` (indexada), y cada insumo nuevo se cachea con `_una_vez`.
"""
from __future__ import annotations

import re
import unicodedata

from backend import db as saddb

LADOS = ("a", "b")

# Los estados del fixture (los mismos padrones del resto del backend)
NO_EMPEZADO = {"NS", "TBD", "PST", "CANC"}
JUGADO = {"FT", "AET", "PEN"}            # condiciones.yaml: partido_jugado = FT/AET/PEN

# LAS CONDICIONES DEL CIERRE: las de la sección «el cierre (partido jugado)» de
# condiciones.yaml, que solo se saben con el partido jugado (16/12/2026,
# incidencia 1584). Las fichas que disparan por una de estas no pueden estar en
# el sello de antes del pitazo; el veredicto las acepta igual (leccion_id). Va
# en código porque la imagen de Railway no lleva `.claude/`; test_condiciones_tde
# la compara con la sección del yaml.
CIERRE = frozenset({"partido_jugado", "partido_con_goles", "roja_en_el_partido", "segunda_roja",
                    "gol_en_el_tramo_final", "recibe_dos_o_mas", "rama_persigue_jugada"})
# condiciones.yaml: «un gol desde el minuto 75 hasta el final del tiempo reglamentario»
TRAMO_FINAL_DESDE = 75
# condiciones.yaml: «un equipo recibe dos goles o más»
RECIBE_MIN = 2
# condiciones.yaml: «dos rojas o más en el partido»
ROJAS_MIN = 2
# condiciones.yaml: rotacion_tres_o_mas = f1.{a|b}.rotadosPromedio ≥ 3 (el corte de F1 = 0 en tde.f1_rotacion)
ROTADOS_MIN = 3


def _alguno(valores) -> bool | None:
    vs = list(valores)
    if any(v is True for v in vs):
        return True
    if vs and all(v is False for v in vs):
        return False
    return None


def _por_lado(fn) -> bool | None:
    return _alguno(fn(l) for l in LADOS)


def _sin_tilde(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(t or "")) if unicodedata.category(c) != "Mn").lower()


def _num(v) -> float | None:
    try:
        return None if v is None or v == "" else float(v)
    except (TypeError, ValueError):
        return None


# ── el partido, antes ────────────────────────────────────────────────────────
def _partido_unico_eliminatorio(c):
    """Llave a partido único: una ronda de copa a partido único o una final única.
    Si la llave tiene ida, es a dos partidos (False). Una llave que no se sabe
    si es a uno o a dos partidos no se afirma (None), como en eliminatoria.py."""
    fx = c.fx
    if not fx:
        return None
    from backend import eliminatoria as elim
    from backend.analisis.disparo import _eliminatoria, _partido_de_vuelta
    e = _eliminatoria(c)
    if e is not True:
        return e
    if elim._ronda_unica(fx) or elim._final_unica(fx.get("league_round")):
        return True
    if _partido_de_vuelta(c) is True:
        return False
    return None


def _rotacion_tres_o_mas(c):
    def lado(l):
        f1 = ((c.tde or {}).get("f1") or {}).get(l)
        if not isinstance(f1, dict) or f1.get("sinDato") or f1.get("rotadosPromedio") is None:
            return None
        return float(f1["rotadosPromedio"]) >= ROTADOS_MIN
    return _por_lado(lado)


def _clases_bloque(c) -> dict[str, str] | None:
    """La clase del bloque de cada lado, de la cuenta del DTP del parte. El
    checklist del DTP con foco en X evalúa el bloque del RIVAL de X."""
    if not c.parte:
        return None
    from backend.analisis import dtp_cowork

    def leer():
        out = {}
        for b in (c.parte.get("dtp") or {}).get("bloques") or []:
            if not isinstance(b, dict) or b.get("equipo") not in LADOS:
                continue
            chk = (((b.get("apertura") or {}).get("m2") or {}).get("checklistBloqueRival")) or {}
            clase = dtp_cowork.clasificar_bloque(chk).get("clase") or ""
            if clase:
                out["b" if b["equipo"] == "a" else "a"] = clase
        return out
    return c._una_vez("tde:clases_bloque", leer)


def _bloque_no_probado(c):
    clases = _clases_bloque(c)
    if not clases:
        return None
    return any(v == "estructural no probado" for v in clases.values())


def _bloque_rival_estructural(c):
    clases = _clases_bloque(c)
    if not clases:
        return None
    return any(v == "estructural" for v in clases.values())


def _banco(c) -> dict | None:
    from backend.analisis import banco
    return c._una_vez("tde:banco", lambda: banco.banco_probable(c.fixture_id))


def _banco_ofensivo_probable(c):
    """Algún lado tiene en el banco (la hoja, o el probable) un delantero (F).
    Un banco con volantes (M) y sin delanteros no se afirma ni se niega: la
    posición de la base no distingue el volante ofensivo del de contención.
    Antes del partido no se sabe qué lado persigue: vale cualquiera de los dos."""
    b = _banco(c)
    if not isinstance(b, dict):
        return None

    def lado(l):
        d = b.get(l)
        if not isinstance(d, dict) or "lista" not in d:
            return None
        pos = [str(x.get("posicion") or "").strip().upper()[:1] for x in d.get("lista") or []]
        if "F" in pos:
            return True
        if "M" in pos:
            return None
        # un banco probable vacío puede ser falta de hojas, no falta de banco
        return False if d.get("fuente") == "hoja" else None
    return _por_lado(lado)


# ── el TDE depositado ────────────────────────────────────────────────────────
def _bloques(c) -> list[dict] | None:
    """Los bloques del TDE del parte, con lo que se hereda del DTP. None sin
    parte o sin TDE."""
    if not c.parte:
        return None
    from backend.analisis import parte as _parte

    def leer():
        bl = _parte.bloques_tde(c.parte.get("tde") or {})
        if not bl:
            return None
        try:
            from backend.analisis import dtp_cowork
            her = dtp_cowork.herencia_tde(c.parte.get("dtp") or {})
        except Exception:  # noqa: BLE001 — un DTP a medio escribir no hereda: quedan los indicadores declarados
            her = {}
        return [_parte._heredar(b, her.get(b.get("equipo") or "")) for b in bl]
    return c._una_vez("tde:bloques", leer)


def _ind(b: dict, clave: str) -> float | None:
    ind = b.get("indicadores") or {}
    for k, v in ind.items():
        if str(k).upper() == clave.upper():
            return _num(v)
    return None


def _ramas(b: dict):
    for nombre, r in (b.get("reasignacion") or {}).items():
        if isinstance(r, dict):
            yield nombre, r


def _sob1_uno(c):
    bl = _bloques(c)
    if bl is None:
        return None
    vals = [_ind(b, "SOB1") for b in bl] + [_num(r.get("sob1")) for b in bl for _, r in _ramas(b)]
    vals = [v for v in vals if v is not None]
    return any(v == 1 for v in vals) if vals else None


def _s3_uno(c):
    bl = _bloques(c)
    if bl is None:
        return None
    vals = [v for v in (_ind(b, "S3") for b in bl) if v is not None]
    return any(v == 1 for v in vals) if vals else None


def _indices(c) -> list[dict] | None:
    """El IE y el ISE CALCULADOS de cada bloque (tde.indice sobre los
    indicadores, con la herencia del DTP); el declarado no cuenta."""
    bl = _bloques(c)
    if bl is None:
        return None
    from backend.analisis import tde as _tde

    def leer():
        return [_tde.indice(b.get("indicadores") or {}) if b.get("indicadores") else {} for b in bl]
    return c._una_vez("tde:indices", leer)


def _tde_dual(c):
    from backend.analisis.parte import DUAL_TDE
    idx = _indices(c)
    if idx is None:
        return None
    pares = [(_num(i.get("ie")), _num(i.get("ise"))) for i in idx]
    if any(ie is not None and ise is not None and ie >= DUAL_TDE and ise >= DUAL_TDE for ie, ise in pares):
        return True
    # un bloque con un índice sin calcular no niega la configuración dual
    return False if pares and all(ie is not None and ise is not None for ie, ise in pares) else None


def _ie_alto(c):
    """IE en la banda alta: el nivel «rojo» que declara el skill, o el tramo
    ordinal «alto» del IE calculado (tde.ORDINAL, el mismo de la banda)."""
    bl = _bloques(c)
    if bl is None:
        return None
    idx = _indices(c) or []
    vals = []
    for i, b in enumerate(bl):
        if str(b.get("ieNivel") or "").lower() == "rojo":
            return True
        calc = idx[i] if i < len(idx) else {}
        tramo = ((calc or {}).get("bandaOrdinal") or {}).get("tramo")
        if _num((calc or {}).get("ie")) is not None and tramo:
            vals.append(tramo == "alto")
        else:
            vals.append(None)
    return _alguno(vals)


def _relevancia_baja(c):
    """La misma cuenta de TDE-RELEVANCIA-SIN-DECLARAR (parte.relevancia_tde),
    declarada o no: P1a y SOB1 en 0,5 o menos en los DOS lados."""
    from backend.analisis.parte import RELEVANCIA_BAJA_MAX
    bl = _bloques(c)
    if bl is None:
        return None
    por_lado = {b.get("equipo"): b for b in bl if b.get("equipo") in LADOS}
    sin_dato = False
    for l in LADOS:
        b = por_lado.get(l)
        vals = (None, None) if b is None else (_ind(b, "P1a"), _ind(b, "SOB1"))
        if any(v is not None and v > RELEVANCIA_BAJA_MAX for v in vals):
            return False
        if any(v is None for v in vals):
            sin_dato = True
    return None if sin_dato else True


def _via(tipologia) -> str:
    t = str(tipologia or "").strip().upper()
    if t.startswith("SOB"):
        return "SOB"
    if t.startswith("ECHADA"):
        return "ECHADA"
    return ""


def _misma_via_dos_bloques(c):
    bl = _bloques(c)
    if bl is None:
        return None
    vias = {b.get("equipo"): _via(b.get("tipologia")) for b in bl if b.get("equipo") in LADOS}
    if len(vias) < 2 or not all(vias.values()):
        return None
    return vias["a"] == vias["b"]


def _tipologias(c) -> list[str] | None:
    """Todas las tipologías del TDE del parte: la de cada bloque y la de cada
    rama. None sin parte o sin ninguna tipología escrita."""
    bl = _bloques(c)
    if bl is None:
        return None
    tips = [b.get("tipologia") for b in bl] + [r.get("tipologia") for b in bl for _, r in _ramas(b)]
    tips = [str(t).strip().upper() for t in tips if str(t or "").strip()]
    return tips or None


_CODIGO_ECHADA = re.compile(r"^\s*ECHADA\s*[-_ ]\s*([A-Z]+)")


def _echada(codigo: str):
    def fn(c):
        tips = _tipologias(c)
        if tips is None:
            return None
        return any((m := _CODIGO_ECHADA.match(_sin_tilde(t).upper())) and m.group(1) == codigo for t in tips)
    fn.__name__ = f"_tipologia_echada_{codigo.lower()}"
    return fn


def _tipologia_sob(c):
    tips = _tipologias(c)
    if tips is None:
        return None
    return any(t.startswith("SOB") for t in tips)


_SIGUE_ATACANDO = re.compile(r"sigue\s+atacando")


def _rama_sigue_atacando(c):
    bl = _bloques(c)
    if bl is None:
        return None
    notas = [r.get("nota") for b in bl for _, r in _ramas(b)]
    if not notas:
        return None
    return any(_SIGUE_ATACANDO.search(_sin_tilde(n)) for n in notas if n)


def _desenlace_rescata(c):
    """Una rama del que persigue (parte.rama_empuja) declara `desenlace` rescata.
    Sin ninguna rama del que persigue en el TDE, sin dato."""
    bl = _bloques(c)
    if bl is None:
        return None
    from backend.analisis.parte import rama_empuja
    persiguen = [r for b in bl for n, r in _ramas(b) if rama_empuja(n, r)]
    if not persiguen:
        return None
    return any(str(r.get("desenlace") or "").lower() == "rescata" for r in persiguen)


# ── el momento del análisis ──────────────────────────────────────────────────
def _deposito(c) -> str | None:
    """Cuándo se depositó el parte (la fila de parte_cowork). En el POST la
    fila ya se escribió antes del sello; si no está, el parte es de ahora."""
    def leer():
        from backend.analisis import db as efedb
        from backend.analisis import parte as _parte
        try:
            with _parte._conectar() as con:
                fila = con.execute("SELECT actualizado_en FROM parte_cowork WHERE fixture_id=?",
                                   (c.fixture_id,)).fetchone()
        except Exception:  # noqa: BLE001 — sin tabla de partes: el parte que hay es el de ahora
            fila = None
        return (fila["actualizado_en"] if fila and fila["actualizado_en"] else None) or efedb.ahora()
    return c._una_vez("tde:deposito", leer)


def _partido_empezado(c):
    """Con parte: se depositó con el pitazo ya dado (el mismo corte de
    `antesDelPitazo`). Sin parte: el estado del fixture."""
    fx = c.fx
    if not fx:
        return None
    if c.parte:
        from backend.analisis.parte import _antes_del_pitazo, _utc
        if _utc(fx.get("date")) is None:
            return None
        return not _antes_del_pitazo(_deposito(c), fx["date"])
    st = str(fx.get("status_short") or "").upper()
    if not st:
        return None
    return st not in NO_EMPEZADO


def _con_estudio_reventon(c) -> bool | None:
    def leer():
        from backend.analisis import reventones
        with reventones._conectar() as con:
            return con.execute("SELECT 1 FROM reventon_estudio WHERE fixture_id=? LIMIT 1",
                               (c.fixture_id,)).fetchone() is not None
    return c._una_vez("tde:estudio_reventon", leer)


def _modo_retro(c):
    """Retrospectivo: hay un estudio de reventón de este partido, o el parte se
    depositó después del pitazo; sin parte, un partido ya jugado solo se puede
    analizar hacia atrás."""
    if _con_estudio_reventon(c):
        return True
    fx = c.fx
    if not fx:
        return None
    if c.parte:
        return _partido_empezado(c)
    st = str(fx.get("status_short") or "").upper()
    if st in JUGADO:
        return True
    return False if st in NO_EMPEZADO else None


# ── el cierre: los eventos del partido ───────────────────────────────────────
def _estado(c) -> str | None:
    fx = c.fx
    if not fx or not fx.get("status_short"):
        return None
    st = str(fx["status_short"]).upper()
    return "antes" if st in NO_EMPEZADO else "jugado" if st in JUGADO else "en juego"


def _partido_jugado(c):
    e = _estado(c)
    return None if e is None else e == "jugado"


def _eventos(c) -> dict | None:
    """Goles y rojas del partido (los de veredicto.py) y si la ficha de eventos
    está capturada y cuadra con el marcador de los 90."""
    fx = c.fx
    if not fx:
        return None

    def leer():
        from backend.analisis import veredicto as v
        home = fx["home_team_id"]
        n = saddb.query_one("sad", "SELECT COUNT(*) AS n FROM fixture_eventos WHERE fixture_id=?", (c.fixture_id,))
        con_ficha = bool(n and n["n"])
        goles = v._goles(c.fixture_id, home) if con_ficha else []
        rojas = v._rojas(c.fixture_id, home) if con_ficha else []
        gl = fx.get("fulltime_home") if fx.get("fulltime_home") is not None else fx.get("goals_home")
        gv = fx.get("fulltime_away") if fx.get("fulltime_away") is not None else fx.get("goals_away")
        return {"conFicha": con_ficha, "goles": goles, "rojas": rojas, "gl": gl, "gv": gv,
                "cuadra": con_ficha and v.goles_cuadran_90(goles, gl, gv)}
    return c._una_vez("tde:eventos", leer)


def _con_marcador(c, fn_marcador, fn_eventos, necesita_cuadre: bool = True):
    """El esqueleto del cierre: antes del pitazo, False; en juego, solo lo que
    ya pasó (True o None); jugado, el marcador si decide (`fn_marcador` da
    True/False; None = no alcanza) y si no los eventos (negar pide la ficha
    completa)."""
    e = _estado(c)
    if e is None:
        return None
    if e == "antes":
        return False
    ev = _eventos(c)
    if ev is None:
        return None
    if e == "jugado" and fn_marcador is not None and ev["gl"] is not None and ev["gv"] is not None:
        v = fn_marcador(int(ev["gl"]), int(ev["gv"]))
        if v is not None:
            return v
    si = fn_eventos(ev) if ev["conFicha"] else None
    if si:
        return True
    completo = ev["cuadra"] if necesita_cuadre else ev["conFicha"]
    return False if e == "jugado" and completo else None


def _partido_con_goles(c):
    e = _estado(c)
    if e is None:
        return None
    if e != "jugado":
        return False                       # «el partido terminó con al menos un gol»
    ev = _eventos(c) or {}
    if ev.get("gl") is not None and ev.get("gv") is not None:
        return int(ev["gl"]) + int(ev["gv"]) > 0 or bool(ev.get("goles"))
    return True if ev.get("goles") else None


def _en_el_tramo_final(g: dict) -> bool:
    if g.get("enAnadido"):
        return g.get("baseAnadido") == 90          # el añadido del segundo tiempo sí; la prórroga no
    return TRAMO_FINAL_DESDE <= (g.get("minuto") or 0) <= 90


def _gol_en_el_tramo_final(c):
    # un 0-0 no tuvo gol en ningún tramo; con goles, decide el minuto de cada uno
    return _con_marcador(c, lambda gl, gv: False if gl + gv == 0 else None,
                         lambda ev: any(_en_el_tramo_final(g) for g in ev["goles"]))


def _recibe_dos_o_mas(c):
    def por_eventos(ev):
        n = {l: sum(1 for g in ev["goles"] if g["lado"] != l and (g["baseAnadido"] if g.get("enAnadido")
                                                                    else g["minuto"]) <= 90) for l in LADOS}
        return any(v >= RECIBE_MIN for v in n.values())
    return _con_marcador(c, lambda gl, gv: gl >= RECIBE_MIN or gv >= RECIBE_MIN, por_eventos)


def _roja_en_el_partido(c):
    return _con_marcador(c, None, lambda ev: len(ev["rojas"]) >= 1, necesita_cuadre=False)


def _segunda_roja(c):
    return _con_marcador(c, None, lambda ev: len(ev["rojas"]) >= ROJAS_MIN, necesita_cuadre=False)


def _rama_persigue_jugada(c):
    """La rama que jugó el partido (veredicto.rama_jugada, desde los goles con
    minuto) es del que persigue en algún bloque del TDE del parte: siRecibePrimero,
    o el segundo giro siLeEmpatan cuando vuelve a empujar."""
    bl = _bloques(c)
    if bl is None:
        return None
    bl = [b for b in bl if b.get("equipo") in LADOS]
    if not bl:
        return None
    from backend.analisis import veredicto as v
    from backend.analisis.parte import rama_empuja

    def por_eventos(ev):
        total = len(ev["goles"])
        for b in bl:
            rj = v.rama_jugada(b, ev["goles"], total, True, ev["rojas"])
            if rj.get("rama") == "siRecibePrimero":
                return True
            giro = rj.get("segundoGiro") or {}
            if giro.get("rama") == "siLeEmpatan" and rama_empuja("siLeEmpatan", giro.get("loDeclarado")):
                return True
        return False
    e = _estado(c)
    if e is None:
        return None
    if e == "antes":
        return False
    ev = _eventos(c)
    if ev is None:
        return None
    if e == "jugado" and ev["gl"] is not None and ev["gv"] is not None and int(ev["gl"]) + int(ev["gv"]) == 0:
        return False                         # sin goles ninguna rama se activó
    if not ev["conFicha"] or not ev["goles"]:
        return None
    if por_eventos(ev):
        return True
    return False if e == "jugado" and ev["cuadra"] else None


CONDICIONES = {
    # el partido, antes
    "partido_unico_eliminatorio": _partido_unico_eliminatorio,
    "rotacion_tres_o_mas": _rotacion_tres_o_mas,
    "bloque_no_probado": _bloque_no_probado,
    "bloque_rival_estructural": _bloque_rival_estructural,
    "banco_ofensivo_probable": _banco_ofensivo_probable,
    # el TDE depositado
    "sob1_uno": _sob1_uno,
    "s3_uno": _s3_uno,
    "tde_dual": _tde_dual,
    "ie_alto": _ie_alto,
    "relevancia_baja": _relevancia_baja,
    "misma_via_dos_bloques": _misma_via_dos_bloques,
    "tipologia_echada_vol": _echada("VOL"),
    "tipologia_echada_fis": _echada("FIS"),
    "tipologia_echada_sup": _echada("SUP"),
    "tipologia_echada_psi": _echada("PSI"),
    "tipologia_echada_num": _echada("NUM"),
    "tipologia_sob": _tipologia_sob,
    "rama_sigue_atacando": _rama_sigue_atacando,
    "desenlace_rescata": _desenlace_rescata,
    # el momento del análisis
    "partido_empezado": _partido_empezado,
    "modo_retro": _modo_retro,
    # el cierre
    "partido_jugado": _partido_jugado,
    "partido_con_goles": _partido_con_goles,
    "roja_en_el_partido": _roja_en_el_partido,
    "segunda_roja": _segunda_roja,
    "gol_en_el_tramo_final": _gol_en_el_tramo_final,
    "recibe_dos_o_mas": _recibe_dos_o_mas,
    "rama_persigue_jugada": _rama_persigue_jugada,
}
