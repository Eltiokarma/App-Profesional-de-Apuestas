"""EL HISTORIAL DE CADA FICHA: cómo le fue a la regla en los partidos ya cerrados
(02/01/2027, usuario: «el ensayo debe apoyarse en lo que aprende de los skills»).

Lo aprendido vivía en la pantalla de Aprendizaje y quien escribe el parte recibía
la regla sin saber si viene fallando. Acá se cuenta, por ficha y por clase de
lección (`leccion_id.CLASES`), y viaja en `GET /analisis/cowork/{id}/fichas` y en
`pronostico.razon` del parte.

Dos fuentes, que no se pisan:
- las lecciones con `reglaId` (desde el 15/12/2026), del inventario;
- las del estudio del 09/12 (24/11 al 08/12), leídas una por una y casadas con la
  ficha de hoy en `docs/revisiones/estudio_lecciones_2026-12-09/casar_fichas.py`
  → `historial_estudio.json`. Lo que no casó claro quedó fuera.

Y APARTE, `comoRazon` (02/01/2027, usuario: «tenemos que arreglar eso»): cuántas veces
la ficha fue la razón declarada de un parte y si el partido se dio por ahí
(`razon.cumplida` del veredicto). Una regla con 16 lecciones a favor y 1 en contra
fue razón en 13 ensayos de prueba y ninguno se cumplió entero: que la idea fuera
buena no es que el partido se decida por ella. Arranca con los 30 partidos del
estudio del 01/01 (`historial_razones.json`); un partido ya juzgado por su veredicto
no se cuenta dos veces.

Reglas de la cuenta:
- solo casos que pueden mover números (ciega + PRE, sin cuarentena ni copa nacional);
- solo partidos de días ANTERIORES al partido que se analiza: un parte rehecho o
  releído nunca ve una lección de su futuro;
- **no es una tasa de acierto**: la lección se escribe cuando alguien mira la
  ficha, no en cada partido donde disparó. Por eso van los conteos y nunca un %.
  Y «mal aplicada» no es culpa de la regla: dice dónde se equivoca quien la usa.
"""
from __future__ import annotations

import json
import os
import threading
import time
from functools import lru_cache

from backend.analisis import fichas as _fichas

# clase de la lección → cómo se llama en el historial; el resto va a `otras`
CLAVES = {"regla_sostuvo": "sostuvo", "regla_fallo": "fallo", "mal_aplicada": "malAplicada"}
ORDEN = ("sostuvo", "fallo", "malAplicada", "otras")
RAZON = ("si", "parcial", "no", "sinDatos")
RAZONES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial_razones.json")
ESTUDIO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial_estudio.json")
# Cada veredicto invalida el inventario, y de noche se cierran partidos mientras se
# escriben partes: el historial no se rehace por uno más.
TTL_S = float(os.environ.get("SAD_CACHE_HISTORIAL_S", "1800") or "0")
_CACHE: dict = {}
_LOCK = threading.Lock()
_HILO: threading.Thread | None = None
ESPERA_S = 2.0


