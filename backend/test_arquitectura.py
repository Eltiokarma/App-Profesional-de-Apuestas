"""EL ESCANEO PREVENTIVO DEL CÓDIGO (30/10/2026, pedido del usuario: «un
escaneo preventivo sobre nuestro código, para en el futuro no fallar»).

El escaneo de `backend/analisis/escaneo.py` mira los DATOS. Este mira el
CÓDIGO: cada regla nace de una clase de falla que ya pasó (docs/FALLAS.md) y
falla en CI si alguien la vuelve a abrir, antes de que llegue a un parte. Una
clase de falla nueva que se pueda verificar leyendo el repo se suma acá.

    python -m backend.test_arquitectura
"""
import ast as _ast
import glob
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def leer(rel: str) -> str:
    with open(os.path.join(RAIZ, rel), encoding="utf-8") as f:
        return f.read()


def fuentes() -> list[str]:
    """El código del backend, sin los tests."""
    return sorted(os.path.relpath(p, RAIZ) for p in glob.glob(os.path.join(RAIZ, "backend", "**", "*.py"), recursive=True)
                  if not os.path.basename(p).startswith("test_"))


# ── 1 · QUIÉN ES QUIÉN SE DECIDE EN UN SOLO LUGAR (FALLAS.md: identidad) ────
# La identidad del jugador se parchó ocho veces en un mes en cinco módulos con
# cuatro versiones de «una letra». Comparar letras de nombres fuera de
# backend/identidad.py vuelve a abrir esa clase.
_LETRAS = re.compile(r"sum\(\s*\w+\s*!=\s*\w+\s+for\s+\w+\s*,\s*\w+\s+in\s+zip|SequenceMatcher")
_DEF_IDENTIDAD = re.compile(r"^def (mismo_jugador|misma_pila|apellido_casi|_casi_igual|_casi|_una_letra_|mismo_dt|"
                            r"mismo_nombre_dt)\(", re.M)
fuera = []
for rel in fuentes():
    if rel == os.path.join("backend", "identidad.py"):
        continue
    txt = leer(rel)
    fuera += [f"{rel}: {m.group(0)}" for m in _LETRAS.finditer(txt)]
    fuera += [f"{rel}: def {m.group(1)}" for m in _DEF_IDENTIDAD.finditer(txt)]
check("identidad: ninguna comparación de letras de nombres fuera de backend/identidad.py", not fuera, fuera)
# …ni otra forma de quitar tildes a un NOMBRE (incidencia 811: el NFKD suelto de
# dtp_cowork tiraba la «ð»). Fuera de identidad.py solo se normaliza texto que
# no es un nombre de persona, con su motivo:
NFKD_PERMITIDO = {os.path.join("backend", "analisis", "incidencias.py"): "títulos de incidencias, no nombres",
                  os.path.join("backend", "analisis", "parte.py"): "_palabras: nombres de liga/torneo, no personas"}
nfkd = [rel for rel in fuentes() if rel != os.path.join("backend", "identidad.py") and rel not in NFKD_PERMITIDO
        and 'normalize("NFKD"' in leer(rel)]
check("identidad: ningún módulo quita tildes a un nombre por su cuenta (usa identidad.plano)", not nfkd, nfkd)
# …ni quita la PILA de un nombre cortando la primera palabra (incidencia 1623,
# Tottenham–Bournemouth: «Williams-Barnett» perdía «Williams» como si fuera la
# pila, y la tolerancia lo casaba con Harold William). Se usa identidad.sin_pila,
# que respeta el apellido con guion.
_CORTA_PILA = re.compile(r"tokens\([^)]*\)\[1:\]|partes\[1:\] if len\(partes\)")
pila_suelta = [f"{rel}: {m.group(0)}" for rel in fuentes() if rel != os.path.join("backend", "identidad.py")
               for m in _CORTA_PILA.finditer(leer(rel))]
check("identidad: ningún módulo quita la pila de un nombre por su cuenta (usa identidad.sin_pila)",
      not pila_suelta, pila_suelta)

# ── 2 · UN TEST QUE NO CORRE NO PROTEGE (FALLAS.md: tests fuera de CI) ──────
# El 30/10/2026 siete tests existían y CI no los corría (Jev, coherencia, modo
# de fallo, familias…): se podían romper sin que nadie lo viera.
ci = leer(os.path.join(".github", "workflows", "ci.yml"))
FUERA_DE_CI = {"backend.ingesta.test_paridad": "compara contra las bases del pipeline viejo, que no viven en el repo"}
tests = sorted(os.path.splitext(os.path.relpath(p, RAIZ))[0].replace(os.sep, ".")
               for p in glob.glob(os.path.join(RAIZ, "backend", "test_*.py"))
               + glob.glob(os.path.join(RAIZ, "backend", "ingesta", "test_*.py")))
sin_ci = [t for t in tests if f"python -m {t}" not in ci and t not in FUERA_DE_CI]
check("CI: cada test del backend corre en CI (o está en FUERA_DE_CI con su motivo)", not sin_ci, sin_ci)
import json  # noqa: E402
npm = [k for k in json.loads(leer("package.json")).get("scripts", {}) if k.startswith("test:")]
check("CI: cada `npm run test:*` corre en CI", all(f"npm run {k}" in ci for k in npm),
      [k for k in npm if f"npm run {k}" not in ci])

# 2-bis · un backtest sin test no protege de la fuga (FALLAS.md clase 8: «todo
# backtest nuevo lleva un test que plante la fuga y la detecte»). El 15/11/2026
# backtest_unxdos_motor.py, el que dio los coeficientes del 1X2 del motor, no
# tenía ninguno. Cada backend/backtest_*.py lo importa algún test del backend.
_tests_src = "\n".join(leer(os.path.relpath(p, RAIZ)) for p in glob.glob(os.path.join(RAIZ, "backend", "test_*.py")))
_backtests = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(RAIZ, "backend", "backtest_*.py")))
_bt_sin_test = [b for b in _backtests
                if not re.search(rf"(from backend\.{b} import|from backend import {b}\b|import backend\.{b}\b)", _tests_src)]
check("fuga: cada backend/backtest_*.py lo importa un test (que plante la fuga y la detecte)",
      bool(_backtests) and not _bt_sin_test, _bt_sin_test)

# ── 3 · CONTRATO PRIMERO (CLAUDE.md: «primero docs/openapi.yaml») ───────────
app = leer(os.path.join("backend", "app.py"))
oa = leer(os.path.join("docs", "openapi.yaml"))
rutas = [r for _, r in re.findall(r'@app\.(get|post|put|delete)\(API \+ "([^"]+)"', app)]
documentadas = {re.sub(r"\{[^}]+\}", "{}", p) for p in re.findall(r"^  (/[^:\s]+):", oa, re.M)}
sin_doc = [r for r in rutas if re.sub(r"\{[^}]+\}", "{}", r) not in documentadas]
check("contrato: cada endpoint de backend/app.py está en docs/openapi.yaml", not sin_doc, sin_doc)

parte = leer(os.path.join("backend", "analisis", "parte.py"))
codigos = []
for conj in ("_ALERTAS_CALCULADAS", "_ALERTAS_CAPTURADAS"):
    m = re.search(conj + r" = \{(.*?)\}", parte, re.S)
    codigos += re.findall(r'"([A-Z0-9.\-]+)"', m.group(1)) if m else []
