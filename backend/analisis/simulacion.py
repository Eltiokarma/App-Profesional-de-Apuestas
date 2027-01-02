"""SIMULACIÓN DE APUESTA (28/10/2026, pedido del usuario).

Qué habría pasado con una banca si se hubiera apostado con nuestros 1X2
declarados, con tres estrategias puestas lado a lado:

- **plana** (control): 1 unidad a nuestro elegido —el resultado con más
  probabilidad del pronóstico— en cada partido, a la cuota media de las casas.
- **kelly**: el criterio de Kelly sobre NUESTRAS probabilidades. Por partido,
  la selección con la fracción f* = (p·c − 1)/(c − 1) más alta. Con f* ≤ 0 no
  se apuesta: la cuota no paga lo que creemos. Se apuesta f*·banca, entero
  (`kelly`), a la mitad (`kellyMedio`) y a un cuarto (`kellyCuarto`).
- **martingala**: a nuestro elegido, por LÍNEAS (29/10/2026, usuario): cada
  línea es una martingala propia —1 unidad, se DUPLICA tras perder, vuelve a
  1 al ganar—; una apuesta toma la línea libre que más tiempo lleva libre y,
  si todas están ocupadas con partidos en juego, abre una nueva en 1. Si se
  pierden tres a las 15:00, los tres partidos siguientes van por 2.

- **martingala60**: la misma martingala por líneas, solo con nuestro elegido a
  60 %+ (como `plana60` respecto de la plana).

- **proporcional** (EL MÉTODO, 03/11/2026, usuario: «investiguemos el método
  definitivo»): el 1 % de la banca a nuestro elegido, con un FRENO POR TRAMO
  de confianza (<40 · 40-49 · 50-59 · 60+, los de `lecciones`). El tramo se
  pausa si en sus últimos `FRENO_VENTANA` partidos cerrados acertó menos de lo
  que pedía la cuota (1/cuota media), con `FRENO_Z` errores estándar de
  tolerancia y al menos `FRENO_MINIMO` partidos; en pausa sigue ANOTANDO (los
  partidos sin apuesta cuentan), así que vuelve solo cuando el tramo se
  recupera. No busca valor contra el mercado: la cuota la pone la casa y
  nosotros elegimos dónde poner la plata. Medido el 03/11 sobre 374 partes
  (15/09-01/11) con remuestreo por días y con los resultados sorteados según
  el mercado (sin ventaja): ver `docs/METODO_APUESTA.md`.

Las COPAS NACIONALES quedan fuera (29/10/2026, usuario): se analizan, pero un
favorito al 90 % contra uno de quinta a cuota 1.02 no es la apuesta que se mide.

Cuenta SOLO desde `DESDE` (los partidos del 28/10/2026 en adelante, hora de
Lima): lo anterior no se simula. Entran los partes depositados ANTES del
pitazo (`deposito_previo_en`), sin cuarentena, con el 1X2 completo y las tres
cuotas capturadas. Se RECALCULA al leer, como todo lo derivado: un partido
que termina después mueve las bancas siguientes.

Cada apuesta viaja con la VERSIÓN de cada skill que estaba en la cuenta al
depositar el parte; la del 1X2 es la de `sad-analysis`. La versión sale de
`lecciones.CORTE_VERSION` (por día) y, cuando se sabe la hora en que el
usuario subió el zip, de `SUBIDA_VERSION`: un parte de la madrugada del día
del corte se escribió con la versión anterior.

EL TIEMPO ES EL DE LA VIDA REAL (29/10/2026, usuario): se apuesta en el
pitazo y se cobra `DURACION` después. Una apuesta solo sabe lo que ya se
liquidó: los partidos simultáneos —y los que se solapan— se apuestan con la
banca que había antes, ninguno espera el resultado de otro. Lo que está en
juego queda comprometido: una apuesta nueva no puede pasar de la plata libre
(banca − lo comprometido), así que Kelly no se pasa de la banca con ocho
partidos a la vez y la martingala no apuesta plata que ya está en otra línea.

Esto NO es una recomendación de apuesta. La cuota es la media de las casas
en la última captura prepartido y trae su margen.
"""
from __future__ import annotations

import json
import math
import re
import time
import unicodedata
from collections import deque
from datetime import date, datetime, timedelta, timezone
from threading import Lock

from backend import db as saddb
from backend.analisis import ciego as _ciego
from backend.analisis import cierre as _cierre
from backend.analisis import costumbre as _cost
from backend.analisis import semaforo as _sem, veredicto as _vered
from backend.analisis.escala import copas_nacionales
from backend.analisis.lecciones import (CORTE_VERSION, TRAMOS_CONFIANZA, cuotas_goles, cuotas_mercado,
                                       tramo_confianza)

# 00:00 de Lima (UTC−5) del 28/10/2026: «recién desde los partidos de hoy»
DESDE = "2026-10-28 05:00:00"
BANCA_INICIAL = 100.0
UNIDAD = 1.0
# el tramo alto de confianza del 1X2 (el «60+» de lecciones.TRAMOS_CONFIANZA)
CONFIANZA_ALTA = 60.0
# EL MÉTODO POR EL NÚMERO, NO POR EL COLOR (25/11/2026, usuario: «no usemos semáforo,
# usemos algo más continuo… el problema de esa tabla es que impactaría en las
# simulaciones, donde nos guiamos por color»). Medido hacia atrás sobre 1.018 partes
# (14/09-25/11, sin copas): con lo que decimos del elegido en 55 %+, el elegido ganó
# 74,6 % hasta el 04/11 y 75,1 % después (n 350, el 34 % de los partidos), contra el
# mejor verde por razones (61 %). Lo que decimos ya trae la casa (regla 6-B): mientras
# el número siga al mercado, esta serie mide el número de la casa. Las series por
# color no se tocan (docs/METODO_APUESTA.md, «El número, no el color»).
UMBRAL_METODO = 55.0
# …y SIN ALERTAS (25/11/2026, usuario: «agrega la serie 55 %+ sin alertas»): el mismo
# umbral sin DESCONFIAR sobre el elegido ni su burbuja en riesgo alto (las dos alertas
# del «verde sin alertas», sin el color). Hacia atrás, 1.018 partes: con 55 %+ el
# elegido ganó 74,9 %; sin las dos alertas, 80,5 % hasta el 04/11 y 78,0 % después
# (245 partidos). Dentro del 55 %+, con DESCONFIAR ganó 62 % (sin, 77 %) y con riesgo
# alto 67 % (sin, 77 %). Exigir además el verde no suma (78,4 %). Las alertas se
# eligieron el 24/11 con esos partidos: el resultado hacia atrás sale favorecido.
# LA PRIMERA SERIE DE GOLES (25/11/2026, usuario: «esto abre otro abanico de
# apuestas, las apuestas a goles»; docs/revisiones/ESTUDIO_GOLES_CUOTA_2026-11.md).
# Más de 2,5 goles cuando la casa le da 60 % o más (sin margen: más contra menos
# de 2,5, cada una con la media de las casas), salvo el partido PAREJO (ningún lado
# pasa del 50 % en el 1X2 de la casa) y salvo los equipos FLOJOS: la suma del nivel
# de 3 años de los dos (la media de su nivel en los 1.095 días ANTES del partido,
# con 10 niveles al menos) bajo 5,18. Medido hacia atrás en el padrón (4.236
# partidos con cuota de goles, 15/08-24/11): 407 apuestas, acertó 74,2 % contra el
# 72 % que pedía la cuota; plana +3,0 % (+3,7 y +2,3 en las dos mitades). Sin el
# corte de los flojos daba −2,1 %, y con el nivel de 20 en vez del de 3 años +2,2 %.
# El corte de 5,18 salió de esos partidos: lo que vale es lo que pase desde hoy.
# El nivel de 3 años NO entra al motor (DEUDA 44): solo decide esta serie.
GOLES_CASA_MIN = 60.0
GOLES_PAREJO = 50.0
GOLES_NIVEL_LARGO_MIN = 5.18
NIVEL_LARGO_DIAS = 1095
NIVEL_LARGO_MIN_NIVELES = 10
SELECCION_MAS25 = "mas25"
_GOLES_NIVEL_TXT = f"{GOLES_NIVEL_LARGO_MIN:.2f}".replace(".", ",")
# cuánto después del pitazo se cobra: no tenemos la hora de fin de cada
# partido, y 90 minutos con el descanso y el añadido son unas dos horas
DURACION = timedelta(minutes=120)
CLAVES = ("local", "empate", "visita")
# EL MÉTODO (docs/METODO_APUESTA.md): fracción de la banca y su freno por tramo
PROPORCION = 0.01
FRENO_VENTANA = 50     # últimos partidos cerrados del tramo que se miran
FRENO_MINIMO = 15      # con menos, el tramo no se juzga: se apuesta
FRENO_Z = 0.5          # tolerancia, en errores estándar, antes de pausar
# CRITERIO DE CONTACTO (04/11/2026, usuario: «las gráficas de la martingala son
# muy reveladoras»): ¿después de k fallos seguidos del elegido acertamos más que
# el promedio? En los 374 partes del 15/09-01/11 tras 3 fallos se acertó 20 de 30
# (66,7 %) contra el 55,6 %; en los 2.638 partidos de liga de la base, el
# favorito de la casa tras 3 fallos acertó el 51 %. Se toma en serio con
# `CONTACTO_N`+ casos tras `CONTACTO_K` fallos, una tasa de `CONTACTO_TASA`+ y el
# intervalo de confianza entero por encima del promedio. Fijado ANTES de mirar
# los datos nuevos: no se mueve para que se cumpla (docs/METODO_APUESTA.md).
TRAS_FALLOS_K = (1, 2, 3, 4)
CONTACTO_K = 3
CONTACTO_N = 100
CONTACTO_TASA = 0.65
SKILLS = ("sad-analysis", "efe-clasificador", "teorema-del-echado", "diagnostico-tactico")

# Hora (UTC) en que la versión llegó a la cuenta del usuario, cuando se sabe.
# Sin entrada, la versión rige desde las 00:00 UTC del día de su corte.
SUBIDA_VERSION = {
    # el usuario confirmó la subida de los zips el 28/10 hacia las 06:50 de Lima:
    # el tramo de las 04:47 todavía corrió con EFE v1.7 y sad v4.1
    ("efe-clasificador", "v1.8"): "2026-10-28 11:50:00",
    ("sad-analysis", "v4.2"): "2026-10-28 11:50:00",
    # el usuario subió sad v4.3 (goles acotados) el 30/10 a las 05:47 de Lima
    ("sad-analysis", "v4.3"): "2026-10-30 10:47:00",
    # 1143: el usuario subió los cuatro zips el domingo 01/11 hacia las 08:00
    # de Lima; el tramo de las 04:47 de ese día corrió con la versión anterior
    # (efe-dashboard v1.12 no tiene CORTE_VERSION: va con el EFE)
    ("teorema-del-echado", "v0.1.25"): "2026-11-01 13:00:00",
    ("diagnostico-tactico", "v1.7"): "2026-11-01 13:00:00",
    ("efe-clasificador", "v1.9"): "2026-11-01 13:00:00",
    ("sad-analysis", "v4.4"): "2026-11-01 13:00:00",
    # el usuario subió los cinco zips de la tanda del 10/11 hacia las 07:15 de
    # Lima (avisó a las 07:17): lo de la madrugada del 10/11 corrió con la anterior
    # (efe-dashboard v1.13 va con el EFE)
    ("teorema-del-echado", "v0.1.26"): "2026-11-10 12:15:00",
    ("diagnostico-tactico", "v1.8"): "2026-11-10 12:15:00",
    ("efe-clasificador", "v1.10"): "2026-11-10 12:15:00",
    ("sad-analysis", "v4.5"): "2026-11-10 12:15:00",
    # el usuario subió los cinco zips de la tanda del 17/11 (avisó a las 08:24 de
    # Lima; EFE v1.11 y sad v4.6 ya se veían en la cuenta un rato antes): lo que se
    # depositó antes corrió con la anterior (efe-dashboard v1.14 va con el EFE)
    ("teorema-del-echado", "v0.1.27"): "2026-11-17 13:20:00",
    ("diagnostico-tactico", "v1.9"): "2026-11-17 13:20:00",
    ("efe-clasificador", "v1.11"): "2026-11-17 13:20:00",
    ("sad-analysis", "v4.6"): "2026-11-17 13:20:00",
    # el usuario subió sad v4.7 (caso Bayern–Köln: perfil DC del rival, margen
    # apretado, lo que no es motivo) el 21/11 a las 04:41 de Lima: lo depositado
    # antes corrió con la v4.6
    ("sad-analysis", "v4.7"): "2026-11-21 09:41:00",
    # el usuario subió sad v4.8 («¿entrarías?», separacionLiga, cierre de las
    # burbujas) el 21/11 a las 08:40 de Lima: lo depositado antes corrió con la v4.7
    ("sad-analysis", "v4.8"): "2026-11-21 13:40:00",
    # el usuario avisó la subida de los zips de la tanda del 24/11 a las 07:54 de
    # Lima (efe-dashboard v1.15 va con el EFE): lo depositado antes corrió con la
    # anterior
    ("teorema-del-echado", "v0.1.28"): "2026-11-24 12:54:00",
    ("diagnostico-tactico", "v1.10"): "2026-11-24 12:54:00",
    ("efe-clasificador", "v1.12"): "2026-11-24 12:54:00",
    # DEUDA 51: los skills pasan a fichas en el repo (.claude/skills/) y la
    # corrida los carga de ahí; no hay zip. Entraron con el push a main del
    # 14/12 a las 22:17 de Lima: lo depositado antes corrió con la anterior
    ("teorema-del-echado", "v0.2.0"): "2026-12-15 03:18:00",
    ("diagnostico-tactico", "v2.0"): "2026-12-15 03:18:00",
    ("efe-clasificador", "v2.0"): "2026-12-15 03:18:00",
    ("sad-analysis", "v5.0"): "2026-12-15 03:18:00",
    # sad v5.1 (la conclusión del parte, SAD-6G) entró con el merge a main del 20/12
    # hacia las 08:20 de Lima: lo depositado antes corrió con la v5.0
    ("sad-analysis", "v5.1"): "2026-12-20 13:20:00",
    # sad v5.2 (la razón declarada y su historial, SAD-6G-razon) entró con el push a
    # main del 02/01 hacia las 09:39 de Lima: lo depositado antes corrió con la v5.1
    ("sad-analysis", "v5.2"): "2027-01-02 14:39:00",
}

