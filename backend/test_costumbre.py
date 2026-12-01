"""La costumbre de ser favorito: se cuenta solo con lo anterior, no usa el nivel
del mismo día, sin 20 partidos previos no hay número y desde la demo responde.

    python -m backend.test_costumbre
"""
import os
import sys
from datetime import date, timedelta

os.environ.setdefault("SAD_SIN_HILOS", "1")

from backend.analisis import costumbre as co

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def dia(i):
    return (date(2024, 1, 1) + timedelta(days=7 * i)).isoformat()


# el 1 (nivel 3,0) juega 50 fechas contra el 2 (nivel 2,0): siempre favorito; el 2, nunca
partidos = [{"fecha": dia(i) + "T18:00:00Z", "local": 1 if i % 2 else 2, "visita": 2 if i % 2 else 1} for i in range(50)]
niveles = {1: [("2000-01-01", 3.0)], 2: [("2000-01-01", 2.0)]}
r = co.costumbres(partidos, niveles, {10: (1, 2, dia(50)), 11: (1, 2, dia(10)), 12: (1, 2, dia(30) + "T20:00:00Z")})
check("habitual: favorito en los 40 anteriores", r[10]["local"] == {"partidos": 40, "favorito": 40, "parte": 1.0}, r[10])
check("el rival nunca fue favorito", r[10]["visita"] == {"partidos": 40, "favorito": 0, "parte": 0.0}, r[10])
check("con menos de 20 previos no hay número (no es un cero)", r[11] == {"local": None, "visita": None}, r[11])
check("solo cuenta lo anterior al día del partido", r[12]["local"]["partidos"] == 30, r[12])
check("equipo sin partidos: None", co.costumbres(partidos, niveles, {1: (7, 8, dia(50))})[1] == {"local": None, "visita": None})

# el nivel del mismo día no cuenta: el 2 «sube» el día del partido 45 y recién es favorito desde el 46
sube = {1: [("2000-01-01", 3.0)], 2: [("2000-01-01", 2.0), (dia(45), 9.0)]}
r2 = co.costumbres(partidos, sube, {1: (1, 2, dia(46)), 2: (1, 2, dia(50))})
check("nivel del mismo día: el partido 45 se juzgó con el nivel anterior", r2[1]["visita"]["favorito"] == 0, r2[1])
check("desde el día siguiente sí", r2[2]["visita"]["favorito"] == 4 and r2[2]["local"]["favorito"] == 36, r2[2])

# la ventaja mínima y el partido repetido con dos ids
parejo = co.costumbres(partidos, {1: [("2000-01-01", 2.4)], 2: [("2000-01-01", 2.0)]}, {1: (1, 2, dia(50))})
check("con menos de 0,5 de ventaja nadie es favorito", parejo[1]["local"]["favorito"] == 0)
doble = co.costumbres(partidos + partidos[:5], niveles, {1: (1, 2, dia(25))})
check("el mismo partido dos veces entra una", doble[1]["local"]["partidos"] == 25, doble[1])

check("bandas", [co.banda(x) for x in (None, 0.0, 0.199, 0.2, 0.5, 0.6, 1.0)]
      == [None, "0-20", "0-20", "20-40", "40-60", "60-100", "60-100"])
check("sin pedidos, vacío", co.de_partidos({}) == {})

# desde la base demo: responde con la forma del contrato o None, sin romperse
try:
    from backend import db as saddb
    fx = saddb.query("sad", "SELECT id, home_team_id, away_team_id, date FROM fixtures ORDER BY date DESC LIMIT 5")
    out = co.de_partidos({f["id"]: (f["home_team_id"], f["away_team_id"], str(f["date"])) for f in fx})
    ok = all(set(v) == {"local", "visita"} and all(c is None or set(c) == {"partidos", "favorito", "parte"}
                                                  for c in v.values()) for v in out.values())
    check("base demo: la forma del contrato", ok and (not fx or len(out) == len(fx)), out)
except Exception as e:  # noqa: BLE001 — sin las .db demo el caso no corre (CI las genera antes)
    print(f"--  base demo no disponible: {e}")

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