check("contrato: cada alerta calculada o capturada está documentada en docs/openapi.yaml",
      codigos and all(c in oa for c in codigos), [c for c in codigos if c not in oa])

# ── 4 · UN FALLO NO SE TRAGA CALLADO (FALLAS.md: deuda 8) ───────────────────
# Tres semanas sin cuotas prepartido: un except que tragaba el error en cada
# corrida. Un `except Exception` dice POR QUÉ es seguro seguir: un comentario
# en su línea o en la primera de su cuerpo, o el cuerpo lo deja escrito
# (print / log).
mudos = []
for rel in fuentes():
    lineas = leer(rel).split("\n")
    for i, l in enumerate(lineas):
        if re.search(r"^\s*except\s*(\(?\s*(Exception|BaseException)[^:]*)?:\s*(#.*)?$", l):
            cuerpo = lineas[i + 1] if i + 1 < len(lineas) else ""
            if "#" in l or "#" in cuerpo or re.search(r"\b(print|log\w*)\(", cuerpo):
                continue
            if re.search(r"except\s+\w+Error|except\s+\(\w+Error", l):
                continue
            mudos.append(f"{rel}:{i + 1}")
check("excepciones: cada `except Exception` dice por qué es seguro seguir (o lo registra)", not mudos, mudos)

# ── 5 · LO QUE LOS SKILLS PIDEN, EXISTE (FALLAS.md: rutas inventadas) ───────
# El prompt pedía `/estadisticas/gap`, que no existía, y la corrida improvisaba.
rx = [re.compile("^" + re.sub(r"\\\{[^}]+\\\}", r"[^/]+", re.escape(r)) + "(/|$)") for r in rutas]


def existe(p: str) -> bool:
    p = p.rstrip("/")
    return any(x.match(p) for x in rx) or any(r.startswith(p + "/") for r in rutas)


inventadas = []
_rutas_citadas: list[tuple[str, str]] = []
# El skill de la corrida va partido en un archivo por modo (1377): se revisan TODOS.
_corrida = os.path.join(".claude", "skills", "corrida-sad")
_corrida_md = sorted(os.path.relpath(os.path.join(d, f), RAIZ)
                     for d, _, fs in os.walk(os.path.join(RAIZ, _corrida)) for f in fs if f.endswith(".md"))
# …y el NÚCLEO de cada skill del pipeline (17/11/2026, prevención del mantenimiento):
# desde la v0.1.27/v1.9/v1.11/v4.6 el TDE, el DTP y el EFE también mandan leer rutas
# de la app (`tde/{id}`, `dtp/{id}`, `f1/{id}`, `bancoProbable`) y antes solo se
# miraba sad-analysis. El HISTORIAL no: cita rutas de su época a propósito.
_nucleos = sorted(os.path.relpath(os.path.join(d, f), RAIZ)
                  for d, _, fs in os.walk(os.path.join(RAIZ, "docs", "skills"))
                  for f in fs if f.endswith(".md") and f != "HISTORIAL.md"
                  and os.path.basename(os.path.dirname(os.path.join(d, f))) in (
                      "teorema-del-echado", "diagnostico-tactico", "efe-clasificador", "efe-dashboard",
                      "sad-analysis", "references"))
# …y los skills que la corrida CARGA desde DEUDA 51 (15/12/2026, prevención del
# mantenimiento del mediodía): viven en `.claude/skills/<skill>/` (SKILL.md y
# calculos.md; veredicto-sad SOLO ahí) y la guardia leía nada más docs/skills,
# así que una ruta inventada o denegada al token en el skill que de verdad se
# carga no tumbaba nada. El HISTORIAL tampoco acá (cita rutas de su época).
_skills_repo = sorted(os.path.relpath(os.path.join(d, f), RAIZ)
                      for d, _, fs in os.walk(os.path.join(RAIZ, ".claude", "skills"))
                      for f in fs if f.endswith(".md") and f != "HISTORIAL.md"
                      and os.path.basename(d) != "corrida-sad"
                      and os.path.basename(os.path.dirname(d)) != "corrida-sad")
check("skills del repo: la guardia de rutas lee los que la corrida carga (veredicto-sad incluido)",
      any(r.endswith(os.path.join("veredicto-sad", "SKILL.md")) for r in _skills_repo), _skills_repo)
for rel in (*_corrida_md, os.path.join("docs", "COWORK.md"), *_nucleos, *_skills_repo):
    t = leer(rel)
    t = re.sub(r"\$(B|SAD_API_BASE)/", " /", t)
    # `antecedentes/` también: el encargo pedía «GET antecedentes/{id}», que no
    # existe (es /analisis/cowork/antecedentes/{id}) y daba 403 (1177)
    t = re.sub(r"(GET|POST)\s+(?=analisis/|equipos/|fixtures/|cuotas/|predicciones/|antecedentes/)", r"\1 /", t)
    t = re.sub(r"\{[^}/\n]*\}", "{x}", t)
    for m in re.finditer(r"(?<![\w.…])(/(?:analisis|equipos|fixtures|cuotas|constantes|constantes-cuota|predicciones|"
                         r"niveles|health|ligas|analisis-prepartido|antecedentes)(?:/[A-Za-z0-9_{}\-]+)*)", t):
        if not existe(m.group(1)):
            inventadas.append(f"{rel}: {m.group(1)}")
        _rutas_citadas.append((rel, m.group(1)))
check("skills y prompt: cada ruta que citan existe en backend/app.py", not inventadas, sorted(set(inventadas)))

# 5-vicies · LO QUE LA RUTINA PIDE, SU TOKEN LO PUEDE PEDIR (FALLAS.md clase 14:
# «la automatización que no hace lo que creemos»; prevención del mantenimiento,
# 04/12/2026). La corrida corre con SAD_TOKEN_COWORK, que es una lista de
# permitidos (`app._COWORK_PERMITIDO`, CLAUDE.md: «un endpoint nuevo nace
# denegado»). Una ruta que el skill de la corrida, docs/COWORK.md o el núcleo
# de un skill manda pedir y que el token no puede pedir es una rutina que
# dispara, se lleva un 403 y sigue sin el dato (1177: «GET antecedentes/{id}»
# daba 403). Se lee la lista del árbol de app.py, sin importarlo. Abrir un
# endpoint es decisión del usuario: acá no se abre nada, se avisa.
_NO_ES_DEL_TOKEN = {
    # el motor por API de Claude: docs/COWORK.md lo cita para decir que la
    # corrida NO lo llama (🚫 403, gasta créditos)
    "/analisis/efe",
    # la prueba de que el token es el acotado: el índice de la corrida la pide
    # para que dé 403 (09-10/12/2026, el entorno traía otro token y los GET
    # de lectura daban 200 igual)
    "/analisis/simulacion",
}
_permitidas = []
for _n in _ast.parse(leer(os.path.join("backend", "app.py"))).body:
    if isinstance(_n, _ast.Assign) and getattr(_n.targets[0], "id", "") == "_COWORK_PERMITIDO":
        _permitidas = [re.compile(_e.elts[1].value + "$")
                       for _e in _n.value.args[0].generators[0].iter.elts]