# EL MEDIO: lo que la casa (sin margen) le da al elegido, en % [desde, hasta)
MEDIO = (45.0, 60.0)
# el criterio cuenta desde los partidos del 14/11/2026, 00:00 de Lima
MEDIO_DESDE = "2026-11-14 05:00:00"
MEDIO_ESCALONES = (30, 60)
MEDIO_SEPARACION = 0.05   # pts de ventaja (acierto − lo que pide la cuota) de las puntas sobre el medio
# CÓMO SE PONE LA PLATA FUERA DEL MEDIO (14/11/2026, usuario: «viendo que el
# control seguía creciendo, es evidente que estamos poniendo mal la plata»).
# La ajustada que recuperaba TODA la deuda de la línea en un acierto cayó 27 %
# con el control subiendo: la línea 9 perdió seis seguidas (31/10-03/11, deuda
# 54 u) y se rescató con 90 u y 104 u a favoritos de 1,35 y 1,23. Backtest
# sobre los 240 partidos fuera del medio de producción (28/10-13/11, 100 u):
#   recuperaba todo      207,3 u · caída 27,2 % · apuesta máx 104 · cae con el control subiendo 27,2 %
#   recupera 1/3         150,0 u · caída  7,9 % · apuesta máx  16 ·                             2,2 %
#   proporcional al 3 %  199,1 u · caída 24,4 % · apuesta máx   7 ·                             2,1 %
# (1/2 daba 160,1 · 8,4 % · 28 · 4,3 %; 1/4, 144,6 · 7,5 % · 12 · 1,8 %).
# La del tope del 25 % salió (no evitaba el pozo: recortaba la apuesta y la
# línea seguía cargada).
# EL ORDEN DE LAS APUESTAS (14/11/2026, usuario: «el nuevo método tiene que ver
# con tener cuidado con el orden de las apuestas»): con los mismos 240
# partidos, barajando 1000 veces qué partido cae en qué horario (aciertos y
# cuotas reales), la que recuperaba todo quebraba en el 10,7 % de los órdenes;
# toda martingala depende del orden. La MIXTA no: en el favorito (cuota ≤ 2)
# pone el X % de la banca y en la sorpresa lo que GANA ese X %, X / (cuota − 1).
#   barajado: banca típica · 10 % peor · caída típica · 10 % peor · 1 % peor · bajo 100 u
#   martingala ⅓ (1 u)   149 · 137 · 11,8 % · 23,4 % · 53,4 % · 0,9 %
#   mixta 2 %            150 · 148 · 13,5 % · 19,2 % · 25,6 % · 0 %
#   mixta 3 %            179 · 176 · 19,8 % · 27,8 % · 36,4 % · 0 %
#   mixta 4 %            212 · 205 · 25,8 % · 35,8 % · 46,8 % · 0 %
#   proporcional 3 %     198 · 191 · 25,8 % · 34,7 % · 46,8 % · 0 %
# El usuario eligió la mixta al 3 %, al lado de la martingala ⅓ para comparar.
RECUPERA_FUERA_MEDIO = 1 / 3       # la parte de la deuda de la línea que busca cada apuesta
MIXTA_FUERA_MEDIO = 0.03           # la mixta fuera del medio: 3 % de la banca (o lo que gana el 3 %)
# LA MARTINGALA CUIDADA (18/11/2026, usuario: «veo a martingala hasta el culo…
# es como que no supiera en qué partido duplicar… lo estamos dejando menos
# cuidado que Kelly»). La clásica cayó de 211 u a 5,50 u: duplicaba a ciegas, y
# las apuestas que la hundieron (64 u y 86 u, 15-17/11) fueron EN EL MEDIO, donde
# no hay ventaja (447 partidos: medio 54,8 % de acierto contra 55,4 % que pide la
# cuota; puntas 63,0 % contra 56,6 %). La cuidada le pone tres cuidados:
#   DÓNDE duplica: solo fuera del medio (las puntas, `MEDIO`);
#   CUÁNTO arriesga: la unidad de la línea es el 1 % de la banca cobrada al
#     empezar cada ciclo (como el método y Kelly, crece y se achica con la banca);
#   HASTA DÓNDE: tras `CORTE_CUIDADA` derrotas seguidas la línea acepta la
#     pérdida y vuelve a la unidad (1 · 2 · 4 y corta: a lo más 7 % por línea).
# Backtest sobre los 447 partidos de producción (28/10-17/11, 100 u):
#   orden real: banca · caída máx · apuesta máx
#   barajado (1000 órdenes): banca típica · 10 % peor · caída 1 % peor · bajo 100 u
#   sin ventaja (500, resultados sorteados con la casa): P(banca < 50) · quiebra
#   clásica                       5,5 · 97 % · 86  | 192 ·   0 · 100 % · 21 %  | 66 % · 60 %
#   sin medio (sin corte)       153,7 · 42 % · 64  | 175 ·  92 · 100 % · 11 %  | —
#   corta a 3, en todo          119,6 · 28 % ·  4  | 148 · 125 ·  41 % · 0,4 % | 46 % · 12 %
#   sin medio, corta a 3, 1 u   155,9 ·  9 % ·  4  | 147 · 129 ·  31 % · 0 %   | 24 % · 1,6 %
#   cuidada (sin medio, 3, 1 %) 169,7 · 14 % · 6,7 | 154 · 129 ·  37 % · 0,1 % | 13 % · 0 %
# Cortar a 4 quiebra el 10 % sin ventaja; a 2 es casi la plana. El medio salió
# de datos que se solapan con estos: se mide hacia adelante (docs/METODO_APUESTA.md).
PROPORCION_CUIDADA = 0.01          # la unidad de cada ciclo de la línea: 1 % de la banca cobrada
CORTE_CUIDADA = 3                  # derrotas seguidas tras las que la línea acepta la pérdida
# GANAR FIJO (18/11/2026, usuario: «evalúa un método de poner dinero que sea
# mejor que la mixta 3 %» y «¿es el único camino?»). Fuera del medio cada unidad
# rinde parecido en todas las franjas de la casa (+10 a +14 %), así que conviene
# poner más donde menos se falla: cada apuesta busca GANAR lo mismo
# (`GANAR_FIJO` de la banca / (cuota − 1)), con un tope de `TOPE_GANAR_FIJO`
# veces eso. La mixta ya lo hacía con la sorpresa y dejaba al favorito clavado.
# Cuatro cuidados más: no apuesta en el medio; no apuesta con el semáforo fuera
# de verde (usuario, 18/11: «saber cuándo no apostar»; verde y sin pasarse, 365
# partidos a +12,0 % por unidad contra −16,6 % de los otros 82); no apuesta cuando le damos al
# elegido más de `ALERTA_SOBRE_CASA` puntos sobre la casa (46 partidos a −14 %
# por unidad contra +9 % del resto); y un freno por FRANJA (sorpresa: la casa
# bajo el medio; favorito: sobre el medio) con la regla del método. Medido sobre
# los 447 partidos de producción (28/10-17/11) en docs/METODO_APUESTA.md: es la
# misma muestra donde salieron el medio y la alerta, se mide hacia adelante.
GANAR_FIJO = 0.025                 # lo que cada apuesta busca ganar: 2,5 % de la banca cobrada
# VERDE SIN ALERTAS (24/11/2026, usuario: «agrega las dos series a la
# simulación; también Martingala Cuidada y Ganar Fijo adaptadas al verde sin
# alertas fuera del medio»). No se apuesta si el semáforo del elegido no está en
# verde, si la alerta DESCONFIAR está activa sobre el elegido (sellada o
# recalculada, `alerta_confianza`) o si su burbuja total está en riesgo ALTO
# (`SIN_ALERTAS_RIESGOS`). Medido ese día sobre los partes cerrados (1 u plana,
# las mismas apuestas, contacto.armar):
#   28/10-09/11 (167): verde 154 a 59,1 % +6,5 u · sin alertas 96 a 62,5 % +9,1 u
#                      · sin alertas y fuera del medio 58 a 70,7 % +12,3 u
#   10/11-24/11 (227): verde 194 a 56,2 % −14,7 u · sin alertas 143 a 62,9 % +3,4 u
#                      · sin alertas y fuera del medio 93 a 69,9 % +9,1 u
# El riesgo «muy alto» NO entra: en las dos semanas su elegido ganó 66 % (32) y
# el «alto» 41 % (63); en las anteriores el alto no separó (54 % contra 58 %).
# La regla se armó mirando esos partidos: lo que vale es lo que pase desde
# `SIN_ALERTAS_DESDE` (docs/METODO_APUESTA.md, «Verde sin alertas»).
SIN_ALERTAS_RIESGOS = ("alto",)
SIN_ALERTAS_DESDE = "2026-11-25 05:00:00"   # 00:00 de Lima del 25/11/2026
# LA COSTUMBRE DE SER FAVORITO (01/12/2026, usuario: «esto tendría que ser una señal, como el
# semáforo, y algo en la simulación para aprender a confiar en esa señal… algo más continuo, con
# números»). El número (backend/analisis/costumbre.py): de los 40 partidos de liga anteriores del
# elegido, en qué parte fue favorito por nivel. En 5 años y 25 ligas el favorito gana 38 % con
# costumbre bajo 10 % y 70 % desde 75 %, en escalera y en las dos mitades. Viaja en cada apuesta,
# con su tabla por bandas, y dos series PLANAS —para leerlas contra el control—: sin el favorito
# ocasional (bajo 20 %) y solo con el habitual (50 % o más). Los dos cortes salieron de esos 5
# años: lo que vale es lo que pase desde `COSTUMBRE_DESDE`.
# EL CIERRE DE TORNEO EN SUDAMÉRICA Y MÉXICO (02/12/2026, usuario: «vamos con eso»): una señal de
# NO apostar medida sobre nuestro elegido (backend/analisis/cierre.py). En las 372 cerradas del
# 13/11-30/11, dentro del verde sin alertas fuera del medio el elegido no ganó 50 % en esas ligas
# (48, casi todas en cierre) y 27 % en el resto (95), en las dos mitades. La serie nueva es la
# mejor serie sin esas apuestas. La regla salió de esos partidos: vale lo que pase desde `CIERRE_DESDE`.
CIERRE_DESDE = "2026-12-03 05:00:00"       # 00:00 de Lima del 03/12/2026
COSTUMBRE_OCASIONAL = 20.0
COSTUMBRE_HABITUAL = 50.0
COSTUMBRE_DESDE = "2026-12-02 05:00:00"    # 00:00 de Lima del 02/12/2026
# LA CONCLUSIÓN DEL PARTE (20/12/2026, sad-analysis v5.1; usuario: «que el parte nos diga él gana o
# él no gana, o no sé… no con un porcentaje»). `pronostico.conclusion` de la lista cerrada de
# `parte.CONCLUSION_VALORES`. Se mide SOLO DESDE HOY (usuario: «no lo vamos a hacer desde atrás…
# los skills han cambiado mucho y la narrativa a veces pudo haber estado bugueada»): un parte de
# antes no tiene conclusión, y aunque un re-depósito se la ponga, no cuenta. Por acierto, nunca
# contra la casa: «con todo» tiene que acertar más que «gana», «X no gana» acierta si X no gana y
# «no ir» se juzga por los tropiezos del elegido del número que caza.
CONCLUSION_DESDE = "2026-12-20 05:00:00"    # 00:00 de Lima del 20/12/2026
CONCLUSION_CON_TODO = 2.0                   # «con todo» va con el doble de la unidad
TOPE_GANAR_FIJO = 2.0              # la apuesta no pasa de 2 × eso (5 % de la banca; pega con cuota < 1,50)
FRANJAS_GANAR_FIJO = ("sorpresa", "favorito")