@lru_cache(maxsize=1)
def _estudio() -> dict:
    with open(ESTUDIO_PATH, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _razones_estudio() -> list[dict]:
    with open(RAZONES_PATH, encoding="utf-8") as f:
        return json.load(f)["partidos"]


def _calcular() -> dict:
    """{lecciones: [(día del partido, reglaId, clase)], razones: [...]} de lo que cuenta."""
    from backend.analisis import lecciones
    # (2000, "") es el que `lecciones.calentar` ya deja calculado
    n = lecciones._nucleo(2000, "")
    filas = [(str(i.get("fecha") or "")[:10], i["reglaId"], i["clase"])
             for i in n["todos"]
             if i.get("reglaId") and i.get("clase") and i.get("puedeMoverNumeros")]
    nucleo = {"lecciones": filas, "razones": n.get("razones") or []}
    _CACHE.update(en=time.monotonic(), nucleo=nucleo)
    return nucleo


def _de_fondo() -> None:
    try:
        _calcular()
    except Exception as e:  # noqa: BLE001 — queda el último calculado; el pedido siguiente lo reintenta
        print(f"[historial] no se pudo calcular ({e})", flush=True)


def _nucleo() -> dict:
    """Lo último calculado, SIN ESPERAR: el inventario entero tarda ~6 s en caliente y
    5 minutos o más después de un deploy (02/01/2027: las fichas de ocho partidos no
    contestaron en todo ese rato). Se rehace en un hilo; en frío, a los `ESPERA_S`
    sale el historial de los estudios guardados, sin las lecciones nuevas."""
    global _HILO
    if TTL_S <= 0:
        return _calcular()
    if _CACHE and time.monotonic() - _CACHE["en"] < TTL_S:
        return _CACHE["nucleo"]
    with _LOCK:
        if _HILO is None or not _HILO.is_alive():
            _HILO = threading.Thread(target=_de_fondo, daemon=True, name="historial")
            _HILO.start()
        hilo = _HILO
    if not _CACHE:
        hilo.join(ESPERA_S)
    return _CACHE.get("nucleo") or {"lecciones": [], "razones": []}


def _como_razon(dia: str, razones: list[dict]) -> dict[str, dict[str, int]]:
    """{reglaId: {si, parcial, no, sinDatos}}: cuántas veces sostuvo un parte y se vio en la cancha."""
    vistos = {r["fixtureId"] for r in razones}
    out: dict[str, dict[str, int]] = {}
    for r in razones + [x for x in _razones_estudio() if x["fixtureId"] not in vistos]:
        if r["fecha"] and r["fecha"][:10] < dia:
            for rid in r["fichas"]:
                d = out.setdefault(rid, {})
                d[r["cumplida"]] = d.get(r["cumplida"], 0) + 1
    return out


def por_ficha(antes_de: str) -> dict[str, dict]:
    """{reglaId: {sostuvo, fallo, malAplicada, otras, comoRazon}} con lo aprendido en partidos
    de días anteriores a `antes_de` (la fecha del partido). Solo los conteos > 0."""
    dia = str(antes_de or "")[:10]
    if not dia:
        return {}
    out: dict[str, dict[str, int]] = {}

    def sumar(rid: str, clase: str, n: int) -> None:
        d = out.setdefault(rid, dict.fromkeys(ORDEN, 0))
        d[CLAVES.get(clase, "otras")] += n

    nucleo = _nucleo()
    for fecha, rid, clase in nucleo["lecciones"]:
        if fecha and fecha < dia:
            sumar(rid, clase, 1)
    estudio = _estudio()
    if estudio["hasta"] < dia:
        for rid, clases in estudio["porId"].items():
            for clase, n in clases.items():
                sumar(rid, clase, n)
    fuera: dict[str, dict] = {rid: {k: v for k, v in d.items() if v} for rid, d in out.items()}
    for rid, d in _como_razon(dia, nucleo["razones"]).items():
        fuera.setdefault(rid, {})["comoRazon"] = d
    return fuera


def de_fixture(fixture_id: int) -> dict[str, dict]:
    from backend.analisis import parte as _parte
    fx = _parte._fixture(int(fixture_id))
    return por_ficha(fx["date"]) if fx else {}


def o_nada(fixture_id: int) -> dict[str, dict]:
    """Como `de_fixture`, pero un inventario caído deja las fichas sin historial."""
    try:
        return de_fixture(fixture_id)
    except Exception as e:  # noqa: BLE001 — el historial acompaña: sin él, las fichas y el parte salen igual
        print(f"[historial] no se pudo calcular ({e})", flush=True)
        return {}


def de_razon(fixture_id: int, ids: list[str]) -> list[dict]:
    """El historial de las fichas en que se apoya la conclusión, para guardarlo con
    el parte: con qué antecedentes se decidió."""
    h = o_nada(fixture_id) if ids else {}
    return [{"id": i, "titulo": (_fichas.ficha(i) or {}).get("titulo") or "",
             **{k: h.get(i, {}).get(k, 0) for k in ORDEN},
             "comoRazon": h.get(i, {}).get("comoRazon") or {}} for i in ids]