check("token de Cowork: la lista de permitidos se lee de app.py", len(_permitidas) >= 5, len(_permitidas))
_denegadas = sorted({f"{rel}: {r}" for rel, r in _rutas_citadas
                     if r not in _NO_ES_DEL_TOKEN
                     and not any(x.match(re.sub(r"\{[^}/]*\}", "1", r)) for x in _permitidas)})
check("token de Cowork: cada ruta que la rutina manda pedir está en _COWORK_PERMITIDO (sin 403)",
      not _denegadas, _denegadas)
check("token de Cowork: cada excepción sigue citada (si no, sale de la lista)",
      _NO_ES_DEL_TOKEN <= {r for _, r in _rutas_citadas}, sorted(_NO_ES_DEL_TOKEN - {r for _, r in _rutas_citadas}))
# Y la prueba tiene dos caras (13/12/2026, mantenimiento de la tarde): sin
# SAD_API_TOKEN en Railway la API queda abierta (`auth_bearer` deja pasar todo,
# uso local) y /analisis/simulacion da 200 con cualquier token, así que el 200
# culpaba al token del entorno. El índice pide la misma ruta SIN cabecera y
# exige 401 antes: el 200 ahí es la API abierta, no el token.
_idx_corrida = leer(os.path.join(_corrida, "SKILL.md"))
check("corrida-sad: la prueba del token pide 403 con el acotado y 401 sin cabecera (API abierta)",
      "/analisis/simulacion" in _idx_corrida and "**403**" in _idx_corrida
      and "SIN cabecera" in _idx_corrida and "401" in _idx_corrida and "SAD_API_TOKEN" in _idx_corrida)

# ── 5-ter · LA CORRIDA ES AHORRADORA (incidencia 1377, usuario 11/11/2026) ──
# Una corrida vacía cargaba el SKILL.md entero (5 modos + «No se reporta»,
# ~60 KB). El índice queda chico, cada modo en su archivo y la lista aparte:
# si alguien vuelve a pegar un modo en el índice, esto lo frena.
_indice = leer(os.path.join(_corrida, "SKILL.md"))
_modos = ("partes", "rehacer", "veredictos", "reventones", "mantenimiento")
_faltan_modos = [m for m in _modos if not os.path.exists(os.path.join(RAIZ, _corrida, "modos", f"{m}.md"))
                 or f"modos/{m}.md" not in _indice and "modos/<modo>.md" not in _indice]
check("corrida-sad: un archivo por modo en modos/ y el índice los nombra", not _faltan_modos, _faltan_modos)
check("corrida-sad: el índice SKILL.md es chico (≤ 9.000 caracteres) y no trae los modos ni «No se reporta»",
      len(_indice) <= 9000 and "## Modo `" not in _indice and "desde la pasada" not in _indice, len(_indice))
# Y CLAUDE.md se carga en CADA paso de CADA agente: el resumen operativo queda
# ahí y la regla entera, con su historia, en docs/REGLAS.md (1377: 49 KB → 18 KB).
_claude = leer("CLAUDE.md")
check("CLAUDE.md es el resumen (≤ 24.000 caracteres) y remite a docs/REGLAS.md, que existe",
      len(_claude) <= 24000 and "docs/REGLAS.md" in _claude and os.path.exists(os.path.join(RAIZ, "docs", "REGLAS.md")),
      len(_claude))
check("corrida-sad: partes y veredictos terminan en una línea con la lista vacía (como rehacer)",
      all(x in _indice for x in ("veredictos/pendientes", "porHacer", "pendientes` vacío")))

# ── 5-bis · LOS DÍAS DE DESCANSO SE CUENTAN EN UN SOLO LUGAR ──────────────
# Incidencias 769 y 870: el calendario restaba días del calendario y el F2 del
# TDE horas, y el mismo descanso salía 3 en una pantalla y 2 en la otra. Un
# `.days` cerca de «descanso» fuera de backend/jugadores.dias_descanso reabre eso.
descanso_suelto = []
for rel in fuentes():
    lineas = leer(rel).split("\n")
    for i, ln in enumerate(lineas):
        if ".days" in ln and "descanso" in " ".join(lineas[max(0, i - 6):i + 4]).lower():
            descanso_suelto.append(f"{rel}:{i + 1}")
check("descanso: los días entre partidos salen de jugadores.dias_descanso (por horas), no de restar fechas",
      not descanso_suelto, descanso_suelto)
# Y el descanso SIN su liga en la base no es dato (1357, Anaitasuna «38 días»):
# todo módulo que cuenta el descanso de un equipo antes de un partido pasa por
# `jugadores.sin_liga_en_la_base` (directo o vía `_congestion`).
sin_regla = [rel for rel in ("backend/analisis/tde.py", "backend/analisis/dtp_cowork.py", "backend/calendario.py")
             if "sin_liga_en_la_base" not in leer(rel) and "_congestion(" not in leer(rel)]
check("descanso: el TDE, el DTP y el calendario aplican la regla de «sin su liga en la base»",
      not sin_regla, sin_regla)

# 3-bis · un `no`, `off`, `yes` u `on` sin comillas en un enum del contrato es un
# booleano en YAML 1.1 (incidencia 1059: `escenario.aparecio` y `d3` traían
# [si, parcial, no] y un validador rechazaba «no»)
_bools = [f"docs/openapi.yaml:{i}" for i, ln in enumerate(oa.split("\n"), 1)
          for m in re.finditer(r"enum: \[([^\]]*)\]", ln)
          if any(x.strip() in ("no", "yes", "on", "off", "No", "Yes", "On", "Off") for x in m.group(1).split(","))]
check("contrato: ningún enum de docs/openapi.yaml trae un no/yes/on/off sin comillas (YAML lo lee booleano)",
      not _bools, _bools)

# 5-ter · cada copa nacional de la base tiene su formato decidido (FALLAS.md: una
# regla del fútbol leída del marcador; 1106: la KNVB Beker entró a LIGAS el
# 29/10 y sus partidos únicos salían con `avanza` null sin que nadie lo notara)
from backend import eliminatoria as _elim  # noqa: E402
from backend.analisis.escala import COPAS as _COPAS  # noqa: E402
from backend.ingesta.extractor import LIGAS as _LIGAS  # noqa: E402
_sin_formato = sorted(f"{i} {_LIGAS[i]}" for i in set(_LIGAS) & _COPAS
                      if i not in _elim.PARTIDO_UNICO and i not in _elim.FORMATO_SIN_AFIRMAR)
check("copas: cada copa nacional de extractor.LIGAS está en eliminatoria.PARTIDO_UNICO o en "
      "FORMATO_SIN_AFIRMAR con su motivo", not _sin_formato, _sin_formato)
_doble = sorted(set(_elim.PARTIDO_UNICO) & set(_elim.FORMATO_SIN_AFIRMAR))
check("copas: ninguna copa está a la vez en PARTIDO_UNICO y en FORMATO_SIN_AFIRMAR", not _doble, _doble)

# 5-quater · una hora de pitazo que viaja a un agente lleva la de Lima al lado
# (FALLAS.md: contrato; 1230: la agenda daba «18:00» en UTC sin decirlo y el
# orquestador fijó la hora tope cuatro horas después del pitazo de Aldosivi–River)
_horas_sin_lima = []
for _rel in ("backend/analisis/parte.py", "backend/analisis/escaneo.py"):
    _ls = leer(_rel).split("\n")
    for _i, _ln in enumerate(_ls):
        if re.search(r'"hora":\s*[^,]*\[11:16\]', _ln) and not any("hora_lima" in x for x in _ls[_i:_i + 8]):
            _horas_sin_lima.append(f"{_rel}:{_i + 1}")