ESTRATEGIAS = (
    ("proporcional", "Proporcional con freno",
     f"{100 * PROPORCION:g} % de la banca a nuestro elegido; un tramo de confianza se pausa si en sus últimos "
     f"{FRENO_VENTANA} partidos acertó menos de lo que pedía la cuota, y vuelve cuando se recupera"),
    # EL MÉTODO SOLO EN VERDE (11/11/2026, usuario: «me apoyaré de ese
    # semáforo»): el mismo 1 % y el mismo freno, pero apuesta solo cuando el
    # semáforo del elegido está en verde (backend/analisis/semaforo.py). En papel
    ("metodoVerde", "Método solo en verde",
     f"el método ({100 * PROPORCION:g} % de la banca y el mismo freno por tramo) apostando solo cuando el "
     "semáforo del elegido está en verde: la espina del elegido lo acompaña y la del rival no dice que siga"),
    ("metodo55", f"Método {UMBRAL_METODO:g} %+",
     f"el método ({100 * PROPORCION:g} % de la banca y el mismo freno por tramo) apostando solo cuando le damos "
     f"al elegido {UMBRAL_METODO:g} % o más: guiado por el número, no por el color"),
    ("metodo55SinAlertas", f"Método {UMBRAL_METODO:g} %+ sin alertas",
     f"el método {UMBRAL_METODO:g} %+ y además sin la alerta DESCONFIAR sobre el elegido ni su burbuja en riesgo "
     "alto: las alertas del verde sin alertas, sin mirar el color"),
    ("golesMas25", "Más de 2,5 goles",
     f"{100 * PROPORCION:g} % de la banca a más de 2,5 goles cuando la casa le da {GOLES_CASA_MIN:g} % o más, salvo "
     f"el partido parejo (ningún lado pasa del {GOLES_PAREJO:g} % en la casa) y salvo los equipos flojos (el nivel "
     f"de 3 años de los dos suma menos de {_GOLES_NIVEL_TXT}); no mira nuestro 1X2"),
    # EL MÉTODO FUERA DEL MEDIO (13/11/2026, usuario: «siento que hay una forma
    # correcta de apostar… por un lado un gran win rate, por otro buena ganancia
    # con bajo win rate»). Medido en 748 partes (14/09-13/11): la ventaja sobre
    # la cuota está en las dos PUNTAS de lo que la casa le da al elegido (< 40 %:
    # +8,4 pts; 60-70 %: +11,3; 70 %+: +9,0) y en el medio no hay (50-60 %: −1,5).
    # Sin el medio (45-60 %) la plana dio +11,5 % (n 465; +12,3 % y +9,9 % en las
    # dos mitades) contra +5,2 % de todos y −5,0 % del medio solo (n 283). Los
    # cortes salieron de esos datos: el criterio cuenta desde `MEDIO_DESDE`.
    # Las series con el marcador (método ⚽, 🟢⚽ y su martingala) se quitaron el
    # mismo día por decisión del usuario: el marcador alineado era la punta de
    # los favoritos; su tabla de win rate sigue.
    ("metodoFueraMedio", "Método fuera del medio",
     f"el método ({100 * PROPORCION:g} % de la banca y el mismo freno por tramo) sin apostar cuando la casa le da "
     f"al elegido entre {MEDIO[0]:g} % y {MEDIO[1]:g} % (sin margen): ahí no le sacamos nada a la cuota"),
    ("plana", "Apuesta plana (control)",
     f"{UNIDAD:g} unidad a nuestro elegido en cada partido"),
    # CONTROL DE CONFIANZA (29/10/2026, usuario): el tramo de 60 %+ es el que
    # más acierta en «Métricas · confianza»; esto mide si además gana plata,
    # porque al favorito claro la cuota le paga poco
    ("plana60", f"Plana solo {CONFIANZA_ALTA:g} %+",
     f"{UNIDAD:g} unidad a nuestro elegido solo cuando le damos {CONFIANZA_ALTA:g} % o más"),
    ("planaSinOcasional", "Plana sin favorito ocasional",
     f"{UNIDAD:g} unidad a nuestro elegido salvo cuando fue favorito por nivel en menos del "
     f"{COSTUMBRE_OCASIONAL:g} % de sus {_cost.VENTANA} partidos de liga anteriores. El corte salió de 5 años de "
     "partidos: vale lo que pase desde el 02/12"),
    ("planaHabitual", "Plana solo favorito habitual",
     f"{UNIDAD:g} unidad a nuestro elegido solo cuando fue favorito por nivel en el {COSTUMBRE_HABITUAL:g} % o más "
     f"de sus {_cost.VENTANA} partidos de liga anteriores. El corte salió de 5 años de partidos: vale lo que pase "
     "desde el 02/12"),
    ("kelly", "Kelly completo",
     "f* = (p·c − 1)/(c − 1) de la banca a la selección con más ventaja; sin ventaja no apuesta"),
    ("kellyMedio", "Kelly ½", "la mitad de la fracción de Kelly"),
    ("kellyCuarto", "Kelly ¼", "un cuarto de la fracción de Kelly"),
    ("martingala", "Martingala",
     f"por líneas: cada línea va {UNIDAD:g} unidad a nuestro elegido, se duplica tras perder y vuelve a "
     f"{UNIDAD:g} al ganar; con todas en juego se abre otra"),
    # la martingala del tramo alto (29/10/2026, usuario): las mismas líneas,
    # solo con los partidos donde el elegido tiene 60 %+
    ("martingala60", f"Martingala {CONFIANZA_ALTA:g} %+",
     f"la misma martingala por líneas, solo cuando nuestro elegido tiene {CONFIANZA_ALTA:g} % o más"),
    # LA MARTINGALA AJUSTADA A LA CUOTA (13/11/2026, usuario: «agrega la
    # martingala ajustada a la cuota tanto a Martin 60 % y al Método 🟢⚽, borra
    # martingala Método 🟢⚽ sin ajuste»). La clásica duplica y solo recupera
    # con cuota 2,00+; con favoritos (1,40-1,60) dos derrotas dejan un hueco que
    # el acierto no tapa (la 🟢⚽ clásica ganó 76 de 112 y quedó en −0,8 %). La
    # ajustada apuesta lo que recupera lo perdido en la línea MÁS lo que habría
    # ganado 1 u: 1 + pérdida / (cuota − 1). Recupera de verdad, y crece más
    # rápido que duplicar: la caída máxima y la apuesta máxima lo dicen.
    ("martingala60Ajustada", f"Martingala {CONFIANZA_ALTA:g} %+ ajustada",
     f"por líneas, solo con nuestro elegido a {CONFIANZA_ALTA:g} % o más; tras perder apuesta 1 + lo perdido en "
     "la línea / (cuota − 1): recupera todo y gana lo de 1 u, con cualquier cuota"),
    # LA MARTINGALA AJUSTADA FUERA DEL MEDIO (13/11/2026, usuario), corregida el
    # 14/11/2026 (ver `RECUPERA_FUERA_MEDIO`): cada apuesta busca un TERCIO de la
    # deuda de la línea más lo de 1 u, no toda la deuda de una vez, así una racha
    # se paga en varios aciertos y no con 100 u a un favorito de cuota 1,20.
    ("martingalaFueraMedio", "Martingala fuera del medio, recupera ⅓",
     f"por líneas, sin apostar cuando la casa le da al elegido entre {MEDIO[0]:g} % y {MEDIO[1]:g} %; tras perder "
     "apuesta 1 + (lo perdido en la línea / 3) / (cuota − 1): cada acierto descuenta lo que gana de la deuda"),
    ("martingalaCuidada", "Martingala cuidada",
     f"por líneas, sin apostar cuando la casa le da al elegido entre {MEDIO[0]:g} % y {MEDIO[1]:g} %; cada ciclo de "
     f"la línea empieza con el {100 * PROPORCION_CUIDADA:g} % de la banca, se duplica tras perder y tras "
     f"{CORTE_CUIDADA} derrotas seguidas acepta la pérdida y vuelve a empezar"),
    ("mixtaFueraMedio", f"Mixta fuera del medio al {100 * MIXTA_FUERA_MEDIO:g} %",
     f"al favorito (cuota hasta 2) el {100 * MIXTA_FUERA_MEDIO:g} % de la banca; a la sorpresa, lo que gana ese "
     f"{100 * MIXTA_FUERA_MEDIO:g} %: {100 * MIXTA_FUERA_MEDIO:g} % / (cuota − 1). Sin apostar cuando la casa le da "
     f"entre {MEDIO[0]:g} % y {MEDIO[1]:g} % y sin freno: no mira lo que pasó antes, así que no depende del orden"),
    ("metodoVerdeSinAlertas", "Método verde sin alertas",
     f"el método ({100 * PROPORCION:g} % de la banca y el mismo freno por tramo) apostando solo en verde, sin la "
     "alerta DESCONFIAR sobre el elegido y sin su burbuja en riesgo alto. La regla salió de los partidos hasta el "
     "24/11: vale lo que pase desde el 25/11"),
    ("metodoVerdeSinAlertasFueraMedio", "Método verde sin alertas fuera del medio",
     f"el método verde sin alertas, y además sin apostar cuando la casa le da al elegido entre {MEDIO[0]:g} % y "
     f"{MEDIO[1]:g} %. La regla salió de los partidos hasta el 24/11: vale lo que pase desde el 25/11"),
    # SOLO EL FAVORITO CLARO (02/12/2026, usuario: «vamos 1», priorizar el acierto): la serie caía y 6 de
    # sus 11 pérdidas del 26-30/11 eran elegidos a los que la casa les daba menos de 45 %. Esa punta
    # baja entró a «fuera del medio» porque paga, no porque acierte: en el grupo del 13-30/11 no ganó
    # 14 de 35 (40 %), contra 16 de 70 (23 %) con la casa en 60 %+. La clave se conserva.
    ("metodoVerdeSinAlertasFueraMedioSinCierre", f"Método verde sin alertas, casa {MEDIO[1]:g} %+, sin cierre americano",
     f"el método verde sin alertas apostando solo cuando la casa le da al elegido {MEDIO[1]:g} % o más (ni el medio "
     f"ni el elegido bajo {MEDIO[0]:g} %), y sin apostar cuando al elegido le quedan {_cierre.CIERRE_FECHAS} partidos "
     "o menos de su torneo en una liga de Sudamérica o México. Busca acierto: las reglas salieron de los partidos "
     "hasta el 30/11 y vale lo que pase desde el 03/12"),
    ("martingalaCuidadaSinAlertas", "Martingala cuidada verde sin alertas",
     f"la martingala cuidada ({100 * PROPORCION_CUIDADA:g} % de la banca por ciclo, duplica y corta a "
     f"{CORTE_CUIDADA} derrotas, sin el medio) apostando solo en verde, sin DESCONFIAR y sin la burbuja del "
     "elegido en riesgo alto: una derrota filtrada no abre ni carga una línea"),
    ("ganarFijo", "Ganar fijo",
     f"cada apuesta busca ganar el {100 * GANAR_FIJO:g} % de la banca: apuesta {100 * GANAR_FIJO:g} % / (cuota − 1), "
     f"sin pasar del {100 * GANAR_FIJO * TOPE_GANAR_FIJO:g} %. No apuesta cuando la casa le da al elegido entre "
     f"{MEDIO[0]:g} % y {MEDIO[1]:g} %, ni cuando le damos más de 2 puntos sobre la casa, ni con el semáforo fuera de verde; sorpresas y favoritos se "
     f"pausan por separado si en sus últimos {FRENO_VENTANA} partidos acertaron menos de lo que pedía la cuota"),
    ("conclusion", "Plana por la conclusión",
     f"lo que dice la conclusión del parte, sin mirar el número: «gana X» {UNIDAD:g} u a X; «con todo» "
     f"{CONCLUSION_CON_TODO * UNIDAD:g} u; «X no gana» {UNIDAD:g} u a la doble oportunidad contraria (1X o X2) "
     "cuando hay su cuota; «no ir» no apuesta. Cuenta desde el 20/12, sin partes de antes"),
    # LA RECONSTRUIDA A CIEGAS (20/12/2026, usuario: «reconstrúyelas a ciegas y muéstralas
    # aparte»): la misma plana con la conclusión escrita después sobre el parte de antes del
    # pitazo, para los partes del skill nuevo (desde el 15/12) que no la traían. Nunca se mezcla
    ("conclusionReconstruida", "Plana por la conclusión reconstruida",
     f"la misma plana por la conclusión, con la conclusión reconstruida a ciegas (escrita el 20/12 sobre el parte de "
     "antes del pitazo, sin el resultado) en los partes del skill nuevo que no la traían. Va aparte de la del analista"),
    ("ganarFijoSinAlertas", "Ganar fijo verde sin alertas",
     f"ganar fijo (busca ganar el {100 * GANAR_FIJO:g} % de la banca, sin el medio, sin pasarse de la casa y con su "
     "freno por franja) y además sin DESCONFIAR sobre el elegido ni su burbuja en riesgo alto"),
)
_MARTINGALAS = ("martingala", "martingala60", "martingala60Ajustada", "martingalaFueraMedio", "martingalaCuidada",
                "martingalaCuidadaSinAlertas")
# las cuidadas (1 % por ciclo, duplica y corta) y las de ganar fijo (24/11/2026: con su versión sin alertas)
_CUIDADAS = ("martingalaCuidada", "martingalaCuidadaSinAlertas")
_GANAR_FIJO = ("ganarFijo", "ganarFijoSinAlertas")
# las que no apuestan fuera del verde, con DESCONFIAR ni con la burbuja del elegido en riesgo alto
_SIN_ALERTAS = ("metodoVerdeSinAlertas", "metodoVerdeSinAlertasFueraMedio", "martingalaCuidadaSinAlertas",
                "ganarFijoSinAlertas", "metodoVerdeSinAlertasFueraMedioSinCierre")
# las que no apuestan con el elegido en cierre de torneo de Sudamérica o México
_SIN_CIERRE = ("metodoVerdeSinAlertasFueraMedioSinCierre",)
# las que, tras perder, apuestan lo que recupera según la cuota (no duplican)
_AJUSTADAS = ("martingala60Ajustada", "martingalaFueraMedio")
# las que no apuestan en el medio (lo que la casa le da al elegido, 45-60 %)
_FUERA_MEDIO = ("metodoFueraMedio", "martingalaFueraMedio", "martingalaCuidada", "mixtaFueraMedio", "ganarFijo",
                "metodoVerdeSinAlertasFueraMedio", "martingalaCuidadaSinAlertas", "ganarFijoSinAlertas",
                "metodoVerdeSinAlertasFueraMedioSinCierre")
# las ajustadas que buscan solo una parte de la deuda de la línea en cada apuesta
_RECUPERA_PARTE = {"martingalaFueraMedio": RECUPERA_FUERA_MEDIO}
# las series con el freno por tramo (anotan todo partido cerrado del tramo)
_CON_FRENO = ("proporcional", "metodoVerde", "metodoFueraMedio", "metodoVerdeSinAlertas",
              "metodoVerdeSinAlertasFueraMedio", "metodo55", "metodo55SinAlertas",
              "metodoVerdeSinAlertasFueraMedioSinCierre")
_SOLO_ALTA = ("plana60", "martingala60", "martingala60Ajustada")
# las planas que miran la costumbre de favorito del elegido: {clave: (corte en %, cómo se llama lo que queda fuera)}
_COSTUMBRE = {"planaSinOcasional": (COSTUMBRE_OCASIONAL, "favorito ocasional"),
              "planaHabitual": (COSTUMBRE_HABITUAL, "no es favorito habitual")}
_FRACCION_KELLY = {"kelly": 1.0, "kellyMedio": 0.5, "kellyCuarto": 0.25}


# LA OTRA MITAD DEL ANÁLISIS: EN QUIÉN DESCONFIAR (10/11/2026, usuario: «tal vez
# no podemos elegir quién va a ganar, pero podemos elegir en quién desconfiar»).
# Del estudio de los 107 fallos del 01-09/11 (docs/revisiones/ESTUDIO_ECHADOS_2026-11.md,
# §7-§8) salieron dos señales previas que separan: nuestra probabilidad del
# elegido 2+ puntos SOBRE la de la casa (nunca se adelantó en el 57 %, base
# 26,5 %) y una «burbuja» de UN solo partido positivo con riesgo alto o muy
# alto (39 %, contra 11 % de las de 3+ partidos). Con alerta, el elegido acertó
# 50 % (n 28) y sin alerta 61 % (n 236): medido sobre la misma semana donde se
# encontraron, por eso se REGISTRA desde ya y se mide hacia adelante. No cambia
# el elegido ni ninguna estrategia: es una marca por apuesta y un resumen.
ALERTA_DESDE = "2026-11-10 05:00:00"   # 00:00 de Lima del 10/11/2026
ALERTA_SOBRE_CASA = 2.0                # puntos de probabilidad sobre la casa (sin margen)
_RIESGOS_ALTOS = ("alto", "muy alto")


def alerta_confianza(probs: dict, mercado: dict | None, burbuja: dict | None) -> dict:
    """La alerta de confianza de una apuesta. `probs` y `mercado` en % (el
    mercado sin margen); `burbuja` = {signo, partidos, riesgo} de la familia
    total del ELEGIDO al día del partido, o None si no se pudo calcular."""
    p = _normalizar(probs)
    motivos = []
    if not p:
        return {"activa": False, "motivos": motivos}
    e = _elegido(p)
    if mercado and mercado.get(e) is not None:
        d = 100 * p[e] - float(mercado[e])
        if d > ALERTA_SOBRE_CASA:
            motivos.append({"codigo": "SOBRE-LA-CASA",
                            "detalle": f"le damos {100 * p[e]:.1f} % al elegido y la casa {float(mercado[e]):.1f} % (+{d:.1f} pts)"})
    if e != "empate" and burbuja and burbuja.get("signo") == "+" and burbuja.get("partidos") == 1 \
            and burbuja.get("riesgo") in _RIESGOS_ALTOS:
        motivos.append({"codigo": "BURBUJA-DE-UN-PARTIDO",
                        "detalle": f"la racha del elegido es de un solo partido con riesgo {burbuja['riesgo']}"})
    return {"activa": bool(motivos), "motivos": motivos}


def resumen_alerta(cerradas: list[dict]) -> dict:
    """Con alerta contra sin alerta, sobre las cerradas que la registran: el
    acierto del elegido, lo que pedía la cuota, la plana a 1 u y la doble
    oportunidad elegido-o-empate. Y el DESCARTE: cuánto salió lo que menos
    probable le dimos, contra lo que le daba la casa (bajar de 3 a 2)."""
    con = [f for f in cerradas if f.get("alerta") is not None]

    def grupo(fs):
        n = len(fs)
        if not n:
            return {"n": 0, "aciertos": 0, "tasa": None, "pide": None, "roiPlano": None,
                    "dobleOportunidad": None, "intervalo": None}
        ac = sum(1 for f in fs if f["resultado"] == f["elegido"])
        dc = [f for f in fs if f["elegido"] != "empate"]
        dca = sum(1 for f in dc if f["resultado"] in (f["elegido"], "empate"))
        gan = sum((f["cuotas"][f["elegido"]] - 1) if f["resultado"] == f["elegido"] else -1 for f in fs)
        return {"n": n, "aciertos": ac, "tasa": round(ac / n, 4), "intervalo": _wilson(ac, n),
                "pide": round(sum(1 / f["cuotas"][f["elegido"]] for f in fs) / n, 4),
                "roiPlano": round(gan / n, 4),
                "dobleOportunidad": ({"n": len(dc), "aciertos": dca, "tasa": round(dca / len(dc), 4),
                                      "pide": round(sum((f["mercado"][f["elegido"]] + f["mercado"]["empate"]) / 100
                                                        for f in dc) / len(dc), 4)} if dc else None)}

    desc = []
    for f in con:
        d = min(CLAVES, key=lambda k: f["probabilidades"][k])
        desc.append((f["resultado"] == d, f["mercado"][d] / 100))
    motivos: dict[str, int] = {}
    for f in con:
        for m in f["alerta"]["motivos"]:
            motivos[m["codigo"]] = motivos.get(m["codigo"], 0) + 1
    return {
        "desde": ALERTA_DESDE, "sobreCasa": ALERTA_SOBRE_CASA,
        "conAlerta": grupo([f for f in con if f["alerta"]["activa"]]),
        "sinAlerta": grupo([f for f in con if not f["alerta"]["activa"]]),
        "porMotivo": motivos,
        "descarte": ({"n": len(desc), "salio": sum(1 for s, _ in desc if s),
                      "tasa": round(sum(1 for s, _ in desc if s) / len(desc), 4),
                      "casaLeDaba": round(sum(p for _, p in desc) / len(desc), 4)} if desc else None),
        "nota": ("la alerta no cambia el elegido ni ninguna estrategia: se registra por apuesta desde el 10/11/2026 "
                 "y se mide hacia adelante (docs/revisiones/ESTUDIO_ECHADOS_2026-11.md). Con 100+ partidos con alerta "
                 "se decide si frena la carga del método"),
    }


