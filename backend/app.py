"""SAD API — backend FastAPI de solo lectura sobre el pipeline SQLite.

Implementa el contrato docs/openapi.yaml del repo App-Profesional-de-Apuestas
(el frontend web lo consume con VITE_DATA_SOURCE=http). v0: sin escrituras;
auth bearer opcional (SAD_API_TOKEN), rate limit por IP (SAD_RATE_LIMIT),
CORS solo local salvo SAD_CORS_ORIGINS, docs desactivables (SAD_DOCS).

Ejecutar junto a las DBs reales:
    uvicorn backend.app:app --port 8000
"""
import json
import os
import pickle
import re
import secrets
import sqlite3
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from datetime import date as date_t, datetime, timedelta, timezone
from functools import lru_cache
from typing import Literal

from fastapi import Body, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict

from backend import db
from backend.jugadores import _llave_antes, choque, dias_descanso
from backend.nombres import canonizar, normalizar

# /docs, /redoc y /openapi.json: encendidos en local, apagados por defecto en
# cuanto hay token (despliegue). SAD_DOCS=1/0 fuerza el comportamiento.
_DOCS_ON = os.environ.get("SAD_DOCS", "0" if os.environ.get("SAD_API_TOKEN") else "1").strip().lower() in {"1", "true", "si", "sí", "yes"}

app = FastAPI(
    title="SAD API",
    version="0.1.0",
    docs_url="/docs" if _DOCS_ON else None,
    redoc_url="/redoc" if _DOCS_ON else None,
    openapi_url="/openapi.json" if _DOCS_ON else None,
)

API = "/api/v1"

# Auth bearer: sin SAD_API_TOKEN la API queda abierta (uso local); con token,
# todo salvo /health y docs exige `Authorization: Bearer <token>`.
# Se leen los globals en cada request para poder monkeypatchearlos en tests.
#
# DOS TOKENS, y la diferencia importa:
#
#   SAD_API_TOKEN     la llave maestra. Abre TODO, incluidos los endpoints que
#                     gastan dinero (/analisis/efe|timeline|dtp queman créditos
#                     de la API de Claude; /fixtures/{id}/vip y
#                     /ligas/{id}/refrescar pueden tirar de SAD_EMERGENCIA_KEY,
#                     que factura excedente de API-Football) y el DELETE.
#   SAD_TOKEN_COWORK  acotado: solo la superficie del parte y las lecturas que
#                     el pipeline necesita. Es el que se le da a Cowork.
#
# Por qué acotado y no el mismo: Cowork es un agente que lee páginas de prensa
# y pantallazos, o sea contenido que no controlamos. Mínimo privilegio no es
# paranoia ahí — es que un texto en una página de resultados no debería tener
# ni la posibilidad teórica de acabar en una llamada que cuesta dinero. Y de
# paso el token se rota solo, sin tocar el acceso del frontend.
#   SAD_TOKEN_WEB     el de la WEB (deuda 1): viaja en el bundle del navegador,
#                     así que cualquiera que abra la página lo tiene. Por eso
#                     solo LEE: todo GET menos el backtest (calibración pesada),
#                     y el GET de la plantilla NO lanza ingesta con él. Lo que
#                     escribe o gasta lo hace la web en «modo administrador»,
#                     con la llave maestra pegada en TU navegador, nunca en el
#                     código.
API_TOKEN = os.environ.get("SAD_API_TOKEN", "")
TOKEN_COWORK = os.environ.get("SAD_TOKEN_COWORK", "")
TOKEN_WEB = os.environ.get("SAD_TOKEN_WEB", "")
_AUTH_EXEMPT = {f"{API}/health", "/docs", "/redoc", "/openapi.json"}

# Lista de PERMITIDOS, no de prohibidos: un endpoint nuevo nace denegado para
# Cowork y hay que abrirlo a mano. Al revés, cada endpoint que añadiéramos
# sería un agujero hasta que alguien se acordara de cerrarlo.
_COWORK_PERMITIDO = tuple(
    (metodo, re.compile(re.escape(API) + patron + "$"))
    for metodo, patron in (
        # la superficie del parte (OJO: sin DELETE — borrar es cosa tuya)
        ("GET", r"/analisis/cowork(?:/.*)?"),
        ("POST", r"/analisis/cowork"),
        ("POST", r"/analisis/cowork/\d+/xi"),
        # APERTURA DELIBERADA. `xi/auto` cierra bloques F desde alineaciones que
        # la ingesta YA trajo: no gasta tokens, no llama a ningún modelo, no
        # toca cuota de API-Football y es idempotente. Es justo lo que el batch
        # tiene que poder disparar solo cuando salen los onces.
        ("POST", r"/analisis/cowork/xi/auto"),
        ("POST", r"/analisis/cowork/\d+/veredicto"),
        # corregir SOLO el DT de un parte: sin esto, el único camino era
        # re-depositar el parte entero y un cuerpo recortado lo vaciaba
        ("POST", r"/analisis/cowork/\d+/dt"),
        # EL 1X2 CIEGO (22/11/2026): la lectura propia, sellada ANTES de ver la
        # cuota. Escribe SOLO su tabla, una vez por partido: 0 tokens, 0 cuota
        ("POST", r"/analisis/cowork/\d+/ciego"),
        # LA CONCLUSIÓN RECONSTRUIDA A CIEGAS (20/12/2026, pedido del usuario): la de los
        # partes del skill nuevo que no la traen. Escribe SOLO su tabla, una vez por
        # partido: 0 tokens, 0 cuota (backend/analisis/reconstruida.py)
        ("POST", r"/analisis/cowork/\d+/conclusion-reconstruida"),
        # LA HISTORIA DEL ESPECIALISTA (02/12/2026): la entrada escrita de un equipo con
        # especialista sobre un partido ya jugado. Escribe SOLO su tabla: 0 cuota
        ("POST", r"/analisis/cowork/\d+/historia"),
        # LO QUE LO HACE ESPECIALISTA (05/12/2026, pedido del usuario): la ficha del
        # equipo y su párrafo antes del partido para el Ensayo. Escriben SOLO sus
        # tablas: 0 tokens, 0 cuota, nada del parte
        ("POST", r"/analisis/cowork/especialistas/\d+/ficha"),
        ("POST", r"/analisis/cowork/\d+/especialista"),
        # EL HINCHA ÚNICO (02/01/2027, pedido del usuario), en prueba: su respuesta antes
        # del pitazo y si se vio. Escribe SOLO su tabla: 0 tokens, 0 cuota, nada del parte
        ("POST", r"/analisis/cowork/\d+/hincha(?:/juicio)?"),
        # el estudio de un reventón hacia atrás: escribe SOLO su tabla, 0 cuota
        ("POST", r"/analisis/cowork/reventones/\d+/\d+/estudio"),
        # APERTURA DELIBERADA (18/10/2026): las corridas depositan lo que vieron
        # roto y la rutina de mantenimiento marca qué hizo con cada cosa. Solo
        # escribe la tabla `incidencia`: 0 tokens, 0 cuota, nada del parte.
        ("POST", r"/analisis/cowork/incidencias"),
        ("POST", r"/analisis/cowork/incidencias/\d+/estado"),
        # lo que el pipeline necesita LEER para escribir el parte
        ("GET", r"/(?:health|fixtures|equipos|ligas|cuotas|constantes|constantes-cuota"
                r"|niveles|predicciones|analisis-prepartido)(?:/.*)?"),
    )
)


# las cuotas de UN partido (y sus subrutas): con el token de Cowork, tapadas
# hasta que el 1X2 ciego de ese partido esté sellado
_CUOTAS_FIXTURE = re.compile(re.escape(API) + r"/cuotas/(\d+)(?:/.*)?$")


# lo que el token de la web NO puede leer: la calibración pesada
# y el ping de Jev, que sale a la red y gasta (24/11/2026: la doc decía «maestro»
# y el token de la web, que lee todo GET, también podía)
_WEB_DENEGADO = (re.compile(re.escape(API) + r"/analisis/burbujas/backtest$"),
                 re.compile(re.escape(API) + r"/analisis/jev/ping$"))


def _web_puede(metodo: str, ruta: str) -> bool:
    return metodo in ("GET", "HEAD") and not any(rx.match(ruta) for rx in _WEB_DENEGADO)


def _cowork_puede(metodo: str, ruta: str) -> bool:
    return any(m == metodo and rx.match(ruta) for m, rx in _COWORK_PERMITIDO)


def _igual(a: str, b: str) -> bool:
    """compare_digest en bytes: con str revienta si llega un header no-ASCII."""
    return bool(a) and bool(b) and secrets.compare_digest(a.encode(), b.encode())


@app.middleware("http")
async def auth_bearer(request: Request, call_next):
    if not API_TOKEN or request.url.path in _AUTH_EXEMPT:
        return await call_next(request)
    auth = request.headers.get("authorization", "")
    presentado = auth[7:] if auth.startswith("Bearer ") else ""
    if _igual(presentado, API_TOKEN):
        request.state.maestro = True
        return await call_next(request)
    request.state.maestro = False
    if TOKEN_WEB and TOKEN_WEB != API_TOKEN and _igual(presentado, TOKEN_WEB):
        if _web_puede(request.method, request.url.path):
            return await call_next(request)
        return JSONResponse(
            {"detail": f"La web no puede {request.method} {request.url.path} con su token de "
                       "lectura (SAD_TOKEN_WEB). Para escribir o gastar, activá el modo "
                       "administrador (🔑 arriba a la derecha) con la llave maestra.",
             "necesitaAdmin": True},
            status_code=403,
        )
    # el token acotado: si el valor es el mismo que el maestro no hay recorte
    # que valga (ya habría pasado arriba), así que se ignora y se avisa al
    # arrancar en vez de fingir que protege algo
    if TOKEN_COWORK and TOKEN_COWORK != API_TOKEN and _igual(presentado, TOKEN_COWORK):
        if _cowork_puede(request.method, request.url.path):
            request.state.cowork = True
            # LA CASA SE ABRE DESPUÉS DEL CIEGO (22/11/2026): las cuotas de un
            # partido por jugarse no se le muestran a quien escribe el parte
            # hasta que su 1X2 ciego esté sellado (backend/analisis/ciego.py)
            m_ = _CUOTAS_FIXTURE.match(request.url.path)
            if m_ and request.method == "GET":
                from backend.analisis import ciego as _ciego
                fid_ = int(m_.group(1))
                if _ciego.tapado(fid_):
                    return JSONResponse({"detail": _ciego.mensaje_tapado(fid_), "pendienteCiego": True},
                                        status_code=409)
            return await call_next(request)
        return JSONResponse(
            {"detail": f"El token de Cowork no puede {request.method} {request.url.path}. "
                       "Es un token acotado (SAD_TOKEN_COWORK): solo la superficie del parte "
                       "y las lecturas del pipeline. Los endpoints que gastan créditos o cuota, "
                       "y el borrado, necesitan SAD_API_TOKEN."},
            status_code=403,
        )
    return JSONResponse(
        {"detail": "No autorizado"}, status_code=401, headers={"WWW-Authenticate": "Bearer"}
    )


if TOKEN_WEB and TOKEN_WEB == API_TOKEN:
    print("[auth] SAD_TOKEN_WEB es idéntico a SAD_API_TOKEN: la web seguiría llevando la llave "
          "maestra en el bundle. Pon un valor distinto.", flush=True)
if TOKEN_COWORK and TOKEN_COWORK == API_TOKEN:
    print("[auth] SAD_TOKEN_COWORK es idéntico a SAD_API_TOKEN: no recorta nada "
          "y se ignora. Pon un valor distinto o quítalo.", flush=True)


# Rate limit en memoria por IP, ventana fija de 60 s (SAD_RATE_LIMIT req/min,
# 0 = apagado). Detrás de un proxy inverso la IP vista es la del proxy: en un
# despliegue real hay que limitar también en el proxy o propagar la IP real.
RATE_LIMIT = int(os.environ.get("SAD_RATE_LIMIT", "120"))
_hits: dict[str, tuple[int, int]] = {}