check("contrato: cada «hora» de pitazo cortada de la fecha UTC viaja con hora_lima al lado",
      not _horas_sin_lima, _horas_sin_lima)

# 5-quinquies · una regla pensada para CLUBES mira antes si el equipo es una
# selección (FALLAS.md clase 16; 1395 y 1396: en la Nations League la tabla F1
# mandaba a los convocados «a otro equipo» por su club y el calendario daba
# «recién ascendidas» a casi todas). Quién es selección sale de UNA lista:
# `escala.torneos_selecciones` / `escala.es_seleccion`.
_club_sin_sel = [r for r, fn in (("backend/analisis/f1_base.py", "es_seleccion"),
                                 ("backend/calendario.py", "torneos_selecciones"))
                 if fn not in leer(r)]
check("selecciones: juegan_en_otro y _es_ascendido saltan a las selecciones con la lista única de escala",
      not _club_sin_sel, _club_sin_sel)
# el banco probable usa la regla única de «se fue» (FALLAS.md clase 4; 1443: el
# banco probable no miraba ni convocatorias ni salidas, y nombraba a un jugador
# fallecido del Tenerife y a otro que la tabla F1 daba en otro equipo)
_banco_src = leer("backend/analisis/banco.py")
check("banco probable: saca a los idos con f1_base.juegan_en_otro/salidos y a los no convocados (CONVOCATORIAS)",
      "juegan_en_otro" in _banco_src and "salidos" in _banco_src and "CONVOCATORIAS" in _banco_src)

# 5-sexies · lo que la app SUMA a una fila al leer vuelve en el eco del GET, y
# el POST lo tiene que aceptar (FALLAS.md clase 5; 1404: `con_filas_del_once`
# agregaba `delOnceOficial` y `agregadaPorLaApp` y el re-depósito los rechazaba
# como «campo desconocido»). Cada clave del dict de la fila agregada está en
# `_CLAVES_JUGADOR` o `_ECO_JUGADOR`.
_src_parte = leer("backend/analisis/parte.py")
_m_filas = re.search(r"def con_filas_del_once.*?extra = \[\{(.*?)\} for c in nuevos\]", _src_parte, re.S)
_claves_filas = set(re.findall(r'"(\w+)":', _m_filas.group(1))) if _m_filas else set()
_m_cj = re.search(r"_CLAVES_JUGADOR = \{(.*?)\}", _src_parte, re.S)
_m_ej = re.search(r"_ECO_JUGADOR = \{(.*?)\}", _src_parte, re.S)
_aceptadas = set(re.findall(r'"(\w+)"', (_m_cj.group(1) if _m_cj else "") + (_m_ej.group(1) if _m_ej else "")))
check("eco: cada clave que con_filas_del_once agrega a una fila del plantel la acepta el POST",
      bool(_claves_filas) and _claves_filas <= _aceptadas, sorted(_claves_filas - _aceptadas))

# 5-sexies-bis · lo que `_totales` calcula para un lado vuelve en el eco del GET y
# el POST lo ignora en silencio (FALLAS.md clase 5; 1592: `pocosBloques` salía en
# `rechazos` como «campo desconocido» al re-depositar el GET en el rehacer).
_m_tot = re.search(r"def _totales\(.*?\n(?=def )", _src_parte, re.S)
_claves_tot = set(re.findall(r'"(\w+)":', _m_tot.group(0))) - {"ponderado", "topePonderado"} if _m_tot else set()
_m_ee = re.search(r"_ECO_EQUIPO = \{(.*?)\}", _src_parte, re.S)
_eco_eq = set(re.findall(r'"(\w+)"', _m_ee.group(1))) if _m_ee else set()
check("eco: cada clave que _totales devuelve para un lado está en _ECO_EQUIPO",
      bool(_claves_tot) and _claves_tot <= _eco_eq, sorted(_claves_tot - _eco_eq))

# 5-septies · el grid se lee como posiciones SOLO si es confiable (FALLAS.md
# clase 11; 1413/1415: el grid revuelto de Nacional–Albion daba DEF al arquero y
# «el central en el arco»). Los lectores de roles por la fila del grid pasan por
# `ficha_tactica.grid_confiable`.
_sin_gc = [r for r in ("backend/analisis/f1_base.py", "backend/analisis/dtp_cowork.py")
           if "grid_confiable" not in leer(r)]
check("grid: la F1 y el rol contra el grid leen la fila solo con ficha_tactica.grid_confiable",
      not _sin_gc, _sin_gc)

# 5-octies · las copas nacionales quedan fuera de TODA métrica (FALLAS.md clase
# 13; usuario, 29/10/2026: las copas inflaban el tramo de 60 %+). Las tres
# poblaciones que se miden —el valor contra el mercado, Aprendizaje y la
# simulación— filtran con `escala.copas_nacionales`; y toda función de
# `backend/analisis/` que arme una población de veredictos (lee `veredicto_json
# IS NOT NULL`) también, salvo la huella de una caché, que solo cuenta filas
# (prevención del mantenimiento, 19/11/2026: una métrica nueva nacía sin el filtro).
_METRICAS = {("backend/analisis/parte.py", "historial_valor"), ("backend/analisis/lecciones.py", "_casos"),
             ("backend/analisis/simulacion.py", "_insumos")}


def _funciones(rel: str) -> dict[str, str]:
    src = leer(rel)
    return {n.name: _ast.get_source_segment(src, n) or "" for n in _ast.walk(_ast.parse(src))
            if isinstance(n, (_ast.FunctionDef, _ast.AsyncFunctionDef))}


# LO QUE LEE VEREDICTOS SIN MEDIRLOS, con su motivo (una entrada nueva acá se
# justifica igual que una métrica: por escrito)
_NO_METRICA = {
    ("backend/analisis/modo_fallo.py", "reetiquetar"):
        "etiqueta el modo de fallo que Jev no selló (402, 24/11/2026); no mide nada y las lecciones de copa "
        "también van al dossier con su etiqueta",
    ("backend/analisis/parte.py", "ultima_corrida_veredictos"):
        "solo la hora del último veredicto cerrado, para que el latido sepa qué ya pudo cerrar una corrida "
        "(30/12/2026); no arma población ni mide nada",
}
_sin_copas = [f"{r}:{fn}" for r, fn in sorted(_METRICAS) if "copas_nacionales" not in _funciones(r).get(fn, "")]
for _r in sorted(glob.glob(os.path.join(RAIZ, "backend", "analisis", "*.py"))):
    _rel = os.path.relpath(_r, RAIZ)
    for _fn, _cuerpo in _funciones(_rel).items():
        if ("veredicto_json IS NOT NULL" in _cuerpo and "huella" not in _fn
                and "copas_nacionales" not in _cuerpo and (_rel, _fn) not in _NO_METRICA):
            _sin_copas.append(f"{_rel}:{_fn}")
check("métricas: cada población de veredictos saca las copas nacionales con escala.copas_nacionales",
      not _sin_copas, _sin_copas)