# EL CRITERIO DEL SEMÁFORO DE LAS ESPINAS (13/11/2026, usuario: el semáforo
# dice dónde NO meter plata; «no por el value, no por el valor de la cuota»).
# Fijado ANTES de que haya partidos nuevos y, como el de contacto, NO se mueve.
# Cuenta desde los partidos del 13/11/2026 (`semaforo.DESDE`). Lo que se
# juzga es si la DESCONFIANZA acierta: el elegido en no-verde (amarillo +
# rojo) tiene que ganar MENOS que en verde. n = no-verdes nuevos cerrados
# (son los raros: ~10 % de los partes), IC = Wilson 95 % de su acierto:
#   - n < 30: en observación (faltan hasta el escalón 30).
#   - en cualquier escalón: `no_se_sostiene` si los no-verdes aciertan lo
#     mismo o más que los verdes (la desconfianza no separa).
#   - escalón 30: `prometedor` si los verdes aciertan ≥ 10 pts más; si no,
#     en observación.
#   - escalón 60: `confirmado` si los verdes aciertan ≥ 10 pts más y el
#     límite SUPERIOR del IC de los no-verdes queda por debajo del acierto de
#     los verdes; si no, `sin_contacto`.
# La cuota viaja como información (`pide`): no decide.
SEMAFORO_ESCALONES = (30, 60)
SEMAFORO_N = SEMAFORO_ESCALONES[-1]
SEMAFORO_SEPARACION = 0.10


def _grupo_semaforo(fs: list[dict]) -> dict:
    n = len(fs)
    if not n:
        return {"n": 0, "aciertos": 0, "tasa": None, "intervalo": None, "pide": None, "ventaja": None,
                "roiPlano": None}
    ac = sum(1 for f in fs if f["resultado"] == f["elegido"])
    pide = sum(1 / f["cuotas"][f["elegido"]] for f in fs) / n
    gan = sum((f["cuotas"][f["elegido"]] - 1) if f["resultado"] == f["elegido"] else -1 for f in fs)
    return {"n": n, "aciertos": ac, "tasa": round(ac / n, 4), "intervalo": _wilson(ac, n),
            "pide": round(pide, 4), "ventaja": round(ac / n - pide, 4), "roiPlano": round(gan / n, 4)}


def criterio_semaforo(v: dict, nv: dict) -> dict:
    """El estado del criterio por escalones con los verdes (`v`) y los
    no-verdes —amarillos + rojos— (`nv`) NUEVOS, cada uno como lo arma
    `_grupo_semaforo`."""
    n = nv["n"]
    escalon = max((e for e in SEMAFORO_ESCALONES if n >= e), default=0)
    proximo = next((e for e in SEMAFORO_ESCALONES if n < e), None)
    tv, tnv, ic = v["tasa"], nv["tasa"], nv["intervalo"]
    sep = None if tv is None or tnv is None else tv - tnv
    debajo = ic is not None and tv is not None and ic[1] < tv
    if escalon == 0:
        estado = "en_observacion"
    elif sep is None or sep <= 0:
        estado = "no_se_sostiene"
    elif escalon < SEMAFORO_N:
        estado = "prometedor" if sep >= SEMAFORO_SEPARACION - 1e-9 else "en_observacion"
    else:
        estado = "confirmado" if sep >= SEMAFORO_SEPARACION - 1e-9 and debajo else "sin_contacto"
    pct = lambda x: f"{100 * x:.1f} %"  # noqa: E731
    cifras = (f"el elegido gana {pct(tv)} en verde ({v['n']}) y {pct(tnv)} en amarillo o rojo ({n}, IC "
              f"{100 * ic[0]:.0f}-{100 * ic[1]:.0f} %): {100 * sep:+.1f} pts"
              if sep is not None else "")
    sigue = f" · faltan {proximo - n} no-verdes para el escalón {proximo}" if proximo else ""
    if estado == "confirmado":
        texto = (f"CONFIRMADO en el escalón {escalon}: {cifras}, {100 * SEMAFORO_SEPARACION:.0f}+ pts con el "
                 "intervalo de los no-verdes entero por debajo: la desconfianza de las espinas separa")
    elif estado == "no_se_sostiene":
        texto = (f"NO SE SOSTIENE en el escalón {escalon}: "
                 + (f"{cifras}; el amarillo y el rojo no aciertan menos que el verde" if cifras
                    else "sin verdes con que comparar"))
    elif estado == "prometedor":
        texto = f"PROMETEDOR en el escalón {escalon}: {cifras}{sigue}"
    elif estado == "sin_contacto":
        texto = (f"sin contacto en el escalón {escalon}: {cifras}; pide {100 * SEMAFORO_SEPARACION:.0f}+ pts con "
                 "el intervalo de los no-verdes entero por debajo del verde")
    else:
        texto = (f"en observación{f' (escalón {escalon})' if escalon else ''}: {n} amarillos o rojos nuevos"
                 + (f", {cifras}" if cifras else "") + sigue)
    return {
        "escalon": escalon, "proximoEscalon": proximo, "escalones": list(SEMAFORO_ESCALONES),
        "faltan": (proximo - n) if proximo else 0, "n": n,
        "verdes": {"n": v["n"], "tasa": tv},
        "noVerdes": {"n": n, "tasa": tnv, "intervalo": ic},
        "separacion": None if sep is None else round(sep, 4),
        "nMinimo": SEMAFORO_N, "separacionMinima": SEMAFORO_SEPARACION,
        "noVerdesDebajo": debajo,
        "cumple": estado == "confirmado", "estado": estado, "texto": texto,
    }


# EL CRITERIO DEL MARCADOR (13/11/2026, usuario: «no era medir contra la cuota,
# era medir si nuestro win rate mejoraba»). Fijado ANTES de los partidos nuevos
# y, como el del semáforo, NO se mueve. Cuenta desde `MARCADOR_DESDE` (00:00 de
# Lima del 14/11: la regla salió de los partes hasta el 13/11). Se juzga el
# WIN RATE del elegido con el marcador más probable alineado contra el resto
# (1-1, 0-0 o contrario). n = alineados nuevos cerrados (~28 % de los partes),
# IC = Wilson 95 % de su acierto, con los escalones del semáforo:
#   - n < 30: en observación.
#   - en cualquier escalón: `no_se_sostiene` si los alineados ganan lo mismo
#     o menos que el resto.
#   - escalón 30: `prometedor` con 10+ pts sobre el resto; si no, en observación.
#   - escalón 60: `confirmado` con 10+ pts y el límite INFERIOR del IC de los
#     alineados por encima del win rate del resto; si no, `sin_contacto`.
# La cuota viaja como información (`pide`, `roiPlano`): no decide.
MARCADOR_DESDE = "2026-11-14 05:00:00"
MARCADOR_ESCALONES = (30, 60)
MARCADOR_SEPARACION = 0.10


def criterio_marcador(al: dict, resto: dict) -> dict:
    """El estado del criterio con los alineados (`al`) y el resto NUEVOS, cada
    uno como lo arma `_grupo_semaforo`."""
    n = al["n"]
    escalon = max((e for e in MARCADOR_ESCALONES if n >= e), default=0)
    proximo = next((e for e in MARCADOR_ESCALONES if n < e), None)
    ta, tr, ic = al["tasa"], resto["tasa"], al["intervalo"]
    sep = None if ta is None or tr is None else ta - tr
    encima = ic is not None and tr is not None and ic[0] > tr
    if escalon == 0:
        estado = "en_observacion"
    elif sep is None or sep <= 0:
        estado = "no_se_sostiene"
    elif escalon < MARCADOR_ESCALONES[-1]:
        estado = "prometedor" if sep >= MARCADOR_SEPARACION - 1e-9 else "en_observacion"
    else:
        estado = "confirmado" if sep >= MARCADOR_SEPARACION - 1e-9 and encima else "sin_contacto"
    pct = lambda x: f"{100 * x:.1f} %"  # noqa: E731
    cifras = (f"el elegido gana {pct(ta)} con el marcador alineado ({n}, IC {100 * ic[0]:.0f}-{100 * ic[1]:.0f} %)"
              f" y {pct(tr)} con el resto ({resto['n']}): {100 * sep:+.1f} pts" if sep is not None else "")
    sigue = f" · faltan {proximo - n} alineados para el escalón {proximo}" if proximo else ""
    textos = {
        "confirmado": f"CONFIRMADO en el escalón {escalon}: {cifras}, {100 * MARCADOR_SEPARACION:.0f}+ pts con el "
                      "intervalo de los alineados entero por encima del resto: el marcador separa",
        "no_se_sostiene": f"NO SE SOSTIENE en el escalón {escalon}: " + (
            f"{cifras}; con el marcador alineado no se gana más" if cifras else "sin partidos con que comparar"),
        "prometedor": f"PROMETEDOR en el escalón {escalon}: {cifras}{sigue}",
        "sin_contacto": f"sin contacto en el escalón {escalon}: {cifras}; pide {100 * MARCADOR_SEPARACION:.0f}+ pts "
                        "con el intervalo de los alineados entero por encima del resto",
    }
    texto = textos.get(estado) or (f"en observación{f' (escalón {escalon})' if escalon else ''}: {n} alineados "
                                   "nuevos" + (f", {cifras}" if cifras else "") + sigue)
    return {"escalon": escalon, "proximoEscalon": proximo, "escalones": list(MARCADOR_ESCALONES),
            "faltan": (proximo - n) if proximo else 0, "n": n,
            "alineados": {"n": n, "tasa": ta, "intervalo": ic}, "resto": {"n": resto["n"], "tasa": tr},
            "separacion": None if sep is None else round(sep, 4),
            "nMinimo": MARCADOR_ESCALONES[-1], "separacionMinima": MARCADOR_SEPARACION,
            "alineadosEncima": encima, "cumple": estado == "confirmado", "estado": estado, "texto": texto}


def resumen_marcador(cerradas: list[dict]) -> dict:
    """Alineados contra el resto (y sin marcador), en todo lo simulado y en lo
    NUEVO (desde `MARCADOR_DESDE`), que es lo único que cuenta para el criterio."""
    def al(f):
        return (f.get("marcador") or {}).get("alineado")

    def grupos(fs):
        con = [f for f in fs if f.get("marcador")]
        return {"alineado": _grupo_semaforo([f for f in con if al(f)]),
                "resto": _grupo_semaforo([f for f in con if not al(f)]),
                "sinMarcador": _grupo_semaforo([f for f in fs if not f.get("marcador")]),
                "verdeAlineado": _grupo_semaforo([f for f in con if al(f) and
                                                  (f.get("semaforo") or {}).get("estado") == "confirma"])}
    desde = _utc(MARCADOR_DESDE)
    nuevas = [f for f in cerradas if (_utc(f["pitazo"]) or desde) >= desde]
    todo, nuevo = grupos(cerradas), grupos(nuevas)
    return {"desde": MARCADOR_DESDE, "todo": todo, "nuevo": nuevo,
            "criterio": criterio_marcador(nuevo["alineado"], nuevo["resto"]),
            "nota": ("el marcador más probable del modelo de goles (el de la lista de Partidos), con la historia "
                     "anterior al partido: el mismo al minuto 0. Se juzga el win rate; la cuota es información")}


def resumen_cierre(cerradas: list[dict]) -> dict:
    """La señal de no apostar del cierre de torneo: el elegido con ella contra sin ella,
    en todo lo simulado y desde `CIERRE_DESDE`. «Sin» son los partidos de esas mismas
    ligas fuera del cierre; el resto del mundo va aparte."""
    inicio = _utc(CIERRE_DESDE)

    def grupo(fs: list[dict]) -> dict:
        k = sum(1 for f in fs if f["resultado"] == f["elegido"])
        return {"n": len(fs), "aciertos": k, "tasa": round(k / len(fs), 4) if fs else None, "intervalo": _wilson(k, len(fs))}

    def tabla(fs: list[dict]) -> dict:
        ct = lambda f: f.get("cierreTorneo") or {}  # noqa: E731
        return {"enCierre": grupo([f for f in fs if ct(f).get("activo")]),
                "fueraDelCierre": grupo([f for f in fs if ct(f).get("restan") is not None and not ct(f).get("activo")]),
                "otrasLigas": grupo([f for f in fs if ct(f).get("restan") is None])}
    return {"desde": CIERRE_DESDE, "fechas": _cierre.CIERRE_FECHAS,
            "todo": tabla(cerradas), "nuevo": tabla([f for f in cerradas if _utc(f["pitazo"]) >= inicio])}


def resumen_costumbre(cerradas: list[dict]) -> dict:
    """Para aprender a confiar en el número: por banda de la costumbre de favorito del
    elegido, cuántos partidos, cuántos acertó y lo que la casa le daba, en toda la
    historia y desde `COSTUMBRE_DESDE` (lo anterior es de cuando se fijaron los cortes)."""
    inicio = _utc(COSTUMBRE_DESDE)

    def tabla(fs: list[dict]) -> dict:
        filas = []
        for a, b in _cost.BANDAS:
            g = [f for f in fs if (f.get("costumbre") or {}).get("banda") == f"{a}-{min(b, 100)}"]
            k = sum(1 for f in g if f["resultado"] == f["elegido"])
            filas.append({"banda": f"{a}-{min(b, 100)}", "n": len(g), "aciertos": k,
                          "tasa": round(k / len(g), 4) if g else None, "intervalo": _wilson(k, len(g)),
                          "casa": round(sum(f["mercado"][f["elegido"]] for f in g) / len(g), 1) if g else None})
        return {"bandas": filas,
                "sinNumero": sum(1 for f in fs if (f.get("costumbre") or {}).get("elegido") is None)}
    return {"desde": COSTUMBRE_DESDE, "ventana": _cost.VENTANA, "minimo": _cost.MINIMO,
            "ocasional": COSTUMBRE_OCASIONAL, "habitual": COSTUMBRE_HABITUAL,
            "todo": tabla(cerradas), "nuevo": tabla([f for f in cerradas if _utc(f["pitazo"]) >= inicio])}


def _conclusion_de(parte: dict) -> dict | None:
    c = (parte.get("pronostico") or {}).get("conclusion")
    return {"valor": c["valor"], "frase": c.get("frase") or "", "porque": c.get("porque") or ""} \
        if isinstance(c, dict) and c.get("valor") else None


def acierto_conclusion(valor: str, resultado: str) -> bool | None:
    """¿Acertó la conclusión? None para «no ir» (no apuesta: se juzga aparte)."""
    from backend.analisis.parte import CONCLUSION_DOBLE, CONCLUSION_LADO
    if valor in CONCLUSION_LADO:
        return resultado == CONCLUSION_LADO[valor]
    if valor in CONCLUSION_DOBLE:
        return resultado in _DOBLE[CONCLUSION_DOBLE[valor]]
    return None