@app.middleware("http")
async def rate_limiter(request: Request, call_next):
    if RATE_LIMIT > 0:
        ip = request.client.host if request.client else "?"
        window = int(time.monotonic() // 60)
        prev_window, count = _hits.get(ip, (window, 0))
        if prev_window != window:
            count = 0
        if count >= RATE_LIMIT:
            return JSONResponse(
                {"detail": "Demasiadas peticiones"}, status_code=429, headers={"Retry-After": "60"}
            )
        if len(_hits) > 10_000:
            _hits.clear()
        _hits[ip] = (window, count + 1)
    return await call_next(request)


# GZIP (13/11/2026, usuario: «esa página demora mucho en cargarse»): la
# Simulación mandaba ~1 MB de JSON por lectura, Aprendizaje y los partes también
# pasan de cientos de KB, y nada iba comprimido. El JSON se comprime ~10 veces;
# el navegador y urllib/httpx lo descomprimen solos. No hay respuestas en
# streaming que bufferizar. Va antes de CORS: CORS sigue siendo la capa de afuera.
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS se registra el último para que envuelva a auth y rate limit (los 401/429
# también deben llevar cabeceras CORS). Sin SAD_CORS_ORIGINS solo se permiten
# los orígenes de desarrollo local; en despliegue, fijar el dominio real.
_DEV_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.environ.get("SAD_CORS_ORIGINS", _DEV_ORIGINS).split(",") if o.strip()],
    # POST: los endpoints de análisis EFE (/analisis/efe) — el preflight del
    # navegador se rechazaba con solo GET y el POST ni salía ("Failed to fetch")
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Ingesta programada opcional (despliegue de un solo servicio: el volumen de
# Railway solo se monta en un servicio, así que el cron vive aquí dentro).
# SAD_INGESTA_HORA=HH:MM[,HH:MM…] (UTC) lanza backend.ingesta.corrida_diaria
# en subproceso a cada hora de la lista (varias corridas/día = varios snapshots
# de cuotas en odds_history). El backend HTTP sigue siendo de solo lectura:
# quien escribe es la capa de ingesta; aquí solo se programa.
# SAD_SIN_HILOS=1: NINGÚN hilo de fondo (ingesta, backfill, refresco, en vivo,
# despensa). Lo pone el propio backend cuando lanza un subproceso que importa
# este módulo —el backtest del reventón importa `constantes_de` de acá— y el
# CLI del backtest. Sin esto, cada `python -m backend.backtest_burbuja` en el
# servidor arrancaba a los 30 s un backfill + pipeline enteros dentro del
# proceso del backtest.
SIN_HILOS = os.environ.get("SAD_SIN_HILOS", "").strip() == "1"

INGESTA_HORA = os.environ.get("SAD_INGESTA_HORA", "").strip()


def _ingesta_diaria_loop() -> None:
    horas = sorted(
        (int(hh), int(mm))
        for hh, mm in (x.strip().split(":") for x in INGESTA_HORA.split(",") if x.strip())
    )
    while True:
        ahora = datetime.now(timezone.utc)
        candidatos = (ahora.replace(hour=hh, minute=mm, second=0, microsecond=0) for hh, mm in horas)
        objetivo = min(c if c > ahora else c + timedelta(days=1) for c in candidatos)
        time.sleep((objetivo - ahora).total_seconds())
        print(f"[ingesta] corrida diaria {datetime.now(timezone.utc).isoformat()}", flush=True)
        subprocess.run([sys.executable, "-u", "-m", "backend.ingesta.corrida_diaria"])
        liga_meta.cache_clear()  # puede haber ligas nuevas en sad.db
        _correr_backfill("tras la corrida diaria")  # reanuda si quedó a medias


if INGESTA_HORA and not SIN_HILOS:
    threading.Thread(target=_ingesta_diaria_loop, daemon=True, name="ingesta-diaria").start()

# SAD_INGESTA_AL_ARRANCAR=1 dispara UNA corrida diaria completa (ventana por
# fecha + cuotas + sanar_90 + sanar_fechas + purga de ligas no seguidas) a los
# ~40 s del arranque, sin esperar a SAD_INGESTA_HORA. Para aplicar un parche de
# ingesta "lo antes posible" tras un deploy; el backfill ya corre solo al
# arrancar, esto añade la parte de curación por fecha y la limpieza de zombis.
INGESTA_AL_ARRANCAR = os.environ.get("SAD_INGESTA_AL_ARRANCAR", "").strip().lower() in (
    "1", "true", "si", "sí", "yes", "on"
)


def _corrida_al_arranque() -> None:
    time.sleep(40)  # tras el arranque; después del backfill_arranque (30 s) para no solaparse
    print(f"[ingesta] corrida diaria al arranque {datetime.now(timezone.utc).isoformat()}", flush=True)
    subprocess.run([sys.executable, "-u", "-m", "backend.ingesta.corrida_diaria"])
    liga_meta.cache_clear()


if INGESTA_AL_ARRANCAR and not SIN_HILOS:
    threading.Thread(target=_corrida_al_arranque, daemon=True, name="corrida-arranque").start()

# SAD_ADELGAZAR=1 (one-shot): a los ~60 s del arranque corre
# `backend.ingesta.adelgazar --aplicar` en un subproceso —borra de sad.db los
# mercados que ninguna pantalla lee, aplica la retención y compacta con VACUUM—
# con la salida en los Deploy Logs. Desde la consola web de Railway no se puede:
# la sesión se cierra sola y se lleva el proceso. Al terminar deja
# `.adelgazar_hecho.json` junto a la base y no vuelve a correr aunque la
# variable siga puesta; para repetirlo, borrar el marcador. Quitar la variable
# después. El VACUUM bloquea escrituras unos minutos: los ciclos en vivo de ese
# rato fallan y el siguiente sigue solo.
ADELGAZAR = os.environ.get("SAD_ADELGAZAR", "").strip() == "1"


def _adelgazar_arranque() -> None:
    time.sleep(60)
    from backend.ingesta.adelgazar import MARCA as _MARCA
    marca = os.path.join(db.BASE_DIR, _MARCA)
    if os.path.exists(marca):
        print(f"[adelgazar] ya aplicado ({marca}); quitá SAD_ADELGAZAR o borrá el marcador para repetir", flush=True)
        return
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1", "SAD_SIN_HILOS": "1"}
    print(f"[adelgazar] arranca {datetime.now(timezone.utc).isoformat()} sobre {db.db_path('sad')}", flush=True)
    proc = subprocess.run(
        [sys.executable, "-u", "-m", "backend.ingesta.adelgazar", "--db", db.db_path("sad"), "--aplicar"],
        cwd=raiz, env=env,
    )
    print(f"[adelgazar] terminó con código {proc.returncode}", flush=True)


if ADELGAZAR and not SIN_HILOS:
    threading.Thread(target=_adelgazar_arranque, daemon=True, name="adelgazar").start()

# Backfill histórico: SAD_BACKFILL_DESDE=2020 trae los fixtures de TODAS las
# ligas de la lista desde esa temporada. Corre al arrancar y tras cada corrida
# diaria; el extractor lleva el progreso en .backfill_hist.json (en el volumen)
# y cuando está completo sale con 0 requests, así que puede quedarse puesta.
BACKFILL_DESDE = os.environ.get("SAD_BACKFILL_DESDE", "").strip()


def _correr_backfill(motivo: str) -> None:
    if not BACKFILL_DESDE:
        return
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    print(f"[ingesta] backfill histórico desde {BACKFILL_DESDE} ({motivo})", flush=True)
    subprocess.run(
        [sys.executable, "-u", "-m", "backend.ingesta.extractor", "--historico", BACKFILL_DESDE],
        cwd=db.BASE_DIR, env=env,
    )
    # niveles/constantes de las temporadas nuevas: el pipeline es local (0 requests)
    pipe = subprocess.run(
        [sys.executable, "-u", "-m", "backend.ingesta.pipeline", "--out", "."],
        cwd=db.BASE_DIR, env=env,
    )
    from backend.ingesta.corrida_diaria import motivo_pipeline   # 1430: que el log diga si murió
    print(f"[ingesta] backfill: {motivo_pipeline(pipe.returncode)}", flush=True)
    liga_meta.cache_clear()


def _backfill_arranque() -> None:
    time.sleep(30)  # dejar que el server termine de arrancar y sirva tráfico
    _correr_backfill("arranque")


if BACKFILL_DESDE and not SIN_HILOS:
    threading.Thread(target=_backfill_arranque, daemon=True, name="backfill-historico").start()

# Relleno puntual de fechas (one-shot al arranque): SAD_RELLENO_FECHAS="2026-05-31"
# o un rango "2026-05-01:2026-06-05" re-pide /fixtures POR FECHA en ese tramo
# (todas las temporadas, filtrado a nuestras ligas) y regenera el pipeline.
# Es la palanca para tapar A MANO un hueco detectado —p. ej. el 31/05 de las
# ligas de año cruzado que la ventana por temporada nunca vio— y verlo en los
# logs sin esperar a la corrida programada. Sirve para fechas de CUALQUIER
# temporada porque pide por fecha. Es idempotente pero gasta requests en cada
# arranque: quitar la variable cuando el hueco quede tapado.
RELLENO_FECHAS = os.environ.get("SAD_RELLENO_FECHAS", "").strip()


def _relleno_fechas_arranque() -> None:
    desde, _, hasta = RELLENO_FECHAS.partition(":")
    desde, hasta = desde.strip(), (hasta.strip() or desde.strip())
    try:  # una variable con formato inválido no debe tumbar el hilo en silencio
        datetime.strptime(desde, "%Y-%m-%d")
        datetime.strptime(hasta, "%Y-%m-%d")
    except ValueError:
        print(f"[ingesta] SAD_RELLENO_FECHAS inválida ({RELLENO_FECHAS!r}; "
              f"formato YYYY-MM-DD o YYYY-MM-DD:YYYY-MM-DD) — se ignora", flush=True)
        return
    time.sleep(35)  # tras el arranque del server (y del backfill_arranque, que espera 30 s)
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    print(f"[ingesta] relleno puntual de fechas {desde} → {hasta} (arranque)", flush=True)
    subprocess.run(
        [sys.executable, "-u", "-m", "backend.ingesta.extractor",
         "--desde", desde, "--hasta", hasta, "--solo", "fixtures"],
        cwd=db.BASE_DIR, env=env,
    )
    # niveles/constantes de lo recién rellenado (pipeline local, 0 requests)
    subprocess.run(
        [sys.executable, "-u", "-m", "backend.ingesta.pipeline", "--out", "."],
        cwd=db.BASE_DIR, env=env,
    )
    liga_meta.cache_clear()


if RELLENO_FECHAS and not SIN_HILOS:
    threading.Thread(target=_relleno_fechas_arranque, daemon=True, name="relleno-fechas").start()

# Refresco de día de partido (fase 2 de docs/EXTRACCION_TIEMPO_REAL.md):
# SAD_REFRESCO_MIN=30 corre cada N minutos un extractor ligero (--ventana-horas 6:
# SOLO cuotas de NS que empiezan en <6 h). Sin partidos próximos el extractor
# sale con 0 requests, así que el bucle puede correr ciego. Vacía = apagado.
REFRESCO_MIN = os.environ.get("SAD_REFRESCO_MIN", "").strip()
REFRESCO_VENTANA_H = os.environ.get("SAD_REFRESCO_VENTANA_HORAS", "6").strip() or "6"


def _refresco_cuotas_loop() -> None:
    minutos = max(10, int(REFRESCO_MIN))  # piso de 10 min: más fino es fase 3 (en vivo)
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    while True:
        time.sleep(minutos * 60)
        print(f"[ingesta] refresco de cuotas {datetime.now(timezone.utc).isoformat()}", flush=True)
        subprocess.run(
            [sys.executable, "-u", "-m", "backend.ingesta.extractor", "--ventana-horas", REFRESCO_VENTANA_H],
            cwd=db.BASE_DIR, env=env,
        )


if REFRESCO_MIN and not SIN_HILOS:
    threading.Thread(target=_refresco_cuotas_loop, daemon=True, name="refresco-cuotas").start()

# En vivo (fase 3 de docs/EXTRACCION_TIEMPO_REAL.md): SAD_LIVE_SEGUNDOS=60
# corre backend.ingesta.en_vivo cada N segundos (piso 30). El módulo decide
# solo: sin partidos en ventana de juego sale con 0 requests, así que el bucle
# corre ciego sin gastar presupuesto en horas muertas. Vacía = apagado.
LIVE_SEGUNDOS = os.environ.get("SAD_LIVE_SEGUNDOS", "").strip()


def _en_vivo_loop() -> None:
    segundos = max(30, int(LIVE_SEGUNDOS))
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
    while True:
        time.sleep(segundos)
        subprocess.run(
            [sys.executable, "-u", "-m", "backend.ingesta.en_vivo"],
            cwd=db.BASE_DIR, env=env,
        )


if LIVE_SEGUNDOS and not SIN_HILOS:
    threading.Thread(target=_en_vivo_loop, daemon=True, name="ingesta-en-vivo").start()

# APRENDIZAJE CALIENTE (10/11/2026, usuario: «la sección Aprendizaje carga
# mucho y es bien lenta»). El inventario de lecciones rehace el objetivo de
# cada veredicto (~1 s por caso en producción, cientos de casos): el primer
# pedido tras un deploy esperaba 2 a 5 minutos y el proxy cortaba a los 300 s.
# Este hilo lo calcula en el fondo al arrancar y cada SAD_CALENTAR_S (300 por
# defecto; 0 = apagado) lo revisa: si nada cambió, la revisión es de
# milisegundos (las huellas de `lecciones._objetivo`); si entró un veredicto o
# corrió el pipeline, rehace SOLO lo que cambió, antes de que alguien entre.
# No calcula nada distinto de lo que calcularía la pantalla: la misma función,
# antes.
CALENTAR_S = float(os.environ.get("SAD_CALENTAR_S", "300") or "0")


def _calentar_loop() -> None:
    time.sleep(45)  # que el arranque (despensa, backfill) no compita por la CPU
    while True:
        try:
            from backend.analisis import lecciones
            lecciones.calentar()
            # LA SIMULACIÓN TAMBIÉN (13/11/2026): con las series del marcador
            # calcula los goles acotados de cada parte (una vez por proceso y
            # partido); después de un deploy eso no lo paga el primer pedido.
            # Con la huella igual, es de milisegundos.
            from backend.analisis import simulacion
            simulacion.simulacion()
        except Exception as e:  # noqa: BLE001 — calentar es un atajo: si falla, la pantalla calcula al leer como siempre
            print(f"[calentar] falló: {e}", flush=True)
        time.sleep(CALENTAR_S)


if CALENTAR_S > 0 and not SIN_HILOS:
    threading.Thread(target=_calentar_loop, daemon=True, name="calentar-aprendizaje").start()

# Despensa EN BLOQUE: la investigación versionada en el repo se deposita en
# efe.db al arrancar. Es local, idempotente y no gasta ni un token — pero
# ahorra la parte cara del EFE (las búsquedas web de dt/plantel). Se salta con
# SAD_DESPENSA_BULK=0. Nunca pisa un dato más nuevo que ya esté cargado.
if os.environ.get("SAD_DESPENSA_BULK", "1").strip() != "0" and not SIN_HILOS:
    try:
        from backend.analisis import despensa_bulk
        despensa_bulk.cargar_todo()
    except Exception as e:  # un bloque roto no puede impedir que el backend arranque
        print(f"[despensa-bulk] no se pudo cargar: {e}", flush=True)

# Primera línea de los logs tras cada deploy: confirma qué quedó encendido.
# Si no aparece, el deploy corriendo es anterior a las fases 2/3.
print(
    f"[ingesta] programación → diaria: {INGESTA_HORA or 'apagada'} · "
    f"refresco: {REFRESCO_MIN + ' min' if REFRESCO_MIN else 'apagado'} · "
    f"en vivo: {LIVE_SEGUNDOS + ' s' if LIVE_SEGUNDOS else 'apagado'} · "
    f"backfill: {'desde ' + BACKFILL_DESDE if BACKFILL_DESDE else 'apagado'}"
    + (" · corrida al arranque" if INGESTA_AL_ARRANCAR else "")
    + (f" · relleno: {RELLENO_FECHAS}" if RELLENO_FECHAS else ""),
    flush=True,
)

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

LIVE_SHORT = {"1H", "HT", "2H", "ET", "BT", "P", "LIVE", "INT", "SUSP"}
FIN_SHORT = {"FT", "AET", "PEN", "AWD", "WO"}

# Bins fijos v6 (Ley del Marcador) — mismos umbrales que el discretizador
BINS = [
    (0.6, "Sin datos"), (1.3, "Muy débil"), (1.6, "Débil"), (1.9, "Regular bajo"),
    (2.1, "Promedio bajo"), (2.35, "Promedio"), (2.55, "Promedio alto"),
    (2.85, "Fuerte"), (3.2, "Muy fuerte"), (float("inf"), "Élite"),
]

# Ley de la Regresión al Nivel (§5) — μ v2 (2026-07): OLS sobre 10 000 obs de
# sad.db real (backtest_gap --calibrar); la v1 heredada (1.110/0.686/−0.669/
# 0.422) sobreestimaba a los favoritos en ~0.4 pts. Ver MOTOR_SAD_EXTRACCION.md §5.
MU = {"intercept": 1.241, "nivel": 0.334, "rival": -0.357, "localia": 0.382}
RECENT_WINDOW = 5

# Camino de recuperación (§5 v2): el gap dice dirección, el calendario futuro
# dice dónde puede expresarse. Banderas descriptivas: NO entran en μ ni en el gap.
RECOVERY_NEXT = 3        # próximos fixtures considerados
CAL_UMBRAL = 0.15        # blando/duro vs la μ genérica (provisional hasta backtest)
TRAMPA_VENTANA_DIAS = 4  # "grande" a ≤4 días del partido analizado
TRAMPA_DELTA_NIVEL = 0.8 # rival de hoy claramente inferior: nivel ≤ propio − 0.8
# estados que sacan un fixture del camino (pospuesto/cancelado/abandonado)
_NO_CAMINO = ("CANC", "PST", "ABD", "AWD", "WO")

# Ligas de torneos internacionales de clubes (ids de API-Football);
# ampliable con SAD_INTL_LEAGUE_IDS="2,3,848,..."
INTL_LEAGUE_IDS = {
    int(x) for x in os.environ.get("SAD_INTL_LEAGUE_IDS", "2,3,848,13,11,15,531").split(",") if x.strip()
}


def level_bin(level: float) -> tuple[int, str]:
    for i, (mx, label) in enumerate(BINS):
        if level < mx:
            return i, label
    return 9, "Élite"


def mu(nivel: float, nivel_rival: float, localia: float) -> float:
    v = MU["intercept"] + MU["nivel"] * nivel + MU["rival"] * nivel_rival + MU["localia"] * localia
    return max(0.0, min(3.0, v))


def iso(dt_text) -> str:
    """Normaliza el DATETIME de SQLite a ISO-8601 con 'T' (y Z si es naive)."""
    if dt_text is None:
        return ""
    s = str(dt_text).replace(" ", "T")
    if "." in s:
        s = s.split(".")[0]
    if not s.endswith("Z") and "+" not in s[10:]:
        s += "Z"
    return s


def _dt(dt_text) -> datetime:
    """DATETIME de SQLite (o ISO) → datetime naive."""
    s = str(dt_text).replace("T", " ").rstrip("Z").split(".")[0]
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return datetime.strptime(s[:10], "%Y-%m-%d")


def abrev(nombre: str) -> str:
    return (nombre or "???").replace(" ", "")[:3].upper()


def equipo_dto(team_id: int, nombre: str, logo: str | None = None) -> dict:
    return {"id": team_id, "nombre": nombre, "abreviatura": abrev(nombre), "logo": logo}


def estado_de(status_short, status_long) -> str:
    ss = (status_short or "").upper()
    if ss in LIVE_SHORT:
        return "en_vivo"
    if ss in FIN_SHORT or (status_long or "") == "Match Finished":
        return "finalizado"
    return "programado"


# Equivalente SQL de estado_de(): el filtro debe aplicarse ANTES del LIMIT
# (filtrar en Python devolvía menos filas de las pedidas o ninguna).
_SS = "COALESCE(UPPER(f.status_short),'')"
_EN_VIVO_SQL = f"{_SS} IN ({','.join('?' * len(LIVE_SHORT))})"
_FIN_SQL = f"({_SS} IN ({','.join('?' * len(FIN_SHORT))}) OR COALESCE(f.status_long,'')='Match Finished')"

# Resultado DENTRO DE LOS 90 MINUTOS: toda la matemática (K, gap §5, stats,
# tabla) usa fulltime_* — en partidos con prórroga/penales (AET/PEN) goals_*
# trae el marcador de los 120'. El marcador MOSTRADO en la UI sigue siendo el
# final real (goals_*). COALESCE cubre filas sin fulltime.
_G90_H = "COALESCE(f.fulltime_home, f.goals_home)"
_G90_A = "COALESCE(f.fulltime_away, f.goals_away)"
_FIN90_SQL = "(f.status_short IN ('FT','AET','PEN') OR f.status_long='Match Finished')"
# LA TABLA CUENTA EL PARTIDO GANADO POR MESA (29/11/2026, incidencia 1532,
# Primera de Chile: Everton salía con 37 en 27 y Cobresal con 27 en 27 y la
# prensa los daba con 40 y 30 en 28; los dos 3-0 adjudicados contra Unión La
# Calera —1505349 y 1505362, AWD— no entraban porque `_FIN90_SQL` no los toma).
# Solo para los puntos de la tabla: el nivel, la forma y los goles siguen sin
# ellos (no se jugaron).
_FIN_TABLA_SQL = f"({_FIN90_SQL} OR f.status_short IN ('AWD','WO'))"

# FASE del torneo (Apertura/Clausura/…): API-Football la trae en league_round
# como "<Fase> - <jornada>" ("Apertura - 5", "Clausura - 12", "Regular Season -
# 3"). Muchas ligas de la región parten el año en torneos cortos que arrancan de
# cero; otras traen una sola fase. Quitamos la jornada final para quedarnos con
# el nombre de la fase, tal cual lo nombre cada país — sin traducir ni inventar.
_RE_FASE = re.compile(r"^(.*?)\s*[-–]\s*\d+\s*$")


def _fase_de_round(ronda: str | None) -> str | None:
    if not ronda:
        return None
    m = _RE_FASE.match(ronda)
    return (m.group(1) if m else ronda).strip() or None


def _fases_liga(liga_id: int, temporada: int | None) -> list[str]:
    """Fases de una temporada, ordenadas por la fecha de su primer partido.
    [] cuando hay una sola fase (la liga no parte el año): la tabla general
    ya la cubre y no tiene sentido ofrecer un filtro con una única opción."""
    if temporada is None:
        return []
    rows = db.query(
        "sad",
        "SELECT league_round AS r, MIN(date) AS d FROM fixtures "
        "WHERE league_id=? AND league_season=? AND league_round IS NOT NULL "
        "GROUP BY league_round",
        (liga_id, temporada),
    )
    primero: dict[str, str] = {}
    for row in rows:
        fase = _fase_de_round(row["r"])
        if fase is None:
            continue
        d = row["d"]
        if fase not in primero or (d is not None and (primero[fase] is None or d < primero[fase])):
            primero[fase] = d
    if len(primero) <= 1:
        return []
    return sorted(primero, key=lambda f: (primero[f] is None, primero[f] or ""))


# LA TABLA POR DEFECTO DE UN TORNEO INTERNACIONAL ES LA DE SU FASE CON TABLA
# (08/12/2026, incidencia 1571: la «tabla del año» de la Champions sumaba las
# clasificatorias con la fase liga —81 equipos, el Brujas 20.º— y el parte del
# Napoli–Brujas tuvo que sacar el 13.º de la prensa). Es la clase de la 293, que
# se arregló solo en el calendario: la tabla mezclada no le sirve a nadie, así
# que sin `fase` la de un torneo internacional de clubes es la de su fase liga
# o de grupos. Las ligas nacionales siguen con la tabla del año.
def fases_tabla_defecto(liga_id: int, temporada: int | None) -> list[str]:
    """Las fases que forman la tabla por defecto de un torneo internacional de
    clubes (la fase liga, o todos los grupos); [] = la tabla del año."""
    from backend.calendario import fase_con_tabla
    from backend.partido_ajeno import _internacionales
    if temporada is None or liga_id not in _internacionales():
        return []
    return [f for f in _fases_liga(liga_id, temporada) if fase_con_tabla(f)]


def fase_tabla_defecto(liga_id: int, temporada: int | None) -> str | None:
    """El nombre de esa tabla: la fase si es una, «Fase de grupos» si son varios grupos."""
    fases = fases_tabla_defecto(liga_id, temporada)
    return (fases[0] if len(fases) == 1 else "Fase de grupos") if fases else None


def estado_sql(estado: str) -> tuple[str, list]:
    live, fin = sorted(LIVE_SHORT), sorted(FIN_SHORT)
    if estado == "en_vivo":
        return _EN_VIVO_SQL, live
    if estado == "finalizado":
        return f"(NOT {_EN_VIVO_SQL} AND {_FIN_SQL})", live + fin
    return f"(NOT {_EN_VIVO_SQL} AND NOT {_FIN_SQL})", live + fin


@lru_cache(maxsize=None)
def liga_meta(league_id) -> dict:
    """Metadatos de leagues (nombre, país, logo, bandera); tolera DBs sin la tabla."""
    try:
        row = db.query_one(
            "sad", "SELECT name, country, logo, flag, season FROM leagues WHERE id=?", (league_id,)
        )
        if row and row["name"]:
            return {
                "nombre": row["name"],
                "pais": row["country"],
                "logo": row["logo"],
                "bandera": row["flag"],
                "temporada": row["season"],
            }
    except Exception:
        pass  # la tabla leagues puede no existir en DBs antiguas
    return {"nombre": f"Liga {league_id}", "pais": None, "logo": None, "bandera": None, "temporada": None}


def fixture_dto(f) -> dict:
    estado = estado_de(f["status_short"], f["status_long"])
    liga = liga_meta(f["league_id"])
    return {
        "id": f["id"],
        "fecha": iso(f["date"]),
        "ligaId": f["league_id"] or 0,
        "liga": liga["nombre"],
        "temporada": f["league_season"] or 0,
        "estado": estado,
        "minuto": f["elapsed"] if estado == "en_vivo" else None,
        "estadio": f["venue_name"] or "",
        "local": equipo_dto(f["home_team_id"], f["home_name"], f["home_logo"]),
        "visitante": equipo_dto(f["away_team_id"], f["away_name"], f["away_logo"]),
        "golesLocal": f["goals_home"] if estado != "programado" else None,
        "golesVisitante": f["goals_away"] if estado != "programado" else None,
        "ligaLogo": liga["logo"],
        "ligaBandera": liga["bandera"],
        # desambigua torneos homónimos (Copa de la Liga de Perú vs la de Chile)
        "ligaPais": liga["pais"],
    }


FIXTURE_SQL = """
SELECT f.id, f.date, f.status_long, f.status_short, f.elapsed,
       f.league_id, f.league_season, f.venue_name,
       f.goals_home, f.goals_away,
       f.fulltime_home, f.fulltime_away,
       f.home_team_id, ht.name AS home_name, ht.logo AS home_logo,
       f.away_team_id, at.name AS away_name, at.logo AS away_logo
FROM fixtures f
JOIN teams ht ON ht.id = f.home_team_id
JOIN teams at ON at.id = f.away_team_id
"""


def get_fixture(fixture_id: int):
    row = db.query_one("sad", FIXTURE_SQL + " WHERE f.id=?", (fixture_id,))
    if not row:
        raise HTTPException(404, f"fixture {fixture_id} no existe")
    return row


def nivel_a_fecha(team_id: int, fecha_iso: str | None, fallback: float = 0.5) -> float:
    """Último level con date <= fecha (fallback 0.5 — §2.3; 1.0 al ponderar
    como rival, §3.1 / discrepancia 2)."""
    if fecha_iso:
        row = db.query_one(
            "levels",
            "SELECT level FROM team_levels WHERE team_id=? AND date<=? ORDER BY date DESC, id DESC LIMIT 1",
            (team_id, fecha_iso.replace("T", " ").rstrip("Z")),
        )
    else:
        row = db.query_one(
            "levels",
            "SELECT level FROM team_levels WHERE team_id=? ORDER BY date DESC, id DESC LIMIT 1",
            (team_id,),
        )
    return float(row["level"]) if row else fallback


def _sin_ajenos(team_id: int, alias: str = "f") -> tuple[str, list]:
    """El filtro de los partidos del homónimo (1371): UNA regla, en backend/partido_ajeno.py."""
    from backend.partido_ajeno import sql_fuera
    frag, params = sql_fuera(team_id, alias)
    return frag, list(params)


def forma_reciente(team_id: int, antes_de: str | None) -> list[dict] | None:
    """Últimos 5 terminados con rival, fecha y localía (None si no hay 5)."""
    # sin los partidos del homónimo (1371, backend/partido_ajeno.py)
    cond, params = _sin_ajenos(team_id)
    params = [team_id, team_id, *params]
    if antes_de:
        cond += " AND f.date < ?"
        params.append(antes_de.replace("T", " ").rstrip("Z"))
    rows = db.query(
        "sad",
        f"""SELECT f.date, f.home_team_id, f.away_team_id,
                   {_G90_H} AS goals_home, {_G90_A} AS goals_away
            FROM fixtures f
            WHERE (f.home_team_id=? OR f.away_team_id=?)
              AND {_FIN90_SQL}
              AND {_G90_H} IS NOT NULL AND {_G90_A} IS NOT NULL{cond}
            ORDER BY f.date DESC LIMIT {RECENT_WINDOW}""",
        tuple(params),
    )
    if len(rows) < RECENT_WINDOW:
        return None
    forma = []
    for r in rows:
        es_local = r["home_team_id"] == team_id
        gf, ga = (r["goals_home"], r["goals_away"]) if es_local else (r["goals_away"], r["goals_home"])
        forma.append({
            "gf": gf,
            "ga": ga,
            "rival_id": r["away_team_id"] if es_local else r["home_team_id"],
            "fecha": str(r["date"]),
            "es_local": es_local,
        })
    return forma


def _senal_de(gap: float) -> str:
    a = abs(gap)
    return "fuerte" if a > 0.5 else "leve" if a >= 0.3 else "equilibrio"


def _tendencia_de(gap):
    return None if gap is None or gap == 0 else ("mejora" if gap > 0 else "empeora")


# Calibración por liga (2026-07, doc §5): países CONMEBOL donde la localía
# real (~+0.5–0.7) casi dobla la de μ v2 (+0.382)
_CONMEBOL = {"Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador",
             "Paraguay", "Peru", "Uruguay", "Venezuela"}


def fiabilidad_mu(league_id) -> dict:
    """Confianza en μ v2 para la liga del fixture. Reglas DESCRIPTIVAS derivadas
    de la calibración por liga (2026-07, MOTOR_SAD_EXTRACCION.md §5); no tocan μ."""
    meta = liga_meta(league_id)
    nombre = (meta["nombre"] or "").lower()
    pais = meta["pais"] or ""
    if "friendl" in nombre or "amistoso" in nombre:
        return {"nivel": "baja",
                "nota": "Amistosos: nivel y localía pesan mucho menos de lo que μ asume (rotaciones, sedes neutras) — señales de gap poco fiables."}
    if pais == "Argentina":
        return {"nivel": "media",
                "nota": "Liga de paridad: la diferencia de niveles predice ~la mitad de lo que μ asume — desconfiar de favoritismos claros."}
    if pais in _CONMEBOL or "libertadores" in nombre or "sudamericana" in nombre:
        return {"nivel": "media",
                "nota": "Sudamérica: la localía real (~+0.5–0.7) casi dobla la de μ (+0.38) — el local vale más de lo que μ dice."}
    return {"nivel": "alta",
            "nota": "Sin desviaciones detectadas para esta liga en la calibración por liga (2026-07)."}


def fiabilidad_mu_partido(f) -> dict:
    """La de la liga del fixture, BAJADA cuando los dos equipos vienen de bases
    distintas (la misma condición que la alerta ESCALA-LIGAS del parte). μ cruza
    los dos niveles y el nivel no compara entre bases: Atlante con el nivel de la
    Liga de Expansión salía favorito ante el colista de la Liga MX con confianza
    «alta» (1551003, 20/10/2026). μ no se toca; se dice cuánto creerle."""
    out = fiabilidad_mu(f["league_id"])
    try:
        from backend.analisis import escala
        fecha = str(f["date"])[:10]
        rel = escala.relacion(escala.base_de(f["home_team_id"], fecha), escala.base_de(f["away_team_id"], fecha))
    except Exception:  # noqa: BLE001 — sin base no se baja nada: se dice lo de la liga
        return out
    if rel in ("misma", "sin dato"):
        return out
    return {"nivel": "baja", "escala": rel, "notaLiga": out["nota"],
            "nota": (f"Los dos equipos vienen de bases distintas ({rel}, mirado desde el local): el nivel se "
                     "calcula contra los rivales de cada uno y NO compara entre bases, y μ los cruza — el "
                     "favorito que sale de acá puede ser un artefacto de la escala (alerta ESCALA-LIGAS).")}


def fiabilidad_mu_fixture(f, comps: dict | None = None) -> dict:
    """La fiabilidad de μ del partido con la COMPOSICIÓN de la ventana del nivel
    de cada lado (30/10/2026, incidencia 860, Konyaspor 0-4 Galatasaray: seis
    amistosos en la ventana de 20 del líder). μ no se toca: con 3+ amistosos
    en un lado, «alta» baja a «media» y la nota lo dice."""
    from backend.analisis import ventana_nivel
    fecha = iso(f["date"])
    if comps is None:
        comps = {"local": ventana_nivel.composicion(f["home_team_id"], fecha),
                 "visitante": ventana_nivel.composicion(f["away_team_id"], fecha)}
    try:
        sede = f["venue_name"]
    except (KeyError, IndexError):
        sede = None
    try:
        fid = f["id"]
    except (KeyError, IndexError):
        fid = None
    # 1090: la sede se mira en la base por el id del partido (venue_id), así
    # /predicciones y tde/{id} dicen lo mismo aunque el fixture que les llega
    # traiga o no `venue_name`
    neutral = ventana_nivel.cancha_neutral(f["home_team_id"], sede, fecha, fixture_id=fid)
    # 1333: los dos equipos con la misma sede de local en la temporada (clásico
    # de Potosí en el Ugarte): la localía de μ no aplica, se avisa
    compartida = ventana_nivel.sede_compartida(f["home_team_id"], f["away_team_id"], fecha)
    return ventana_nivel.fiabilidad_con_ventana(fiabilidad_mu_partido(f), comps, fecha=fecha, neutral=neutral,
                                                compartida=compartida)


def gap_equipo(team_id: int, fecha: str | None) -> dict:
    nivel = nivel_a_fecha(team_id, fecha)
    forma = forma_reciente(team_id, fecha)
    esperados = mu(nivel, 2.0, 0.5)  # rival promedio, localía neutra
    recientes = None
    esperados_adj = None
    if forma is not None:
        recientes = sum(3 if p["gf"] > p["ga"] else 1 if p["gf"] == p["ga"] else 0 for p in forma) / RECENT_WINDOW
        # ajuste por calendario: μ con el rival y la localía REALES de cada uno
        # de esos 5 partidos (nivel del rival a la fecha, fallback 1.0 — §3.1)
        esperados_adj = sum(
            mu(nivel, nivel_a_fecha(p["rival_id"], p["fecha"], fallback=1.0), 1.0 if p["es_local"] else 0.0)
            for p in forma
        ) / RECENT_WINDOW
    gap = None if recientes is None else esperados - recientes
    gap_adj = None if recientes is None or esperados_adj is None else esperados_adj - recientes
    return {
        "equipoId": team_id,
        "nivel": round(nivel, 4),
        "ptsRecientes": recientes,
        "ptsEsperados": round(esperados, 4),
        "gap": None if gap is None else round(gap, 4),
        "senal": None if gap is None else _senal_de(gap),
        "tendencia": _tendencia_de(gap),
        "ptsEsperadosAjustados": None if esperados_adj is None else round(esperados_adj, 4),
        "gapAjustado": None if gap_adj is None else round(gap_adj, 4),
        "senalAjustada": None if gap_adj is None else _senal_de(gap_adj),
        "tendenciaAjustada": _tendencia_de(gap_adj),
    }


def proximos_de(team_id: int, nivel: float, fixture) -> list[dict]:
    """Camino de recuperación (§5 v2): próximos fixtures del equipo tras el
    analizado, con la μ esperada contra el rival real de cada uno."""
    marks = ",".join("?" * len(_NO_CAMINO))
    ajeno, p_ajeno = _sin_ajenos(team_id)   # el homónimo no es un próximo (1371)
    rows = db.query(
        "sad",
        FIXTURE_SQL + f""" WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.id != ? AND f.date > ?
            AND {_SS} NOT IN ({marks}){ajeno}
            ORDER BY f.date ASC LIMIT {RECOVERY_NEXT}""",
        (team_id, team_id, fixture["id"], str(fixture["date"]), *_NO_CAMINO, *p_ajeno),
    )
    prox, prev = [], _dt(fixture["date"])
    for r in rows:
        es_local = r["home_team_id"] == team_id
        rival_id = r["away_team_id"] if es_local else r["home_team_id"]
        nivel_rival = nivel_a_fecha(rival_id, iso(r["date"]), fallback=1.0)
        d = _dt(r["date"])
        prox.append({
            "fixtureId": r["id"],
            "fecha": iso(r["date"]),
            "rival": equipo_dto(rival_id, r["away_name"] if es_local else r["home_name"],
                                r["away_logo"] if es_local else r["home_logo"]),
            "esLocal": es_local,
            "nivelRival": round(nivel_rival, 4),
            "muEsperado": round(mu(nivel, nivel_rival, 1.0 if es_local else 0.0), 4),
            "esInternacional": (r["league_id"] or 0) in INTL_LEAGUE_IDS,
            # por horas, la misma regla del calendario y del TDE (870)
            "diasDescanso": dias_descanso(str(prev), str(d)) or 0,
            # el mismo equipo dos veces a menos de HORAS_CHOQUE: uno de los dos está mal (843, 892, 1574)
            **({"conflicto": True} if choque(str(prev), str(d)) else {}),
        })
        if prox[-1].get("conflicto") and len(prox) > 1:
            prox[-2]["conflicto"] = True
        prev = d
    return prox


def partido_trampa(team_id: int, fixture, nivel: float, nivel_rival_hoy: float) -> bool:
    """Rival de hoy claramente inferior + un 'grande' (internacional o nivel ≥
    propio) a ≤4 días, antes o después: candidato a rotación/cansancio."""
    if nivel_rival_hoy > nivel - TRAMPA_DELTA_NIVEL:
        return False
    d = _dt(fixture["date"])
    ini = (d - timedelta(days=TRAMPA_VENTANA_DIAS)).strftime("%Y-%m-%d %H:%M:%S")
    fin = (d + timedelta(days=TRAMPA_VENTANA_DIAS)).strftime("%Y-%m-%d %H:%M:%S")
    ajeno, p_ajeno = _sin_ajenos(team_id)
    rows = db.query(
        "sad",
        f"""SELECT f.date, f.league_id, f.home_team_id, f.away_team_id FROM fixtures f
           WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.id != ? AND f.date BETWEEN ? AND ?{ajeno}""",
        (team_id, team_id, fixture["id"], ini, fin, *p_ajeno),
    )
    for r in rows:
        rival_id = r["away_team_id"] if r["home_team_id"] == team_id else r["home_team_id"]
        if (r["league_id"] or 0) in INTL_LEAGUE_IDS or nivel_a_fecha(rival_id, iso(r["date"]), fallback=1.0) >= nivel:
            return True
    return False


def contexto_calendario(team_id: int, fixture, g: dict) -> dict:
    """Enriquecimiento §5 v2 del GapEquipo cuando hay fixture en mano: μ del
    propio partido, camino de recuperación y bandera de partido trampa."""
    es_local = fixture["home_team_id"] == team_id
    rival_id = fixture["away_team_id"] if es_local else fixture["home_team_id"]
    nivel = g["nivel"]
    nivel_rival_hoy = nivel_a_fecha(rival_id, iso(fixture["date"]), fallback=1.0)
    prox = proximos_de(team_id, nivel, fixture)
    recup = round(sum(p["muEsperado"] for p in prox) / len(prox), 4) if prox else None
    senal_cal = None
    if recup is not None:
        dif = recup - g["ptsEsperados"]
        senal_cal = "blando" if dif > CAL_UMBRAL else "duro" if dif < -CAL_UMBRAL else "neutro"
    return {
        "muPartido": round(mu(nivel, nivel_rival_hoy, 1.0 if es_local else 0.0), 4),
        "proximos": prox,
        "recuperabilidad": recup,
        "senalCalendario": senal_cal,
        "partidoTrampa": partido_trampa(team_id, fixture, nivel, nivel_rival_hoy),
    }


def _nivel_rival_exacto(c, gf: int, ga: int, rival_id: int) -> float:
    """El nivel continuo del rival con el que el motor ponderó ESTA fila,
    recuperado de sus q (§3.2: q_goles_anotado = gf·nivel, q_goles_recibido =
    −ga·nivel). En un 0-0 no queda huella: se lee levels.db a la fecha, con el
    1.0 de §3.1 si el rival no tiene niveles."""
    qa, qr = c["q_goles_anotado"], c["q_goles_recibido"]
    if gf and qa is not None:
        return round(float(qa) / gf, 4)
    if ga and qr is not None:
        return round(-float(qr) / ga, 4)
    return round(nivel_a_fecha(rival_id, c["date"], fallback=1.0), 4)


# HISTORIAS COMPARTIDAS DENTRO DE UN CÁLCULO (10/11/2026, Aprendizaje lento):
# el objetivo de un veredicto pide la historia del mismo equipo a la misma
# fecha tres veces (reventón, otras familias y goles acotados) y cada una
# rehacía las consultas y el armado. Dentro de `historias_compartidas()` la
# primera se guarda (serializada: quien la reciba puede tocarla sin ensuciar a
# la siguiente) y las otras la leen. Fuera del bloque, nada cambia. Se abre por
# CASO, no por pedido: guardar la historia de cada equipo a cada fecha de
# cientos de casos sería memoria facturada en Railway.
_HISTORIAS = threading.local()


@contextmanager
def historias_compartidas():
    previo = getattr(_HISTORIAS, "memo", None)
    if previo is None:
        _HISTORIAS.memo = {}
    try:
        yield
    finally:
        if previo is None:
            _HISTORIAS.memo = None


def _corte(fecha: str | None) -> str | None:
    """La misma normalización que aplican las consultas: «…T12:00:00Z» y
    «… 12:00:00» son el mismo corte (y la misma historia)."""
    return fecha.replace("T", " ").rstrip("Z") if fecha else fecha


def _historia(clave: tuple, calcular):
    memo = getattr(_HISTORIAS, "memo", None)
    if memo is None:
        return calcular()
    crudo = memo.get(clave)
    if crudo is None:
        crudo = memo[clave] = pickle.dumps(calcular(), protocol=pickle.HIGHEST_PROTOCOL)
    return pickle.loads(crudo)


def constantes_de(team_id: int, limit: int, hasta: str | None = None, antes: str | None = None) -> list[dict]:
    return _historia(("constantes", team_id, limit, _corte(hasta), _corte(antes)),
                     lambda: _constantes_de(team_id, limit, hasta, antes))


def _constantes_de(team_id: int, limit: int, hasta: str | None = None, antes: str | None = None) -> list[dict]:
    """`hasta` = inclusive (foto a esa fecha); `antes` = ESTRICTO (date < fecha):
    la vista «al día del partido» excluye el propio partido, que en constants
    lleva la misma fecha que el fixture."""
    cond, params = "", [team_id]
    if hasta:
        cond += " AND date<=?"
        params.append(hasta.replace("T", " ").rstrip("Z"))
    if antes:
        cond += " AND date<?"
        params.append(antes.replace("T", " ").rstrip("Z"))
    consts = db.query(
        "constants",
        f"SELECT * FROM constants WHERE team_id=?{cond} ORDER BY date DESC, id DESC LIMIT ?",
        (*params, limit),
    )
    if not consts:
        return []
    fixture_ids = tuple(r["fixture_id"] for r in consts)
    marks = ",".join("?" * len(fixture_ids))
    pm_rows = db.query(
        "discreto",
        f"SELECT * FROM processed_matches WHERE equipo_id=? AND fixture_id IN ({marks})",
        (team_id, *fixture_ids),
    )
    pm = {r["fixture_id"]: r for r in pm_rows}
    out = []
    z = lambda v: float(v) if v is not None else 0.0  # noqa: E731
    # Columnas opcionales: la familia Doble Oportunidad (§3.6) la emite el
    # pipeline; si esta constants.db aún no la tiene, se sirve como 0 (racha
    # vacía) sin romper el contrato — se poblará al re-correr la extracción.
    cols = set(consts[0].keys())
    col = lambda c, n: c[n] if n in cols else None  # noqa: E731
    nombres_rival: dict[int, str] = {}
    for c in consts:
        p = pm.get(c["fixture_id"])
        if p:
            es_local = (p["condicion"] or "") == "Local"
            gf, ga = (p["goals_home"], p["goals_away"]) if es_local else (p["goals_away"], p["goals_home"])
            rival_id, rival_nombre = p["rival_id"], p["rival_nombre"]
            liga_id = p["league_id"] or 0
            temporada = p["league_season"] if "league_season" in p.keys() else None
        else:  # fallback si el discretizador va por detrás de constants
            f = db.query_one("sad", FIXTURE_SQL + " WHERE f.id=?", (c["fixture_id"],))
            if not f:
                continue
            es_local = f["home_team_id"] == team_id
            # regla de 90': fulltime_* manda (goals_* incluye la prórroga)
            g90h = f["fulltime_home"] if f["fulltime_home"] is not None else f["goals_home"]
            g90a = f["fulltime_away"] if f["fulltime_away"] is not None else f["goals_away"]
            gf, ga = (g90h, g90a) if es_local else (g90a, g90h)
            rival_id = f["away_team_id"] if es_local else f["home_team_id"]
            rival_nombre = f["away_name"] if es_local else f["home_name"]
            liga_id = f["league_id"] or 0
            temporada = f["league_season"]
        # Nivel del rival CONTINUO (§3.1), el que ponderó el motor. OJO: el
        # pipeline guarda en processed_matches.nivel_rival el BIN 0–9 (feature
        # de ML, §4.1), y servir eso como «nivel» hacía que en producción el
        # reventón comparara un próximo rival continuo (2.3) contra medianas en
        # bins (5). Se recupera exacto de las q de la propia fila
        # (q_goles_anotado = gf·nivel, q_goles_recibido = −ga·nivel) y solo en
        # un 0-0 se lee levels.db a la fecha — el mismo criterio que backfill_kdc.
        # el discretizador deja rival_nombre vacío en algunas ligas (O'Higgins y
        # Cobresal, incidencia 546): el nombre sale de `teams`, una vez por rival
        if not rival_nombre and rival_id:
            if rival_id not in nombres_rival:
                t = db.query_one("sad", "SELECT name FROM teams WHERE id=?", (rival_id,))
                nombres_rival[rival_id] = t["name"] if t else ""
            rival_nombre = nombres_rival[rival_id]
        nivel_rival = _nivel_rival_exacto(c, gf or 0, ga or 0, rival_id)
        # Márgenes (§3.7): 18 columnas opcionales, leídas con degradación elegante.
        # kVicN/kDerN pasan tal cual (no llevan fusión ±) → mismo valor en k y fusion.
        mraw = {
            f"{s}{b}{suf}": z(col(c, f"k_{s}{b}{cs}"))
            for s in ("vic", "der")
            for b in (1, 2, 3)
            for suf, cs in (("", ""), ("Local", "_local"), ("Visita", "_visita"))
        }
        mfus = {"k" + kk[0].upper() + kk[1:]: v for kk, v in mraw.items()}
        out.append(
            {
                "equipoId": team_id,
                "fixtureId": c["fixture_id"],
                "fecha": iso(c["date"]),
                "condicion": "Local" if es_local else "Visita",
                "rivalId": rival_id,
                "rivalNombre": rival_nombre,
                "nivelRival": nivel_rival,
                "ligaId": liga_id,
                "esInternacional": liga_id in INTL_LEAGUE_IDS,
                # la temporada del torneo (2026, o 2025 para una 2025/26 europea):
                # el período «esta temporada» del reventón corta por acá
                "temporada": int(temporada) if temporada is not None else None,
                "golesFavor": gf or 0,
                "golesContra": ga or 0,
                "q": {
                    "local": c["q_local"],
                    "visita": c["q_visita"],
                    "negativo": z(c["q_negativo"]),
                    "golesAnotado": z(c["q_goles_anotado"]),
                    "golesRecibido": z(c["q_goles_recibido"]),
                    "dc": z(col(c, "q_dc")),
                },
                "k": {
                    "positivo": z(c["k_positivo"]),
                    "negativo": z(c["k_negativo"]),
                    "positivoLocal": z(c["k_positivo_local"]),
                    "negativoLocal": z(c["k_negativo_local"]),
                    "positivoVisita": z(c["k_positivo_visita"]),
                    "negativoVisita": z(c["k_negativo_visita"]),
                    "golesAnotado": z(c["k_goles_anotado"]),
                    "golesRecibido": z(c["k_goles_recibido"]),
                    "golesLocalAnotado": z(c["k_goles_local_anotado"]),
                    "golesLocalRecibido": z(c["k_goles_local_recibido"]),
                    "golesVisitaAnotado": z(c["k_goles_visita_anotado"]),
                    "golesVisitaRecibido": z(c["k_goles_visita_recibido"]),
                    # Doble Oportunidad (§3.6): acumuladores no-negativos
                    "dc": z(col(c, "k_dc")),
                    "dcLocal": z(col(c, "k_dc_local")),
                    "dcVisita": z(col(c, "k_dc_visita")),
                    **mraw,  # Márgenes (§3.7)
                },
                # fusión §4.2: k = k⁺ + k⁻ (NULL→0); los k_goles y k_dc pasan tal cual
                "fusion": {
                    "k": z(c["k_positivo"]) + z(c["k_negativo"]),
                    "kLocal": z(c["k_positivo_local"]) + z(c["k_negativo_local"]),
                    "kVisita": z(c["k_positivo_visita"]) + z(c["k_negativo_visita"]),
                    "golesAnotado": z(c["k_goles_anotado"]),
                    "golesRecibido": z(c["k_goles_recibido"]),
                    "golesLocalAnotado": z(c["k_goles_local_anotado"]),
                    "golesLocalRecibido": z(c["k_goles_local_recibido"]),
                    "golesVisitaAnotado": z(c["k_goles_visita_anotado"]),
                    "golesVisitaRecibido": z(c["k_goles_visita_recibido"]),
                    "kDc": z(col(c, "k_dc")),
                    "kDcLocal": z(col(c, "k_dc_local")),
                    "kDcVisita": z(col(c, "k_dc_visita")),
                    **mfus,  # Márgenes (§3.7)
                },
            }
        )
    return out


def constantes_cuota_de(team_id: int) -> list[dict]:
    """Filas de constants_cuota (k_cuota, §3.8) del equipo, en orden cronológico:
    rachas de suma de cuota del 1X2 y de la Doble Oportunidad (1X/12/X2, en la
    perspectiva del equipo). Si la tabla aún no existe (no se corrió
    backfill_cuota) devuelve []."""
    try:
        # tope de seguridad: si hubiera más de 1000 filas se conservan las más recientes
        rows = db.query(
            "constants",
            "SELECT * FROM (SELECT * FROM constants_cuota WHERE team_id=? ORDER BY date DESC, id DESC LIMIT 1000) ORDER BY date, id",
            (team_id,),
        )
    except sqlite3.OperationalError:
        return []
    out = []
    # Columnas opcionales: la Doble Oportunidad (§3.8) la emite el pipeline; si
    # esta constants.db se construyó antes, sus 9 acumuladores y sus 3 cuotas se
    # sirven como 0/null (racha vacía) sin romper el contrato.
    cols = set(rows[0].keys()) if rows else set()
    col = lambda r, n: r[n] if n in cols else None  # noqa: E731
    z = lambda v: float(v) if v is not None else 0.0  # noqa: E731
    for r in rows:
        out.append(
            {
                "equipoId": team_id,
                "fixtureId": r["fixture_id"],
                "fecha": iso(r["date"]),
                "resultado": r["resultado"],
                "esLocal": bool(r["es_local"]),
                "cuota": {
                    "victoria": r["cuota_victoria"], "empate": r["cuota_empate"], "derrota": r["cuota_derrota"],
                    "dc1x": col(r, "cuota_dc1x"), "dc12": col(r, "cuota_dc12"), "dcX2": col(r, "cuota_dcx2"),
                },
                "k": {
                    "victoria": r["k_cuota_victoria"], "victoriaLocal": r["k_cuota_victoria_local"], "victoriaVisita": r["k_cuota_victoria_visita"],
                    "empate": r["k_cuota_empate"], "empateLocal": r["k_cuota_empate_local"], "empateVisita": r["k_cuota_empate_visita"],
                    "derrota": r["k_cuota_derrota"], "derrotaLocal": r["k_cuota_derrota_local"], "derrotaVisita": r["k_cuota_derrota_visita"],
                    "dc1x": z(col(r, "k_cuota_dc1x")), "dc1xLocal": z(col(r, "k_cuota_dc1x_local")), "dc1xVisita": z(col(r, "k_cuota_dc1x_visita")),
                    "dc12": z(col(r, "k_cuota_dc12")), "dc12Local": z(col(r, "k_cuota_dc12_local")), "dc12Visita": z(col(r, "k_cuota_dc12_visita")),
                    "dcX2": z(col(r, "k_cuota_dcx2")), "dcX2Local": z(col(r, "k_cuota_dcx2_local")), "dcX2Visita": z(col(r, "k_cuota_dcx2_visita")),
                },
            }
        )
    return out


def _historia_nivel(team_id: int) -> list[tuple]:
    """La historia con la que el pipeline calculó los niveles del equipo
    (misma selección que `pipeline.leer_fixtures`: terminados con goles de
    los 90', orden date,id): [(fixture_id, date, gf, ga)]."""
    try:
        ajeno, p_ajeno = _sin_ajenos(team_id, alias="")   # el pipeline los saca (1371)
        filas = db.query(
            "sad",
            f"""SELECT id, date, home_team_id, away_team_id,
                      COALESCE(fulltime_home, goals_home) AS gh, COALESCE(fulltime_away, goals_away) AS ga
               FROM fixtures
               WHERE (home_team_id=? OR away_team_id=?)
                 AND (status_short IN ('FT','AET','PEN') OR status_long='Match Finished')
                 AND COALESCE(fulltime_home, goals_home) IS NOT NULL
                 AND COALESCE(fulltime_away, goals_away) IS NOT NULL{ajeno}
               ORDER BY date, id""",
            (team_id, team_id, *p_ajeno),
        )
    except Exception:  # noqa: BLE001 — base sin la tabla: lista vacía, no un 500
        return []
    # sin los duplicados, igual que el pipeline (incidencias 19 y 74)
    from backend.ingesta.pipeline import sin_duplicados
    vivos = {fx[0] for fx in sin_duplicados([(r["id"], r["date"], r["home_team_id"], r["away_team_id"],
                                              r["gh"], r["ga"]) for r in filas])[0]}
    return [(r["id"], r["date"], r["gh"], r["ga"]) if r["home_team_id"] == team_id
            else (r["id"], r["date"], r["ga"], r["gh"]) for r in filas if r["id"] in vivos]


def niveles_de(team_id: int, limit: int, hasta: str | None = None, antes: str | None = None) -> list[dict]:
    return _historia(("niveles", team_id, limit, _corte(hasta), _corte(antes)), lambda: _niveles_de(team_id, limit, hasta, antes))


def _niveles_de(team_id: int, limit: int, hasta: str | None = None, antes: str | None = None) -> list[dict]:
    from backend.ingesta.niveles import desglose_nivel
    cond, params = "", [team_id]
    if hasta:
        cond += " AND date<=?"
        params.append(hasta.replace("T", " ").rstrip("Z"))
    if antes:
        cond += " AND date<?"
        params.append(antes.replace("T", " ").rstrip("Z"))
    rows = db.query(
        "levels",
        f"SELECT fixture_id, date, level FROM team_levels WHERE team_id=?{cond} ORDER BY date DESC, id DESC LIMIT ?",
        (*params, limit),
    )
    # el desglose P + G del nivel (§2.1) se recalcula de la historia y se
    # verifica contra el nivel guardado: si la historia cambió desde que
    # corrió el pipeline (un partido curado), va null antes que inventarlo
    hist = _historia_nivel(team_id) if rows else []
    indice = {fid: i for i, (fid, *_r) in enumerate(hist)}
    out = []
    for r in rows:
        nivel = round(float(r["level"]), 4)
        b, label = level_bin(float(r["level"]))
        desglose = None
        i = indice.get(r["fixture_id"])
        if i is not None:
            d = desglose_nivel(hist, i)
            if d and abs(d["puntos"] + d["goles"] + 1 - nivel) < 1e-3:
                desglose = d
        out.append(
            {
                "equipoId": team_id,
                "fixtureId": r["fixture_id"],
                "fecha": iso(r["date"]),
                "nivel": nivel,
                "bin": b,
                "binEtiqueta": label,
                "desglose": desglose,
            }
        )
    return out


# Mapeo bet_name/value de API-Football → mercados del contrato: vive en
# backend/cuota_mercados.py porque la INGESTA lo usa para no guardar lo que
# ninguna pantalla lee (y esa fue la razón de una sad.db de 30 GB).
from backend.cuota_mercados import _BETS_FUERA, cuota_key, sin_dc_incoherente, historial_util, sin_incoherentes  # noqa: E402,F401


# ---------------------------------------------------------------------------
# endpoints
# ---------------------------------------------------------------------------


@app.get(API + "/health")
def health():
    db_ok = True
    last_run = None
    try:
        for name in db.DB_FILES:
            db.query_one(name, "SELECT 1")
        row = db.query_one("discreto", "SELECT MAX(processed_at) AS m FROM processed_matches")
        last_run = iso(row["m"]) if row and row["m"] else None
    except Exception:  # noqa: BLE001 — una base que no responde se informa en /health (db_ok false), no revienta
        db_ok = False
    # ¿ESTÁ LA CLAVE DE JEV? Sin esto, la única forma de saberlo era hacer un
    # depósito y leer el recibo. Dice si está y en qué modo corre el revisor;
    # nunca la clave. Probarla de verdad es /analisis/jev/ping (maestro).
    from backend.analisis import coherencia as _coh, jev as _jev
    # QUÉ COMMIT CORRE (27/10/2026): el mantenimiento cierra una incidencia como
    # resuelta solo cuando producción ya tiene el merge; Railway lo da en
    # RAILWAY_GIT_COMMIT_SHA en los despliegues desde GitHub. "" = no se sabe.
    commit = (os.environ.get("RAILWAY_GIT_COMMIT_SHA") or os.environ.get("SAD_COMMIT") or "").strip()
    return {"status": "ok" if db_ok else "degraded", "version": app.version, "dbOk": db_ok, "commit": commit,
            "lastPipelineRun": last_run,
            "jev": {"disponible": _jev.disponible(), "modo": _coh.modo(), "modelo": _jev.MODELO,
                    "via": _jev.via(), "oficial": _jev.oficial()}}


def _norm(s: str) -> str:
    return normalizar(s)


@lru_cache(maxsize=2)
def _equipos_norm(bucket: int) -> tuple[tuple[int, str, str | None, str], ...]:
    # caché por minuto: evita escanear y normalizar toda la tabla en cada búsqueda
    return tuple((r["id"], r["name"], r["logo"], _norm(r["name"])) for r in db.query("sad", "SELECT id, name, logo FROM teams"))


@app.get(API + "/equipos")
def buscar_equipos(buscar: str = Query(min_length=2, max_length=60), limit: int = Query(default=10, ge=1, le=25)):
    """Búsqueda inteligente: sin tildes ni mayúsculas; ranking
    prefijo > inicio de palabra > contiene."""
    q = _norm(buscar)
    scored = []
    for tid, nombre, logo, n in _equipos_norm(int(time.monotonic() // 60)):
        if q in n:
            rank = 0 if n.startswith(q) else 1 if any(w.startswith(q) for w in n.split()) else 2
            scored.append((rank, len(n), tid, nombre, logo))
    scored.sort()
    return [equipo_dto(tid, nombre, logo) for _, __, tid, nombre, logo in scored[:limit]]


@app.get(API + "/fixtures")
def fixtures(
    fecha: date_t | None = None,
    desde: date_t | None = None,
    estado: Literal["programado", "en_vivo", "finalizado"] | None = None,
    orden: Literal["asc", "desc"] = "desc",
    ligaId: int | None = None,
    temporada: int | None = None,
    equipoId: int | None = None,
    rivalId: int | None = None,
    # tope 500: un día con amistosos de clubes globales supera los 200 partidos
    limit: int = Query(default=50, ge=1, le=500),
):
    if rivalId is not None and equipoId is None:
        raise HTTPException(status_code=422, detail="rivalId requiere equipoId")
    cond, params = [], []
    if fecha:
        # rango en vez de date(f.date)=? para poder usar el índice sobre f.date
        cond.append("f.date >= ? AND f.date < ?")
        params.extend([fecha.isoformat(), (fecha + timedelta(days=1)).isoformat()])
    if desde:
        cond.append("f.date >= ?")
        params.append(desde.isoformat())
    if estado:
        sql, extra = estado_sql(estado)
        cond.append(sql)
        params.extend(extra)
    if ligaId is not None:
        cond.append("f.league_id=?")
        params.append(ligaId)
    if temporada is not None:
        cond.append("f.league_season=?")
        params.append(temporada)
    if equipoId is not None and rivalId is not None:
        cond.append("((f.home_team_id=? AND f.away_team_id=?) OR (f.home_team_id=? AND f.away_team_id=?))")
        params.extend([equipoId, rivalId, rivalId, equipoId])
    elif equipoId is not None:
        # los partidos del homónimo con el id cruzado no son del equipo (1371)
        ajeno, p_ajeno = _sin_ajenos(equipoId)
        cond.append("(f.home_team_id=? OR f.away_team_id=?)" + ajeno)
        params.extend([equipoId, equipoId, *p_ajeno])
    where = (" WHERE " + " AND ".join(cond)) if cond else ""
    orden_sql = "ASC" if orden == "asc" else "DESC"
    rows = db.query("sad", FIXTURE_SQL + where + f" ORDER BY f.date {orden_sql} LIMIT ?", (*params, limit))
    return [fixture_dto(r) for r in rows]


@app.get(API + "/fixtures/{fixture_id}")
def fixture(fixture_id: int):
    return fixture_dto(get_fixture(fixture_id))


def _fecha_antes_de(antes_de: int | None) -> str | None:
    """Vista «al día del partido»: la fecha del fixture, para cortar la historia
    ESTRICTAMENTE antes de él (docs/REVENTON.md §9). 404 si no existe."""
    if antes_de is None:
        return None
    return iso(get_fixture(antes_de)["date"])


@app.get(API + "/niveles/{equipo_id}")
def niveles(equipo_id: int, limit: int = Query(default=50, ge=1, le=500), antesDe: int | None = None):
    return niveles_de(equipo_id, limit, antes=_fecha_antes_de(antesDe))


@app.get(API + "/constantes/{equipo_id}")
def constantes(equipo_id: int, limit: int = Query(default=50, ge=1, le=500), antesDe: int | None = None):
    """`antesDe=<fixtureId>`: solo las filas anteriores a ese partido (sin el
    propio partido): lo que el motor sabía ese día, para releer un análisis
    pasado sin el resultado a la vista."""
    return constantes_de(equipo_id, limit, antes=_fecha_antes_de(antesDe))


@app.get(API + "/constantes-cuota/{equipo_id}")
def constantes_cuota(equipo_id: int):
    """k_cuota (§3.8): rachas de suma de cuota del 1X2 y de la Doble
    Oportunidad (1X/12/X2), solo 2026. La tabla
    constants_cuota se reconstruye en cada corrida del pipeline (y también con
    backend/backfill_cuota, que además puede inyectar cuotas sintéticas).
    Favorito y tapado (ROADMAP_BURBUJAS §3) se DERIVAN al leer: la cuota 1X2
    de cada fila + el nivel del rival de /constantes."""
    filas = constantes_cuota_de(equipo_id)
    if not filas:
        return filas
    from backend.cuota_engine import favorito_tapado
    niveles = {c["fixtureId"]: c.get("nivelRival") for c in constantes_de(equipo_id, 1000)
               if c.get("nivelRival") is not None}
    ft = favorito_tapado([{"fixtureId": r["fixtureId"], "esLocal": r["esLocal"], "resultado": r["resultado"],
                           "cuotaV": r["cuota"]["victoria"], "cuotaE": r["cuota"]["empate"],
                           "cuotaD": r["cuota"]["derrota"]} for r in filas], niveles)
    for r, x in zip(filas, ft):
        r["favorito"] = x["rol"]
        r["nivelRival"] = niveles.get(r["fixtureId"])
        r["k"].update(x["k"])
    return filas


@app.get(API + "/predicciones/{fixture_id}")
def prediccion(fixture_id: int):
    from backend.analisis import unxdos_motor
    f = get_fixture(fixture_id)
    fecha = iso(f["date"])
    local = gap_equipo(f["home_team_id"], fecha)
    local.update(contexto_calendario(f["home_team_id"], f, local))
    visitante = gap_equipo(f["away_team_id"], fecha)
    visitante.update(contexto_calendario(f["away_team_id"], f, visitante))
    gap_diff = None
    if local["gap"] is not None and visitante["gap"] is not None:
        gap_diff = round(local["gap"] - visitante["gap"], 4)
    gap_diff_adj = None
    if local["gapAjustado"] is not None and visitante["gapAjustado"] is not None:
        gap_diff_adj = round(local["gapAjustado"] - visitante["gapAjustado"], 4)
    # de qué partidos está hecho el nivel de cada uno (amistosos, internacionales):
    # dato contado, no corrige μ (incidencia 860)
    from backend.analisis import ventana_nivel
    local["ventanaNivel"] = ventana_nivel.composicion(f["home_team_id"], fecha)
    visitante["ventanaNivel"] = ventana_nivel.composicion(f["away_team_id"], fecha)
    return {
        "fixtureId": fixture_id,
        "local": local,
        "visitante": visitante,
        "gapDiff": gap_diff,
        "gapDiffAjustado": gap_diff_adj,
        "fiabilidadMu": fiabilidad_mu_fixture(f, {"local": local["ventanaNivel"],
                                                  "visitante": visitante["ventanaNivel"]}),
        # la fuente «motor» del pronóstico en la escala del 1X2 (μ son puntos:
        # no se meten en un Poisson). docs/MOTOR_SAD_EXTRACCION.md §5.6
        "unXDos": unxdos_motor.del_partido(local.get("muPartido"), visitante.get("muPartido")),
        "generadoEn": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


@app.get(API + "/analisis-prepartido/{fixture_id}")
def analisis_prepartido(fixture_id: int):
    f = get_fixture(fixture_id)
    home_id, away_id = f["home_team_id"], f["away_team_id"]
    # foto a la fecha del fixture: para partidos pasados el análisis usa el
    # estado del motor de ese momento, no el actual (igual que /predicciones)
    fecha = iso(f["date"])
    niveles_h = niveles_de(home_id, 1, hasta=fecha)
    niveles_a = niveles_de(away_id, 1, hasta=fecha)
    const_h = constantes_de(home_id, 1, hasta=fecha)
    const_a = constantes_de(away_id, 1, hasta=fecha)
    pred = prediccion(fixture_id)

    def nv(rows, team_id):
        if rows:
            return rows[0]
        b, label = level_bin(0.5)
        return {"equipoId": team_id, "fixtureId": 0, "fecha": "", "nivel": 0.5, "bin": b, "binEtiqueta": label}

    nh, na = nv(niveles_h, home_id), nv(niveles_a, away_id)
    dir_ = lambda g: (  # noqa: E731
        "tiende a mejorar" if g["tendencia"] == "mejora" else "tiende a empeorar" if g["tendencia"] == "empeora" else "en equilibrio"
    )
    resumen = (
        f"{f['home_name']} (nivel {nh['nivel']:.2f}, {nh['binEtiqueta']}) recibe a "
        f"{f['away_name']} (nivel {na['nivel']:.2f}, {na['binEtiqueta']}). "
        f"Regresión al nivel: local {dir_(pred['local'])}, visitante {dir_(pred['visitante'])}."
    )
    return {
        "fixtureId": fixture_id,
        "niveles": {"local": nh, "visitante": na},
        "constantes": {"local": const_h[0] if const_h else None, "visitante": const_a[0] if const_a else None},
        "prediccion": pred,
        "resumen": resumen,
    }


@app.get(API + "/equipos/{equipo_id}/stats")
def equipo_stats(equipo_id: int):
    """Stats de temporada calculadas de los fixtures terminados (siempre al día).
    xG/posesión/tiros/córners salen de las stats por partido ya ingestadas
    (`ficha_tactica.promedios_avanzados`): últimos partidos con ficha, cada
    promedio con su muestra en `avanzadas.n`; sin ficha, null (no un cero)."""
    team = db.query_one("sad", "SELECT id, name FROM teams WHERE id=?", (equipo_id,))
    if not team:
        raise HTTPException(404, f"equipo {equipo_id} no existe")
    ajeno, p_ajeno = _sin_ajenos(equipo_id)
    rows = db.query(
        "sad",
        f"""SELECT f.home_team_id, {_G90_H} AS goals_home, {_G90_A} AS goals_away
           FROM fixtures f
           WHERE (f.home_team_id=? OR f.away_team_id=?)
             AND {_FIN90_SQL}
             AND {_G90_H} IS NOT NULL AND {_G90_A} IS NOT NULL{ajeno}
           ORDER BY f.date DESC LIMIT 2000""",
        (equipo_id, equipo_id, *p_ajeno),
    )
    pts = gf_tot = gc_tot = 0
    forma = []
    for i, r in enumerate(rows):
        gf, ga = (r["goals_home"], r["goals_away"]) if r["home_team_id"] == equipo_id else (r["goals_away"], r["goals_home"])
        res = "W" if gf > ga else "D" if gf == ga else "L"
        pts += 3 if res == "W" else 1 if res == "D" else 0
        gf_tot += gf
        gc_tot += ga
        if i < RECENT_WINDOW:
            forma.append(res)  # más reciente primero
    pj = len(rows)
    from backend.ficha_tactica import VENTANA_AVANZADAS, promedios_avanzados
    av = promedios_avanzados(equipo_id)
    return {
        "equipoId": equipo_id,
        "nombre": team["name"],
        "partidosJugados": pj,
        "puntos": pts,
        "forma": forma,
        "golesFavorProm": round(gf_tot / pj, 2) if pj else 0,
        "golesContraProm": round(gc_tot / pj, 2) if pj else 0,
        "xgProm": av["xg"],
        "xgContraProm": av["xgContra"],
        "posesionProm": av["posesion"],
        "tirosPuertaProm": av["tirosPuerta"],
        "cornersProm": av["corners"],
        "avanzadas": {"partidos": av["partidos"], "ventana": VENTANA_AVANZADAS, "n": av["n"]},
        # LO DE ARRIBA ES TODA LA HISTORIA DE LA BASE (Orense 230 partidos, Delfín
        # 292: incidencias 520 y 539). Lo de la TEMPORADA en su liga doméstica va
        # aparte: puntos por partido (el E2 del EFE) y posición en la tabla del año
        "temporada": _stats_temporada(equipo_id),
    }


def _stats_temporada(equipo_id: int) -> dict | None:
    """La temporada en curso en su liga doméstica (`escala.base_de`): partidos,
    puntos, puntos por partido, goles y la posición en la tabla del año.
    None si no tiene liga doméstica en la base (solo copas o equipo nuevo)."""
    from backend.analisis import escala
    try:
        b = escala.base_de(equipo_id, None)
    except Exception:  # noqa: BLE001 — sin la base no hay temporada que dar
        return None
    if not b or not b.get("id"):
        return None
    ult = db.query_one("sad", "SELECT MAX(league_season) AS s FROM fixtures WHERE league_id=? "
                              "AND (home_team_id=? OR away_team_id=?)", (b["id"], equipo_id, equipo_id))
    season = ult["s"] if ult else None
    if season is None:
        return None
    rows = db.query(
        "sad",
        f"""SELECT f.home_team_id, {_G90_H} AS goals_home, {_G90_A} AS goals_away FROM fixtures f
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.league_id=? AND f.league_season=?
              AND {_FIN_TABLA_SQL} AND {_G90_H} IS NOT NULL AND {_G90_A} IS NOT NULL""",
        (equipo_id, equipo_id, b["id"], season),
    )
    pts = gf_t = gc_t = 0
    for r in rows:
        gf, ga = (r["goals_home"], r["goals_away"]) if r["home_team_id"] == equipo_id else (r["goals_away"], r["goals_home"])
        pts += 3 if gf > ga else 1 if gf == ga else 0
        gf_t += gf
        gc_t += ga
    pj = len(rows)
    posicion = None
    try:
        posicion = next((x["posicion"] for x in standings(b["id"], season, None) if x["equipoId"] == equipo_id), None)
    except Exception:  # noqa: BLE001 — sin tabla, sin posición
        posicion = None
    return {"ligaId": b["id"], "liga": b.get("nombre"), "temporada": season, "partidosJugados": pj,
            "puntos": pts, "puntosPorPartido": round(pts / pj, 2) if pj else None,
            "golesFavor": gf_t, "golesContra": gc_t, "posicion": posicion,
            "nota": "tabla del año de la liga doméstica; en torneos cortos (Apertura/Clausura) la fase va en /ligas/{id}/standings?fase="}


# Ingesta de plantilla BAJO DEMANDA: al entrar a un equipo sin datos de
# jugadores se lanza en segundo plano backend.ingesta.jugadores --equipo
# (mismo patrón de subprocesos que la ingesta programada: el HTTP sigue siendo
# de solo lectura, quien escribe es la capa de ingesta). Dedupe en memoria por
# equipo; SAD_PLANTILLA_ONDEMAND=0 la apaga. La UI sondea hasta que llega.
_plantillas_en_curso: set[int] = set()
_plantillas_lock = threading.Lock()


def _ondemand_activo() -> bool:
    return os.environ.get("SAD_PLANTILLA_ONDEMAND", "1").strip().lower() not in ("0", "false", "no")


def _lanzar_ingesta_plantilla(equipo_id: int) -> bool:
    """True si la ingesta del equipo quedó lanzada (o ya estaba en curso)."""
    if not _ondemand_activo():
        return False
    try:  # sin API_FOOTBALL_KEY (p. ej. demo local) no hay nada que lanzar
        from backend.ingesta.extractor import leer_clave
        leer_clave()
    except BaseException:  # noqa: BLE001 — sin API_FOOTBALL_KEY leer_clave sale con SystemExit: no hay clave
        return False
    with _plantillas_lock:
        if equipo_id in _plantillas_en_curso:
            return True
        _plantillas_en_curso.add(equipo_id)
    # temporada: la del último fixture conocido del equipo (torneos de año
    # cruzado incluidos); fallback al año en curso
    row = db.query_one(
        "sad",
        "SELECT league_season FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
        "AND league_season IS NOT NULL ORDER BY date DESC LIMIT 1",
        (equipo_id, equipo_id),
    )
    temporada = row["league_season"] if row else datetime.now(timezone.utc).year
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}

    def _trabajo() -> None:
        try:
            print(f"[jugadores] ingesta on-demand equipo {equipo_id} t{temporada}", flush=True)
            subprocess.run(
                [sys.executable, "-u", "-m", "backend.ingesta.jugadores",
                 "--equipo", str(equipo_id), "--temporada", str(temporada)],
                cwd=db.BASE_DIR, env=env,
            )
        finally:
            with _plantillas_lock:
                _plantillas_en_curso.discard(equipo_id)

    threading.Thread(target=_trabajo, daemon=True, name=f"plantilla-{equipo_id}").start()
    return True


@app.get(API + "/equipos/{equipo_id}/plantilla")
def equipo_plantilla(equipo_id: int, request: Request):
    """Plantilla con indicadores (docs/JUGADORES.md): por-90 con encogimiento,
    dependencia HHI, bajas, traspasos, DT. Calculado en lectura de las tablas
    de jugadores de sad.db (backend.ingesta.jugadores); sin ingesta aún,
    jugadores=[] + ingesta on-demand lanzada en segundo plano (ingestaLanzada
    avisa a la UI para sondear) — nada se inventa."""
    team = db.query_one("sad", "SELECT id, name FROM teams WHERE id=?", (equipo_id,))
    if not team:
        raise HTTPException(404, f"equipo {equipo_id} no existe")
    from backend import jugadores as jug
    p = jug.plantilla_de(equipo_id)
    p["nombre"] = team["name"]
    # la ingesta on-demand gasta cuota de API-Football: con el token de la web
    # (solo lectura) no se lanza; sin auth configurada (local) o con la
    # maestra, sí
    puede_lanzar = not API_TOKEN or getattr(request.state, "maestro", False)
    p["ingestaLanzada"] = False if p["jugadores"] or not puede_lanzar else _lanzar_ingesta_plantilla(equipo_id)
    return p


@app.get(API + "/equipos/{equipo_id}/calendario")
def equipo_calendario(equipo_id: int, n: int = Query(default=4, ge=1, le=10)):
    """Calendario SAD: los próximos partidos con el mapa de rivales del bloque G
    (etiquetas del protocolo EFE) calculado de sad.db, cada etiqueta con el dato
    que la sostiene. Cero requests y cero tokens: esto lo deducía el modelo."""
    team = db.query_one("sad", "SELECT id FROM teams WHERE id=?", (equipo_id,))
    if not team:
        raise HTTPException(404, f"equipo {equipo_id} no existe")
    from backend import calendario as cal
    return cal.calendario_de(equipo_id, n)


@app.get(API + "/equipos/{equipo_id}/historia")
def equipo_historia(equipo_id: int, limite: int = Query(default=30, ge=1, le=200)):
    """La historia escrita del equipo por su especialista, lo más nuevo primero.
    `especialista` false = el equipo no tiene: la lista sale vacía."""
    from backend.analisis import especialista
    return especialista.historia(equipo_id, limite)


@app.get(API + "/equipos/{equipo_id}/burbujas")
def equipo_burbujas(equipo_id: int, antesDe: int | None = None, proximo: int | None = None):
    """Reventón de la burbuja (docs/REVENTON.md): cuándo la K de resultado del
    equipo suele volver a cero. Todo sale de la base —constantes, niveles,
    calendario y plantilla— y se calcula en backend/analisis/burbuja.py.
    Es una guía con sus motivos, no una probabilidad; lo que no está en la
    base (dueños, organización) viaja declarado en sinDato. 0 requests, 0
    tokens: la plantilla se LEE, no se lanza su ingesta desde acá."""
    team = db.query_one("sad", "SELECT id, name FROM teams WHERE id=?", (equipo_id,))
    if not team:
        raise HTTPException(404, f"equipo {equipo_id} no existe")
    from backend import calendario as cal, jugadores as jug
    from backend.analisis import burbuja
    # Vista «al día del partido» (antesDe): la historia se corta ESTRICTAMENTE
    # antes de ese fixture y ese fixture hace de próximo — la misma
    # construcción anti-hindsight del backtest, para releer un análisis pasado
    # sin el resultado a la vista.
    antes = _fecha_antes_de(antesDe)
    filas = list(reversed(constantes_de(equipo_id, 500, antes=antes)))  # el contrato entrega desc; el análisis va cronológico
    nv = niveles_de(equipo_id, 1, antes=antes)
    nivel, bin_ = (nv[0]["nivel"], nv[0]["bin"]) if nv else (0.5, level_bin(0.5)[0])
    # `proximo=<fixtureId>`: ESE partido hace de próximo, con la historia entera.
    # Sin él, el próximo sale del calendario del equipo, y si en la base quedó
    # un fixture viejo sin marcar, se elige ese: al Betis le salió un rival que
    # no era ni el del partido ni ninguno de sus dos siguientes. Cowork analiza
    # un fixture concreto, así que pide ese.
    fx_prox = antesDe if antesDe is not None else proximo
    prox = None
    if fx_prox is not None:
        f = get_fixture(fx_prox)
        if equipo_id not in (f["home_team_id"], f["away_team_id"]):
            raise HTTPException(400, f"el equipo {equipo_id} no juega el fixture {fx_prox}")
        es_local = f["home_team_id"] == equipo_id
        rid = f["away_team_id"] if es_local else f["home_team_id"]
        nr = niveles_de(rid, 1, antes=antes)
        prox = {
            "fixtureId": f["id"], "fecha": str(f["date"])[:10], "rivalId": rid,
            "rival": f["away_name"] if es_local else f["home_name"],
            "condicion": "L" if es_local else "V",
            "nivelRival": nr[0]["nivel"] if nr else 1.0,
        }
    else:
        proximos = cal.calendario_de(equipo_id, 1)
        if proximos:
            p = proximos[0]
            nr = niveles_de(p["rivalId"], 1)
            prox = {
                "fixtureId": p["fixtureId"], "fecha": p["fecha"], "rivalId": p["rivalId"], "rival": p["rival"],
                "condicion": p["condicion"],
                # sin niveles del rival, el motor pondera con 1.0 (§3.1): misma regla
                "nivelRival": nr[0]["nivel"] if nr else 1.0,
            }
    r = burbuja.analizar(
        filas, equipo_id=equipo_id, nivel=nivel, bin_=bin_, proximo=prox,
        # en la vista al día del partido la plantilla de HOY no es la de entonces:
        # va sin dato (la confianza no pasa de media) en vez de fingir estabilidad
        plantilla=None if antesDe is not None else jug.plantilla_de(equipo_id),
        hoy=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        nombre=team["name"],
    )
    # LAS OTRAS BURBUJAS (doble oportunidad, márgenes, goles), contadas para la
    # narrativa: descripción sin puntos (REVENTON §15) y el perfil de doble
    # oportunidad por condición, que sí agrega al 1X2 (§15.1)
    from backend.analisis import familias as _familias
    r["otrasFamilias"] = _familias.describir(filas, prox["condicion"] if prox else None, team["name"])
    # LA ESPINA DE LA TARJETA por familia: el movimiento más probable de la guía
    # calibrada, dicho como resultado del equipo (positiva · cero · negativa)
    from backend.analisis import burbuja as _burbuja
    for _fam in (r.get("familias") or {}).values():
        _rg = _fam.get("riesgo") or {}
        _fam["espinaTarjeta"] = _burbuja.espina_tarjeta(((_fam.get("actual") or {}).get("signo")),
                                                        _rg.get("movimiento"))
        if _fam["espinaTarjeta"] is None:
            _fam["sinTarjeta"] = _burbuja.sin_tarjeta(_fam)   # el porqué del null (866)
    # LA ESCALA DEL RIVAL (copas, ascendidos): el riesgo compara su nivel con
    # los rivales que reventaron las burbujas en la liga del equipo; si el
    # rival viene de otra base, se dice y se trae lo que sí compara.
    if prox:
        from backend.analisis import escala
        try:
            cerrados, _, _ = burbuja.episodios(filas, "total")
            _f = db.query_one("sad", "SELECT league_id FROM fixtures WHERE id=?", (prox["fixtureId"],))
            liga_px = _f["league_id"] if _f else None
            r["escala"] = {**escala.entre(equipo_id, prox["rivalId"], prox["fecha"], liga_px),
                           "historial": escala.historial(equipo_id, filas, {c["fixtureId"] for c in cerrados})}
            _hist = escala.historia_otra_categoria(filas, (escala.base_de(equipo_id, prox["fecha"]) or {}).get("id"))
            if _hist:
                r["escala"]["historiaOtraCategoria"] = _hist
        except Exception as e:  # noqa: BLE001 — se declara, no tumba la tarjeta
            r["escala"] = {"relacion": "sin dato", "comparable": True, "nota": f"no se pudo calcular: {e}"}
        # LA ESCALA MUEVE LA CONFIANZA, NUNCA EL RIESGO (la misma regla que la
        # estabilidad): con el rival o la historia en otra categoría los puntos
        # comparan cosas distintas. Elversberg ascendido salió MUY ALTO tres
        # semanas seguidas con confianza «media» y fue 1 de 3 (14/10/2026).
        escala.bajar_confianza(r.get("familias") or {}, r["escala"])
        # y la MARCA donde se lee: rival, tarjeta de la espina y perfil DC
        # (decisión del usuario, 22/10/2026: se marca, no se mueve ningún número)
        escala.marcar(r.get("familias") or {}, r["escala"])
        escala.marcar_perfil(r.get("otrasFamilias"), r["escala"])
    # CUÁNTO SEPARA EL RIESGO EN SU LIGA (29/10/2026): medido liga por liga; no
    # mueve los puntos, dice cuánto pesar la guía (backend/analisis/separacion_liga.py)
    from backend.analisis import escala as _escala, separacion_liga
    try:
        _base = _escala.base_de(equipo_id, prox["fecha"] if prox else None)
    except Exception:  # noqa: BLE001 — sin base, «sin medir», no un error
        _base = None
    # si el próximo es de una competición medida (copa, o la liga a la que subió
    # un ascendido: 869), manda la separación de esa competición
    _lc = None
    if prox:
        _fx_copa = db.query_one("sad", "SELECT league_id FROM fixtures WHERE id=?", (prox["fixtureId"],))
        _lc = _fx_copa["league_id"] if _fx_copa else None
    r["separacionLiga"] = separacion_liga.del_partido((_base or {}).get("id"), (_base or {}).get("nombre"),
                                                      _lc, liga_meta(_lc).get("nombre") if _lc else None)
    # LOS GOLES ACOTADOS contra el próximo rival (REVENTON §17, 30/10/2026):
    # cuánto mete y cuánto recibe, en un intervalo con su probabilidad. Lectura
    # del marcador, no señal de apuesta; con la historia anterior al partido.
    if prox:
        from backend.analisis import goles as _goles, ventana_nivel as _vn
        try:
            _fx_g = get_fixture(prox["fixtureId"])
            # la ventana del nivel de cada lado, leída UNA vez: marca el rival
            # del reventón (1104) y los goles acotados (1108); no mueve puntos
            _fecha_g = iso(_fx_g["date"])
            _comps = {"local": _vn.composicion(_fx_g["home_team_id"], _fecha_g),
                      "visitante": _vn.composicion(_fx_g["away_team_id"], _fecha_g)}
            _es_local = _fx_g["home_team_id"] == equipo_id
            _vn.marcar_rival(r.get("familias") or {}, _comps["local" if _es_local else "visitante"],
                             _comps["visitante" if _es_local else "local"])
            r["golesAcotados"] = _goles.desde_equipo(_goles.acotar_fixture(_fx_g, _comps), _es_local)
        except Exception as e:  # noqa: BLE001 — se declara, no tumba la tarjeta
            r["golesAcotados"] = {"sinDato": f"no se pudo calcular: {e}"}
    if antesDe is not None:
        r["estabilidad"]["motivos"] = [
            "vista al día del partido: la plantilla de hoy no es la de entonces y no se usa; "
            "la estabilidad de ese día no está guardada"]
        r["vistaAlDia"] = {"fixtureId": antesDe, "fecha": prox["fecha"] if prox else None}
    return r


@app.get(API + "/analisis/burbujas/backtest")
def burbujas_backtest(padron: bool = True, horizonte: int = Query(default=1, ge=1, le=5),
                      muestra: int = Query(default=0, ge=0, le=2000), liga: int | None = None,
                      minFilas: int = Query(default=12, ge=10, le=200), calibrar: bool = False,
                      lecciones: bool = False):
    """Backtest hacia atrás del reventón (docs/REVENTON.md §8) sobre las .db
    del servidor, donde viven los datos reales. Token maestro: NO está en la
    lista de permitidos de Cowork porque no es un dato del parte, es
    calibración de la guía. 0 requests, 0 tokens; tarda segundos-minutos
    según el padrón (usar `muestra` para acotar). `calibrar=true` añade la
    regresión logística sobre las señales y la tabla de puntos propuesta."""
    # EN SUBPROCESO, NO EN EL PROCESO WEB. El backtest carga las constantes de
    # todos los equipos del padrón (171k burbujas) y Python no devuelve al
    # sistema la memoria de ese pico: tras la calibración del 16/09 el backend
    # quedó plano en 7 GB de RAM, y Railway cobra ese tamaño cada hora del mes
    # (22,63 de los 24,69 dólares de septiembre eran memoria con la CPU casi
    # en cero). Un subproceso muere al terminar y se lleva todo. Igual que la
    # ingesta; y con SAD_SIN_HILOS para que ese proceso no arranque a su vez
    # ingestas ni backfills al importar backend.app.
    import tempfile
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "PYTHONPATH": raiz, "PYTHONUTF8": "1", "SAD_SIN_HILOS": "1"}
    args = [sys.executable, "-m", "backend.backtest_burbuja", "--horizonte", str(horizonte),
            "--muestra", str(muestra), "--min-filas", str(minFilas)]
    if padron:
        args.append("--padron")
    if liga is not None:
        args += ["--liga", str(liga)]
    if calibrar:
        args.append("--calibrar")
    if lecciones:
        args.append("--lecciones")
    fd, salida = tempfile.mkstemp(prefix="sad_backtest_", suffix=".json")
    os.close(fd)
    try:
        proc = subprocess.run(args + ["--json", salida], cwd=db.BASE_DIR, env=env,
                              capture_output=True, text=True, timeout=1800)
        if proc.returncode != 0:
            # Un «Internal Server Error» de 21 bytes no dice nada a quien corre la
            # calibración desde su PC: van las últimas líneas de la traza. Ya pasó
            # una vez: el backtest corrió mientras la ingesta regeneraba las bases.
            traza = [l.strip() for l in (proc.stderr or "").strip().splitlines()[-4:]]
            raise HTTPException(500, detail={
                "error": f"el backtest terminó con código {proc.returncode}",
                "donde": traza,
                "pista": "si la ingesta acaba de correr (lastPipelineRun reciente en /health), las bases "
                         "derivadas pueden estar regenerándose: reintentá en unos minutos",
            })
        with open(salida, encoding="utf-8") as f:
            return json.load(f)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, detail={"error": "el backtest superó los 30 minutos",
                                         "pista": "acotá con `muestra` o `liga`"})
    finally:
        try:
            os.remove(salida)
        except OSError:
            pass


@app.get(API + "/fixtures/{fixture_id}/ficha")
def fixture_ficha(fixture_id: int):
    """Ficha de partido (docs/JUGADORES.md): plantillas con indicadores +
    congestión de calendario de AMBOS equipos. Es el puente con los skills
    (EFE/DTP/timeline): JSON determinista calculado por código."""
    from backend import jugadores as jug
    ficha = jug.ficha_partido(fixture_id)
    if not ficha:
        raise HTTPException(404, f"fixture {fixture_id} no existe")
    return ficha


@app.get(API + "/ligas/{liga_id}")
def liga(liga_id: int, temporada: int | None = None):
    """Metadatos de la liga (nombre, país, logo, bandera, temporadas capturadas
    y fases del torneo —Apertura/Clausura/…— de la temporada pedida)."""
    meta = liga_meta(liga_id)
    if meta["pais"] is None and meta["logo"] is None and meta["nombre"] == f"Liga {liga_id}":
        raise HTTPException(404, f"liga {liga_id} no existe")
    rows = db.query(
        "sad",
        "SELECT DISTINCT league_season AS s FROM fixtures WHERE league_id=? AND league_season IS NOT NULL ORDER BY s DESC",
        (liga_id,),
    )
    temporadas = [r["s"] for r in rows]
    temp = temporada if temporada is not None else (temporadas[0] if temporadas else None)
    return {"id": liga_id, **meta, "temporadas": temporadas, "fases": _fases_liga(liga_id, temp),
            "faseTabla": fase_tabla_defecto(liga_id, temp)}


@app.get(API + "/ligas/{liga_id}/standings")
def standings(liga_id: int, temporada: int | None = None, fase: str | None = None):
    """Tabla de posiciones calculada de los fixtures terminados de la liga.
    Con `fase` (Apertura/Clausura/… según la región) solo cuentan los partidos
    de esa fase —cada torneo corto arranca de cero—; sin ella, la tabla del año."""
    return tabla_posiciones(liga_id, temporada, fase)


def tabla_posiciones(liga_id: int, temporada: int | None = None, fase: str | None = None,
                     antes: str | None = None):
    """La tabla; con `antes` (ISO), solo con los partidos ESTRICTAMENTE
    anteriores: la vista «al día del partido» del timeline de un parte (el
    del City–PSG mostraba la tabla con la victoria de ese mismo partido)."""
    if temporada is None:
        row = db.query_one("sad", "SELECT MAX(league_season) AS s FROM fixtures WHERE league_id=?", (liga_id,))
        temporada = row["s"] if row and row["s"] is not None else 0
    # sin fase, un torneo internacional cuenta su fase liga o de grupos, no la mezcla (1571)
    defecto = set(fases_tabla_defecto(liga_id, temporada)) if fase is None else set()

    def en_fase(ronda) -> bool:
        if fase is not None:
            return _fase_de_round(ronda) == fase
        return not defecto or _fase_de_round(ronda) in defecto
    rows = db.query(
        "sad",
        f"""SELECT f.home_team_id, f.away_team_id, {_G90_H} AS goals_home, {_G90_A} AS goals_away,
                  f.league_round AS ronda, ht.name AS home_name, at.name AS away_name
           FROM fixtures f
           JOIN teams ht ON ht.id=f.home_team_id JOIN teams at ON at.id=f.away_team_id
           WHERE f.league_id=? AND f.league_season=? AND {_FIN_TABLA_SQL}
             AND {_G90_H} IS NOT NULL AND {_G90_A} IS NOT NULL
             AND (? IS NULL OR f.date < ?)
           LIMIT 5000""",
        (liga_id, temporada, antes, antes),
    )
    acc: dict[int, dict] = {}

    def upsert(tid, nombre, gf, ga):
        e = acc.setdefault(tid, {"equipoId": tid, "nombre": nombre, "puntos": 0, "partidosJugados": 0, "golesFavor": 0, "golesContra": 0})
        e["partidosJugados"] += 1
        e["golesFavor"] += gf
        e["golesContra"] += ga
        e["puntos"] += 3 if gf > ga else 1 if gf == ga else 0
        e["_ganados"] = e.get("_ganados", 0) + (1 if gf > ga else 0)

    for r in rows:
        if not en_fase(r["ronda"]):
            continue
        upsert(r["home_team_id"], r["home_name"], r["goals_home"], r["goals_away"])
        upsert(r["away_team_id"], r["away_name"], r["goals_away"], r["goals_home"])
    # LIGA COMPLETA: los equipos de la temporada (o de la fase) que aún no tienen
    # partidos terminados (jornada 1 a medias, pospuestos) entran con ceros — sin
    # esto la tabla salía coja y los prompts de despensa/timeline (que se arman
    # con ella) barrían solo una parte de la liga
    todos = db.query(
        "sad",
        """SELECT DISTINCT t.id AS tid, t.name AS nombre, f.league_round AS ronda FROM fixtures f
           JOIN teams t ON t.id IN (f.home_team_id, f.away_team_id)
           WHERE f.league_id=? AND f.league_season=?""",
        (liga_id, temporada),
    )
    for r in todos:
        if not en_fase(r["ronda"]):
            continue
        if r["tid"] not in acc:
            acc[r["tid"]] = {"equipoId": r["tid"], "nombre": r["nombre"], "puntos": 0,
                             "partidosJugados": 0, "golesFavor": 0, "golesContra": 0}
    # EL DESEMPATE ES EL DEL REGLAMENTO (incidencia 837: Cruzeiro salía 5.º con
    # 54 puntos y la prensa lo daba 3.º: en el Brasileirão el primer criterio son
    # las victorias, no la diferencia de gol)
    if liga_id in DESEMPATE_VICTORIAS:
        clave = lambda e: (-e["puntos"], -e.get("_ganados", 0), -(e["golesFavor"] - e["golesContra"]),  # noqa: E731
                           -e["golesFavor"], e["nombre"])
    else:
        clave = lambda e: (-e["puntos"], -(e["golesFavor"] - e["golesContra"]), -e["golesFavor"], e["nombre"])  # noqa: E731
    tabla = sorted(acc.values(), key=clave)
    # LOS GRUPOS QUE NUNCA SE CRUZAN SON TABLAS APARTE (17/11/2026, incidencia 1440: la
    # Liga de las Naciones y las eliminatorias salían en una sola tabla con todos los
    # grupos mezclados; los puntos estaban bien y la posición no servía para leer qué se
    # juega cada uno). La API no trae el grupo: sale de quién jugó contra quién en la
    # temporada (o la fase). Con UNA sola componente —una liga, o una fase de liga con
    # cruces como la Champions nueva— la tabla queda como siempre, sin `grupo`.
    grupos = grupos_de_pares([(r["home_team_id"], r["away_team_id"]) for r in pares_liga(liga_id, temporada)
                              if en_fase(r["ronda"])])
    if len(set(grupos.values())) > 1:
        orden: dict[int, int] = {}
        for e in tabla:   # el grupo del mejor equipo de la tabla general va primero
            g = grupos.get(e["equipoId"])
            if g is not None and g not in orden:
                orden[g] = len(orden)
        salida, cuenta = [], {}
        for e in sorted(tabla, key=lambda e: orden.get(grupos.get(e["equipoId"]), len(orden))):
            g = orden.get(grupos.get(e["equipoId"]), len(orden))
            cuenta[g] = cuenta.get(g, 0) + 1
            salida.append({"posicion": cuenta[g], "grupo": f"Grupo {g + 1}",
                           **{k: v for k, v in e.items() if not k.startswith("_")}})
        return salida
    return [{"posicion": i + 1, **{k: v for k, v in e.items() if not k.startswith("_")}} for i, e in enumerate(tabla)]


def pares_liga(liga_id: int, temporada) -> list:
    """Quién juega contra quién en la temporada (jugados o no), con la ronda."""
    return db.query("sad", "SELECT home_team_id, away_team_id, league_round AS ronda FROM fixtures "
                           "WHERE league_id=? AND league_season=?", (liga_id, temporada))


def grupos_de_pares(pares) -> dict[int, int]:
    """Componentes conexas del grafo de partidos: equipo → índice de grupo. Un
    grupo de 2 equipos solos (un cruce de eliminación suelto) no parte la tabla:
    se cuentan solo las componentes de 3 o más; si hay menos de 2 de esas, {}."""
    padre: dict[int, int] = {}

    def raiz(x):
        while padre.setdefault(x, x) != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    for a, b in pares:
        if a is None or b is None:
            continue
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[ra] = rb
    comp: dict[int, list[int]] = {}
    for x in list(padre):
        comp.setdefault(raiz(x), []).append(x)
    grandes = [sorted(v) for v in comp.values() if len(v) >= 3]
    if len(grandes) < 2:
        return {}
    return {t: i for i, v in enumerate(sorted(grandes)) for t in v}


# ligas cuyo primer desempate son las victorias (reglamento): Brasileirão A y B
DESEMPATE_VICTORIAS = {71, 72}


@app.get(API + "/cuotas/{fixture_id}")
def cuotas(fixture_id: int):
    rows = db.query(
        "sad",
        "SELECT bookmaker_name, bet_name, value, odd FROM odds WHERE fixture_id=? AND odd IS NOT NULL",
        (fixture_id,),
    )
    filas = []
    for r in rows:
        key = cuota_key(r["bet_name"], r["value"])
        if key:
            filas.append({"casa": (r["bookmaker_name"] or "").strip().lower(), "mercado": key[0],
                          "seleccion": key[1], "cuota": float(r["odd"])})
    # una casa con la doble oportunidad que no cuadra con su propio 1X2 no entra
    # a la media (incidencia 68: 1xBet arrastraba el 1X de 1.05 a 1.46), ni la
    # que da otro mercado bajo «ambos marcan» o «más/menos» (incidencia 717)
    acc: dict[tuple[str, str], list[float]] = {}
    for f in sin_incoherentes(filas):
        acc.setdefault((f["mercado"], f["seleccion"]), []).append(f["cuota"])
    # la hora de la última CAPTURA, no la del pedido (incidencia 363, Santos–Pumas:
    # el parte citaba como «cuota de las 19:58» una leída horas antes); sin
    # historial queda la del pedido, que es lo que había
    ultima = db.query("sad", "SELECT MAX(captured_at) AS t FROM odds_history WHERE fixture_id=?",
                      (fixture_id,)) if acc else []
    now = (iso(ultima[0]["t"]) if ultima and ultima[0]["t"]
           else datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
    return [
        {
            "fixtureId": fixture_id,
            "mercado": mercado,
            "seleccion": seleccion,
            "cuota": round(sum(v) / len(v), 2),  # media entre bookmakers
            "actualizadoEn": now,
        }
        for (mercado, seleccion), v in sorted(acc.items())
    ]


# Mapeo de eventos crudos de API-Football → tipos del contrato
def _tipo_evento(tipo: str, detalle: str):
    t = (tipo or "").lower()
    d = (detalle or "").lower()
    if t == "goal":
        return None if "missed" in d else "gol"
    if t == "card":
        if "second yellow" in d or "red" in d:
            return "roja"
        if "yellow" in d:
            return "amarilla"
    return None  # sustituciones, VAR, etc. no se sirven (por ahora)


VIP_CADUCIDAD_H = 8  # espejo de backend/ingesta/en_vivo.py — las marcas caducan solas


def _vip_ruta() -> str:
    return os.path.join(db.BASE_DIR, ".vip_fixtures.json")


def _vip_marcas() -> dict:
    """Marcas VIP vigentes {fixture_id_str: 'YYYY-MM-DD HH:MM:SS'} — las
    caducadas se filtran al leer, igual que hace la ingesta."""
    try:
        with open(_vip_ruta(), encoding="utf-8") as f:
            datos = json.load(f)
        if not isinstance(datos, dict):
            return {}
    except (OSError, ValueError):
        return {}
    limite = datetime.now(timezone.utc) - timedelta(hours=VIP_CADUCIDAD_H)
    vivas = {}
    for fid, marcado_en in datos.items():
        try:
            cuando = datetime.strptime(str(marcado_en)[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            if cuando >= limite:
                vivas[str(fid)] = str(marcado_en)
        except (ValueError, TypeError):
            continue
    return vivas


class VipRequest(BaseModel):
    activo: bool


@app.post(API + "/fixtures/{fixture_id}/vip")
def fixture_vip(fixture_id: int, req: VipRequest):
    """Marca/desmarca un partido como VIP: 'este lo quiero sí o sí'. La marca
    vive en .vip_fixtures.json (la raíz de datos, NO las .db — la regla de
    solo-lectura sobre las bases sigue intacta) y la lee el ciclo en vivo:
    con plan sano el VIP entra al rescate por fixture aunque su liga sea
    menor; con el plan agotado, el modo emergencia (SAD_EMERGENCIA_KEY, la
    clave que puede facturar excedente) le mantiene marcador y cuotas.
    Caduca sola a las 8 h: nadie paga por un olvido."""
    if not db.query_one("sad", "SELECT id FROM fixtures WHERE id=?", (fixture_id,)):
        raise HTTPException(404, f"fixture {fixture_id} no existe")
    marcas = _vip_marcas()
    if req.activo:
        marcas[str(fixture_id)] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    else:
        marcas.pop(str(fixture_id), None)
    try:
        with open(_vip_ruta(), "w", encoding="utf-8") as f:
            json.dump(marcas, f)
    except OSError as e:
        raise HTTPException(503, f"no se pudo guardar la marca VIP: {e}")
    return {"fixtureId": fixture_id, "vip": req.activo}


@app.post(API + "/ligas/{liga_id}/refrescar")
def liga_refrescar(liga_id: int):
    """Refresco forzado del MARCADOR de una liga (el botón ⟳ de Partidos).
    Escribe el pedido en .refresco_ligas.json (la raíz de datos, NO las .db) y
    el próximo ciclo en vivo actualiza estado/marcador/minuto de todos los
    partidos en ventana de esa liga por /fixtures?ids= — con presupuesto normal
    si queda, o con la clave de emergencia si el plan está muerto. Solo
    marcador: las cuotas siguen sus reglas (VIP para pagarlas). El pedido se
    consume al atenderse y caduca a los 15 min."""
    if not db.query_one("sad", "SELECT 1 FROM fixtures WHERE league_id=? LIMIT 1", (liga_id,)):
        raise HTTPException(404, f"liga {liga_id} sin fixtures en la base")
    ruta = os.path.join(db.BASE_DIR, ".refresco_ligas.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            pedidos = json.load(f)
        if not isinstance(pedidos, dict):
            pedidos = {}
    except (OSError, ValueError):
        pedidos = {}
    pedidos[str(liga_id)] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(pedidos, f)
    except OSError as e:
        raise HTTPException(503, f"no se pudo guardar el pedido: {e}")
    # cuántos partidos va a tocar el ciclo: con 0 el ✓ de la app sería una
    # mentira (pedido anotado, nada que refrescar). Import perezoso para no
    # cargar la ingesta al arrancar el backend.
    try:
        from backend.ingesta.en_vivo import fixtures_para_refresco
        con = db.connect("sad")
        try:
            n = len(fixtures_para_refresco(con, {liga_id}))
        finally:
            con.close()
    except Exception:
        n = -1  # no se pudo calcular: la app no afirma nada
    return {"ligaId": liga_id, "pedido": True, "fixtures": n}


def _presupuesto_agotado() -> bool:
    """¿El plan de API-Football del día está agotado? Lo dice el marcador que
    comparten todas las corridas de ingesta (.extractor_cuota.json, en el
    volumen). Con el plan agotado el ciclo en vivo no hace ni una request: no
    hay cuotas, no hay marcador y no hay nada que la liga pueda explicar."""
    try:
        with open(os.path.join(db.BASE_DIR, ".extractor_cuota.json"), encoding="utf-8") as f:
            d = json.load(f)
        if d.get("dia") != datetime.now(timezone.utc).strftime("%Y-%m-%d"):
            return False  # marcador de otro día: la ventana ya reseteó
        limite = d.get("limite_api")
        return bool(limite) and int(d.get("usadas", 0)) >= int(limite) - 5
    except (OSError, ValueError, TypeError):
        return False  # sin marcador no se afirma nada


@app.get(API + "/fixtures/{fixture_id}/live")
def fixture_live(fixture_id: int):
    """Estado en vivo real: marcador/minuto de fixtures (refrescados por la
    ingesta en vivo) + última captura y serie de odds_live. Sin cobertura o
    con la ingesta apagada, cuotas/serie van vacías — nada se inventa.

    `coberturaLive` dice POR QUÉ van vacías: sin él, la pantalla decía "sin
    cobertura de cuotas en vivo en esta liga" en los dos casos, y en el de
    "todavía no le tocó turno del ciclo" eso era mentira (bugs del 26 y 27/07
    de 2026 en Perú y Ecuador, y el de Argentina que los siguió)."""
    f = db.query_one(
        "sad",
        "SELECT status_short, status_long, elapsed, goals_home, goals_away, league_id "
        "FROM fixtures WHERE id=?",
        (fixture_id,),
    )
    if not f:
        raise HTTPException(404, f"fixture {fixture_id} no existe")
    try:
        filas = db.query(
            "sad",
            "SELECT minuto, bet_name, value, odd, suspendida, captured_at FROM odds_live "
            "WHERE fixture_id=? ORDER BY captured_at",
            (fixture_id,),
        )
    except Exception:  # noqa: BLE001 — base sin odds_history: sin historial, la pantalla lo dice
        filas = []
    ultima = filas[-1]["captured_at"] if filas else None
    # la marca de la RONDA de la liga (no del fixture): distingue "nunca se
    # preguntó" de "se preguntó y la API no cubre esta liga"
    cobertura, cobertura_en = "sin_consultar", None
    # el plan del día manda sobre todo lo demás: agotado, el ciclo en vivo no
    # hace NI UNA request, así que la última ronda de la liga es de hace horas
    # y presentarla como el motivo actual es contar otra película (29/07/2026:
    # 7496/7495 usadas y la ficha diciendo "esta liga vino vacía")
    if _presupuesto_agotado():
        cobertura = "presupuesto"
    try:
        c = db.query_one(
            "sad",
            "SELECT consultada_en, con_datos, estado FROM odds_live_consultas WHERE league_id=?",
            (f["league_id"],),
        )
        if c:
            # `estado` dice POR QUÉ; el booleano viejo solo decía "no hubo", y
            # con eso la pantalla culpaba a la cobertura de la API en los
            # cuatro casos. DBs sin la columna caen al booleano.
            estado = {"ok": "con_datos", "vacia": "sin_datos",
                      "ajena": "feed_ajeno", "fallo": "fallo"}.get(
                c["estado"], "con_datos" if c["con_datos"] else "sin_datos")
            if cobertura != "presupuesto" or estado == "con_datos":
                cobertura = estado
            cobertura_en = c["consultada_en"]
    except Exception:
        pass  # DBs sin la tabla (el ciclo en vivo nunca corrió): sin_consultar
    # MINUTO EFECTIVO por captura (monótono): en el descuento del 1er tiempo y
    # el descanso la API repite elapsed=45 (o manda null), y al arrancar el 2º
    # tiempo la curva se apilaba en vertical y dibujaba lazos hacia atrás. Los
    # null heredan el último minuto conocido, los retrocesos del feed se
    # recortan, y las capturas de un mismo minuto se reparten en fracciones
    # (45.0, 45.33, 45.67 → 46) — no se pierde ningún punto y la X siempre avanza.
    orden_capturas: list = []
    minuto_de: dict = {}
    for r in filas:
        if r["captured_at"] not in minuto_de:
            orden_capturas.append(r["captured_at"])
            minuto_de[r["captured_at"]] = r["minuto"]
    minutos, previo = [], 0
    for cap in orden_capturas:
        m = minuto_de[cap]
        m = previo if m is None else max(int(m), previo)
        minutos.append(m)
        previo = m
    minuto_efectivo: dict = {}
    i = 0
    while i < len(minutos):
        j = i
        while j < len(minutos) and minutos[j] == minutos[i]:
            j += 1
        for k in range(i, j):
            minuto_efectivo[orden_capturas[k]] = round(minutos[i] + (k - i) / (j - i), 2)
        i = j
    cuotas = []
    serie = []
    for r in filas:
        key = cuota_key(r["bet_name"], r["value"])
        if not key:
            continue
        punto = {"mercado": key[0], "seleccion": key[1], "cuota": round(float(r["odd"]), 2)}
        if not r["suspendida"]:
            serie.append({"minuto": minuto_efectivo.get(r["captured_at"], r["minuto"]), **punto})
        if r["captured_at"] == ultima:
            cuotas.append({**punto, "suspendida": bool(r["suspendida"])})
    try:
        filas_ev = db.query(
            "sad",
            "SELECT minuto, tipo, detalle, equipo_id, jugador FROM fixture_eventos "
            "WHERE fixture_id=? ORDER BY minuto, id",
            (fixture_id,),
        )
    except Exception:  # noqa: BLE001 — base anterior a fixture_eventos: sin eventos
        filas_ev = []
    eventos = []
    for e in filas_ev:
        tipo = _tipo_evento(e["tipo"], e["detalle"])
        if tipo:
            eventos.append(
                {"minuto": e["minuto"], "tipo": tipo, "equipoId": e["equipo_id"],
                 "jugador": e["jugador"], "detalle": e["detalle"]}
            )
    return {
        "fixtureId": fixture_id,
        "estado": estado_de(f["status_short"], f["status_long"]),
        "minuto": f["elapsed"],
        "golesLocal": f["goals_home"],
        "golesVisitante": f["goals_away"],
        "cuotas": cuotas,
        "serie": serie,
        "eventos": eventos,
        "actualizadoEn": iso(ultima) if ultima else None,
        "coberturaLive": cobertura,
        "coberturaConsultadaEn": iso(cobertura_en) if cobertura_en else None,
        "vip": str(fixture_id) in _vip_marcas(),
    }


@app.get(API + "/cuotas/{fixture_id}/casas")
def cuotas_casas(fixture_id: int):
    """Cuota de cada casa por selección (última foto). La más alta de cada
    selección va marcada con mejor=true: ahí paga más ese acierto."""
    rows = db.query(
        "sad",
        "SELECT id, bookmaker_id, bookmaker_name, bet_name, value, odd FROM odds "
        "WHERE fixture_id=? AND odd IS NOT NULL AND bookmaker_id IS NOT NULL",
        (fixture_id,),
    )
    # DEDUPE por casa: el upsert viejo acumulaba filas de la misma casa (ids
    # nulos / variantes del valor) y la casa salía 2-3 veces con cuotas
    # distintas — se conserva SOLO la fila más reciente por (selección, casa)
    ultima: dict[tuple, dict] = {}
    for r in rows:
        key = cuota_key(r["bet_name"], r["value"])
        if not key:
            continue
        casa = (r["bookmaker_name"] or f"casa {r['bookmaker_id']}").strip()
        ck = (key, casa.lower())
        if ck not in ultima or r["id"] > ultima[ck]["_id"]:
            ultima[ck] = {
                "_id": r["id"],
                "fixtureId": fixture_id,
                "mercado": key[0],
                "seleccion": key[1],
                "casaId": r["bookmaker_id"],
                "casa": casa,
                "cuota": round(float(r["odd"]), 2),
            }
    vivas = sin_incoherentes(list(ultima.values()))  # incidencias 68 y 717
    por_sel: dict[tuple[str, str], list[dict]] = {}
    for fila in vivas:
        key = (fila["mercado"], fila["seleccion"])
        por_sel.setdefault(key, []).append({k: v for k, v in fila.items() if k != "_id"})
    out = []
    for key in sorted(por_sel):
        filas = sorted(por_sel[key], key=lambda f: -f["cuota"])
        tope = filas[0]["cuota"]
        out.extend({**f, "mejor": f["cuota"] >= tope - 1e-9} for f in filas)
    return out


@app.get(API + "/cuotas/{fixture_id}/historial/fuentes")
def cuotas_historial_fuentes(fixture_id: int):
    """Casas de referencia con historial propio para este fixture (además de
    la media). [] en DBs anteriores a la migración."""
    try:
        rows = db.query(
            "sad",
            "SELECT DISTINCT casa FROM odds_history WHERE fixture_id=? AND casa IS NOT NULL ORDER BY casa",
            (fixture_id,),
        )
        return [r["casa"] for r in rows]
    except Exception:  # noqa: BLE001 — base sin la columna casa: sin casas
        return []


@app.get(API + "/cuotas/{fixture_id}/historial")
def cuotas_historial(fixture_id: int, casa: str | None = None):
    """Snapshots prepartido de odds_history (asc por captura). Sin `casa`:
    la media entre casas; con `casa`: el movimiento crudo de esa casa de
    referencia. [] si la DB aún no tiene la tabla."""
    try:
        if casa:
            rows = db.query(
                "sad",
                "SELECT bet_name, value, odd, casas, captured_at FROM odds_history "
                "WHERE fixture_id=? AND lower(casa)=lower(?) AND odd IS NOT NULL "
                "ORDER BY captured_at, bet_name, value",
                (fixture_id, casa),
            )
        else:
            rows = db.query(
                "sad",
                "SELECT bet_name, value, odd, casas, captured_at FROM odds_history "
                "WHERE fixture_id=? AND casa_id IS NULL AND odd IS NOT NULL "
                "ORDER BY captured_at, bet_name, value",
                (fixture_id,),
            )
    except Exception:
        # DB anterior a la migración (sin columna casa): todo es media
        try:
            rows = db.query(
                "sad",
                "SELECT bet_name, value, odd, casas, captured_at FROM odds_history "
                "WHERE fixture_id=? AND odd IS NOT NULL ORDER BY captured_at, bet_name, value",
                (fixture_id,),
            ) if not casa else []
        except Exception:  # noqa: BLE001 — base sin la tabla de cuotas: sin cuotas
            return []
    # COLAPSO ANTI-DUPLICADOS: si una captura escribió más de una fila para la
    # misma selección (variantes del valor, casas repetidas del upsert viejo),
    # se funden en UNA media ponderada por nº de casas — sin esto la curva
    # zigzaguea alternando entre las filas gemelas.
    acumulado: dict[tuple, list] = {}  # (mercado, sel, captured_at) → [Σ odd·peso, Σ peso]
    orden: list[tuple] = []
    for r in rows:
        key = cuota_key(r["bet_name"], r["value"])
        if not key:
            continue
        k = (key[0], key[1], r["captured_at"])
        peso = max(int(r["casas"] or 1), 1)
        if k not in acumulado:
            acumulado[k] = [0.0, 0]
            orden.append(k)
        acumulado[k][0] += float(r["odd"]) * peso
        acumulado[k][1] += peso
    out = [
        {
            "fixtureId": fixture_id,
            "mercado": mk,
            "seleccion": sel,
            "cuota": round(suma / peso, 2),
            "casas": peso,
            "capturadoEn": iso(cap),
        }
        for (mk, sel, cap) in orden
        for (suma, peso) in (acumulado[(mk, sel, cap)],)
    ]
    fx = db.query_one("sad", "SELECT date FROM fixtures WHERE id=?", (fixture_id,))
    return historial_util(out, fx["date"] if fx else None)


# ---------------------------------------------------------------------------
# análisis EFE+DTP (docs/efe-dtp/PLAN_ADAPTADO.md)
# ---------------------------------------------------------------------------
# Excepción documentada a la regla de solo lectura: estos endpoints escriben
# efe.db (propiedad exclusiva de backend/analisis/), nunca las DBs del SAD.
# El POST cuesta créditos de la API de Claude: queda protegido por el auth
# bearer global (SAD_API_TOKEN) igual que el resto de la API.


class EfeRequest(BaseModel):
    fixtureId: int
    forzar: bool = False  # regenerar: descarta el análisis guardado y relanza
    # candado de análisis frío: true = acepto pagar el análisis sin despensa
    # (~$0.6-1.2); por defecto se bloquea y se guía al flujo gratis
    permitirFrio: bool = False


class EquipoDespensa(BaseModel):
    equipo: str
    # str para los tipos del EFE; timeline_eventos acepta la LISTA de eventos
    # (o un string con el JSON de la lista, que se parsea)
    datos: dict[str, str | list]


class CargaDespensaRequest(BaseModel):
    equipos: list[EquipoDespensa]
    fuentes: list[str] = []


@app.post(API + "/analisis/despensa")
def cargar_despensa(body: CargaDespensaRequest):
    """Carga MANUAL de la despensa (docs/DESPENSA_DESKTOP.md): la investigación
    hecha gratis en el Claude de escritorio (suscripción plana) se deposita
    aquí y el EFE por API ya no busca en la web — solo razona sobre datos
    cacheados (~$0.10-0.20 en vez del análisis frío completo).

    Misma excepción documentada de solo-lectura que /analisis/efe: escribe
    efe.db (tabla investigacion), nunca las DBs del SAD. El nombre del equipo
    debe coincidir con el de la app (teams.name); los tipos fuera del catálogo
    de la despensa se ignoran."""
    from backend.analisis import db as efedb
    if not body.equipos:
        raise HTTPException(422, "equipos vacío: nada que depositar")

    # CANONIZACIÓN: el barrido de liga puede traer variantes del nombre
    # ("Universitario de Deportes" vs "Universitario"). La despensa se guarda
    # bajo teams.name (es la clave con la que el EFE la busca): match exacto
    # normalizado, o parcial ÚNICO; ambiguo o desconocido queda tal cual.
    equipos_db = [(r["name"], _norm(r["name"])) for r in db.query("sad", "SELECT name FROM teams")]

    def _canonico(nombre: str) -> str:
        return canonizar(nombre, equipos_db)

    depositados, ignorados = 0, []
    canonizados: dict[str, str] = {}
    tipos_validos = set(efedb.TIPOS) | {"timeline_eventos"}
    for e in body.equipos:
        nombre = (e.equipo or "").strip()
        if not nombre:
            continue
        canon = _canonico(nombre)
        if canon != nombre:
            canonizados[nombre] = canon
        for tipo, contenido in e.datos.items():
            if tipo not in tipos_validos:
                ignorados.append(tipo)
                continue
            if tipo == "timeline_eventos":
                # lista de eventos (o string con el JSON de la lista)
                if isinstance(contenido, str):
                    try:
                        contenido = json.loads(contenido)
                    except ValueError:
                        continue
                if not isinstance(contenido, list) or not contenido:
                    continue
            else:
                contenido = (contenido or "").strip() if isinstance(contenido, str) else ""
                if not contenido:
                    continue
            efedb.guardar_investigacion(canon, tipo, contenido, body.fuentes or None)
            depositados += 1
    print(f"[despensa] carga manual: {depositados} datos "
          f"({', '.join(e.equipo for e in body.equipos)})"
          + (f" · canonizados: {canonizados}" if canonizados else "")
          + (f" · tipos ignorados: {sorted(set(ignorados))}" if ignorados else ""), flush=True)
    return {
        "depositados": depositados,
        "equipos": [canonizados.get(e.equipo, e.equipo) for e in body.equipos],
        "canonizados": canonizados,
        "tiposValidos": list(efedb.TIPOS),
        "tiposIgnorados": sorted(set(ignorados)),
    }


@app.post(API + "/analisis/efe")
def analisis_efe(body: EfeRequest):
    """Lanza el análisis EFE del fixture (o lo devuelve si ya existe).

    Con `forzar` el análisis guardado se borra y se emite uno nuevo (créditos).
    Respuesta INMEDIATA — el análisis tarda 1-3 min y corre en un hilo del
    servidor: estado 'listo' (con registro), 'generando' o 'error'. El
    frontend sondea /analisis/efe/estado/{id} hasta que esté listo."""
    from backend.analisis import motor as efemotor
    try:
        return efemotor.iniciar_efe(body.fixtureId, forzar=body.forzar,
                                    permitir_frio=body.permitirFrio)
    except efemotor.FixtureNoExiste as e:
        raise HTTPException(status_code=404, detail=str(e))
    except efemotor.SinClave as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.get(API + "/analisis/efe/estado/{fixture_id}")
def analisis_efe_estado(fixture_id: int):
    """Sondeo del trabajo: listo (con registro) / generando / error / nada."""
    from backend.analisis import motor as efemotor
    return efemotor.estado_efe(fixture_id)


@app.get(API + "/analisis/efe/preflight/{fixture_id}")
def analisis_efe_preflight(fixture_id: int):
    """Qué va a costar el EFE ANTES de generarlo — costo cero.

    Resuelve las mismas fuentes que la corrida real (misma función), pero sin
    llamar a ningún modelo y sin gastar cuota de API-Football. El candado de
    análisis frío solo evita la catástrofe; esto informa también del caso
    intermedio, que es el que sorprende en la factura."""
    from backend.analisis import motor as efemotor
    try:
        return efemotor.preflight_efe(fixture_id)
    except efemotor.FixtureNoExiste as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post(API + "/analisis/timeline")
def analisis_timeline(body: EfeRequest):
    """Lanza el timeline comparativo del fixture (modo futbol-timeline).

    Mismo patrón asíncrono que el EFE: respuesta inmediata y sondeo en
    /analisis/timeline/estado/{id}. Con `forzar` regenera. Hereda alertas y
    colores del EFE previo si existe (cero búsquedas duplicadas)."""
    from backend.analisis import motor as efemotor
    try:
        return efemotor.iniciar_timeline(body.fixtureId, forzar=body.forzar)
    except efemotor.FixtureNoExiste as e:
        raise HTTPException(status_code=404, detail=str(e))
    except efemotor.SinClave as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.get(API + "/analisis/timeline/estado/{fixture_id}")
def analisis_timeline_estado(fixture_id: int):
    """Sondeo del trabajo de timeline: listo / generando / error / nada."""
    from backend.analisis import motor as efemotor
    return efemotor.estado_timeline(fixture_id)


class DtpRequest(BaseModel):
    fixtureId: int
    # el DTP es POR EQUIPO FOCO: la cadena rodante es la película de UN equipo
    equipoFoco: int
    forzar: bool = False


@app.post(API + "/analisis/dtp")
def analisis_dtp(body: DtpRequest):
    """Lanza el DTP del fixture visto desde `equipoFoco` (docs/efe-dtp/DTP_DISENO.md).

    Mismo patrón asíncrono que el EFE. NO busca en la web: se alimenta de la
    ficha de partido que ingesta backend.ingesta.ficha_partido, así que si esa
    ficha falta responde 409 explicando qué correr — no paga una llamada para
    inventar carriles."""
    from backend.analisis import motor as efemotor
    try:
        return efemotor.iniciar_dtp(body.fixtureId, body.equipoFoco, forzar=body.forzar)
    except efemotor.FixtureNoExiste as e:
        raise HTTPException(status_code=404, detail=str(e))
    except efemotor.SinClave as e:
        raise HTTPException(status_code=503, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.get(API + "/analisis/dtp/estado/{fixture_id}")
def analisis_dtp_estado(fixture_id: int, equipoFoco: int):
    """Sondeo del trabajo de DTP: listo / generando / error / nada."""
    from backend.analisis import motor as efemotor
    try:
        return efemotor.estado_dtp(fixture_id, equipoFoco)
    except efemotor.FixtureNoExiste as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get(API + "/equipos/{equipo_id}/cadena")
def equipo_cadena(equipo_id: int, limit: int = Query(default=20, ge=1, le=100)):
    """La película del equipo: pronóstico → qué pasó → veredicto → lección,
    del partido más reciente hacia atrás. [] si aún no hay ningún DTP."""
    fila = db.query_one("sad", "SELECT name FROM teams WHERE id=?", (equipo_id,))
    if not fila:
        raise HTTPException(404, f"equipo {equipo_id} no existe")
    from backend.analisis import motor as efemotor
    return efemotor.cadena_de_equipo(fila["name"], limit)


@app.get(API + "/analisis/partido/{fixture_id}")
def analisis_partido(fixture_id: int):
    """Todo lo emitido para un fixture (lectura pura, cero créditos)."""
    from backend.analisis import motor as efemotor
    return efemotor.analisis_del_partido(fixture_id)


# ---------------------------------------------------------------------------
# parte de Cowork — el análisis escrito con la suscripción (docs/COWORK.md)
# ---------------------------------------------------------------------------
# El camino barato: Cowork analiza de noche y DEPOSITA aquí; el backend guarda,
# calcula lo que es aritmética (totales, IP, reducción por zona, ramas del
# bloque F) y lo sirve. Cero créditos de la API de Claude — el motor de
# /analisis/efe queda de emergencia.
#
# Misma excepción documentada de solo-lectura que el resto de /analisis:
# escribe efe.db (tabla parte_cowork), nunca las DBs del SAD. El POST va
# protegido por el bearer global (SAD_API_TOKEN), que es la credencial que
# lleva Cowork.


class XiLadoBody(BaseModel):
    once: list[str] = []
    banca: list[str] = []
    formacion: str = ""
    fuente: str = ""   # "pantallazo BeSoccer", "rueda de prensa", …
    # un lado que ya viene de la ficha de API-Football no se pisa a mano sin esto
    reemplazar: bool = False


class XiBody(BaseModel):
    a: XiLadoBody | None = None
    b: XiLadoBody | None = None
    # sin ningún once en el cuerpo se intenta con la ficha ya ingestada
    desdeFicha: bool = False


@app.get(API + "/analisis/cowork/agenda")
def cowork_agenda(
    fecha: date_t | None = None,
    # sin `limite`, el cupo del día (`parte.AGENDA_LIMITE`, 16 o
    # SAD_AGENDA_LIMITE): el mismo número para la corrida y para el latido que
    # mide su cobertura. `corte` dice siempre qué quedó fuera por este número.
    limite: int | None = Query(default=None, ge=1, le=30),
    ligaId: int | None = None,
    liga: str | None = Query(default=None, max_length=60,
                             description="solo las ligas cuyo país o nombre contiene este texto (España, LaLiga, Perú)"),
    desdeAhora: bool = False,
    horas: int = Query(default=12, ge=1, le=72),
    incluirDescartados: bool = False,
    grupos: bool = Query(default=False, description="incluir la fase de grupos / fase liga internacional (fuera por defecto)"),
    segundas: bool = Query(default=False, description="incluir las segundas divisiones (fuera por defecto)"),
):
    """Los partidos del día ordenados por prioridad — paso 1 del batch.

    Calculado de nuestra base con el criterio del protocolo (Liga 1 Perú,
    derbi de ciudad, copa internacional, liga grande con equipo arriba o en
    crisis, choque del top 6 europeo). Sin `fecha` ni `desdeAhora`: desde
    ahora y por 24 h, a la hora que se corra. La fase de grupos internacional
    y las segundas divisiones quedan fuera salvo `grupos`/`segundas`.
    Los descartados viajan con su motivo: un descarte sin motivo no se audita.

    Mandos manuales para apuntar el batch sin tocar el padrón: `ligaId` o
    `liga` (texto: «España») acotan, `desdeAhora`+`horas` abre una ventana
    rodante desde este momento e `incluirDescartados` mete a los de prioridad
    0 al final, con su motivo. Un filtro puesto ANTES del pitazo no contamina
    la población: el caso sigue siendo `ciega`."""
    from backend.analisis import parte as cowork
    return cowork.agenda(fecha, limite or cowork.AGENDA_LIMITE, ligaId, desdeAhora, horas, incluirDescartados,
                         liga=liga, grupos=grupos, segundas=segundas)


@app.get(API + "/analisis/cowork/pendientes")
def cowork_pendientes(limite: int = Query(default=50, ge=1, le=200)):
    """Partes que todavía esperan once. Lo primero que se mira al despertar."""
    from backend.analisis import parte as cowork
    return cowork.pendientes(limite)


@app.post(API + "/analisis/cowork/xi/auto")
def cowork_xi_auto(limite: int = Query(default=50, ge=1, le=200)):
    """Cierra el bloque F de todos los partes cuya alineación ya está ingestada.

    EL ONCE NO NECESITA AL MODELO: cerrar el bloque F es cruzar dos listas de
    nombres y aplicar los pesos de rol. Por eso seis partidos que arrancan
    juntos no son seis análisis contra el reloj, son seis cierres de
    milisegundos. Idempotente; lo que no se pudo cerrar sale con el motivo.
    """
    from backend.analisis import parte as cowork
    return cowork.cerrar_onces_pendientes(limite)


@app.get(API + "/analisis/cowork/contrato")
def cowork_contrato():
    """La forma del cuerpo del POST, derivada de las constantes que validan.

    `/openapi.json` está apagado en despliegue y con razón —expone también lo
    que gasta dinero—, pero dejar al que deposita adivinando la forma garantiza
    depósitos a medias. Esto sale de los mismos `_CLAVES_*` que rechazan, así
    que no puede desincronizarse del código.
    """
    from backend.analisis import parte as cowork
    return cowork.contrato()


@app.get(API + "/analisis/jev/ping")
def jev_ping():
    """¿La clave de Jev sirve? UNA pregunta trivial: modelo, latencia, tokens,
    y el error tal cual si algo falla (401 = clave mala, 429 = límite). Gasta
    milésimas de centavo, así que es del token MAESTRO: nace denegado para
    Cowork como todo lo que sale a la red."""
    from backend.analisis import jev
    return jev.ping()


@app.post(API + "/analisis/jev/reetiquetar")
def jev_reetiquetar(aplicar: bool = False, limite: int = Query(300, ge=1, le=2000)):
    """Los veredictos cuyo modo de fallo quedó sellado con un ERROR de Jev
    (402 sin crédito desde el 22/11/2026, 401, 429) se vuelven a preguntar.
    Sin `aplicar` solo cuenta. Lo que ya tiene etiqueta no se toca. Gasta
    tokens de Jev: token MAESTRO, nace denegado para Cowork y la web."""
    from backend.analisis import modo_fallo
    return modo_fallo.reetiquetar(aplicar=aplicar, limite=limite)


@app.get(API + "/analisis/cowork/revisor")
def cowork_revisor(horas: int = Query(default=24, ge=1, le=336),
                   dia: str | None = Query(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")):
    """El reporte del día del revisor de coherencia (Jev, docs/JEV.md): qué
    encontró, qué hizo Cowork con eso y cuánto costó. Sin `dia`, las últimas
    `horas` hacia atrás. Es lectura del pipeline: el token de Cowork lo ve."""
    from backend.analisis import parte as cowork
    return cowork.revisor(horas, dia)


@app.get(API + "/analisis/cowork/rehacer")
def cowork_rehacer(desdeMin: int | None = Query(default=None, ge=0, le=240),
                   hastaMin: int | None = Query(default=None, ge=1, le=240)):
    """La comprobación barata de la rutina de rehacer (22/10/2026): los partes
    con DTP-REHACER que arrancan entre `desdeMin` y `hastaMin` minutos. Vacío =
    no hay nada que rehacer, sin leer la agenda ni cada parte. Sin parámetros,
    la ventana vigente de `parte.REHACER_DESDE_MIN`/`REHACER_HASTA_MIN` (el
    defecto vivía duplicado acá y se quedó en 15 cuando el piso bajó a 5)."""
    from backend.analisis import parte as cowork
    return cowork.rehacer_pendientes(cowork.REHACER_DESDE_MIN if desdeMin is None else desdeMin,
                                     cowork.REHACER_HASTA_MIN if hastaMin is None else hastaMin)


@app.get(API + "/analisis/cowork/escaneo")
def cowork_escaneo(horas: int = Query(default=36, ge=1, le=168),
                   jugadosHoras: int = Query(default=48, ge=1, le=336),
                   fresco: bool = Query(default=False, description="saltar la caché de 10 minutos")):
    """EL ESCANEO PREVENTIVO (30/10/2026): los chequeos de lo básico —quién no
    puede jugar, quién es quién, quién dirige, si el partido existe y si el
    mercado está— sobre la agenda de las próximas `horas` y las partes jugadas
    en las últimas `jugadosHoras`, agrupados por chequeo. Solo lee; el
    mantenimiento deposita lo que encuentra como incidencias."""
    from backend.analisis.escaneo import escanear
    return escanear(horas, jugadosHoras, fresco=fresco)


@app.get(API + "/analisis/cowork/latido")
def cowork_latido(horas: int = Query(default=36, ge=1, le=336)):
    """¿Está corriendo el pipeline, o lleva dos días muerto y nadie se enteró?

    Una tubería automática sin vigilancia no falla con ruido: falla en silencio.
    Esto contesta de una sola llamada las cuatro señales que delatan la caída
    —nada depositado, partidos de la agenda de ayer sin parte, veredictos
    vencidos, onces sin cerrar— y trata el SILENCIO como fallo: cero partes en
    la ventana es rojo, no «sin novedad».
    """
    from backend.analisis import parte as cowork
    return cowork.latido(horas)


@app.get(API + "/analisis/cowork/ciego/espejo")
def cowork_ciego_espejo():
    """EL ESPEJO DEL 1X2 CIEGO (24/11/2026): lo que el analista le dio a su
    elegido contra lo que ganó, por tramo, y el empate, SIN la casa. Lo lee la
    corrida de partes una vez, antes de sellar los ciegos; se recalcula en cada
    llamada con los veredictos cerrados. docs/METODO_APUESTA.md, «El espejo»."""
    from backend.analisis import simulacion
    return simulacion.espejo_ciego()


@app.get(API + "/analisis/cowork/marcas")
def cowork_marcas(ids: str = Query(default="", description="fixtureIds separados por coma")):
    """¿Cuáles de estos partidos ya tienen parte de Cowork? Para la marca al
    costado de cada tarjeta en la lista de partidos. Solo vienen los que lo
    tienen, con su estado (once cerrado, veredicto). Segmento suelto: va
    declarado ANTES de /{fixture_id} para que el parámetro de camino no se lo
    coma (la misma regresión que tuvo `latido`)."""
    from backend.analisis import parte as cowork
    try:
        lista = [int(x) for x in ids.split(",") if x.strip()]
    except ValueError:
        raise HTTPException(422, "ids tiene que ser una lista de enteros separados por coma")
    return cowork.marcas(lista)


class LeccionBody(BaseModel):
    estado: str
    aplicadaEn: str = ""
    nota: str = ""


@app.get(API + "/analisis/cowork/lecciones")
def cowork_lecciones(skill: str = Query(default=""), estado: str = Query(default=""),
                     limite: int = Query(default=400, ge=1, le=2000),
                     cohorte: str = Query(default="", description="'' = todas · 'vigente' · o una clave"),
                     resumen: bool = Query(default=False, description="sin lecciones: solo conteos y métricas"),
                     de: str = Query(default="", description="'' = lecciones · 'cuarentena' · 'sinSkill' (con cuantas)"),
                     desde: int = Query(default=0, ge=0),
                     cuantas: int = Query(default=0, ge=0, le=500, description="0 = todas; > 0 pagina `items`"),
                     buscar: str = Query(default="", max_length=200,
                                         description="fixtures o nombres separados por espacio (con `cuantas`)")):
    """Lo que el bucle aprendió, indexado por skill (fase C).

    El CONTENIDO de cada lección se deriva del veredicto al leer —no hay copia
    que se quede vieja cuando alguien corrige un caso—; lo único guardado
    aparte es el ESTADO, que es lo que corta el bucle infinito.

    Las métricas salen SOLO de la población acreditable (ciega + PRE) y con su
    `n` a la vista; las otras poblaciones se cuentan aparte y no se suman."""
    from backend.analisis import lecciones
    # el buscador mira TODA la historia: con el límite de 400 veredictos un caso
    # de septiembre no aparecía (LDU 1631509, 04/11/2026)
    if buscar.strip() and limite == 400:
        limite = 2000
    return lecciones.inventario(skill, estado, limite, cohorte, resumen=resumen, de=de,
                                desde=desde, cuantas=cuantas, buscar=buscar)


@app.get(API + "/analisis/semaforo")
def analisis_semaforo(ids: str = Query(..., max_length=4000, description="fixtures separados por coma")):
    """El semáforo del elegido de estos partidos, para la web (11/11/2026).
    NO está abierto a Cowork, a propósito (regla anti-Goodhart: si el analista
    lo viera, aprendería a pintarse de verde pegándose a la casa)."""
    from backend.analisis import semaforo
    lista = [int(x) for x in ids.replace(" ", "").split(",") if x.isdigit()]
    return {"partes": {str(k): v for k, v in semaforo.de_partidos(lista).items()}}


@app.get(API + "/analisis/lista-partidos")
def analisis_lista_partidos(ids: str = Query(..., max_length=4000, description="fixtures separados por coma")):
    """La lectura de la tarjeta en Partidos (13/11/2026): la alerta DESCONFIAR
    del elegido (la misma regla que el parte y la Simulación) y los tres
    marcadores más probables del modelo de goles. Solo los partidos con parte.
    Nace denegado para Cowork: no lo necesita (la alerta ya va en su parte)."""
    from backend.analisis import lista_partidos
    lista = [int(x) for x in ids.replace(" ", "").split(",") if x.isdigit()]
    return {"partes": {str(k): v for k, v in lista_partidos.de_partidos(lista).items()}}


@app.get(API + "/analisis/ligas-analizadas")
def analisis_ligas_analizadas(dias: int = Query(default=30, ge=1, le=180)):
    """Las ligas que analizamos normalmente (13/11/2026): las que tuvieron al
    menos un parte en los últimos `dias`. La lista de Partidos las pone arriba
    y manda las demás a un desplegable minimizado. Medido, no declarado."""
    from backend.analisis import lista_partidos
    return lista_partidos.ligas_analizadas(dias)


@app.get(API + "/analisis/simulacion")
def analisis_simulacion(pagina: int | None = Query(default=None, ge=1),
                        porPagina: int | None = Query(default=None, ge=1, le=200,
                                                      description="tamaño de la página de apuestas"),
                        q: str | None = Query(default=None, max_length=120),
                        desde: date_t | None = None, hasta: date_t | None = None,
                        soloApuestas: bool = False, soloResumen: bool = False,
                        fixtureId: int | None = Query(default=None, ge=1)):
    """Historial filtrable y resumen global sobre los 1X2 desde el 28/10/2026."""
    if desde and hasta and desde > hasta:
        raise HTTPException(status_code=422, detail="La fecha Desde debe ser anterior o igual a Hasta.")
    if soloApuestas and soloResumen:
        raise HTTPException(status_code=422, detail="Elige solo una vista de la simulación.")
    from backend.analisis import simulacion
    return simulacion.simulacion(pagina, porPagina, q=q, desde=desde, hasta=hasta,
                                 solo_apuestas=soloApuestas, solo_resumen=soloResumen, fixture_id=fixtureId)


@app.get(API + "/analisis/cowork/espina/calibracion")
def cowork_espina_calibracion(limite: int = Query(default=400, ge=1, le=2000)):
    """La espina de la tarjeta medida contra nuestros veredictos ciegos: por
    fuerza y nivel de riesgo, y cuánto acierta el analista cuando la sigue y
    cuando va contra ella. Es lo que el parte lee antes de escribir su espina."""
    from backend.analisis import lecciones
    return lecciones.calibracion_espina(limite)


@app.get(API + "/analisis/cowork/derrotas-favorito")
def cowork_derrotas_favorito(cohorte: str = Query(default="vigente"),
                             limite: int = Query(default=400, ge=1, le=2000)):
    """Las derrotas del favorito declarado con lo que el TDE y el DTP habían
    escrito antes del pitazo (21/10/2026). Solo lectura: lo abren la web y Cowork."""
    from backend.analisis import lecciones
    return lecciones.derrotas_favorito(cohorte, limite)


@app.get(API + "/analisis/cowork/antecedentes/{fixture_id}")
def cowork_antecedentes(fixture_id: int, n: int = Query(default=5, ge=1, le=20)):
    """Fase A del aprendizaje: por equipo, lo que el sistema ya dijo en partidos
    ANTERIORES y cómo salió (EFE, pronóstico, 1X2, TDE, clase del bloque,
    marcador, veredicto, lección), el acierto a ciegas y las lecciones abiertas.
    Nunca el partido que se analiza: el caso nuevo sigue siendo ciego. 0 tokens."""
    from backend.analisis import antecedentes
    d = antecedentes.antecedentes(fixture_id, n)
    if not d:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")
    return d


@app.get(API + "/analisis/cowork/revision/{skill}")
def cowork_revision(skill: str, cohorte: str = Query(default="vigente", description="'' = todas · 'vigente' · o una clave")):
    """El dossier de revisión de un skill (fase D, docs/APRENDIZAJE.md § D).

    Las lecciones abiertas agrupadas por la regla que tocan, con su población
    y lo que autoriza cada una; las métricas ciegas SOLO de los casos de este
    skill contra su listón; la etiqueta de Jev; la versión vigente del skill; y
    una lectura calculada de lo que la revisión puede concluir. ABRE la
    revisión, no autoriza nada. Abierto a Cowork (lectura): es lo que toma para
    redactar el diff cuando el usuario lo autoriza."""
    from backend.analisis import lecciones
    return lecciones.revision(skill, cohorte)


@app.post(API + "/analisis/cowork/revision/{skill}/cerrar-anteriores")
def cowork_revision_cerrar_anteriores(skill: str):
    """Pasa a `aplicada` (en la versión vigente) las lecciones pendientes de
    partidos anteriores al corte de esa versión: su dossier ya las leyó. NO
    está abierto a Cowork ni a la web en lectura: es del usuario."""
    from backend.analisis import lecciones
    try:
        return lecciones.cerrar_anteriores(skill)
    except lecciones.LeccionInvalida as e:
        raise HTTPException(422, str(e))


@app.post(API + "/analisis/cowork/revision/{skill}/abrir")
def cowork_revision_abrir(skill: str, cohorte: str = Query(default="vigente")):
    """Pasa a `en_revision` las lecciones pendientes del dossier. NO está
    abierto a Cowork ni a la web en lectura: es una decisión del usuario."""
    from backend.analisis import lecciones
    try:
        return lecciones.abrir_revision(skill, cohorte)
    except lecciones.LeccionInvalida as e:
        raise HTTPException(422, str(e))


class DtBody(BaseModel):
    a: dict | str | None = None
    b: dict | str | None = None


@app.get(API + "/analisis/cowork/especialistas")
def cowork_especialistas(dias: int = Query(default=10, ge=1, le=120), limite: int = Query(default=24, ge=1, le=100)):
    """Los equipos con especialista y sus partidos ya jugados sin entrada en su
    historia: lo que la corrida de veredictos tiene que escribir. 0 tokens."""
    from backend.analisis import especialista
    return especialista.pendientes(dias, limite)


class HistoriaBody(BaseModel):
    equipoId: int
    texto: str = ""


class FichaBody(BaseModel):
    texto: str = ""


@app.post(API + "/analisis/cowork/{fixture_id}/historia")
def cowork_historia(fixture_id: int, body: HistoriaBody):
    """Deposita la entrada de la historia de un equipo con especialista sobre un
    partido ya jugado (qué se esperaba, qué pasó y por qué), escrita con el skill
    `escribidor-escribano`. Volver a depositarla la reemplaza."""
    from backend.analisis import especialista
    try:
        return especialista.guardar(fixture_id, body.equipoId, body.texto)
    except especialista.HistoriaInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")


@app.post(API + "/analisis/cowork/especialistas/{equipo_id}/ficha")
def cowork_ficha_equipo(equipo_id: int, body: FichaBody):
    """Deposita la ficha del equipo con especialista: quién es y lo que su historia
    ya mostró que se repite. Una por equipo; volver a depositarla la reemplaza."""
    from backend.analisis import especialista
    try:
        return especialista.guardar_ficha(equipo_id, body.texto)
    except especialista.HistoriaInvalida as e:
        raise HTTPException(422, str(e))


@app.post(API + "/analisis/cowork/{fixture_id}/especialista")
def cowork_previa_especialista(fixture_id: int, body: HistoriaBody):
    """Deposita la voz del especialista antes del partido: un párrafo por equipo
    con especialista que se lee en el Ensayo del parte. Solo antes del pitazo."""
    from backend.analisis import especialista
    try:
        return especialista.guardar_previa(fixture_id, body.equipoId, body.texto)
    except especialista.HistoriaInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")


def _hincha(f, *a):
    from backend.analisis import hincha
    try:
        return f(*a)
    except hincha.HinchaInvalido as e:
        raise HTTPException(422, str(e))
    except KeyError as e:
        raise HTTPException(404, f"el fixture {e} no está en nuestra base")


@app.get(API + "/analisis/cowork/hincha/medida")
def cowork_hincha_medida():
    """Cómo le va al hincha único con los partidos ya jugados (en prueba: no pesa)."""
    from backend.analisis import hincha
    return hincha.medida()


@app.get(API + "/analisis/cowork/{fixture_id}/hincha")
def cowork_hincha(fixture_id: int):
    """Lo que el hincha lee para responder: los números de los dos equipos, su ficha, su
    historia y los hechos de hoy. Sin la conclusión ni el pronóstico del parte."""
    from backend.analisis import hincha
    return _hincha(hincha.encargo, fixture_id)


@app.post(API + "/analisis/cowork/{fixture_id}/hincha")
def cowork_hincha_guardar(fixture_id: int, body: dict = Body(...)):
    """Sella la respuesta del hincha para un lado, antes del pitazo. En prueba."""
    from backend.analisis import hincha
    return _hincha(hincha.guardar, fixture_id, body)


@app.post(API + "/analisis/cowork/{fixture_id}/hincha/juicio")
def cowork_hincha_juicio(fixture_id: int, body: dict = Body(...)):
    """Después del partido: si se vio lo que el hincha dijo que se vería."""
    from backend.analisis import hincha
    return _hincha(hincha.juzgar, fixture_id, body.get("equipoId"), body.get("juicio"), body.get("prueba"))


@app.post(API + "/analisis/cowork/{fixture_id}/dt")
def cowork_corregir_dt(fixture_id: int, body: DtBody):
    """Cambia SOLO el `dt` de uno o los dos lados; el resto del parte queda
    intacto (ni cohorte, ni coherencia, ni pronóstico, ni veredicto)."""
    from backend.analisis import parte as cowork
    try:
        return cowork.corregir_dt(fixture_id, {"a": body.a, "b": body.b})
    except cowork.ParteInvalido as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")


class CuarentenaBody(BaseModel):
    motivo: str = ""
    # true = fuera de toda métrica, pero sus lecciones siguen fijando rúbrica
    ensena: bool = False


@app.post(API + "/analisis/cowork/{fixture_id}/cuarentena")
def cowork_cuarentena(fixture_id: int, body: CuarentenaBody):
    """Aparta un caso del aprendizaje, con motivo. NO está abierto a Cowork.

    Cuarentena POR CRITERIO, NUNCA POR RESULTADO: se pone por lo que le faltaba
    al parte antes del pitazo (DT viejo, TDE sin nivel, rodaje), no porque el
    veredicto salió fallo. Se guarda el veredicto que tenía el caso al ponerla,
    para que una auditoría vea si se puso después de saber cómo terminó."""
    from backend.analisis import parte as cowork
    try:
        return cowork.poner_cuarentena(fixture_id, body.motivo, body.ensena)
    except cowork.ParteInvalido as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")


@app.delete(API + "/analisis/cowork/{fixture_id}/cuarentena")
def cowork_cuarentena_quitar(fixture_id: int):
    from backend.analisis import parte as cowork
    try:
        return cowork.quitar_cuarentena(fixture_id)
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")


class DescarteCohorteBody(BaseModel):
    nota: str = ""


@app.post(API + "/analisis/cowork/cohortes/{cohorte}/descartar")
def cowork_descartar_cohorte(cohorte: str, body: DescarteCohorteBody):
    """Descarta en bloque las lecciones pendientes de una cohorte vieja. NO está
    abierto a Cowork, y la vigente se rechaza: sus lecciones se miran una a una."""
    from backend.analisis import lecciones
    try:
        return lecciones.descartar_cohorte(cohorte, body.nota)
    except lecciones.LeccionInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay casos cerrados en la cohorte {cohorte!r}")


class DesmentidoBody(BaseModel):
    lado: str = ""
    fuente: str = ""
    nota: str = ""


@app.post(API + "/analisis/cowork/{fixture_id}/banco-desmentido")
def cowork_desmentir_banco(fixture_id: int, body: DesmentidoBody):
    """El DT del banco que trae la alineación de la API está mal en ese lado, y
    la fuente lo prueba: la cuarentena automática por DT equivocado deja de
    comparar ese lado. NO está abierto a Cowork (es un criterio del usuario)."""
    from backend.analisis import parte as cowork
    try:
        return cowork.desmentir_banco(fixture_id, body.lado, body.fuente, body.nota)
    except cowork.ParteInvalido as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")


@app.delete(API + "/analisis/cowork/{fixture_id}/banco-desmentido/{lado}")
def cowork_quitar_desmentido(fixture_id: int, lado: str):
    from backend.analisis import parte as cowork
    try:
        return cowork.quitar_desmentido(fixture_id, lado)
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")


@app.post(API + "/analisis/cowork/lecciones/{clave}")
def cowork_leccion_mover(clave: str, body: LeccionBody):
    """Mueve una lección de estado. NO está abierto al token de Cowork.

    El agente lee sus lecciones; declarar aplicada la suya es del usuario. Y
    marcar `aplicada` exige la versión del skill donde entró: sin eso el
    cambio no se puede auditar seis meses después."""
    from backend.analisis import lecciones
    try:
        return lecciones.mover(clave, body.estado, body.aplicadaEn, body.nota)
    except lecciones.LeccionInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay lección con clave {clave!r} "
                                 "(la clave es fixtureId:lado, ej. 1550964:a)")


@app.post(API + "/analisis/cowork")
def cowork_depositar(payload: dict):
    """Deposita el parte de un partido (idempotente por fixtureId).

    Lo que NO hay que mandar porque lo calcula el backend: total, máximo
    alcanzable, porcentaje, clasificación, IP, reducción por zona, ramas A/B,
    F3, F4, y los nombres/fecha del partido. Ver docs/COWORK.md."""
    from backend.analisis import parte as cowork
    try:
        recibo = cowork.guardar(payload)
    except cowork.ParteInvalido as e:
        raise HTTPException(422, str(e))
    # EL EFE CALCULADO, EN EL RECIBO (02/12/2026, ahorro de tokens): el analista releía el
    # parte entero con un GET solo para decir el EFE % de cada equipo en su respuesta final.
    try:
        equipos = (cowork.dto(int(recibo["fixtureId"])) or {}).get("equipos") or {}
        recibo["efe"] = {lado: {"equipo": e.get("nombre"), "porcentaje": e.get("porcentaje"),
                                "clasificacion": e.get("clasificacion")}
                         for lado, e in equipos.items() if isinstance(e, dict)}
    except Exception:  # noqa: BLE001 — el recibo vale igual sin el resumen: se lee con el GET de siempre
        pass
    return recibo


@app.get(API + "/analisis/cowork/reventones")
def cowork_reventones(liga: int = Query(..., description="id de la liga (Liga 1 Perú = 281)"),
                      meses: int = Query(default=6, ge=1, le=36), limite: int = Query(default=60, ge=1, le=300),
                      conFicha: bool = False):
    """Los reventones que valen un estudio hacia atrás (backend/analisis/reventones.py):
    burbujas de ≥ 3 partidos, o de 2 con la K pico sobre la mediana del equipo, con
    si hay ficha del partido y si ya están estudiadas. 0 tokens, 0 requests."""
    from backend.analisis import reventones
    return reventones.candidatos(liga, meses, limite, conFicha)


@app.get(API + "/analisis/cowork/reventones/resumen")
def cowork_reventones_resumen(liga: int | None = None):
    """Lo estudiado junto: por tipo de reventón, cuántos por mecanismo y por señal
    previa. Frecuencia descriptiva, NO probabilidad de reventar."""
    from backend.analisis import reventones
    return reventones.resumen_global(liga)


@app.get(API + "/analisis/cowork/reventones/backtest")
def cowork_reventones_backtest():
    """El ÚLTIMO backtest de las lecciones (backend/backtest_lecciones.py), GUARDADO:
    se LEE, no se corre. Correrlo es calibración pesada y sigue siendo del token
    maestro (`GET /analisis/burbujas/backtest?lecciones=true` o el CLI con
    --lecciones); leer el resultado no cuesta nada y es lo que el estudio de
    reventones necesita para saber qué lección tiene denominador."""
    from backend import backtest_lecciones
    r = backtest_lecciones.leer()
    cal = backtest_lecciones.leer("calibracion")
    if r is None and cal is None:
        raise HTTPException(404, "todavía no se corrió el backtest de las lecciones: "
                                 "python -m backend.backtest_burbuja --padron --lecciones (o el endpoint maestro)")
    # la última calibración (--calibrar) viaja aparte: es la que propone los puntos
    return {**(r or {}), "calibracionGuardada": cal}


@app.get(API + "/analisis/cowork/reventones/{fixture_id}/{equipo_id}")
def cowork_reventon_ficha(fixture_id: int, equipo_id: int):
    """El reventón al día del partido: burbuja y nivel de los dos con la historia
    cortada antes, ficha táctica, DT de cada banco y el estudio si ya existe."""
    from backend.analisis import reventones
    try:
        return reventones.ficha(fixture_id, equipo_id)
    except reventones.EstudioInvalido as e:
        raise HTTPException(400, str(e))


@app.post(API + "/analisis/cowork/reventones/{fixture_id}/{equipo_id}/estudio")
def cowork_reventon_estudio(fixture_id: int, equipo_id: int, body: dict = Body(...)):
    """Guarda el estudio de un reventón: mecanismo y señales previas de listas
    cerradas, TDE de los dos, DTP, EFE y lecciones por skill. Población
    post_resultado: fija rúbrica, no mueve números. Re-postear reemplaza."""
    from backend.analisis import reventones
    try:
        return reventones.guardar_estudio(fixture_id, equipo_id, body)
    except reventones.EstudioInvalido as e:
        raise HTTPException(422, str(e))


# ── incidencias de las corridas: lo roto, para la rutina de mantenimiento ──
@app.post(API + "/analisis/cowork/incidencias")
def cowork_incidencias_depositar(body: dict = Body(...)):
    """La corrida deposita su «Roto o a mirar»: `{origen, corrida?, items:
    [{titulo, area, severidad?, detalle?, fixtureId?, fixtures?}]}`. Una abierta con el
    mismo título (y partido) no se duplica: suma `veces`."""
    from backend.analisis import incidencias
    try:
        return incidencias.depositar(body)
    except incidencias.IncidenciaInvalida as e:
        raise HTTPException(422, str(e))


@app.get(API + "/analisis/cowork/incidencias")
def cowork_incidencias(estado: str = "abierta", limite: int = Query(default=200, ge=1, le=1000)):
    """Las incidencias por estado (por defecto las abiertas), graves y repetidas primero."""
    from backend.analisis import incidencias
    return incidencias.listar(estado, limite)


@app.get(API + "/analisis/cowork/incidencias/causas")
def cowork_incidencias_causas(recurrentes: bool = False):
    """Las familias de causa (27/10/2026): la misma causa escrita con otras
    palabras, con su `conocida` (la última cerrada), `recurrente` (dato_api en
    3+ partidos sin decisión del usuario) y `reaparece` (volvió después de un PR)."""
    from backend.analisis import incidencias
    return incidencias.causas(solo_recurrentes=recurrentes)


class DecisionBody(BaseModel):
    aprobar: bool
    nota: str = ""
    hecha: bool = False


@app.post(API + "/analisis/cowork/incidencias/{inc_id}/decision")
def cowork_incidencia_decision(inc_id: int, body: DecisionBody):
    """El usuario decide una incidencia en `usuario` desde la app (llave
    maestra; NO está abierto a Cowork): aprobada la implementa el
    mantenimiento, rechazada queda `por_diseno` con la decisión."""
    from backend.analisis import incidencias
    try:
        return incidencias.decidir(inc_id, body.aprobar, body.nota, body.hecha)
    except incidencias.IncidenciaInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay incidencia {inc_id}")


@app.post(API + "/analisis/cowork/incidencias/{inc_id}/estado")
def cowork_incidencia_estado(inc_id: int, body: dict = Body(...)):
    """`{estado, resolucion, pr?, cuarentena?}`: qué se hizo con ella. Cerrar exige
    `resolucion`; `cuarentena` = {fixtures, motivo, ensena} es la propuesta
    estructurada que la tarjeta del usuario aplica en un paso."""
    from backend.analisis import incidencias
    try:
        return incidencias.cambiar_estado(inc_id, body)
    except incidencias.IncidenciaInvalida as e:
        raise HTTPException(422, str(e))
    except KeyError:
        raise HTTPException(404, f"no hay incidencia {inc_id}")


@app.get(API + "/analisis/cowork/conclusion-reconstruida/pendientes")
def cowork_reconstruida_pendientes():
    """Los partes del skill nuevo (desde el 15/12/2026) que esperan su conclusión
    reconstruida a ciegas, y cuántos quedan fuera por motivo. No trae resultados. 0 tokens."""
    from backend.analisis import reconstruida
    return reconstruida.pendientes()


@app.get(API + "/analisis/cowork/{fixture_id}/a-ciegas")
def cowork_a_ciegas(fixture_id: int):
    """El parte tal como se depositó antes del pitazo, sin el resultado ni nada de
    después: lo único que lee quien reconstruye la conclusión. 409 si no entra."""
    from backend.analisis import reconstruida
    try:
        return reconstruida.a_ciegas(fixture_id)
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")
    except reconstruida.NoElegible as e:
        raise HTTPException(409, str(e))


@app.post(API + "/analisis/cowork/{fixture_id}/conclusion-reconstruida")
def cowork_reconstruida(fixture_id: int, body: dict = Body(...)):
    """Sella la conclusión reconstruida a ciegas ({valor, frase, porque}); una vez y no
    se reescribe (409 con la sellada). Se mide aparte de la del analista."""
    from backend.analisis import reconstruida
    try:
        return reconstruida.sellar(fixture_id, body)
    except KeyError:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")
    except reconstruida.YaSellada as e:
        raise HTTPException(409, {"detail": str(e), "conclusionReconstruida": e.existente})
    except (reconstruida.NoElegible, ValueError) as e:
        raise HTTPException(422, str(e))


@app.get(API + "/analisis/cowork/{fixture_id}")
def cowork_parte(fixture_id: int):
    """El parte con lo calculable ya calculado (lectura pura, cero créditos)."""
    from backend.analisis import parte as cowork
    dto = cowork.dto(fixture_id)
    if not dto:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")
    # la conclusión reconstruida a ciegas (20/12/2026), aparte de la del analista; null si no hay
    try:
        from backend.analisis import reconstruida
        dto["conclusionReconstruida"] = reconstruida.de(fixture_id)
    except Exception:  # noqa: BLE001 — sin la tabla el parte se sirve igual, sin la reconstruida
        dto["conclusionReconstruida"] = None
    return dto


@app.get(API + "/analisis/cowork/{fixture_id}/fichas")
def cowork_fichas(fixture_id: int, skill: str | None = None, detalle: str = "breve", ids: str | None = None):
    """LAS FICHAS QUE DISPARAN EN ESTE PARTIDO (DEUDA 51, etapa 3): por skill,
    los principios y las fichas que valen, con su texto y el porqué. Funciona
    antes del parte (desde el expediente) y después. Falla hacia abierto: una
    ficha sin dato para decidir, vale. 0 tokens, 0 requests."""
    from backend.analisis import disparo, fichas
    if skill and skill not in fichas.skills():
        raise HTTPException(422, f"skill desconocido: {skill} (uno de {', '.join(fichas.skills())})")
    if detalle not in ("breve", "completo"):
        raise HTTPException(422, "detalle: breve | completo")
    pedidas = [x.strip() for x in (ids or "").split(",") if x.strip()]
    desconocidas = [x for x in pedidas if fichas.ficha(x) is None]
    if desconocidas:
        raise HTTPException(422, f"fichas desconocidas: {', '.join(desconocidas[:10])}")
    get_fixture(fixture_id)   # 404 si no está en nuestra base
    return disparo.respuesta(fixture_id, skill, detalle, pedidas or None)


@app.delete(API + "/analisis/cowork/{fixture_id}")
def cowork_borrar(fixture_id: int):
    """Descarta el parte (y su once) para volver a depositarlo limpio."""
    from backend.analisis import parte as cowork
    if not cowork.borrar(fixture_id):
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")
    return {"borrado": fixture_id}


class LadoVeredictoBody(BaseModel):
    veredicto: str = ""          # acierto | parcial | fallo
    queP: str = ""               # qué pasó, en una frase
    leccion: str = ""
    skill: str = ""              # a qué skill le toca la lección
    reglaTocada: str = ""
    # la ficha que juzga, de una lista cerrada (DEUDA 51, backend/analisis/leccion_id.py):
    # un id de las fichas del skill o «nueva» con `reglaPropuesta`; y su clase (VER-clase)
    reglaId: str = ""
    clase: str = ""
    reglaPropuesta: str = ""
    # las lecciones después de la primera: [{skill, reglaTocada, reglaId, clase, leccion, queP}]
    otrasLecciones: list = []
    # ¿apareció lo que la matriz escribió para el escenario jugado?
    # {aparecio: si|parcial|no, que: "…"} — observación, sin tasa
    escenario: dict = {}
    # por qué se cortó cada burbuja de objetivo.otrasFamilias marcada porExplicar:
    # [{familia, ambito, mecanismo (lista del estudio de reventones), porque}]
    cortes: list = []


class VeredictoBody(BaseModel):
    # EXTRAS PERMITIDOS, PERO DELATADOS. Antes el modelo los tiraba en silencio
    # y un campo mal escrito era indistinguible de uno que nunca se mandó: el
    # mismo agujero que ya nos costó dos corridas en el parte. Ahora llegan y
    # `guardar_veredicto` los devuelve en `rechazos` con una sugerencia.
    model_config = ConfigDict(extra="allow")

    # población del caso: decide si acredita o si solo fija rúbrica
    seleccion: str               # ciega | por_resultado | post_resultado
    modoEvaluacion: str          # PRE | COND
    # salvedad sobre un caso que SÍ acredita: no cambia la población, pero la
    # deja auditable sin leer prosa
    mancha: str = ""
    falsadorCumplido: bool | None = None
    porLado: dict[str, LadoVeredictoBody] = {}
    notas: str = ""


def _con_banco(d: dict, fixture_id: int) -> dict:
    """EL BANCO PROBABLE, UNA SOLA LISTA (17/11/2026, A8 de la EFE v1.10 = `bancoOfensivo`
    del DTP v1.8 = punto 2 del TDE v0.1.26): la misma en f1, dtp y tde."""
    from backend.analisis import banco
    try:
        d["bancoProbable"] = banco.banco_probable(fixture_id)
    except Exception as e:  # noqa: BLE001 — sin la lista el insumo sigue sirviendo; se dice por qué
        d["bancoProbable"] = {"error": f"no se pudo calcular: {e}"}
    return d


@app.get(API + "/analisis/cowork/dtp/{fixture_id}")
def cowork_dtp(fixture_id: int):
    """Los insumos del DTP que salen de NUESTRA base (ficha de partido ya
    ingestada): partido anterior con goles, posesión y el marcador que la
    produjo, XI de referencia con carriles, cambios, parejas nuevas, descanso y
    la apertura declarada antes del partido anterior (lo que el CIERRE valida).
    0 tokens, 0 requests. No es el DTP: el juicio lo escribe quien analiza."""
    from backend.analisis import dtp_cowork
    d = dtp_cowork.ficha(fixture_id)
    if not d:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")
    return _con_banco(d, fixture_id)


@app.get(API + "/analisis/cowork/f1/{fixture_id}")
def cowork_f1(fixture_id: int):
    """La tabla F1 armada desde la base: por lado, los candidatos con su
    `jugadorId`, zona, rol SUGERIDO por minutos y los `decisivo` que no pueden
    faltar (los que, si faltan, disparan F1-DECISIVO-FUERA en el parte).
    0 tokens, 0 requests: sale de la plantilla ya ingestada."""
    from backend.analisis import f1_base
    d = f1_base.tabla(fixture_id)
    if not d:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")
    return _con_banco(d, fixture_id)


@app.get(API + "/analisis/cowork/tde/{fixture_id}")
def cowork_tde(fixture_id: int, request: Request):
    """Los insumos del TDE que salen de NUESTRA base, ya calculados.

    No devuelve el IE: devuelve lo que el skill manda tomar del motor —P1a es
    «input inviolable», F2 es «dato del motor o no es dato»— más F1, que sale
    de las alineaciones ya ingestadas. Y declara en `noCalculables` los 16
    indicadores que siguen siendo juicio, con el motivo de cada uno: pedirle a
    un modelo que escriba un μ que ya tenemos calculado es lento, caro y peor.
    """
    from backend.analisis import tde as tdemod
    d = tdemod.ficha(fixture_id)
    if not d:
        raise HTTPException(404, f"el fixture {fixture_id} no está en nuestra base")
    # la ventaja por fuerza sale de la probabilidad de la casa: para Cowork viaja
    # tapada hasta que el 1X2 ciego esté sellado (22/11/2026)
    if getattr(request.state, "cowork", False):
        from backend.analisis import ciego as _ciego
        if _ciego.tapado(fixture_id):
            ref = d.get("referencias") or {}
            ref["ventajaPorFuerza"] = {"a": None, "b": None, "pendienteCiego": True,
                                       "nota": "sale de la cuota: se abre cuando sellás el 1X2 ciego "
                                               f"(POST analisis/cowork/{fixture_id}/ciego); volvé a "
                                               "pedir este TDE antes de escribir la rama de ventaja"}
            d["referencias"] = ref
    return _con_banco(d, fixture_id)


def _burbujas_resumen(b: dict) -> dict:
    """La respuesta de /burbujas sin las listas que el análisis no lee: los reventones
    uno por uno y el historial por período de cada familia, y el detalle de las otras
    familias (quedan sus `lineas`, `perfilDc` y `condicion`). En producción eran 90 KB
    por equipo y quedan unos 13: mismos números de riesgo, extremo, espina y goles."""
    for fam in (b.get("familias") or {}).values():
        if isinstance(fam, dict):
            fam.pop("reventones", None)
            fam.pop("historialPorPeriodo", None)
    if isinstance(b.get("otrasFamilias"), dict):
        b["otrasFamilias"].pop("familias", None)
    return b


def _especialista_memoria(equipo_id: int):
    from backend.analisis import especialista
    return especialista.memoria(equipo_id)


@app.get(API + "/analisis/cowork/expediente/{fixture_id}")
def cowork_expediente(fixture_id: int, request: Request):
    """EL EXPEDIENTE DEL PARTIDO (02/12/2026, ahorro de tokens): todo lo que el
    analista leía de la base en ocho llamadas, en una. Son las MISMAS respuestas
    de `antecedentes`, `fixtures/{id}`, `tde`, `dtp`, `f1`, `/burbujas?proximo=`
    de los dos equipos y `predicciones` —se arman llamando a esas mismas rutas—,
    con `bancoProbable` una sola vez y las burbujas sin las listas que el
    análisis no lee. Una parte que no se pudo armar viaja con `error` y se pide
    por su ruta de siempre. Respeta el 1X2 ciego: no trae cuotas, y la ventaja
    por fuerza del TDE viene tapada hasta el sello. 0 tokens, 0 requests."""
    f = get_fixture(fixture_id)

    def parte(fn):
        try:
            return fn()
        except HTTPException as e:
            return {"error": str(e.detail)}
        except Exception as e:  # noqa: BLE001 — una parte caída no tumba el expediente: se pide por su ruta
            return {"error": f"no se pudo armar: {e}"}

    tde, dtp, f1 = (parte(lambda: cowork_tde(fixture_id, request)), parte(lambda: cowork_dtp(fixture_id)),
                    parte(lambda: cowork_f1(fixture_id)))
    banco = None
    for d in (tde, dtp, f1):      # es UNA lista, repetida en las tres: viaja una vez
        if isinstance(d, dict) and "bancoProbable" in d:
            b = d.pop("bancoProbable")
            banco = banco if banco is not None else b
    return {
        "fixtureId": fixture_id,
        "fixture": parte(lambda: fixture_dto(f)),
        "antecedentes": parte(lambda: cowork_antecedentes(fixture_id, 5)),
        "tde": tde, "dtp": dtp, "f1": f1, "bancoProbable": banco,
        "burbujas": {
            "local": parte(lambda: _burbujas_resumen(equipo_burbujas(f["home_team_id"], None, fixture_id))),
            "visita": parte(lambda: _burbujas_resumen(equipo_burbujas(f["away_team_id"], None, fixture_id))),
        },
        "prediccion": parte(lambda: prediccion(fixture_id)),
        # LA LLAVE ANTES DE LA VUELTA (16/12/2026, incidencia 1582, Bucaramanga–
        # Santa Fe 1655702, vuelta de la final del Clausura colombiano con 0-2 en
        # la ida): la base la calculaba en la ficha (`llaveAntes`), pero el
        # expediente no la llevaba y el analista sacó el global de la prensa.
        # Lo que la base calcula viaja en la llamada que el analista sí hace.
        "llaveAntes": parte(lambda: _llave_antes(fixture_id)),
        # LA MEMORIA DEL ESPECIALISTA (05/12/2026): ficha y últimas entradas de cada
        # lado que tiene especialista; null el que no (no lleva párrafo en el Ensayo)
        "especialistas": {
            "local": parte(lambda: _especialista_memoria(f["home_team_id"])),
            "visita": parte(lambda: _especialista_memoria(f["away_team_id"])),
        },
        "nota": ("reemplaza a antecedentes, fixtures/{id}, tde, dtp, f1, las dos /burbujas?proximo= y predicciones: "
                 "no las pidas aparte salvo la parte que traiga `error`. `llaveAntes` (la ida y el global de una "
                 "vuelta) es la de la ficha: no la busques en la prensa. Las burbujas vienen sin `reventones`, "
                 "`historialPorPeriodo` ni `otrasFamilias.familias`; `bancoProbable` va una sola vez, arriba."),
    }


# lo que el cierre de un partido no lee del parte (02/12/2026): ni el prompt «VALIDAR LO DE
# AYER» ni el encargo del veredicto los nombran, y entre todos pesan unos 38 KB por parte
_PARTE_SIN_PARA_CIERRE = ("desconfianza", "vsMercado", "entrada")


def _parte_para_cierre(p: dict) -> dict:
    p = {k: v for k, v in p.items() if k not in _PARTE_SIN_PARA_CIERRE}
    if isinstance(p.get("timeline"), dict):
        p["timeline"] = {k: v for k, v in p["timeline"].items() if k != "eventos"}
    if isinstance(p.get("equipos"), dict):
        p["equipos"] = {lado: ({k: v for k, v in e.items() if k not in ("disponibilidad", "plantel")}
                               if isinstance(e, dict) else e) for lado, e in p["equipos"].items()}
    return p


@app.get(API + "/analisis/cowork/expediente-veredicto/{fixture_id}")
def cowork_expediente_veredicto(fixture_id: int):
    """EL EXPEDIENTE DEL CIERRE (02/12/2026, ahorro de tokens): lo que el analista
    del veredicto leía en tres llamadas, en una. `parte` es el GET del parte sin
    lo que el cierre no lee (los eventos del timeline, la disponibilidad y el
    plantel de cada equipo, `desconfianza`, `vsMercado` y `entrada`); `objetivo`
    es `…/objetivo` y `ficha` es `fixtures/{id}/ficha`, las dos enteras. Una
    parte que no se pudo armar viaja con `error` y se pide por su ruta."""
    from backend.analisis import parte as cowork
    d = cowork.dto(fixture_id)
    if not d:
        raise HTTPException(404, f"no hay parte de Cowork para el fixture {fixture_id}")

    def parte(fn):
        try:
            return fn()
        except HTTPException as e:
            return {"error": str(e.detail)}
        except Exception as e:  # noqa: BLE001 — una parte caída no tumba el expediente: se pide por su ruta
            return {"error": f"no se pudo armar: {e}"}

    return {
        "fixtureId": fixture_id,
        "parte": _parte_para_cierre(d),
        "objetivo": parte(lambda: cowork_objetivo(fixture_id)),
        "ficha": parte(lambda: fixture_ficha(fixture_id)),
        "nota": ("reemplaza a GET analisis/cowork/{id}, …/{id}/objetivo y fixtures/{id}/ficha: no las pidas aparte "
                 "salvo la parte que traiga `error`. El parte viene sin `timeline.eventos`, sin `disponibilidad` ni "
                 "`plantel` de cada equipo y sin `desconfianza`, `vsMercado` ni `entrada`; si necesitás alguno, "
                 "está en GET analisis/cowork/{id}."),
    }


@app.post(API + "/analisis/cowork/{fixture_id}/ciego")
def cowork_ciego(fixture_id: int, body: dict = Body(...)):
    """EL CIEGO: la lectura propia del analista ANTES de ver la cuota. Desde el
    24/11/2026 son DOS lecturas, una por equipo (`{ganaLocal, ganaVisita,
    porque}`, en %): el empate es 100 − las dos, y si se cruzan el empate del
    motor las calza. Sigue aceptando el 1X2 (`{local, empate, visita, porque}`). Antes del pitazo y antes del
    parte; el primero manda (409 con el sellado si ya hay uno). Abre las cuotas
    del partido al token de Cowork. docs/METODO_APUESTA.md, «El 1X2 ciego»."""
    from backend.analisis import ciego as _ciego, parte as cowork
    try:
        # si las dos lecturas se cruzan (suman más de 100), el empate del MOTOR las
        # calza: sale del nivel de los dos, no de la cuota (24/11/2026)
        sello = _ciego.sellar(fixture_id, body, hay_parte=cowork.existe_vigente(fixture_id),
                              empate_motor=lambda: _ciego.empate_motor(fixture_id))
    except _ciego.CiegoYaSellado as e:
        raise HTTPException(409, {"detail": str(e), "ciego": e.existente})
    except _ciego.CiegoInvalido as e:
        raise HTTPException(422, str(e))
    # LO QUE EL SELLO ABRE, EN LA MISMA RESPUESTA (02/12/2026, ahorro de tokens): el analista
    # pedía después las cuotas y otra vez los insumos del TDE solo por la ventaja por fuerza.
    # Dos llamadas menos por partido; si algo falla, el sello ya quedó y se pide como antes.
    try:
        from backend.analisis import tde as _tde
        despues = {"cuotas": cuotas(fixture_id), "ventajaPorFuerza": _tde._ventaja_por_fuerza(fixture_id)}
    except Exception as e:  # noqa: BLE001 — el sello no depende de esto: se avisa y se pide aparte
        despues = {"error": f"no se pudo adjuntar: {e}"}
    return {**sello, "despuesDelSello": despues} if isinstance(sello, dict) else sello


@app.get(API + "/analisis/cowork/{fixture_id}/ciego")
def cowork_ciego_leer(fixture_id: int):
    from backend.analisis import ciego as _ciego
    c = _ciego.de(fixture_id)
    if not c:
        raise HTTPException(404, f"el partido {fixture_id} no tiene 1X2 ciego sellado")
    return {"fixtureId": fixture_id, "ciego": c}


@app.get(API + "/analisis/cowork/veredictos/pendientes")
def cowork_veredictos_pendientes(
    horas: int = Query(default=12, ge=0, le=720),
    limite: int = Query(default=50, ge=1, le=200),
):
    """Partes sin veredicto cuyo partido arrancó hace más de `horas`.

    Es el disparador de la validación (fase B de docs/APRENDIZAJE.md): nadie
    tiene que acordarse de nada y lo que no se validó hoy sigue mañana.

    Devuelve un SOBRE con `pendientes` + `noListados` + `criterio`, no una
    lista pelada: un `[]` no distingue "no hay nada que cerrar" de "los
    partidos siguen jugándose", y quien corre la validación se queda sin saber
    si esperar o seguir. `horas` se cuenta desde el SAQUE (no guardamos la
    hora de término), así que subirlo ESTRECHA la búsqueda."""
    from backend.analisis import parte as cowork
    return cowork.pendientes_veredicto(horas, limite)


@app.post(API + "/analisis/cowork/{fixture_id}/veredicto")
def cowork_veredicto(fixture_id: int, body: VeredictoBody):
    """Cierra el caso 12 h después: ¿acertó el pronóstico?

    Lo objetivo lo calcula el backend y viaja en la respuesta (marcador, si
    acertó el 1X2, el Brier, si cayó gol en la ventana del TDE, y los goles
    con su minuto). Lo que llega de fuera es el juicio: por qué falló, la
    lección, y —esto es lo que no se puede deducir— si el caso es CIEGO o
    está contaminado. Sin pronóstico previo no se escribe veredicto en la
    cadena del equipo: se dice en `sinPronosticoPrevio`."""
    from backend.analisis import parte as cowork
    try:
        # `exclude_unset`: un campo con default rellenaba la clave aunque nadie
        # la mandara, y `falsadorCumplido` (default None) pisaba con null lo que
        # ya estaba guardado. Ausente tiene que llegar ausente para que el
        # backend pueda distinguir «no lo mandé» de «borralo».
        return cowork.guardar_veredicto(fixture_id, body.model_dump(exclude_unset=True))
    except cowork.ParteInvalido as e:
        raise HTTPException(422, str(e))


@app.get(API + "/analisis/cowork/{fixture_id}/objetivo")
def cowork_objetivo(fixture_id: int):
    """Lo objetivo del caso sin veredicto todavía: el GET del veredicto da 404
    hasta el primer POST, y quien lo escribe necesita saber antes qué
    escenario de la matriz se jugó (corrida de veredictos, 16/10/2026)."""
    from backend.analisis import parte as cowork
    o = cowork.objetivo_de(fixture_id)
    if o is None:
        raise HTTPException(404, f"el fixture {fixture_id} no tiene parte depositado")
    return o


@app.get(API + "/analisis/cowork/{fixture_id}/veredicto")
def cowork_veredicto_leer(fixture_id: int):
    """El veredicto guardado con su parte objetiva recalculada al leer."""
    from backend.analisis import parte as cowork
    v = cowork.veredicto_de(fixture_id)
    if not v:
        raise HTTPException(404, f"el fixture {fixture_id} todavía no tiene veredicto")
    return v


@app.post(API + "/analisis/cowork/{fixture_id}/xi")
def cowork_xi(fixture_id: int, body: XiBody):
    """Llega el once y se cierra el bloque F — en local, gratis y al instante.

    Tres caminos, mismo resultado: `desdeFicha` (lo que ya capturó
    API-Football), el once a mano en `a`/`b` (el pantallazo que el usuario le
    pasa a Cowork), o los dos mezclados. Recalcula IP, reducción por zona,
    F3 y F4 con las fórmulas del protocolo: ningún modelo interviene."""
    from backend.analisis import parte as cowork
    onces = {l: v.model_dump() for l, v in (("a", body.a), ("b", body.b)) if v and v.once}
    try:
        if onces:
            return cowork.resolver_xi(fixture_id, onces)
        return cowork.resolver_desde_ficha(fixture_id)
    except cowork.ParteInvalido as e:
        raise HTTPException(409, str(e))