# ── 5-ter · LA HISTORIA DE UN EQUIPO SIN EL HOMÓNIMO ──────────────────────
# Incidencias 1371 y 1473: el id 1137 de Atlético Nacional trae partidos de la
# Copa Perú de otro club; el calendario, el TDE y el DTP los sacaban con
# partido_ajeno.sql_fuera, pero el banco probable lo tomaba como «último
# partido». Cada lector de los partidos recientes de un equipo usa la regla.
_LECTORES_HISTORIA = (("backend/analisis/banco.py", "_previos"), ("backend/analisis/banco.py", "ultima_sin_hoja"),
                      ("backend/analisis/f1_base.py", "onces_recientes"),
                      ("backend/analisis/f1_base.py", "_partidos_temporada"),
                      ("backend/analisis/arquero.py", "perfil"))
_sin_ajeno = [f"{r}:{fn}" for r, fn in _LECTORES_HISTORIA if "sql_fuera" not in _funciones(r).get(fn, "")]
_sin_ajeno += [r for r in ("backend/analisis/tde.py", "backend/analisis/dtp_cowork.py", "backend/calendario.py",
                           "backend/cronologia.py") if "sql_fuera" not in leer(r)]
check("homónimo: el banco, la F1, el arquero, el TDE, el DTP, el calendario y la cronología usan partido_ajeno.sql_fuera",
      not _sin_ajeno, _sin_ajeno)

# 5-nonies · el lado del parte no se cruza con la ficha si la API dio vuelta el
# fixture (FALLAS.md clase 11; 1522, Racing–Liverpool de Montevideo: xi/auto le
# pegó al lado a el once del local de hoy). `cerrar_onces_pendientes` pregunta
# `lados_invertidos` ANTES de pedir el once de la ficha por `home_team_id`.
_cop = _funciones("backend/analisis/parte.py").get("cerrar_onces_pendientes", "")
check("lado invertido: xi/auto mira parte.lados_invertidos antes de cruzar el once de la ficha",
      "lados_invertidos" in _cop and _cop.index("lados_invertidos") < _cop.index("xi_de_ficha"),
      "lados_invertidos" in _cop)

# ── 5-quater · «EN JUEGO» TIENE FECHA ─────────────────────────────────────
# 22/11/2026: dos partidos de agosto y septiembre en SUSP eran candidatos
# perpetuos del ciclo en vivo (cada minuto, feed + /fixtures?ids=) y el 21/11
# el plan se agotó a las 13:50 de Lima. Cada consulta del ciclo que pregunta
# por los estados EN_JUEGO lleva el piso de fecha (en_vivo.piso_en_juego).
_vivo = leer(os.path.join("backend", "ingesta", "en_vivo.py"))
_con_en_juego = len(re.findall(r"\*EN_JUEGO\b", _vivo))
_con_piso = len(re.findall(r"\*EN_JUEGO, piso_en_juego\(\)", _vivo))
check("costo: cada consulta del ciclo en vivo por estados EN_JUEGO lleva el piso de fecha (piso_en_juego)",
      _con_en_juego >= 4 and _con_en_juego == _con_piso, (_con_en_juego, _con_piso))

# 1534 (30/11/2026): docs/COWORK.md daba «echada» como mecanismo de `cortes` y el
# POST del veredicto lo rechazó. La lista de la doc es la de reventones.MECANISMOS.
from backend.analisis.reventones import MECANISMOS as _MEC
_cow = leer(os.path.join("docs", "COWORK.md"))
_bloque = re.search(r"la lista cerrada\s+`reventones\.MECANISMOS`.*?\):\s*(.*?)\. Si de verdad", _cow, re.S)
_nombrados = [x.strip() for x in (_bloque.group(1) if _bloque else "").replace("\n", " ").split(",") if x.strip()]
check("contrato: los mecanismos de `cortes` que nombra docs/COWORK.md son los de reventones.MECANISMOS",
      bool(_bloque) and set(_nombrados) == set(_MEC), (sorted(set(_nombrados) ^ set(_MEC)), bool(_bloque)))

# 5-decies · UNA REGLA NUEVA NO SE COBRA HACIA ATRÁS (FALLAS.md clase 6;
# prevención del mantenimiento, 30/11/2026): `parte.REGLAS_CALCULADAS_DESDE`
# anotaba TDE-RELEVANCIA-SIN-DECLARAR desde el 01/11, pero `dto` pasaba la marca
# `posteriorAlParte` solo a la espina y al empate técnico, así que un parte
# anterior la mostraba cobrable. Cada regla con fecha es una alerta calculada y
# `dto` marca la lista ENTERA de alertas.
import ast as _ast2
_par = leer(os.path.join("backend", "analisis", "parte.py"))
_desde = _ast2.literal_eval(re.search(r"^REGLAS_CALCULADAS_DESDE = (\{.*?\})", _par, re.S | re.M).group(1))
_calc = _ast2.literal_eval(re.search(r"^_ALERTAS_CALCULADAS = (\{.*?\})", _par, re.S | re.M).group(1))
_dto = _funciones(os.path.join("backend", "analisis", "parte.py")).get("dto", "")
check("regla posterior: cada código de REGLAS_CALCULADAS_DESDE es una alerta calculada y `dto` marca la lista entera",
      set(_desde) <= _calc and bool(re.search(r"alertas = marcar_posteriores\(alertas, ", _dto)),
      (sorted(set(_desde) - _calc), bool(re.search(r"alertas = marcar_posteriores\(alertas, ", _dto))))

# 5-undecies · LA BASE DEL NIVEL DE UN EQUIPO SE DECIDE EN escala.base_de
# (FALLAS.md clase 15; 1545, 01/12/2026: el Huesca, que bajó a una liga fuera de
# la base, salía «Segunda» por la liga más frecuente del año). Las reglas que la
# corrigen —la temporada en curso (824) y la liga que se juega sin el equipo
# (1545)— viven ahí: una consulta que vuelva a contar las ligas de UN equipo
# (`GROUP BY league_id` con su id en el WHERE) en otro módulo las saltea.
_GROUP_LIGA = re.compile(r"GROUP BY\s+(?:\w+\.)?league_id")
_POR_EQUIPO = re.compile(r"(?:home|away)_team_id\s*=\s*\?")
_base_fuera = []
for rel in fuentes():
    if rel == os.path.join("backend", "analisis", "escala.py") or \
            os.path.basename(rel).startswith(("backtest_", "fase0")):
        continue
    txt = leer(rel)
    for m in _GROUP_LIGA.finditer(txt):
        sql = txt[max(0, m.start() - 600):m.start()].split('"""')[-1].split("'''")[-1]
        if _POR_EQUIPO.search(sql):
            _base_fuera.append(f"{rel}:{txt.count(chr(10), 0, m.start()) + 1}")
check("escala: la liga base de un equipo (sus ligas contadas con GROUP BY league_id) solo se calcula en "
      "escala.base_de", not _base_fuera, _base_fuera)