def resumen_conclusion(cerradas: list[dict], clave: str = "conclusion") -> dict:
    """LA CONCLUSIÓN DEL PARTE, por acierto (20/12/2026). Solo los partidos con
    conclusión, que son los de desde `CONCLUSION_DESDE`. Por valor: cuántos y cuántos
    acertó; «con todo» contra «gana» a secas; «no ir» por cuántos tropiezos del
    elegido del número cazó (el elegido no ganó), contra la tasa de tropiezo del
    elegido en los otros; y la conclusión contra el número cuando apuntan distinto."""
    from backend.analisis.parte import CONCLUSION_VALORES
    con = [f for f in cerradas if (f.get(clave) or {}).get("valor")]

    def grupo(fs: list[dict], ok) -> dict:
        k = sum(1 for f in fs if ok(f))
        return {"n": len(fs), "aciertos": k, "tasa": round(k / len(fs), 4) if fs else None,
                "intervalo": _wilson(k, len(fs))}

    val = lambda f: f[clave]["valor"]  # noqa: E731
    acierta = lambda f: acierto_conclusion(val(f), f["resultado"]) is True  # noqa: E731
    tropieza = lambda f: f["resultado"] != f["elegido"]  # noqa: E731
    por_valor = [{"valor": v, "dice": d, **grupo([f for f in con if val(f) == v],
                                                  tropieza if v == "noIr" else acierta)}
                 for v, d in CONCLUSION_VALORES.items()]
    contra = [f for f in con if (f[clave].get("contraNumero"))]
    from backend.analisis.reconstruida import DESDE as _DESDE_REC
    return {
        "desde": CONCLUSION_DESDE if clave == "conclusion" else _DESDE_REC,
        # la reconstruida: cuántas se sellaron con el partido ya jugado (el resto, antes del pitazo)
        **({"jugadasAlSellar": sum(1 for f in con if f[clave].get("jugado"))} if clave != "conclusion" else {}),
        "partidos": len(con),
        # en «noIr», `aciertos` son los tropiezos del elegido del número que la conclusión evitó
        "porValor": por_valor,
        "conTodo": grupo([f for f in con if val(f).endswith("ConTodo")], acierta),
        "gana": grupo([f for f in con if val(f) in ("local", "visita")], acierta),
        "noGana": grupo([f for f in con if val(f) in ("noLocal", "noVisita")], acierta),
        "noIr": grupo([f for f in con if val(f) == "noIr"], tropieza),
        # la base: cuánto tropieza el elegido del número donde la conclusión SÍ fue
        "tropiezoFuera": grupo([f for f in con if val(f) != "noIr"], tropieza),
        # cuando la conclusión apunta distinto que el número: ¿quién acertó?
        "contraNumero": {"n": len(contra),
                         "conclusion": sum(1 for f in contra if acierta(f)),
                         "numero": sum(1 for f in contra if f["resultado"] == f["elegido"])},
    }


def en_el_medio(mercado_elegido: float | None) -> bool:
    return mercado_elegido is not None and MEDIO[0] <= float(mercado_elegido) < MEDIO[1]


def criterio_medio(puntas: dict, medio: dict) -> dict:
    """EL CRITERIO DEL MEDIO (fijado el 13/11/2026, no se mueve). Acá lo que se
    juzga SÍ es contra la cuota —la ventaja = acierto − lo que pedía—, porque
    el hallazgo es ese: dónde le sacamos algo a la casa. n = partidos NUEVOS
    cerrados del medio (el grupo chico, ~38 %):
      - n < 30: en observación.
      - en cualquier escalón: `no_se_sostiene` si la ventaja del medio es
        igual o mayor que la de las puntas.
      - escalón 30: `prometedor` si las puntas le sacan 5+ pts de ventaja al medio.
      - escalón 60: `confirmado` con 5+ pts y la plana de las puntas en
        positivo y por encima de la del medio; si no, `sin_contacto`."""
    n = medio["n"]
    escalon = max((e for e in MEDIO_ESCALONES if n >= e), default=0)
    proximo = next((e for e in MEDIO_ESCALONES if n < e), None)
    vp, vm = puntas["ventaja"], medio["ventaja"]
    sep = None if vp is None or vm is None else vp - vm
    rp, rm = puntas["roiPlano"], medio["roiPlano"]
    plata = rp is not None and rm is not None and rp > 0 and rp > rm
    if escalon == 0:
        estado = "en_observacion"
    elif sep is None or sep <= 0:
        estado = "no_se_sostiene"
    elif escalon < MEDIO_ESCALONES[-1]:
        estado = "prometedor" if sep >= MEDIO_SEPARACION - 1e-9 else "en_observacion"
    else:
        estado = "confirmado" if sep >= MEDIO_SEPARACION - 1e-9 and plata else "sin_contacto"
    pts = lambda x: f"{100 * x:+.1f} pts"  # noqa: E731
    cifras = (f"la ventaja sobre la cuota es {pts(vp)} en las puntas ({puntas['n']}, plana {100 * rp:+.1f} %) y "
              f"{pts(vm)} en el medio ({n}, plana {100 * rm:+.1f} %): {pts(sep)}" if sep is not None else "")
    sigue = f" · faltan {proximo - n} partidos del medio para el escalón {proximo}" if proximo else ""
    textos = {
        "confirmado": f"CONFIRMADO en el escalón {escalon}: {cifras}; la plata está en las puntas",
        "no_se_sostiene": f"NO SE SOSTIENE en el escalón {escalon}: " + (
            f"{cifras}; el medio no rinde menos que las puntas" if cifras else "sin partidos con que comparar"),
        "prometedor": f"PROMETEDOR en el escalón {escalon}: {cifras}{sigue}",
        "sin_contacto": f"sin contacto en el escalón {escalon}: {cifras}; pide {100 * MEDIO_SEPARACION:.0f}+ pts "
                        "y la plana de las puntas en positivo y sobre la del medio",
    }
    texto = textos.get(estado) or (f"en observación{f' (escalón {escalon})' if escalon else ''}: {n} partidos "
                                   "nuevos del medio" + (f", {cifras}" if cifras else "") + sigue)
    return {"escalon": escalon, "proximoEscalon": proximo, "escalones": list(MEDIO_ESCALONES),
            "faltan": (proximo - n) if proximo else 0, "n": n,
            "puntas": {"n": puntas["n"], "ventaja": vp, "roiPlano": rp},
            "medio": {"n": n, "ventaja": vm, "roiPlano": rm},
            "separacion": None if sep is None else round(sep, 4),
            "nMinimo": MEDIO_ESCALONES[-1], "separacionMinima": MEDIO_SEPARACION,
            "cumple": estado == "confirmado", "estado": estado, "texto": texto}


def resumen_medio(cerradas: list[dict]) -> dict:
    """Las puntas (baja: la casa le da < MEDIO[0]; alta: ≥ MEDIO[1]) contra el
    medio, en todo lo simulado y en lo NUEVO (desde `MEDIO_DESDE`)."""
    def pm(f):
        return f["mercado"][f["elegido"]]

    def grupos(fs):
        return {"puntaBaja": _grupo_semaforo([f for f in fs if pm(f) < MEDIO[0]]),
                "medio": _grupo_semaforo([f for f in fs if f.get("enElMedio")]),
                "puntaAlta": _grupo_semaforo([f for f in fs if pm(f) >= MEDIO[1]]),
                "puntas": _grupo_semaforo([f for f in fs if not f.get("enElMedio")])}
    desde = _utc(MEDIO_DESDE)
    nuevas = [f for f in cerradas if (_utc(f["pitazo"]) or desde) >= desde]
    todo, nuevo = grupos(cerradas), grupos(nuevas)
    return {"desde": MEDIO_DESDE, "medio": list(MEDIO), "todo": todo, "nuevo": nuevo,
            "criterio": criterio_medio(nuevo["puntas"], nuevo["medio"]),
            "nota": ("lo que la casa le da al elegido, sin margen. La ventaja es el acierto menos lo que pedía la "
                     "cuota: acá el criterio SÍ mira la cuota, porque el hallazgo es dónde le sacamos algo")}


def resumen_semaforo(cerradas: list[dict]) -> dict:
    """Verdes, amarillos, rojos y sin dato: el acierto del elegido (con lo que
    pedía la cuota y la plana a 1 u como información), en todo lo simulado y
    en lo NUEVO (desde `semaforo.DESDE`), que es lo único que cuenta para el
    criterio."""
    def est(f):
        return (f.get("semaforo") or {}).get("estado")

    def por_estado(fs):
        return {"verde": _grupo_semaforo([f for f in fs if est(f) == "confirma"]),
                "amarillo": _grupo_semaforo([f for f in fs if est(f) == "duda"]),
                "rojo": _grupo_semaforo([f for f in fs if est(f) == "noApostar"]),
                "sinDato": _grupo_semaforo([f for f in fs if est(f) not in ("confirma", "duda", "noApostar")])}
    desde = _utc(_sem.DESDE)
    nuevas = [f for f in cerradas if (_utc(f["pitazo"]) or desde) >= desde]
    todo, nuevo = por_estado(cerradas), por_estado(nuevas)
    criterio = criterio_semaforo(nuevo["verde"],
                                 _grupo_semaforo([f for f in nuevas if est(f) in ("duda", "noApostar")]))
    return {
        "desde": _sem.DESDE, "regla": _sem.REGLA,
        "todo": todo, "nuevo": nuevo,
        "criterio": criterio,
        "nota": ("verde = la espina del elegido lo acompaña y la del rival no dice que siga; amarillo = la espina "
                 "del elegido dice empate o la del rival dice que gana o empata; rojo = la espina del elegido dice "
                 "que pierde (no apostar). Sale de las espinas del parte, no de la cuota. Calculado, nunca "
                 "declarado, y fuera de la vista del analista (no va al recibo ni a un endpoint del token de "
                 "Cowork). El criterio cuenta solo los partidos desde el 13/11/2026"),
    }


def _utc(t) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(t).strip().replace("Z", "+00:00").replace(" ", "T"))
    except (TypeError, ValueError):
        return None
    return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)


def version_al(skill: str, momento: str) -> str:
    """La versión del skill que estaba en la cuenta en ese instante (UTC)."""
    t = _utc(momento)
    historial = sorted(CORTE_VERSION.get(skill, []), key=lambda vc: vc[1])
    if not historial or not t:
        return ""
    vigente = ""
    for v, corte in historial:
        inicio = _utc(SUBIDA_VERSION.get((skill, v)) or f"{corte} 00:00:00")
        if inicio and inicio <= t:
            vigente = v
    return vigente or f"anterior a {historial[0][0]}"


def kelly(p: float, cuota: float) -> float:
    """La fracción de Kelly para una apuesta simple: (p·c − 1)/(c − 1).
    Negativa = la cuota no paga lo que creemos."""
    if cuota <= 1:
        return 0.0
    return (p * cuota - 1) / (cuota - 1)


def _normalizar(probs: dict) -> dict | None:
    try:
        vals = {k: float(probs[k]) for k in CLAVES}
    except (KeyError, TypeError, ValueError):
        return None
    tot = sum(vals.values())
    if tot <= 0 or any(v < 0 for v in vals.values()):
        return None
    return {k: v / tot for k, v in vals.items()}


def _elegido(p: dict) -> str:
    return max(CLAVES, key=lambda k: p[k])


def _mejor_kelly(p: dict, cuotas: dict) -> tuple[str, float]:
    s = max(CLAVES, key=lambda k: kelly(p[k], cuotas[k]))
    return s, kelly(p[s], cuotas[s])


def _wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - m) / d, 4), round((c + m) / d, 4)]


def tras_fallos(secuencia: list[bool]) -> dict:
    """Con la secuencia de aciertos del elegido en orden de pitazo: cuánto se
    acierta en general y justo después de k fallos seguidos, y cómo va el
    criterio de contacto. Los simultáneos van por pitazo y fixture: el orden
    entre ellos no lo sabe nadie de antemano, y ninguno ve el resultado del otro."""
    n = len(secuencia)
    k_base = sum(1 for g in secuencia if g)
    base = {"n": n, "aciertos": k_base, "tasa": round(k_base / n, 4) if n else None,
            "intervalo": _wilson(k_base, n)}
    filas = []
    for k in TRAS_FALLOS_K:
        casos = [secuencia[i] for i in range(k, n) if not any(secuencia[i - k:i])]
        a = sum(1 for g in casos if g)
        filas.append({"k": k, "n": len(casos), "aciertos": a,
                      "tasa": round(a / len(casos), 4) if casos else None, "intervalo": _wilson(a, len(casos))})
    c = next(f for f in filas if f["k"] == CONTACTO_K)
    cumple = (c["n"] >= CONTACTO_N and c["tasa"] is not None and c["tasa"] >= CONTACTO_TASA
              and base["tasa"] is not None and c["intervalo"][0] > base["tasa"])
    if cumple:
        texto = (f"CONTACTO: tras {CONTACTO_K} fallos seguidos se acierta el {100 * c['tasa']:.1f} % en {c['n']} casos, "
                 f"con el intervalo entero sobre el promedio ({100 * base['tasa']:.1f} %): tomarlo en serio")
    elif c["n"] < CONTACTO_N:
        texto = (f"en observación: {c['n']} de {CONTACTO_N} casos tras {CONTACTO_K} fallos"
                 + (f", acierta el {100 * c['tasa']:.1f} % (pide {100 * CONTACTO_TASA:.0f} % y el intervalo sobre el "
                    f"promedio)" if c["tasa"] is not None else ""))
    else:
        texto = (f"sin contacto: con {c['n']} casos tras {CONTACTO_K} fallos se acierta el {100 * c['tasa']:.1f} %"
                 f" (pide {100 * CONTACTO_TASA:.0f} % y el intervalo sobre el promedio)")
    return {"base": base, "porK": filas,
            "contacto": {"k": CONTACTO_K, "nMinimo": CONTACTO_N, "tasaMinima": CONTACTO_TASA,
                         "n": c["n"], "tasa": c["tasa"], "intervalo": c["intervalo"],
                         "faltan": max(0, CONTACTO_N - c["n"]), "cumple": cumple,
                         "estado": "contacto" if cumple else ("en_observacion" if c["n"] < CONTACTO_N else "sin_contacto"),
                         "texto": texto}}


def freno_tramo(historia) -> dict:
    """El estado del freno de UN tramo con su historia [(acertó, 1/cuota), …]:
    cuánto acertó, cuánto pedía la cuota y si está en pausa."""
    n = len(historia)
    aciertos = sum(1 for g, _ in historia if g)
    pide = sum(x for _, x in historia) / n if n else None
    tasa = aciertos / n if n else None
    z = None
    if n and pide is not None and 0 < pide < 1:
        z = (tasa - pide) / math.sqrt(pide * (1 - pide) / n)
    pausado = n >= FRENO_MINIMO and z is not None and z < -FRENO_Z
    return {"n": n, "aciertos": aciertos, "tasa": round(tasa, 4) if tasa is not None else None,
            "pide": round(pide, 4) if pide is not None else None,
            "z": round(z, 2) if z is not None else None, "pausado": pausado}


def _franja(fila: dict) -> str:
    """La franja de ganarFijo, fuera del medio: sorpresa (la casa le da al elegido menos que el medio) o favorito."""
    return "sorpresa" if fila["mercado"][fila["elegido"]] < MEDIO[0] else "favorito"


def bloqueo_alertas(fila: dict) -> str:
    """Las dos alertas, sin el color: DESCONFIAR sobre el elegido o su burbuja en riesgo alto."""
    if fila.get("desconfiar"):
        return "alerta DESCONFIAR sobre el elegido"
    if fila.get("riesgoElegido") in SIN_ALERTAS_RIESGOS:
        return f"la burbuja del elegido está en riesgo {fila['riesgoElegido']}"
    return ""


