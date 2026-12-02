"""El cierre de torneo: cuenta lo que le queda a cada equipo después del partido,
solo en las ligas de Sudamérica y México, y desde la demo responde sin romperse.

    python -m backend.test_cierre
"""
import os
import sys

os.environ.setdefault("SAD_SIN_HILOS", "1")

from backend.analisis import cierre as ci

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


# el 1 juega 6 fechas de la liga 281 contra el 2; el 2 juega además una séptima contra el 3
ps = [{"id": i, "fecha": f"2026-11-{i:02d} 20:00:00", "ligaId": 281, "temporada": 2026, "local": 1, "visita": 2} for i in range(1, 7)]
ps.append({"id": 7, "fecha": "2026-11-07 20:00:00", "ligaId": 281, "temporada": 2026, "local": 2, "visita": 3})
ps.append({"id": 8, "fecha": "2026-11-08 20:00:00", "ligaId": 281, "temporada": 2025, "local": 1, "visita": 2})
r = ci.quedan(ps, {1: (281, 2026, 1, 2), 3: (281, 2026, 1, 2), 6: (281, 2026, 1, 2)})
check("al empezar quedan 5 y 6", r[1] == {"local": 5, "visita": 6}, r[1])
check("en la tercera quedan 3 y 4: el local ya está en cierre y el visitante no",
      r[3] == {"local": 3, "visita": 4} and r[3]["local"] <= ci.CIERRE_FECHAS < r[3]["visita"], r[3])
check("en la última no queda nada del local; otra temporada no cuenta", r[6] == {"local": 0, "visita": 1}, r[6])
check("un partido que no está en la lista no tiene número", ci.quedan(ps, {99: (281, 2026, 1, 2)}) == {})
check("ligas: Perú y México sí, la Premier y la Champions no",
      {281, 262} <= ci.LIGAS_CIERRE and not ({39, 2} & ci.LIGAS_CIERRE))
check("fuera de esas ligas no se pregunta a la base", ci.de_partidos({1: (39, 2026, 1, 2)}) == {})
check("sin temporada no hay número", ci.de_partidos({1: (281, None, 1, 2)}) == {})
try:
    out = ci.de_partidos({1: (281, 2026, 1, 2)})
    check("base demo: responde con un diccionario", isinstance(out, dict), out)
except Exception as e:  # noqa: BLE001 — sin las .db demo el caso no corre
    print(f"--  base demo no disponible: {e}")

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