# 5-duodecies · QUIÉN PASÓ UNA LLAVE SE DECIDE EN backend/eliminatoria.py
# (FALLAS.md clase 7; 774, Palmeiras pasó por penales y el parte lo dio por
# eliminado; 846, partido único resuelto en los 90'). La prórroga copiada por la
# API (1384), el global empatado con dueño (1535) y la fase final a partido único
# (1485) viven ahí, con `avanza` null antes que adivinado. Un módulo que vuelva a
# leer la prórroga o los penales de la base (`extratime_*`, `penalty_*`) para
# decidir un pase se saltea esas reglas. Fuera de eliminatoria solo los escriben
# la ingesta y la demo.
_LLAVE = re.compile(r"\b(?:extratime|penalty)_(?:home|away)\b")
_LLAVE_PERMITIDOS = {os.path.join("backend", "eliminatoria.py"), os.path.join("backend", "seed_demo.py")}
_llave_fuera = sorted({rel for rel in fuentes()
                       if rel not in _LLAVE_PERMITIDOS
                       and not rel.startswith(os.path.join("backend", "ingesta") + os.sep)
                       and not os.path.basename(rel).startswith(("backtest_", "fase0"))
                       and _LLAVE.search(leer(rel))})
check("llaves: la prórroga y los penales de la base (extratime_*, penalty_*) solo los lee backend/eliminatoria.py",
      not _llave_fuera, _llave_fuera)

# 5-terdecies · EL DT DE LA BASE SE ESCRIBE EN UN SOLO LUGAR (FALLAS.md clase 2;
# deudas 2 y 6: 17 de 22 DT salientes el 16/09; 1019, «Bolívia» guardado como DT;
# 1128, el interinato viejo de /coachs contra el corte visto en el banco).
# `jugadores.guardar_entrenador` es el único que escribe `entrenadores`: filtra lo
# que no es un DT (`nombres_que_no_son_dt`), elige con `elegir_entrenador` (la
# alineación manda) y deja UN DT por equipo (borra antes de insertar). Los que lo
# leen (`jugadores`, `calendario`, `ficha_tactica`) cuentan con esa fila única.
# Otro escritor se saltaría las tres reglas y dejaría dos DT para un equipo.
_ESCRIBE_DT = re.compile(r"(?:INSERT(?:\s+OR\s+\w+)?\s+INTO|UPDATE|DELETE\s+FROM)\s+entrenadores\b", re.I)
_GUARDA_DT = os.path.join("backend", "ingesta", "jugadores.py")
_dt_fuera = sorted(f"{rel}:{leer(rel).count(chr(10), 0, m.start()) + 1}"
                   for rel in fuentes() if rel not in (_GUARDA_DT, os.path.join("backend", "seed_demo.py"))
                   for m in _ESCRIBE_DT.finditer(leer(rel)))
_fn_dt = _funciones(_GUARDA_DT)
_dt_dentro = sorted(n for n, src in _fn_dt.items() if _ESCRIBE_DT.search(src) and n != "guardar_entrenador")
_g = _fn_dt.get("guardar_entrenador", "")
_g_reglas = [r for r in ("nombres_que_no_son_dt(", "elegir_entrenador(", "DELETE FROM entrenadores") if r not in _g]
check("DT de la base: `entrenadores` solo lo escribe jugadores.guardar_entrenador, con el filtro, la elección "
      "y un DT por equipo", not _dt_fuera and not _dt_dentro and bool(_g) and not _g_reglas,
      (_dt_fuera, _dt_dentro, _g_reglas))

# 5-quaterdecies · «NO ESTÁ EN LA HOJA» SE AFIRMA CON identidad.puede_ser (FALLAS.md
# clase 1; 1549, 02/12/2026, Rayo Majadahonda–Mallorca: «Manin» del plantel y
# «Manin Gonzaga» en la banca; `mismo_jugador` no afirma con un nombre de una
# palabra, y negarlo con él daba por ausente al que estaba). Un `not any(...)`
# sobre la hoja con misma_persona o mismo_jugador vuelve a abrir eso.
_NIEGA_HOJA = re.compile(r"not any\(\s*_?identidad\.(?:misma_persona|mismo_jugador)\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)"
                         r"\s*for\s+\w+\s+in\s+en_hoja\b")
_niega_hoja = sorted(f"{rel}:{leer(rel).count(chr(10), 0, m.start()) + 1}"
                     for rel in fuentes() for m in _NIEGA_HOJA.finditer(leer(rel)))
check("identidad: «nadie de la hoja es él» se dice con identidad.puede_ser, no negando misma_persona/mismo_jugador",
      not _niega_hoja, _niega_hoja)

# 5-quindecies · LA LISTA DEL BANCO SE LEE EN UN SOLO LUGAR (FALLAS.md clase 3;
# 1547, 1548, 1556, 1557, 1558, 02-03/12/2026: nueve FUERA-EN-LA-HOJA falsas en
# dos días, todas por cómo se corta «banco: …» o «banco (…)»). Las reglas —el
# renglón, el «)» que la abrió, «sin … ni …», «arranca», el banco de otro partido
# con el verbo en pasado— viven en dtp_cowork (nombrados_de_banco y sus
# _BANCO_*). Un regex nuevo que capture la lista después de «banco:» o dentro de
# «banco (…)» en otro módulo se saltaría todas.
_LISTA_BANCO = re.compile(r"re\.compile\(r?[\"'][^\n]*banc[oa][^\n]*(?::\\s|\\\(\()")
_lista_fuera = sorted(f"{rel}:{leer(rel).count(chr(10), 0, m.start()) + 1}"
                      for rel in fuentes() if rel != os.path.join("backend", "analisis", "dtp_cowork.py")
                      for m in _LISTA_BANCO.finditer(leer(rel)))
_dtp_listas = len(_LISTA_BANCO.findall(leer(os.path.join("backend", "analisis", "dtp_cowork.py"))))
check("banco: la lista de «banco: …» y «banco (…)» solo se captura en dtp_cowork (nombrados_de_banco)",
      not _lista_fuera and _dtp_listas >= 2, (_lista_fuera, _dtp_listas))

# 5-sexdecies · LA ROJA QUE CAMBIA EL NÚMERO EN CANCHA SE LEE EN UN SOLO LUGAR
# (FALLAS.md clase 7; prevención del mantenimiento, 03/12/2026). Quién quedó con
# diez sale de `veredicto._rojas`, que junta las reglas de cinco incidencias: la
# roja al DT no cuenta (155), la roja sin id se busca en la hoja (730), la del
# suplente que no entró no cuenta (655), la del id distinto al de la hoja se
# busca por nombre (940) y la del ya sustituido tampoco (1561, `_dentro`). Otro
# módulo que lea las tarjetas de la ficha para contar jugadores se saltaría las
# cinco. Fuera de veredicto solo las leen las SANCIONES, donde la roja del banco
# también suspende:
_TARJETAS_SQL = re.compile(r"tipo\s*=\s*'Card'|lower\(\s*(?:\w+\.)?tipo\s*\)\s*=\s*'card'"
                           r"|tipo\s+IN\s*\([^)]*'Card'", re.I)
_LEEN_TARJETAS = {
    os.path.join("backend", "analisis", "veredicto.py"): "_rojas: el número en cancha (tramos del TDE)",
    os.path.join("backend", "sanciones.py"): "_tarjetas_de: el ciclo de amarillas y la roja que suspende",
    os.path.join("backend", "jugadores.py"): "sanciones_de_ficha: la roja del último partido suspende",
}
_tarjetas_fuera = sorted(f"{rel}:{leer(rel).count(chr(10), 0, m.start()) + 1}"
                         for rel in fuentes() if rel not in _LEEN_TARJETAS and not rel.startswith(
                             (os.path.join("backend", "ingesta") + os.sep,))
                         and os.path.basename(rel) not in ("demo.py", "seed_demo.py")
                         for m in _TARJETAS_SQL.finditer(leer(rel)))