def bloqueo_sin_alertas(fila: dict) -> str:
    """Por qué el verde sin alertas no apuesta este partido ("" si apuesta):
    semáforo fuera de verde, DESCONFIAR sobre el elegido o su burbuja en riesgo alto."""
    estado = (fila.get("semaforo") or {}).get("estado") or "sinDato"
    if estado != "confirma":
        return {"duda": "semáforo en amarillo", "noApostar": "semáforo en rojo: no apostar"}.get(
            estado, "semáforo sin dato")
    if fila.get("desconfiar"):
        return "alerta DESCONFIAR sobre el elegido"
    if fila.get("riesgoElegido") in SIN_ALERTAS_RIESGOS:
        return f"la burbuja del elegido está en riesgo {fila['riesgoElegido']}"
    return ""


def datos_goles(casa: dict | None, total: int | None, nivel_largo_suma: float | None) -> dict:
    """Lo que la serie de goles lee de cada partido, con el mismo molde en la base y en la demo."""
    casa = casa or {}
    return {"probMas": round(casa["probMas"], 1) if casa.get("probMas") is not None else None,
            "cuotaMas": round(casa["cuotaMas"], 3) if casa.get("cuotaMas") else None,
            "total": total, "nivelLargo": nivel_largo_suma}


def bloqueo_goles(fila: dict) -> str:
    """Por qué la serie de más de 2,5 no apuesta este partido ("" si apuesta)."""
    g = fila.get("goles") or {}
    if g.get("probMas") is None or not g.get("cuotaMas"):
        return "sin la cuota de más/menos 2,5 capturada"
    if g["probMas"] < GOLES_CASA_MIN:
        return f"la casa le da {g['probMas']:.0f} % a más de 2,5: bajo {GOLES_CASA_MIN:g} %"
    mer = fila.get("mercado") or {}
    if max(mer.get("local", 0), mer.get("visita", 0)) < GOLES_PAREJO:
        return f"partido parejo: en la casa ningún lado pasa del {GOLES_PAREJO:g} %"
    if g.get("nivelLargo") is None:
        return "sin el nivel de 3 años de los dos equipos"
    if g["nivelLargo"] < GOLES_NIVEL_LARGO_MIN:
        return (f"equipos flojos: el nivel de 3 años de los dos suma {g['nivelLargo']:.2f}, "
                f"bajo {GOLES_NIVEL_LARGO_MIN:.2f}").replace(".", ",")
    return ""


_DOBLE = {"1X": ("local", "empate"), "X2": ("empate", "visita")}


def _gano(fila: dict, seleccion: str) -> bool:
    if seleccion == SELECCION_MAS25:
        return ((fila.get("goles") or {}).get("total") or 0) > 2
    if seleccion in _DOBLE:
        return fila["resultado"] in _DOBLE[seleccion]
    return fila["resultado"] == seleccion


def _cuota(fila: dict, seleccion: str) -> float:
    if seleccion in _DOBLE:
        return fila["cuotasDc"][seleccion]
    return fila["goles"]["cuotaMas"] if seleccion == SELECCION_MAS25 else fila["cuotas"][seleccion]


def seleccion_conclusion(fila: dict, clave: str = "conclusion") -> tuple[str | None, float, str]:
    """(selección, unidades, motivo si no apuesta) de la serie por la conclusión
    (`clave`: la del analista o `conclusionReconstruida`)."""
    from backend.analisis.parte import CONCLUSION_DOBLE, CONCLUSION_LADO
    c = (fila.get(clave) or {}).get("valor")
    if not c:
        return None, 0.0, ("el parte no trae conclusión (o es de antes del 20/12)" if clave == "conclusion" else
                           "sin conclusión reconstruida")
    if c in CONCLUSION_LADO:
        return CONCLUSION_LADO[c], (CONCLUSION_CON_TODO if c.endswith("ConTodo") else 1.0) * UNIDAD, ""
    if c in CONCLUSION_DOBLE:
        d = CONCLUSION_DOBLE[c]
        if not (fila.get("cuotasDc") or {}).get(d):
            return None, 0.0, f"«{c}»: sin cuota de la doble oportunidad {d}"
        return d, UNIDAD, ""
    return None, 0.0, "la conclusión dice no ir"


def _apostar(e: dict, clave: str, fila: dict, t: datetime) -> None:
    """Arma la apuesta de una estrategia en el pitazo, con lo que ya se cobró."""
    libre = max(e["banca"] - e["comprometido"], 0.0)
    linea = None
    if clave == "golesMas25":
        motivo = bloqueo_goles(fila)
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
    if clave in _SIN_ALERTAS:
        motivo = bloqueo_sin_alertas(fila)
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
    if clave == "metodoVerde" and (fila.get("semaforo") or {}).get("estado") != "confirma":
        estado = (fila.get("semaforo") or {}).get("estado") or "sinDato"
        fila["porEstrategia"][clave] = {
            "seleccion": None, "monto": 0.0, "ganancia": None, "banca": None, "linea": None,
            "motivo": {"duda": "semáforo en amarillo", "noApostar": "semáforo en rojo: no apostar"}.get(
                estado, "semáforo sin dato")}
        return
    if clave in ("metodo55", "metodo55SinAlertas"):
        motivo = (f"le damos {fila['probabilidades'][fila['elegido']]:.0f} % al elegido: bajo {UMBRAL_METODO:g} %"
                  if fila["probabilidades"][fila["elegido"]] < UMBRAL_METODO else
                  bloqueo_alertas(fila) if clave == "metodo55SinAlertas" else "")
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
    if clave in _SIN_CIERRE and (fila.get("cierreTorneo") or {}).get("activo"):
        fila["porEstrategia"][clave] = {
            "seleccion": None, "monto": 0.0, "ganancia": None, "banca": None, "linea": None,
            "motivo": f"cierre de torneo: al elegido le quedan {fila['cierreTorneo']['restan']} partidos"}
        return
    if clave in _SIN_CIERRE and fila["mercado"][fila["elegido"]] < MEDIO[0]:
        fila["porEstrategia"][clave] = {
            "seleccion": None, "monto": 0.0, "ganancia": None, "banca": None, "linea": None,
            "motivo": f"la casa le da {fila['mercado'][fila['elegido']]:.0f} % al elegido: bajo {MEDIO[0]:g} %"}
        return
    if clave in _COSTUMBRE:
        corte, nombre = _COSTUMBRE[clave]
        c = (fila.get("costumbre") or {}).get("elegido")
        motivo = ("sin la costumbre de favorito del elegido" if c is None else
                  f"{nombre}: fue favorito en el {c:.0f} % de sus anteriores, bajo {corte:g} %" if c < corte else "")
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
    if clave in _FUERA_MEDIO and fila.get("enElMedio"):
        fila["porEstrategia"][clave] = {
            "seleccion": None, "monto": 0.0, "ganancia": None, "banca": None, "linea": None,
            "motivo": (f"la casa le da {fila['mercado'][fila['elegido']]:.0f} % al elegido: en el medio "
                       f"({MEDIO[0]:g}-{MEDIO[1]:g} %)")}
        return
    if clave in _CON_FRENO:
        sel = fila["elegido"]
        tr = tramo_confianza(fila["probabilidades"][sel])
        f = freno_tramo(e["tramos"].setdefault(tr, deque(maxlen=FRENO_VENTANA)))
        if f["pausado"]:
            fila["porEstrategia"][clave] = {
                "seleccion": None, "monto": 0.0, "ganancia": None, "banca": None, "linea": None,
                "motivo": (f"tramo {tr} en pausa: acertó {f['aciertos']} de {f['n']} "
                           f"({100 * f['tasa']:.0f} %) y la cuota pedía {100 * f['pide']:.0f} %")}
            return
        # la banca de AHORA (lo cobrado), como Kelly
        previsto = PROPORCION * e["banca"]
    elif clave in _FRACCION_KELLY:
        sel = fila["kelly"]["seleccion"]
        # la banca de AHORA: lo cobrado; lo que está en juego no cuenta todavía
        previsto = _FRACCION_KELLY[clave] * fila["_f"] * e["banca"] if fila["_f"] > 0 else 0.0
    elif clave in _MARTINGALAS:
        sel = fila["elegido"]
        if clave in _SOLO_ALTA and fila["probabilidades"][sel] < CONFIANZA_ALTA:
            # bajo el 60 % no se apuesta ni se toca una línea
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": f"bajo {CONFIANZA_ALTA:g} %"}
            return
        libres = [l for l in e["lineas"] if not l["ocupada"]]
        if libres:
            linea = min(libres, key=lambda l: (l["libreDesde"], l["id"]))
        else:
            linea = {"id": len(e["lineas"]) + 1, "proximo": UNIDAD, "libreDesde": t, "ocupada": False,
                     "perdida": 0.0, "racha": 0, "unidad": UNIDAD}
            e["lineas"].append(linea)
        previsto = linea["proximo"]
        if clave in _CUIDADAS:
            # un ciclo nuevo de la línea toma su unidad de la banca de AHORA (lo cobrado)
            if linea["racha"] == 0:
                linea["unidad"] = PROPORCION_CUIDADA * e["banca"]
            previsto = linea["unidad"] * 2 ** linea["racha"]
        if clave in _AJUSTADAS:
            c = fila["cuotas"][sel]
            parte = _RECUPERA_PARTE.get(clave, 1.0)
            previsto = UNIDAD + (parte * linea["perdida"] / (c - 1) if c > 1 else 0.0)
    elif clave == "mixtaFueraMedio":
        sel = fila["elegido"]
        c = fila["cuotas"][sel]
        # la banca de AHORA (lo cobrado), como el método; con cuota > 2, lo que gana el X %
        previsto = MIXTA_FUERA_MEDIO * e["banca"] * (min(1.0, 1 / (c - 1)) if c > 1 else 0.0)
    elif clave in _GANAR_FIJO:
        sel = fila["elegido"]
        nuestra, casa = fila["probabilidades"][sel], fila["mercado"][sel]
        fr = _franja(fila)
        f = freno_tramo(e["tramos"].setdefault(fr, deque(maxlen=FRENO_VENTANA)))
        estado = (fila.get("semaforo") or {}).get("estado") or "sinDato"
        motivo = ""
        if estado != "confirma":
            motivo = {"duda": "semáforo en amarillo", "noApostar": "semáforo en rojo: no apostar"}.get(
                estado, "semáforo sin dato")
        elif nuestra - casa > ALERTA_SOBRE_CASA:
            motivo = (f"le damos {nuestra:.1f} % al elegido y la casa {casa:.1f} % (+{nuestra - casa:.1f} pts): "
                      "nos pasamos de la casa")
        elif f["pausado"]:
            motivo = (f"{fr}s en pausa: acertó {f['aciertos']} de {f['n']} ({100 * f['tasa']:.0f} %) y la cuota "
                      f"pedía {100 * f['pide']:.0f} %")
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
        c = fila["cuotas"][sel]
        # la banca de AHORA (lo cobrado); lo que gana el X %, con tope en el favorito de cuota baja
        previsto = GANAR_FIJO * e["banca"] * (min(TOPE_GANAR_FIJO, 1 / (c - 1)) if c > 1 else 0.0)
    elif clave == "golesMas25":
        sel = SELECCION_MAS25
        # la banca de AHORA (lo cobrado), como el método; sin freno: todavía no hay historia que lo calibre
        previsto = PROPORCION * e["banca"]
    elif clave in ("conclusion", "conclusionReconstruida"):
        sel, previsto, motivo = seleccion_conclusion(fila, clave)
        if motivo:
            fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                            "linea": None, "motivo": motivo}
            return
    elif clave == "plana60":
        sel = fila["elegido"]
        previsto = UNIDAD if fila["probabilidades"][sel] >= CONFIANZA_ALTA else 0.0
    else:
        sel = fila["elegido"]
        previsto = UNIDAD
    monto = round(max(min(previsto, libre), 0.0), 4)
    if monto <= 0:
        if previsto > 0:
            motivo = "sin plata libre"
        elif clave in _SOLO_ALTA:
            motivo = f"bajo {CONFIANZA_ALTA:g} %"
        elif clave in _CON_FRENO or clave in ("mixtaFueraMedio", "golesMas25", *_CUIDADAS, *_GANAR_FIJO):
            motivo = "banca en cero"
        else:
            motivo = "sin ventaja"
        fila["porEstrategia"][clave] = {"seleccion": None, "monto": 0.0, "ganancia": None, "banca": None,
                                        "linea": None, "motivo": motivo}
        return
    e["comprometido"] += monto
    e["exposicion"] = max(e["exposicion"], e["comprometido"])
    e["montoMax"] = max(e["montoMax"], monto)
    if linea is not None:
        linea["ocupada"] = True
    fila["porEstrategia"][clave] = {"seleccion": sel, "monto": monto, "ganancia": None, "banca": None,
                                    "linea": linea["id"] if linea else None, "motivo": "",
                                    "_previsto": previsto}


def _cobrar(e: dict, clave: str, fila: dict, t: datetime) -> None:
    """Liquida la apuesta del partido (o solo anota la banca si no hubo)."""
    r = fila["porEstrategia"][clave]
    if r["monto"] > 0:
        gano = _gano(fila, r["seleccion"])
        ganancia = r["monto"] * (_cuota(fila, r["seleccion"]) - 1) if gano else -r["monto"]
        e["banca"] += ganancia
        e["comprometido"] -= r["monto"]
        e["apostado"] += r["monto"]
        e["apuestas"] += 1
        e["ganadas"] += 1 if gano else 0
        if r["linea"]:
            l = e["lineas"][r["linea"] - 1]
            if clave in _AJUSTADAS:
                # lo perdido en la línea: un acierto lo descuenta (entero si la apuesta no se recortó)
                l["perdida"] = max(0.0, l["perdida"] - ganancia) if gano else l["perdida"] + r["monto"]
                l.update(ocupada=False, libreDesde=t, proximo=UNIDAD)
            elif clave in _CUIDADAS:
                # gana o llega al corte: la línea vuelve a empezar (la pérdida del ciclo se acepta)
                racha = 0 if gano or l["racha"] + 1 >= CORTE_CUIDADA else l["racha"] + 1
                if not gano and racha == 0:
                    e["cortes"] += 1
                l.update(ocupada=False, libreDesde=t, racha=racha,
                         proximo=l["unidad"] * 2 ** racha if racha else UNIDAD)
            else:
                # una derrota duplica lo que la línea IBA a apostar, aunque la plata libre lo haya recortado
                l.update(ocupada=False, libreDesde=t, proximo=UNIDAD if gano else r["_previsto"] * 2)
        r["ganancia"] = round(ganancia, 4)
        e["pico"] = max(e["pico"], e["banca"])
        if e["pico"] > 0:
            e["caida"] = max(e["caida"], (e["pico"] - e["banca"]) / e["pico"])
        if e["banca"] < 0.01 and e["quebro"] is None:
            e["quebro"] = fila["fixtureId"]
    else:
        r["ganancia"] = 0.0
    if clave in _CON_FRENO:
        # el freno anota TODO partido cerrado del tramo, se haya apostado o no
        sel = fila["elegido"]
        e["tramos"].setdefault(tramo_confianza(fila["probabilidades"][sel]), deque(maxlen=FRENO_VENTANA)).append(
            (fila["resultado"] == sel, 1 / fila["cuotas"][sel]))
    if clave in _GANAR_FIJO and not fila["enElMedio"]:
        # el freno por franja anota todo partido cerrado fuera del medio, se haya apostado o no
        sel = fila["elegido"]
        e["tramos"].setdefault(_franja(fila), deque(maxlen=FRENO_VENTANA)).append(
            (fila["resultado"] == sel, 1 / fila["cuotas"][sel]))
    r["banca"] = round(e["banca"], 2)
    e["serie"].append({"fixtureId": fila["fixtureId"], "pitazo": fila["pitazo"], "banca": round(e["banca"], 2)})


