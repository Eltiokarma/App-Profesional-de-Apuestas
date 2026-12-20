"""Regenera `src/data/simulacionDemo.ts` con la MISMA cuenta del backend.

    python scripts/generar_simulacion_demo.py

La demo de la pantalla Simulación no tiene copia de la cuenta en TS: sale de
`backend.analisis.simulacion.simular` sobre apuestas inventadas (estas). Cada
apuesta lleva su marcador declarado, las espinas del parte y su semáforo
calculado con `backend.analisis.semaforo` (por las espinas desde el
13/11/2026); las del 13/11 en adelante son las que cuentan para el criterio.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SAD_SIN_HILOS", "1")

from backend.analisis import semaforo as sem  # noqa: E402
from backend.analisis import simulacion as sim  # noqa: E402

# (fixture, pitazo UTC, local, visita, liga, depositado, 1X2 nuestro, cuotas, mercado sin margen, resultado, marcador,
#  espinas del parte (a, b))
APUESTAS = [
    (900001, "2026-10-28 15:00:00", "Real Betis", "Sevilla FC", "LaLiga", "2026-10-28 09:58:00",
     (48.0, 28.0, 24.0), (2.05, 3.4, 3.9), (47.0, 28.3, 24.7), "local", "2-1", ("positiva", "negativa")),
    (900002, "2026-10-28 15:00:00", "Arsenal", "Tottenham", "Premier League", "2026-10-28 10:10:00",
     (62.0, 22.0, 16.0), (1.62, 4.1, 5.4), (59.0, 23.3, 17.7), "empate", "2-0", ("positiva", "cero")),
    (900003, "2026-10-28 19:45:00", "Inter", "Milan", "Serie A", "2026-10-28 14:55:00",
     (52.0, 27.0, 21.0), (2.0, 3.5, 4.0), (48.3, 27.6, 24.1), "local", "1-1", ("positiva", "negativa")),
    (900004, "2026-10-28 20:00:00", "Atlético", "Villarreal", "LaLiga", "2026-10-28 15:02:00",
     (55.0, 27.0, 18.0), (1.75, 3.7, 5.0), (54.9, 25.9, 19.2), "visita", "1-0", ("positiva", "positiva")),
    (900005, "2026-10-29 19:30:00", "Liverpool", "Chelsea", "Premier League", "2026-10-29 09:55:00",
     (60.0, 22.0, 18.0), (1.75, 3.9, 4.6), (54.7, 24.5, 20.8), "local", "2-1", ("positiva", "negativa")),
    (900006, "2026-10-29 20:00:00", "Real Madrid", "Barcelona", "LaLiga", "2026-10-29 15:01:00",
     (40.0, 26.0, 34.0), (2.2, 3.7, 3.2), (43.8, 26.1, 30.1), "local", "2-2", ("cero", "positiva")),
    (900007, "2026-11-11 19:00:00", "Bayern", "Dortmund", "Bundesliga", "2026-11-11 12:05:00",
     (58.0, 22.0, 20.0), (1.68, 4.2, 4.6), (57.2, 22.9, 19.9), "local", "2-1", ("positiva", "negativa")),
    (900008, "2026-11-11 21:00:00", "PSG", "Marseille", "Ligue 1", "2026-11-11 12:20:00",
     (63.0, 20.0, 17.0), (1.52, 4.4, 6.0), (63.4, 21.3, 15.3), "empate", "3-1", ("positiva", "negativa")),
    (900009, "2026-11-12 01:00:00", "Alianza Lima", "Universitario", "Liga 1", "2026-11-11 15:40:00",
     (38.0, 31.0, 31.0), (2.6, 3.0, 3.0), (35.9, 32.0, 32.1), "visita", "1-0", ("negativa", "positiva")),
    (900012, "2026-11-13 19:45:00", "Benfica", "Porto", "Liga Portugal", "2026-11-13 12:10:00",
     (46.0, 27.0, 27.0), (2.1, 3.4, 3.6), (45.6, 28.2, 26.2), "local", "2-1", ("positiva", "negativa")),
    (900013, "2026-11-13 21:00:00", "Juventus", "Lazio", "Serie A", "2026-11-13 12:30:00",
     (50.0, 28.0, 22.0), (1.95, 3.4, 4.2), (49.5, 28.4, 22.1), "empate", "1-0", ("negativa", "positiva")),
    (900011, "2026-11-12 20:00:00", "Napoli", "Roma", "Serie A", "2026-11-12 10:30:00",
     (47.0, 28.0, 25.0), (2.05, 3.35, 3.9), (46.4, 28.4, 24.4), None, "1-0", ("positiva", "negativa")),
    # del 15 al 19/12/2026: skill nuevo sin conclusión → la reconstruida a ciegas (20/12)
    (900019, "2026-12-16 20:00:00", "Inter", "Bologna", "Serie A", "2026-12-16 11:00:00",
     (58.0, 24.0, 18.0), (1.6, 4.0, 5.8), (58.5, 24.0, 17.5), "local", "2-0", ("positiva", "negativa")),
    (900020, "2026-12-17 20:00:00", "Lyon", "Lille", "Ligue 1", "2026-12-17 10:30:00",
     (44.0, 28.0, 28.0), (2.2, 3.3, 3.4), (43.8, 29.2, 27.0), "empate", "1-0", ("cero", "positiva")),
    (900021, "2026-12-18 19:30:00", "Leverkusen", "Mainz", "Bundesliga", "2026-12-18 09:50:00",
     (61.0, 22.0, 17.0), (1.55, 4.3, 5.9), (61.4, 22.3, 16.3), "visita", "2-1", ("positiva", "cero")),
    # desde el 20/12/2026: con la conclusión del parte
    (900014, "2026-12-20 15:00:00", "Arsenal", "Brentford", "Premier League", "2026-12-20 09:40:00",
     (68.0, 19.0, 13.0), (1.42, 4.8, 7.5), (67.5, 19.9, 12.6), "local", "2-0", ("positiva", "negativa")),
    (900015, "2026-12-20 17:30:00", "Getafe", "Real Madrid", "LaLiga", "2026-12-20 10:05:00",
     (18.0, 25.0, 57.0), (5.2, 3.8, 1.65), (18.4, 25.3, 56.3), "empate", "0-1", ("cero", "positiva")),
    (900016, "2026-12-20 20:00:00", "Newcastle", "Aston Villa", "Premier League", "2026-12-20 11:20:00",
     (47.0, 26.0, 27.0), (2.05, 3.6, 3.5), (46.2, 26.3, 27.5), "visita", "2-1", ("cero", "positiva")),
    (900017, "2026-12-21 15:00:00", "Sevilla FC", "Girona", "LaLiga", "2026-12-21 09:10:00",
     (45.0, 28.0, 27.0), (2.15, 3.3, 3.6), (44.4, 28.9, 26.7), "local", "1-0", ("positiva", "cero")),
    (900018, "2026-12-21 20:00:00", "Man City", "Everton", "Premier League", "2026-12-21 12:30:00",
     (72.0, 17.0, 11.0), (1.33, 5.4, 9.0), (71.9, 17.7, 10.4), "local", "3-0", ("positiva", "negativa")),
]
# LA CONCLUSIÓN DEL PARTE (20/12/2026): solo los partidos desde el 20/12 la traen
CONCLUSION = {
    900014: ("localConTodo", "Gana el Arsenal, con todo.", "Brentford llega sin sus dos centrales titulares"),
    900015: ("noVisita", "El Madrid no gana en Getafe.", "rota a seis titulares antes de la Champions"),
    900016: ("visita", "Gana el Villa.", "Newcastle sin Isak ni Guimarães; el Villa viene de cuatro victorias"),
    900017: ("noIr", "No sé: no apostar.", "dos cambios de once sin confirmar en el Sevilla"),
    900018: ("local", "Gana el City.", "el Everton no le hizo gol a nadie de arriba en la temporada"),
}
# LA RECONSTRUIDA A CIEGAS (20/12/2026): los partes del 15 al 19/12 que no la traían
RECONSTRUIDA = {
    900019: ("local", "Gana el Inter.", "el Bologna llega con la defensa de suplentes"),
    900020: ("noIr", "No sé: no apostar.", "dos equipos parejos y el Lyon sin su nueve"),
    900021: ("localConTodo", "Gana el Leverkusen, con todo.", "el Mainz suma cinco partidos sin ganar fuera"),
}
# la doble oportunidad que se cobra (media de las casas)
DOBLE = {900015: {"1X": 1.95, "X2": 1.18}, 900016: {"1X": 1.32, "X2": 1.72}}
# el marcador más probable del modelo de goles de cada partido (13/11/2026): el
# que decide las series «con el marcador» (alineado con el elegido o no)
MAS_PROBABLE = {900001: ("1-1", 0.121), 900002: ("1-0", 0.118), 900003: ("1-1", 0.124), 900004: ("1-0", 0.115),
                900005: ("2-1", 0.102), 900006: ("1-1", 0.119), 900007: ("2-1", 0.104), 900008: ("2-0", 0.112),
                900009: ("1-1", 0.13), 900011: ("1-1", 0.122), 900012: ("1-0", 0.117), 900013: ("1-1", 0.126)}
# la serie de goles (25/11/2026): (prob. de más de 2,5 de la casa sin margen, su cuota, goles del partido,
# suma del nivel de 3 años de los dos); el resto no tiene cuota de goles capturada
GOLES = {900002: (64.0, 1.55, 3, 6.1), 900005: (62.0, 1.6, 2, 5.9), 900007: (70.0, 1.42, 3, 6.4),
         900008: (66.0, 1.5, 4, 5.6), 900004: (61.0, 1.62, 1, 4.9), 900001: (52.0, 1.9, 3, 5.4),
         900003: (63.0, 1.58, 2, 5.8), 900011: (65.0, 1.52, None, 5.7)}
EXCLUIDOS = [{"fixtureId": 900010, "pitazo": "2026-10-28 23:00:00",
              "partido": {"local": "Villarreal", "visita": "Real Betis", "liga": "LaLiga"},
              "motivo": "sin las tres cuotas del 1X2 capturadas"}]


def _marcador(fid: int, probs: dict) -> dict | None:
    mp = MAS_PROBABLE.get(fid)
    if not mp:
        return None
    signo = sem.signo_marcador(mp[0])
    return {"masProbable": mp[0], "prob": mp[1], "signo": signo,
            "alineado": signo == sim._elegido(sim._normalizar(probs))}


def _costumbre(fid: int, mercado: dict) -> dict:
    """Inventada pero fija: sale de lo que la casa le da a cada lado, con un vaivén por partido."""
    def de(lado: str, corr: int) -> dict:
        k = max(0, min(40, round(40 * mercado[lado] / 100) + (fid + corr) % 9 - 4))
        return {"partidos": 40, "favorito": k, "parte": round(k / 40, 3)}
    return {"local": de("local", 0), "visita": de("visita", 3)}


def armar() -> list[dict]:
    out = []
    for fid, pit, loc, vis, liga, dep, p, c, m, res, marcador, (ea, eb) in APUESTAS:
        probs = dict(zip(sim.CLAVES, p))
        mercado = dict(zip(sim.CLAVES, m))
        out.append({
            "fixtureId": fid, "pitazo": pit, "partido": {"local": loc, "visita": vis, "liga": liga},
            "depositadoEn": dep, "versiones": {s: sim.version_al(s, dep) for s in sim.SKILLS},
            "versionPrompt": "v2.5", "probabilidades": probs, "cuotas": dict(zip(sim.CLAVES, c)),
            "mercado": mercado, "resultado": res,
            "semaforo": sem.semaforo(probs, {"a": ea, "b": eb}, mercado, marcador),
            "marcador": _marcador(fid, probs),
            "costumbre": _costumbre(fid, mercado),
            # inventado pero fijo: uno de cada tres partidos es de una liga con cierre, y de esos la mitad está en cierre
            "cierre": {"local": fid % 6, "visita": (fid + 2) % 6} if fid % 3 == 0 else None,
            "cuotasDc": DOBLE.get(fid, {}),
            "conclusion": ({"valor": CONCLUSION[fid][0], "frase": CONCLUSION[fid][1], "porque": CONCLUSION[fid][2]}
                           if fid in CONCLUSION else None),
            "conclusionReconstruida": ({"valor": RECONSTRUIDA[fid][0], "frase": RECONSTRUIDA[fid][1],
                                        "porque": RECONSTRUIDA[fid][2], "jugado": True}
                                       if fid in RECONSTRUIDA else None),
            "goles": sim.datos_goles({"probMas": GOLES[fid][0], "cuotaMas": GOLES[fid][1]} if fid in GOLES else None,
                                     GOLES[fid][2] if fid in GOLES else None, GOLES[fid][3] if fid in GOLES else None),
        })
    return out


def main() -> None:
    out = sim.simular(armar())
    out["excluidos"] = EXCLUIDOS
    out["nota"] = "DEMO: apuestas inventadas para ver la pantalla; en producción salen de los partes depositados"
    destino = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "data",
                           "simulacionDemo.ts")
    with open(destino, "w", encoding="utf-8") as f:
        f.write("// Generado con backend.analisis.simulacion.simular sobre apuestas inventadas:\n"
                "// la demo usa la MISMA cuenta que el backend (no una copia en TS).\n"
                "// Se rehace con: python scripts/generar_simulacion_demo.py\n"
                "import type { SimulacionApuesta } from '../api/types'\n\n"
                "export const SIMULACION_DEMO: SimulacionApuesta = "
                + json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"escrita {destino}: {len(out['apuestas'])} apuestas, semáforo {out['semaforo']['criterio']['texto']}")


if __name__ == "__main__":
    main()