check("tarjetas: las de la ficha se leen solo en veredicto._rojas (número en cancha) y en las sanciones",
      not _tarjetas_fuera, _tarjetas_fuera)
check("tarjetas: cada lector permitido existe y sigue leyéndolas (si se fue, sale de la lista)",
      all(_TARJETAS_SQL.search(leer(rel)) for rel in _LEEN_TARJETAS),
      [rel for rel in _LEEN_TARJETAS if not _TARJETAS_SQL.search(leer(rel))])
check("tarjetas: _rojas pasa por _en_cancha (655, 940, 1561)",
      re.search(r"def _rojas\(.*?_en_cancha\(", leer(os.path.join("backend", "analisis", "veredicto.py")), re.S)
      is not None)

# 5-septendecies · «¿HAY CIEGO?» SE PREGUNTA POR ESTA FECHA (FALLAS.md clase 8;
# 1563, 03/12/2026, Rubio Ñu–Cerro Porteño: el ciego sellado el 29/11 para la
# fecha vieja abría la casa y bloqueaba la lectura nueva del 03/12). Fuera de
# ciego.py, decidir con `ciego.de(...) is None` se saltea al aplazado: se usa
# `ciego.vigente`. `de` queda para MOSTRAR el sello (el dto del parte).
_CIEGO_DE_DECIDE = re.compile(r"ciego\.de\([^()]*(?:\([^()]*\)[^()]*)*\)\s*is\s+(?:not\s+)?None")
_ciego_de = sorted(f"{rel}:{leer(rel).count(chr(10), 0, m.start()) + 1}"
                   for rel in fuentes() if rel != os.path.join("backend", "analisis", "ciego.py")
                   for m in _CIEGO_DE_DECIDE.finditer(leer(rel)))
check("ciego: «¿hay ciego para este partido?» se pregunta con ciego.vigente, no con ciego.de(...) is None",
      not _ciego_de, _ciego_de)
check("ciego: tapado pregunta por el ciego vigente (1563)",
      re.search(r"def tapado\(.*?vigente\(", leer(os.path.join("backend", "analisis", "ciego.py")), re.S) is not None)

# 5-octodecies · LA DIFERENCIA DE NIVEL VIAJA CON LA MARCA DE SU VENTANA
# (FALLAS.md clase 15: «un cálculo nuevo que use la diferencia de nivel trae la
# marca de la ventana o no sale»; prevención del mantenimiento, 04/12/2026: el
# reventonCalculado del parte copiaba `rival.favorito` sin `nivelConAmistosos`,
# que /burbujas sí traía desde la 1104). Dos reglas, leídas del árbol:
# (a) toda función que llama a `burbuja.analizar` y expone su rival llama
#     también a `ventana_nivel.marcar_rival`; la que lo usa solo para MEDIR
#     va abajo con su motivo;
# (b) la fiabilidad de μ sin la ventana (`fiabilidad_mu_partido`, y la de la
#     liga sola, `fiabilidad_mu`) se pide solo dentro de la cadena de app.py que
#     termina en `fiabilidad_mu_fixture` (860: la ventana con 6 amistosos baja
#     «alta» a «media»).
_ANALIZAR_SIN_MARCA = {
    # el veredicto mide el reventón con el tramo y el riesgo del día: no
    # muestra `favorito` ni lo cobra, y marcar no mueve puntos
    ("backend/analisis/veredicto.py", "_reventon_lado"),
}