def _fila_apuesta(a: dict) -> tuple[dict, float]:
    p = _normalizar(a["probabilidades"])
    sel_k, f = _mejor_kelly(p, a["cuotas"])
    elegido = _elegido(p)
    sem = a.get("semaforo") or _sem.semaforo(a["probabilidades"], None)
    mer = a.get("mercado")
    if not mer:
        inv = {k: 1 / a["cuotas"][k] for k in CLAVES}
        mer = {k: round(100 * inv[k] / sum(inv.values()), 1) for k in CLAVES}
    cos = a.get("costumbre") or {}
    c_el = cos.get(elegido) if elegido != "empate" else None
    c_ri = cos.get("visita" if elegido == "local" else "local") if elegido != "empate" else None
    costumbre = {"elegido": round(100 * c_el["parte"], 1) if c_el else None,
                 "rival": round(100 * c_ri["parte"], 1) if c_ri else None,
                 "partidos": c_el["partidos"] if c_el else None,
                 "banda": _cost.banda(c_el["parte"]) if c_el else None}
    quedan = (a.get("cierre") or {}).get(elegido) if elegido != "empate" else None
    cierre_torneo = {"restan": quedan, "activo": quedan is not None and quedan <= _cierre.CIERRE_FECHAS}
    a = {k: v for k, v in a.items() if k != "cierre"}       # el insumo crudo no viaja: va `cierreTorneo`
    for k_ in ("conclusion", "conclusionReconstruida"):
        if a.get(k_):
            from backend.analisis.parte import conclusion_contra_numero
            a = {**a, k_: {**a[k_], "contraNumero": conclusion_contra_numero(a[k_], a["probabilidades"])}}
    return ({**a, "costumbre": costumbre, "cierreTorneo": cierre_torneo, "semaforo": sem, "probabilidades": {k: round(100 * p[k], 1) for k in CLAVES},
             "mercado": mer, "enElMedio": en_el_medio(mer[elegido]), "elegido": elegido,
             "kelly": {"seleccion": sel_k, "fraccion": round(f, 4),
                       "valor": round(p[sel_k] * a["cuotas"][sel_k] - 1, 4)},
             "estado": "cerrada" if a.get("resultado") else "pendiente", "porEstrategia": {}}, f)


def simular(apuestas: list[dict]) -> dict:
    """El corazón, sin base: recibe las apuestas ya armadas
    ({fixtureId, pitazo, probabilidades (en %), cuotas, resultado | None, …})
    y las corre en una línea de tiempo: se apuesta en el pitazo y se cobra
    `DURACION` después. A la misma hora, primero se cobra y después se
    apuesta (la línea que se libera a las 17:00 sirve al partido de las
    17:00). Las abiertas se apuestan pero no se cobran: dicen el monto."""
    orden = sorted(apuestas, key=lambda x: (x["pitazo"], x["fixtureId"]))
    filas, eventos = [], []
    for i, a in enumerate(orden):
        fila, fraccion = _fila_apuesta(a)
        fila["_f"] = fraccion
        filas.append(fila)
        t0 = _utc(a["pitazo"])
        eventos.append((t0, 1, i))                       # 1 = apostar
        if a.get("resultado"):
            eventos.append((t0 + DURACION, 0, i))        # 0 = cobrar (va antes a la misma hora)
    eventos.sort(key=lambda e: (e[0], e[1], e[2]))

    estado = {c: {"banca": BANCA_INICIAL, "comprometido": 0.0, "pico": BANCA_INICIAL, "caida": 0.0,
                  "apostado": 0.0, "apuestas": 0, "ganadas": 0, "quebro": None,
                  "exposicion": 0.0, "montoMax": 0.0, "lineas": [], "tramos": {}, "cortes": 0,
                  "serie": [{"fixtureId": None, "pitazo": None, "banca": BANCA_INICIAL}]}
              for c, _, _ in ESTRATEGIAS}

    for t, tipo, i in eventos:
        fila = filas[i]
        for clave, _, _ in ESTRATEGIAS:
            e = estado[clave]
            if tipo == 1:
                _apostar(e, clave, fila, t)
            else:
                _cobrar(e, clave, fila, t)

    for f in filas:
        f.pop("_f", None)
        for r in f["porEstrategia"].values():
            r.pop("_previsto", None)

    estrategias = []
    for clave, nombre, desc in ESTRATEGIAS:
        e = estado[clave]
        estrategias.append({
            "clave": clave, "nombre": nombre, "descripcion": desc,
            "banca": round(e["banca"], 2), "ganancia": round(e["banca"] - BANCA_INICIAL, 2),
            "apostado": round(e["apostado"], 2), "apuestas": e["apuestas"], "ganadas": e["ganadas"],
            "roi": round((e["banca"] - BANCA_INICIAL) / e["apostado"], 4) if e["apostado"] else None,
            "caidaMaxima": round(e["caida"], 4), "quebro": e["quebro"],
            # lo más que estuvo en juego a la vez y la apuesta más grande
            "exposicionMaxima": round(e["exposicion"], 2), "montoMaximo": round(e["montoMax"], 2),
            "lineas": (({"abiertas": len(e["lineas"]),
                         "perdiendo": sum(1 for l in e["lineas"] if l.get("perdida", 0) > 0.005),
                         "proximoMayor": UNIDAD,
                         # la ajustada no tiene un «próximo» fijo (depende de la cuota): lo que lleva perdido
                         "perdidaMayor": round(max((l.get("perdida", 0) for l in e["lineas"]), default=0.0), 2)}
                        if clave in _AJUSTADAS else
                        # la cuidada: el próximo de una línea que viene de perder, en u, y cuántas veces cortó
                        {"abiertas": len(e["lineas"]),
                         "perdiendo": sum(1 for l in e["lineas"] if l["racha"] > 0),
                         "proximoMayor": round(max((l["proximo"] for l in e["lineas"] if l["racha"] > 0),
                                                   default=0.0), 2),
                         "cortes": e["cortes"]}
                        if clave in _CUIDADAS else
                        {"abiertas": len(e["lineas"]),
                         "perdiendo": sum(1 for l in e["lineas"] if l["proximo"] > UNIDAD),
                         "proximoMayor": round(max((l["proximo"] for l in e["lineas"]), default=UNIDAD), 2)})
                       if clave in _MARTINGALAS else None),
            # solo el método: cómo está hoy el freno de cada tramo
            "tramos": ([{"tramo": tr, **freno_tramo(e["tramos"].get(tr, ()))} for tr, _, _ in TRAMOS_CONFIANZA]
                       if clave in _CON_FRENO else
                       # ganarFijo: el freno de sus dos franjas (sorpresa y favorito)
                       [{"tramo": fr, **freno_tramo(e["tramos"].get(fr, ()))} for fr in FRANJAS_GANAR_FIJO]
                       if clave in _GANAR_FIJO else None),
            "serie": e["serie"],
        })

    # por versión de sad-analysis (la del 1X2): cuánto ganó cada estrategia con cada una
    por_version: dict[str, dict] = {}
    for f in filas:
        if f["estado"] != "cerrada":
            continue
        v = (f.get("versiones") or {}).get("sad-analysis") or "sin versión"
        pv = por_version.setdefault(v, {"version": v, "partidos": 0, "aciertos": 0, "estrategias": {}})
        pv["partidos"] += 1
        pv["aciertos"] += 1 if f["resultado"] == f["elegido"] else 0
        for clave, r in f["porEstrategia"].items():
            ev = pv["estrategias"].setdefault(clave, {"apostado": 0.0, "ganancia": 0.0, "apuestas": 0})
            if r["monto"] > 0:
                ev["apostado"] = round(ev["apostado"] + r["monto"], 4)
                ev["ganancia"] = round(ev["ganancia"] + (r["ganancia"] or 0), 4)
                ev["apuestas"] += 1
    for pv in por_version.values():
        for ev in pv["estrategias"].values():
            ev["roi"] = round(ev["ganancia"] / ev["apostado"], 4) if ev["apostado"] else None

    cerradas = [f for f in filas if f["estado"] == "cerrada"]
    return {
        # el criterio de contacto: acierto del elegido justo después de k fallos seguidos
        "trasFallos": tras_fallos([f["resultado"] == f["elegido"] for f in cerradas]),
        "desde": DESDE, "bancaInicial": BANCA_INICIAL, "unidad": UNIDAD,
        "cerradas": len(cerradas), "pendientes": len(filas) - len(cerradas),
        "aciertos": sum(1 for f in cerradas if f["resultado"] == f["elegido"]),
        "estrategias": estrategias,
        "porVersion": sorted(por_version.values(), key=lambda x: x["version"]),
        # en quién desconfiar (10/11/2026): con alerta contra sin alerta, y el descarte
        "alertaConfianza": resumen_alerta(cerradas),
        # el semáforo del elegido (11/11/2026): verdes contra amarillos y su criterio fijo
        "semaforo": resumen_semaforo(cerradas),
        # el marcador más probable con el elegido (13/11/2026): alineados contra el resto y su criterio
        "marcador": resumen_marcador(cerradas),
        # las puntas contra el medio de lo que la casa le da al elegido (13/11/2026)
        "medio": resumen_medio(cerradas),
        # la costumbre de ser favorito del elegido (01/12/2026): la tabla por bandas, para aprender a confiar
        "costumbre": resumen_costumbre(cerradas),
        # el cierre de torneo en Sudamérica y México (02/12/2026): la señal de no apostar, con y sin
        "cierreTorneo": resumen_cierre(cerradas),
        # el 1X2 CIEGO (22/11/2026): la lectura sin la casa contra la casa, por acierto
        "ciego": _ciego.resumen(cerradas),
        # la conclusión del parte (20/12/2026): cada valor por su acierto, desde hoy
        "conclusion": resumen_conclusion(cerradas),
        # la reconstruida a ciegas (20/12/2026): la misma tabla, aparte
        "conclusionReconstruida": resumen_conclusion(cerradas, "conclusionReconstruida"),
        # lo más nuevo arriba en la pantalla
        "apuestas": list(reversed(filas)),
    }


# LA SIMULACIÓN SE REHACE SOLO SI CAMBIÓ ALGO QUE ENTRA (10/11/2026, usuario:
# «Simulación es bien lenta»). Se sigue recalculando al leer —un partido que
# termina mueve las bancas siguientes—, pero antes se mira la HUELLA de todo lo
# que la decide: de cada parte desde el 28/10, lo único que la simulación lee
# (si el JSON es válido, el 1X2, la versión, el depósito previo y la
# cuarentena); de cada partido su fila (fecha, estado, goles, liga) con el
# nombre de la liga (las copas quedan fuera por nombre), y sus cuotas (filas,
# última y suma). Si la huella es la misma, la salida también: se devuelve la
# misma. `SAD_CACHE_SIMULACION_S` es la red de seguridad (una hora; 0 apaga).
SIMULACION_TTL_S = float(__import__("os").environ.get("SAD_CACHE_SIMULACION_S", "3600") or "0")
_SIM_CACHE: dict[str, tuple] = {}
_SIM_LOCK = Lock()
_LIMA = timezone(timedelta(hours=-5))


def huella_simulacion() -> tuple:
    from backend.analisis.parte import _conectar
    with _conectar() as con:
        partes = con.execute(
            "SELECT fixture_id, version, creado_en, deposito_previo_en, cuarentena_json, json_valid(parte_json) AS ok, "
            "CASE WHEN json_valid(parte_json) THEN json_extract(parte_json, '$.pronostico.probabilidades') END AS probs, "
            "CASE WHEN json_valid(parte_json) THEN json_extract(parte_json, '$.version') END AS vparte, "
            "CASE WHEN json_valid(parte_json) THEN json_extract(parte_json, '$.pronostico.marcador') END AS marcador, "
            # el semáforo sale de las espinas (13/11/2026): una espina re-declarada cambia la huella
            "CASE WHEN json_valid(parte_json) THEN json_extract(parte_json, '$.lecturaSad.espina') END AS espinas, "
            # la conclusión (20/12/2026): una re-declarada cambia la serie por la conclusión
            "CASE WHEN json_valid(parte_json) THEN json_extract(parte_json, '$.pronostico.conclusion') END AS conclusion "
            "FROM parte_cowork WHERE fecha >= ? ORDER BY fixture_id", (DESDE[:10],)).fetchall()
    ids = [f["fixture_id"] for f in partes]
    fx, cu = (), ()
    if ids:
        marcas = ",".join("?" * len(ids))
        fx = tuple(tuple(r) for r in saddb.query(
            "sad", f"SELECT f.*, l.name AS liga_nombre FROM fixtures f LEFT JOIN leagues l ON l.id=f.league_id "
                   f"WHERE f.id IN ({marcas}) ORDER BY f.id", tuple(ids)))
        try:
            cu = tuple(saddb.query_one(
                "sad", f"SELECT COUNT(*), MAX(id), TOTAL(odd), TOTAL(LENGTH(bet_name) + LENGTH(value)) FROM odds "
                       f"WHERE fixture_id IN ({marcas})", tuple(ids)))
        except Exception:  # noqa: BLE001 — sin la tabla de cuotas la simulación tampoco las lee: la huella lo dice
            cu = ("sin cuotas",)
    try:
        from backend.analisis import reconstruida as _rec
        with _rec._conectar() as con:
            rec = tuple(con.execute("SELECT COUNT(*), MAX(sellado_en) FROM conclusion_reconstruida").fetchone())
    except Exception:  # noqa: BLE001 — sin la tabla la huella lo dice y la simulación tampoco las lee
        rec = ("sin reconstruidas",)
    return (tuple(tuple(f) for f in partes), fx, cu, rec)


def _resultado_simulacion() -> dict:
    if SIMULACION_TTL_S <= 0:
        return _simulacion()
    # El calentamiento y las peticiones comparten el resultado de cada huella.
    with _SIM_LOCK:
        huella = huella_simulacion()
        hit = _SIM_CACHE.get("v")
        if hit and hit[0] == huella and time.monotonic() - hit[1] < SIMULACION_TTL_S:
            return hit[2]
        out = _simulacion()
        _SIM_CACHE["v"] = (huella, time.monotonic(), out)
        return out


def espejo_ciego() -> dict:
    """El espejo del 1X2 ciego (24/11/2026): el historial propio del analista
    sin la casa, sobre las mismas cerradas que mide la simulación (copas,
    cuarentenas y depósitos tardíos ya quedaron fuera). Lo lee Cowork antes de
    sellar: no lleva cuotas, mercado ni plata."""
    filas = [{"fixtureId": a["fixtureId"], "pitazo": a["pitazo"], "ciego": a.get("ciego"),
              "resultado": a.get("resultado"),
              "local": (a.get("partido") or {}).get("local"), "visita": (a.get("partido") or {}).get("visita")}
             for a in _resultado_simulacion()["apuestas"] if a.get("estado") == "cerrada"]
    return _ciego.espejo(filas)


def _sin_tildes(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c))


def _filtrar(todas: list[dict], q: str | None, desde: date | None, hasta: date | None) -> list[dict]:
    terminos = re.findall(r"[^\W_]+", _sin_tildes(q or ""))
    if not (terminos or desde or hasta):
        return todas
    filtradas = []
    for apuesta in todas:
        if terminos:
            partido = apuesta["partido"]
            texto = _sin_tildes(" ".join(partido[c] for c in ("local", "visita", "liga")))
            if not all(t in texto for t in terminos):
                continue
        if desde or hasta:
            dia = _utc(apuesta["pitazo"]).astimezone(_LIMA).date()
            if (desde and dia < desde) or (hasta and dia > hasta):
                continue
        filtradas.append(apuesta)
    return filtradas


def _pagina(todas: list[dict], pagina: int | None, por_pagina: int) -> dict:
    por_pagina = max(1, int(por_pagina))
    paginas = max(1, math.ceil(len(todas) / por_pagina))
    pagina = min(max(1, int(pagina or 1)), paginas)
    return {"apuestas": todas[(pagina - 1) * por_pagina: pagina * por_pagina],
            "paginacion": {"pagina": pagina, "porPagina": por_pagina, "total": len(todas), "paginas": paginas}}


def _linea(todas: list[dict]) -> list[dict]:
    return [{"fixtureId": a["fixtureId"], "pitazo": a["pitazo"], "local": a["partido"]["local"],
             "visita": a["partido"]["visita"], "resultado": a["resultado"],
             "sad": (a.get("versiones") or {}).get("sad-analysis") or ""}
            for a in reversed(todas) if a["estado"] == "cerrada"]


def paginar(out: dict, pagina: int | None, por_pagina: int) -> dict:
    return {**out, **_pagina(out["apuestas"], pagina, por_pagina), "linea": _linea(out["apuestas"])}


def simulacion(pagina: int | None = None, por_pagina: int | None = None, *,
               q: str | None = None, desde: date | None = None, hasta: date | None = None,
               solo_apuestas: bool = False, solo_resumen: bool = False,
               fixture_id: int | None = None) -> dict:
    """El historial básico se arma sin calcular las series. El detalle usa la banca global."""
    if solo_apuestas and fixture_id is None:
        apuestas, _, _ = _insumos(q=q, desde=desde, hasta=hasta)
        return _pagina([_fila_apuesta(a)[0] for a in reversed(sorted(
            apuestas, key=lambda a: (a["pitazo"], a["fixtureId"])))], pagina, por_pagina or 20)
    out = _resultado_simulacion()
    if solo_resumen:
        return {**{k: v for k, v in out.items() if k != "apuestas"}, "linea": _linea(out["apuestas"])}
    todas = _filtrar(out["apuestas"], q, desde, hasta)
    if solo_apuestas:
        if fixture_id is not None:
            todas = [a for a in todas if a["fixtureId"] == fixture_id]
        return _pagina(todas, pagina, por_pagina or 20)
    if por_pagina:
        return {**out, **_pagina(todas, pagina, por_pagina), "linea": _linea(out["apuestas"])}
    if todas is not out["apuestas"]:
        return {**out, "apuestas": todas}
    return out


# EL MARCADOR MÁS PROBABLE de cada partido (13/11/2026): el del modelo de
# goles con la historia ANTERIOR al pitazo, así que al minuto 0 es el mismo que
# en cualquier lectura. Se calcula una vez por proceso y por partido.
_MARCADOR: dict[int, dict | None] = {}


def marcador_de(fx, elegido: str) -> dict | None:
    """{masProbable, prob, signo, alineado} o None sin modelo o sin historia."""
    if not fx:
        return None
    if fx["id"] not in _MARCADOR:
        try:
            from backend.analisis import goles
            # sin la marca de la ventana (`goles._ventana`): no cambia el marcador y cuesta
            g = goles._acotar_fixture(dict(fx))
            mp = (g.get("masProbables") or [None])[0] if not g.get("sinDato") else None
            _MARCADOR[fx["id"]] = {"masProbable": mp["marcador"], "prob": mp["prob"]} if mp else None
        except Exception:  # noqa: BLE001 — sin goles acotados la apuesta va «sin marcador»: las series del marcador no apuestan
            _MARCADOR[fx["id"]] = None
    m = _MARCADOR[fx["id"]]
    if not m:
        return None
    signo = _sem.signo_marcador(m["masProbable"])
    return {**m, "signo": signo, "alineado": signo == elegido}


# la burbuja del elegido «al día del partido» no cambia una vez fijada: se
# calcula UNA vez por proceso y por partido (la simulación se lee seguido)
_BURBUJA_ELEGIDO: dict[tuple, dict | None] = {}


def _burbuja_elegido(fx, elegido: str) -> dict | None:
    """{signo, partidos, riesgo} de la familia total del elegido, con la misma
    cuenta que el parte (`parte._reventon_calculado`). None con empate o sin dato."""
    lado = {"local": "a", "visita": "b"}.get(elegido)
    if not lado or not fx:
        return None
    clave = (fx["id"], lado)
    if clave not in _BURBUJA_ELEGIDO:
        try:
            from backend.analisis.parte import _reventon_calculado
            r = (_reventon_calculado(dict(fx)) or {}).get(lado) or {}
            act = r.get("actual") or {}
            _BURBUJA_ELEGIDO[clave] = {"signo": act.get("signo"), "partidos": act.get("partidos"),
                                       "riesgo": (r.get("riesgo") or {}).get("nivel")} if act else None
        except Exception:  # noqa: BLE001 — sin la burbuja la alerta mira solo la casa; no tumba la simulación
            _BURBUJA_ELEGIDO[clave] = None
    return _BURBUJA_ELEGIDO[clave]


def nivel_largo(niveles: list[tuple[str, float]], fecha: str) -> float | None:
    """La media del nivel del equipo en los `NIVEL_LARGO_DIAS` ANTES de `fecha`
    (el nivel del propio partido no entra), con `NIVEL_LARGO_MIN_NIVELES` al
    menos; None si no alcanza. `niveles`: (fecha, nivel) ordenados por fecha.
    Es la «D media3a» de backend/backtest_nivel_largo.py: no toca el motor."""
    dia = str(fecha)[:10]
    lim = (date.fromisoformat(dia) - timedelta(days=NIVEL_LARGO_DIAS)).isoformat()
    vals = [v for f, v in niveles if lim <= str(f)[:10] < dia]
    return sum(vals) / len(vals) if len(vals) >= NIVEL_LARGO_MIN_NIVELES else None


def niveles_largos(partidos: dict[int, tuple[int, int, str]]) -> dict[int, float]:
    """{fixtureId: (local, visita, fecha)} → {fixtureId: suma del nivel de 3 años de los dos},
    en una consulta a team_levels; sin el de alguno de los dos, el partido no figura."""
    if not partidos:
        return {}
    equipos = sorted({t for l, v, _ in partidos.values() for t in (l, v)})
    desde = (min(date.fromisoformat(str(f)[:10]) for _, _, f in partidos.values())
             - timedelta(days=NIVEL_LARGO_DIAS)).isoformat()
    try:
        filas = saddb.query("levels", "SELECT team_id, date, level FROM team_levels "
                                      f"WHERE team_id IN ({','.join('?' * len(equipos))}) AND date >= ? "
                                      "ORDER BY date", (*equipos, desde))
    except Exception:  # noqa: BLE001 — sin la base de niveles la serie de goles no apuesta
        return {}
    por: dict[int, list[tuple[str, float]]] = {}
    for r in filas:
        if r["level"] is not None:
            por.setdefault(r["team_id"], []).append((str(r["date"]), float(r["level"])))
    fuera = {}
    for fid, (l, v, fecha) in partidos.items():
        nl, nv = nivel_largo(por.get(l, []), fecha), nivel_largo(por.get(v, []), fecha)
        if nl is not None and nv is not None:
            fuera[fid] = round(nl + nv, 4)
    return fuera


def _insumos(*, q: str | None = None, desde: date | None = None, hasta: date | None = None) -> tuple:
    """El 1X2 y el resultado se leen sin pedir las historias del modelo de goles."""
    from backend.analisis.parte import _conectar
    with _conectar() as con:
        filas = con.execute(
            "SELECT fixture_id, parte_json, version, creado_en, deposito_previo_en, cuarentena_json, "
            "desconfianza_primera_json FROM parte_cowork WHERE fecha >= ?", (DESDE[:10],)).fetchall()
    ids = [f["fixture_id"] for f in filas]
    fx = {}
    if ids:
        for r in saddb.query(
                "sad",
                "SELECT f.id, f.date, f.status_short, f.home_team_id, f.away_team_id, f.league_id, f.league_season, "
                "ht.name AS home_name, at.name AS away_name, "
                "l.name AS liga FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
                "JOIN teams at ON at.id=f.away_team_id LEFT JOIN leagues l ON l.id=f.league_id "
                f"WHERE f.id IN ({','.join('?' * len(ids))})", tuple(ids)):
            fx[r["id"]] = r
    inicio = _utc(DESDE)
    candidatos = []
    for r in fx.values():
        pitazo = _utc(r["date"])
        if pitazo and pitazo >= inicio:
            candidatos.append({
                "fixtureId": r["id"], "pitazo": pitazo.strftime("%Y-%m-%d %H:%M:%S"),
                "partido": {"local": r["home_name"], "visita": r["away_name"], "liga": r["liga"] or ""},
            })
    candidatos = {p["fixtureId"]: p for p in _filtrar(candidatos, q, desde, hasta)}
    ids = list(candidatos)
    reales = _vered.resultados(ids)
    mercados = cuotas_mercado(ids)
    # la serie de goles (25/11/2026): más/menos 2,5 de la casa, los goles y el nivel de 3 años
    goles_casa = cuotas_goles(ids)
    goles = _vered.goles_totales(ids)
    largos = niveles_largos({i: (fx[i]["home_team_id"], fx[i]["away_team_id"], fx[i]["date"]) for i in ids})
    copas = copas_nacionales(ids)
    # lo que le queda a cada equipo de su torneo (02/12/2026), solo en las ligas de Sudamérica y México
    cierres = _cierre.de_partidos({i: (fx[i]["league_id"], fx[i]["league_season"], fx[i]["home_team_id"],
                                       fx[i]["away_team_id"]) for i in ids})
    # la costumbre de ser favorito de los dos equipos (01/12/2026), con lo anterior a cada partido
    costumbres = _cost.de_partidos({i: (fx[i]["home_team_id"], fx[i]["away_team_id"], str(fx[i]["date"])) for i in ids})
    ciegos = _ciego.de_varios(ids)
    try:
        from backend.analisis import reconstruida as _rec
        reconstruidas = _rec.de_varios(ids)
    except Exception:  # noqa: BLE001 — sin la tabla no hay reconstruidas: la serie aparte no apuesta
        reconstruidas = {}
    apuestas, excluidos = [], []
    for f in filas:
        fid = f["fixture_id"]
        candidato = candidatos.get(fid)
        if candidato is None:
            continue
        r = fx[fid]

        def fuera(motivo: str):
            excluidos.append({**candidato, "motivo": motivo})

        if (r["status_short"] or "") in ("PST", "CANC", "ABD"):
            fuera("partido aplazado, cancelado o suspendido")
            continue
        if not f["deposito_previo_en"]:
            fuera("el parte no se depositó antes del pitazo")
            continue
        if f["cuarentena_json"]:
            fuera("en cuarentena: fuera de toda métrica")
            continue
        if fid in copas:
            # COPA NACIONAL, FUERA (29/10/2026, usuario: «no hay que contaminar
            # las tablas»): el favorito al 90 % contra uno de quinta a cuota 1.02
            fuera(f"copa nacional ({copas[fid]}): se analiza, pero no entra a las tablas")
            continue
        try:
            parte = json.loads(f["parte_json"])
        except (TypeError, ValueError):
            fuera("el parte guardado no se puede leer")
            continue
        probs = (parte.get("pronostico") or {}).get("probabilidades") or {}
        if not _normalizar(probs):
            fuera("el pronóstico no trae el 1X2 completo")
            continue
        m = mercados.get(fid)
        if not m:
            fuera("sin las tres cuotas del 1X2 capturadas")
            continue
        momento = f["deposito_previo_en"]
        mercado_pct = {k: round(m["prob"][k], 1) for k in CLAVES}
        apuestas.append({
            **candidato,
            "depositadoEn": momento,
            # DESCONFIAR del primer depósito (sad-analysis v4.6): manda sobre la recalculada
            "desconfianzaSellada": (json.loads(f["desconfianza_primera_json"])
                                    if f["desconfianza_primera_json"] else None),
            "versiones": {s: version_al(s, momento) for s in SKILLS},
            "versionPrompt": f["version"] or parte.get("version") or "",
            "probabilidades": probs,
            "cuotas": {k: round(m["cuota"][k], 3) for k in CLAVES},
            "mercado": mercado_pct,
            "resultado": reales.get(fid),
            # el semáforo del elegido con el mercado SIN redondear (11/11/2026)
            "semaforo": _sem.del_parte(parte, m["prob"]),
            # el 1X2 ciego, sellado antes de ver la cuota (22/11/2026); None si no hay
            "ciego": ciegos.get(fid),
            "goles": datos_goles(goles_casa.get(fid), goles.get(fid), largos.get(fid)),
            "costumbre": costumbres.get(fid),
            "cierre": cierres.get(fid),
            # la doble oportunidad que se cobra, cuando la hay (la usa la serie por la conclusión)
            "cuotasDc": {k: round(v, 3) for k, v in (m.get("cuotaDc") or {}).items()},
            # la conclusión del parte (20/12/2026): solo desde CONCLUSION_DESDE, nunca hacia atrás
            "conclusion": (_conclusion_de(parte) if _utc(candidato["pitazo"]) >= _utc(CONCLUSION_DESDE) else None),
            # la reconstruida a ciegas (20/12/2026): solo donde el analista no la escribió
            "conclusionReconstruida": (reconstruidas.get(fid)
                                       if not ((parte.get("pronostico") or {}).get("conclusion") or {}).get("valor")
                                       else None),
        })
    return apuestas, excluidos, fx


def _simulacion() -> dict:
    """Completa las señales costosas y simula la banca sobre toda la historia."""
    apuestas, excluidos, fx = _insumos()
    inicio_alerta = _utc(ALERTA_DESDE)
    for a in apuestas:
        r = fx[a["fixtureId"]]
        elegido = _elegido(_normalizar(a["probabilidades"]))
        sellada = (a.get("desconfianzaSellada") or {}).get("alerta")
        burbuja = _burbuja_elegido(r, elegido)
        alerta = sellada or alerta_confianza(a["probabilidades"], a["mercado"], burbuja)
        a["alerta"] = alerta if _utc(a["pitazo"]) >= inicio_alerta else None
        # el verde sin alertas (24/11/2026) las mira en TODA la historia, no desde ALERTA_DESDE
        a["desconfiar"] = bool(alerta.get("activa"))
        a["riesgoElegido"] = (burbuja or {}).get("riesgo")
        a["marcador"] = marcador_de(r, elegido)
    out = simular(apuestas)
    out["excluidos"] = sorted(excluidos, key=lambda x: x["pitazo"], reverse=True)
    out["nota"] = ("simulación sobre los 1X2 declarados en los partes, desde los partidos del 28/10/2026 "
                   "(hora de Lima); cuota = media de las casas en la última captura prepartido, con su margen; "
                   "se apuesta en el pitazo y se cobra dos horas después: los simultáneos se apuestan con la banca "
                   "de antes y ninguna apuesta pasa de la plata libre. No es una recomendación de apuesta")
    return out