def _funciones_que_llaman(rel: str, nombre: str) -> dict[str, set[str]]:
    """{función que contiene una llamada a `nombre`: nombres de todo lo que
    llama esa función}."""
    out: dict[str, set[str]] = {}
    arbol = _ast.parse(leer(rel))
    for fn in _ast.walk(arbol):
        if not isinstance(fn, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
            continue
        llamados = set()
        for n in _ast.walk(fn):
            if isinstance(n, _ast.Call):
                f = n.func
                llamados.add(f.attr if isinstance(f, _ast.Attribute) else getattr(f, "id", ""))
        if nombre in llamados:
            out[fn.name] = llamados
    return out


_analizar_sin_marca, _analizar_vistos = [], set()
for _rel in fuentes():
    _txt = leer(_rel)
    if "burbuja.analizar(" not in _txt or os.path.basename(_rel).startswith("backtest_"):
        continue
    for _fn, _llama in _funciones_que_llaman(_rel, "analizar").items():
        _clave = (_rel.replace(os.sep, "/"), _fn)
        _analizar_vistos.add(_clave)
        if "marcar_rival" not in _llama and _clave not in _ANALIZAR_SIN_MARCA:
            _analizar_sin_marca.append(f"{_rel}:{_fn}")
check("clase 15: quien expone el rival de burbuja.analizar lo marca con ventana_nivel.marcar_rival",
      not _analizar_sin_marca, _analizar_sin_marca)
check("clase 15: cada excepción de la lista sigue llamando a burbuja.analizar (si se fue, sale de la lista)",
      _ANALIZAR_SIN_MARCA <= _analizar_vistos, sorted(_ANALIZAR_SIN_MARCA - _analizar_vistos))
_FIA_PERMITIDAS = {"fiabilidad_mu_partido": {("backend/app.py", "fiabilidad_mu_fixture")},
                   "fiabilidad_mu": {("backend/app.py", "fiabilidad_mu_partido")}}
_fia_fuera = []
for _rel in fuentes():
    for _nom, _perm in _FIA_PERMITIDAS.items():
        if _nom + "(" not in leer(_rel):
            continue
        for _fn in _funciones_que_llaman(_rel, _nom):
            if (_rel.replace(os.sep, "/"), _fn) not in _perm:
                _fia_fuera.append(f"{_rel}:{_fn} → {_nom}")
check("clase 15: la fiabilidad de μ se pide con la ventana (app.fiabilidad_mu_fixture), no la de la liga sola",
      not _fia_fuera, _fia_fuera)

# 5-novodecies · LAS LISTAS CERRADAS DE IDENTIDAD VIVEN EN identidad.py
# (FALLAS.md clase 1; prevención del mantenimiento, 05/12/2026, tras la 1567,
# Real Jaén–Valencia: «Manolo Herrero» del parte y «Manuel Herrero Galaso» de la
# hoja; DT-VS-BANCO sonó falsa hasta que «manolo» entró a HIPOCORISTICOS). El
# diminutivo y el apodo del DT son listas cerradas con su caso: el arreglo de un
# caso nuevo es UNA línea ahí y vale para todo cruce (parte, ingesta, tde,
# calendario). Una copia en otro módulo (un dict o una lista con dos o más de
# sus claves) se desincroniza con la primera línea nueva y el error vuelve por
# el módulo que no se tocó: la clase entera de la identidad (30/10/2026).
_ID_ARBOL = _ast.parse(leer(os.path.join("backend", "identidad.py")))
_ID_CLAVES: set[str] = set()
for _n in _ID_ARBOL.body:
    if (isinstance(_n, _ast.Assign) and any(isinstance(t, _ast.Name) and t.id in ("HIPOCORISTICOS", "APODOS_DT")
                                             for t in _n.targets) and isinstance(_n.value, _ast.Dict)):
        _ID_CLAVES |= {k.value for k in _n.value.keys if isinstance(k, _ast.Constant) and isinstance(k.value, str)}


def _copias_de_identidad(rel: str) -> list[str]:
    out = []
    try:
        arbol = _ast.parse(leer(rel))
    except SyntaxError:
        return out
    for nodo in _ast.walk(arbol):
        if isinstance(nodo, _ast.Dict):
            elems = nodo.keys
        elif isinstance(nodo, (_ast.Set, _ast.List, _ast.Tuple)):
            elems = nodo.elts
        else:
            continue
        lits = {e.value.lower() for e in elems if isinstance(e, _ast.Constant) and isinstance(e.value, str)}
        if len(lits & _ID_CLAVES) >= 2:
            out.append(f"{rel}:{nodo.lineno} {sorted(lits & _ID_CLAVES)[:4]}")
    return out


_id_copias = [c for rel in fuentes() if rel != os.path.join("backend", "identidad.py")
              for c in _copias_de_identidad(rel)]
check("identidad: los diminutivos y los apodos del DT se definen solo en identidad.py (HIPOCORISTICOS, APODOS_DT)",
      len(_ID_CLAVES) >= 40 and not _id_copias, (len(_ID_CLAVES), _id_copias))
# la guardia muerde: una copia plantada se ve
check("identidad: la guardia de las listas cerradas detecta una copia plantada",
      bool([n for n in _ast.walk(_ast.parse('X = {"pepe": "jose", "manolo": "manuel"}'))
            if isinstance(n, _ast.Dict) and len({k.value for k in n.keys} & _ID_CLAVES) >= 2]))


# ── CHOQUE · el umbral de «dos partidos a pocas horas» vive en UNA constante ──
# 14/12/2026, incidencia 1574 (SC Braga, 29 h entre Taça y Conference): el
# umbral pasó de 24 a 36 h y los motivos escritos a mano decían «24 h». El
# texto del conflicto sale de jugadores.HORAS_CHOQUE; un «menos de NN h»
# literal en el código del conflicto vuelve a separar el número del texto.
_choque_literal = [rel for rel in ("backend/calendario.py", "backend/app.py", "backend/analisis/parte.py",
                                   "backend/analisis/escaneo.py")
                   if re.search(r"(otro partido|dos veces|figura en)[^\n]{0,60}menos de \d+ h", leer(rel))]
check("choque: el motivo de `conflicto` sale de jugadores.HORAS_CHOQUE, no de un «menos de NN h» escrito a mano (1574)",
      not _choque_literal, _choque_literal)
check("choque: jugadores.choque compara contra HORAS_CHOQUE (una sola regla, 843/892/1288/1574)",
      "HORAS_CHOQUE * 3600" in leer("backend/jugadores.py"))

# ── SELLO · lo que cambia el parte antes del pitazo re-sella las fichas ──────
# 28/12/2026, incidencia 1626 (Anderlecht–St. Truiden): el sello de
# `fichasDisparadas` se hacía solo en el POST; el once entró después por
# `resolver_xi`, la F3 salió con él y sus fichas no llegaron al sello. Toda
# función de parte.py que reescribe `parte_json` o `xi_json` fuera del POST
# llama a `_resellar` (que no toca nada después del pitazo).
_sello_sin = []
for _fn in _ast.walk(_ast.parse(leer("backend/analisis/parte.py"))):
    if not isinstance(_fn, _ast.FunctionDef):
        continue
    _txt_fn = _ast.unparse(_fn)
    if re.search(r"UPDATE parte_cowork SET (parte_json|xi_json)=", _txt_fn) and "_resellar(" not in _txt_fn:
        _sello_sin.append(_fn.name)
check("sello: lo que reescribe parte_json/xi_json fuera del POST re-sella las fichas disparadas (1626)",
      not _sello_sin, _sello_sin)
check("sello: la guardia ve las dos escrituras de hoy (resolver_xi y corregir_dt)",
      len(re.findall(r"UPDATE parte_cowork SET (?:parte_json|xi_json)=", leer("backend/analisis/parte.py"))) >= 2)

# ── COSTO · el inventario de lecciones no frena un pedido ───────────────────
# 02/01/2027, incidencia 1632 (rehacer de las 09:43 de Lima): tras un deploy el
# inventario entero (`lecciones._nucleo`) tardó 5 minutos o más; GET fichas y
# el depósito con razón lo esperaban a través de `historial`, los POST de cinco
# rehacer en paralelo se colgaron y Railway dio 502. Desde 7db0231 el historial
# lo calcula un hilo (`historial._de_fondo`) y el pedido contesta con lo último
# calculado. Fuera de lecciones.py, solo `historial._calcular` pide el
# inventario; y `_calcular` corre en el hilo, o en línea solo con la caché
# apagada (TTL_S <= 0, los tests).
_inv_fuera = []
for _rel in fuentes():
    _rel_n = _rel.replace(os.sep, "/")
    if _rel_n == "backend/analisis/lecciones.py" or os.path.basename(_rel).startswith("test_") \
            or "lecciones._nucleo(" not in leer(_rel):
        continue
    for _fn in _ast.walk(_ast.parse(leer(_rel))):
        if not isinstance(_fn, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
            continue
        _pide = any(isinstance(n, _ast.Call) and isinstance(n.func, _ast.Attribute) and n.func.attr == "_nucleo"
                    and isinstance(n.func.value, _ast.Name) and n.func.value.id == "lecciones"
                    for n in _ast.walk(_fn))
        if _pide and (_rel_n, _fn.name) != ("backend/analisis/historial.py", "_calcular"):
            _inv_fuera.append(f"{_rel_n}:{_fn.name}")
check("costo: el inventario de lecciones (lecciones._nucleo) solo lo pide historial._calcular (1632)",
      not _inv_fuera, _inv_fuera)
_hist = _funciones("backend/analisis/historial.py")
_calc_en = sorted(fn for fn, cuerpo in _hist.items() if fn != "_calcular" and "_calcular(" in cuerpo)
_nuc = _hist.get("_nucleo", "")
check("costo: historial._calcular corre en el hilo (_de_fondo) y, en _nucleo, solo con la caché apagada (1632)",
      _calc_en == ["_de_fondo", "_nucleo"] and "Thread(" in _nuc
      and re.search(r"if TTL_S <= 0:\s*\n\s*return _calcular\(\)", _nuc) is not None
      and _nuc.count("_calcular(") == 1, (_calc_en, _nuc[:200]))

# ── 6 · CADA CLASE DE FALLA TIENE SU GUARDIA ESCRITA ────────────────────────
fallas = leer(os.path.join("docs", "FALLAS.md"))
clases = re.findall(r"^### ", fallas, re.M)
sin_guardia = [b.split("\n")[0] for b in re.split(r"^### ", fallas, flags=re.M)[1:] if "**Guardia" not in b]
check("docs/FALLAS.md: cada clase de falla dice cuál es su guardia", len(clases) >= 10 and not sin_guardia,
      (len(clases), sin_guardia))

print("\nTODO OK" if not fallos else f"\n{fallos} FALLA(S)")
sys.exit(1 if fallos else 0)
