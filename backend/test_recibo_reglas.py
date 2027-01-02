"""Test de lo que el recibo verifica de las fichas (backend/analisis/recibo_reglas.py) — sin red.

DEUDA 51, etapa 3: las reglas de sad-analysis y del EFE que más se aplicaban
mal y no tenían chequeo. Cada regla, con un caso que dispara y uno que no.
Son avisos tipo dato: van a `faltan`, nunca rechazan.

    python -m backend.test_recibo_reglas
"""
import os
import sys
import tempfile

os.environ.setdefault("SAD_DATA_DIR", tempfile.mkdtemp(prefix="sad-recibo-reglas-"))
os.environ.setdefault("SAD_SIN_HILOS", "1")

from backend.analisis import recibo_reglas as rr  # noqa: E402

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def codigos(avisos):
    return [a["codigo"] for a in avisos]


P = {"local": 55, "empate": 25, "visita": 20}


def main() -> int:
    # 1 · el descarte
    check("descarte: 1X2 sin frase → DESCARTE-SIN-FRASE",
          codigos(rr.aviso_descarte({"probabilidades": P, "descarte": ""})) == ["DESCARTE-SIN-FRASE"])
    check("descarte: con frase, o sin 1X2, nada",
          rr.aviso_descarte({"probabilidades": P, "descarte": "la visita no gana: sin su 9"}) == []
          and rr.aviso_descarte({"probabilidades": {"local": 0, "empate": 0, "visita": 0}}) == [])
    a = rr.aviso_descarte({"probabilidades": P})[0]
    check("descarte: el aviso es tipo dato, con su ficha y su bloque",
          a["tipo"] == "dato" and a["ficha"] == "SAD-6B-descarte" and a["bloque"] == "pronostico.descarte", a)

    # 2 · el marcador
    ac = {"marcadorAcotado": {"marcadores": ["1-0", "1-1", "2-0", "2-1"]}}
    fuera = {"probabilidades": P, "marcador": "3-0", "falsador": "(1X2) si la visita empata"}
    check("marcador: fuera del acotado sin vía en el falsador → MARCADOR-FUERA-ACOTADO",
          codigos(rr.avisos_marcador(fuera, ac, {})) == ["MARCADOR-FUERA-ACOTADO"])
    check("marcador: fuera del acotado con la vía en el falsador, nada",
          rr.avisos_marcador({**fuera, "falsador": "(marcador) si el 3-0 no llega por pelota parada"}, ac, {}) == [])
    check("marcador: dentro del acotado, nada; sin acotado, nada",
          rr.avisos_marcador({**fuera, "marcador": "2-1"}, ac, {}) == []
          and rr.avisos_marcador(fuera, {"sinDato": "x"}, {}) == [])
    check("marcador: fuera con la ventana poco fiable nombrada en la lectura, nada",
          rr.avisos_marcador(fuera, {**ac, "porVentana": True}, {"datoEstructural": "la ventana tiene 4 amistosos"}) == [])
    check("marcador: «1-1» con el local elegido → MARCADOR-CONTRA-1X2",
          codigos(rr.avisos_marcador({"probabilidades": P, "marcador": "1-1"}, ac, {})) == ["MARCADOR-CONTRA-1X2"])
    check("marcador: contra el 1X2 con la lectura que dice cuál manda, nada; a favor del elegido, nada",
          rr.avisos_marcador({"probabilidades": P, "marcador": "1-1"}, ac,
                             {"unXDos": {"texto": "manda el 1X2; el marcador es la rama del empate"}}) == []
          and rr.avisos_marcador({"probabilidades": P, "marcador": "2-1 (2-2 al lado)"}, ac, {}) == [])
    check("marcador: con dos empatados arriba no se cruza con el 1X2",
          rr.avisos_marcador({"probabilidades": {"local": 35, "empate": 30, "visita": 35}, "marcador": "1-1"},
                             ac, {}) == [])

    # 3 · el falsador
    bueno = ("(1X2) si la visita empata o gana con un gol de pelota parada\n"
             "(marcador) si el local no marca un segundo gol antes del 70'")
    check("falsador: cláusulas etiquetadas, sin «y si» ni volumen, nada", rr.avisos_falsador({"falsador": bueno}) == [])
    check("falsador: dos etiquetas en un renglón separado por coma se parten en dos cláusulas",
          [c["etiqueta"] for c in rr.clausulas("(1X2) si la visita empata de pelota parada, (marcador) si el local "
                                               "no marca dos")] == ["1x2", "marcador"])
    check("falsador: la etiqueta al final también cuenta",
          [c["etiqueta"] for c in rr.clausulas("si la visita empata de contra (1X2); si el local no marca dos "
                                               "(marcador)")] == ["1x2", "marcador"])
    check("falsador: un renglón sin etiqueta → FALSADOR-SIN-ETIQUETA",
          codigos(rr.avisos_falsador({"falsador": bueno + "\nsi el 9 no marca en el primer tiempo"}))
          == ["FALSADOR-SIN-ETIQUETA"])
    check("falsador: «A y si B» → FALSADOR-A-Y-B",
          codigos(rr.avisos_falsador({"falsador": "(1X2) si la visita empata de pelota parada y si el local "
                                                  "pierde a su central"})) == ["FALSADOR-A-Y-B"])
    check("falsador: xG o remates en una cláusula (1X2) → FALSADOR-VOLUMEN-1X2",
          codigos(rr.avisos_falsador({"falsador": "(1X2) si la visita supera 1,5 de xG"})) == ["FALSADOR-VOLUMEN-1X2"]
          and codigos(rr.avisos_falsador({"falsador": "(1X2) si la visita tiene más remates y posesión"}))
          == ["FALSADOR-VOLUMEN-1X2"])
    # 1613 (Nottingham Forest–Everton 1557525): «tiro libre» es la vía de gol, no volumen
    check("1613: tiro libre, de esquina o penal en una cláusula (1X2) no es volumen; «más tiros» sí",
          rr.avisos_falsador({"falsador": "(1X2) si Everton empata con un gol de tiro libre"}) == []
          and rr.avisos_falsador({"falsador": "(1X2) si el local marca de tiro de esquina o de tiro penal"}) == []
          and codigos(rr.avisos_falsador({"falsador": "(1X2) si la visita suma más tiros que el local"}))
          == ["FALSADOR-VOLUMEN-1X2"])
    check("falsador: volumen en una cláusula (marcador) no se avisa; sin falsador, nada (lo pide parte.py)",
          rr.avisos_falsador({"falsador": "(marcador) si el local pasa 2 de xG"}) == []
          and rr.avisos_falsador({"falsador": ""}) == [])

    # 4 · DIV-MOTOR-MERCADO y DC-TRAMPA
    merc = {"local": 70.0, "empate": 18.0, "visita": 12.0}
    check("DIV: mercado 70 % y motor 48 % sobre el favorito (22 pts) → DIV-MOTOR-MERCADO",
          codigos(rr.aviso_div_motor_mercado(merc, {"local": 48, "empate": 28, "visita": 24}, {"alertas": []}))
          == ["DIV-MOTOR-MERCADO"])
    check("DIV: 19 puntos, nada; declarada en las alertas, nada",
          rr.aviso_div_motor_mercado(merc, {"local": 51, "empate": 27, "visita": 22}, {}) == []
          and rr.aviso_div_motor_mercado(merc, {"local": 48, "empate": 28, "visita": 24},
                                         {"alertas": [{"codigo": "DIV-MOTOR-MERCADO", "detalle": "70 · 48"}]}) == [])
    check("DC-TRAMPA: 1X del favorito local a 1,07 sin nombrarla → DC-TRAMPA",
          codigos(rr.aviso_dc_trampa(merc, {"1X": 1.07, "X2": 2.9}, {"lecturaSad": {}})) == ["DC-TRAMPA"])
    check("DC-TRAMPA: a 1,04 nada; nombrada en la lectura, nada; el favorito visita mira el X2",
          rr.aviso_dc_trampa(merc, {"1X": 1.04}, {}) == []
          and rr.aviso_dc_trampa(merc, {"1X": 1.07}, {"lecturaSad": {"unXDos": {"texto": "la doble oportunidad "
                                                                                          "paga 1,07"}}}) == []
          and rr.aviso_dc_trampa({"local": 20, "empate": 25, "visita": 55}, {"1X": 1.9, "X2": 1.04}, {}) == [])

    # 5 · EJE-DEBUTANTE sobre el once oficial
    pn = {"a": [{"linea": "defensa", "jugadores": ["Juan Pérez", "Luis Gómez"], "vecesJuntos": 0}]}
    check("EJE: línea nueva del once oficial sin EJE-DEBUTANTE → EJE-DEBUTANTE-SIN-DECLARAR",
          codigos(rr.avisos_eje_once({"alertas": []}, pn)) == ["EJE-DEBUTANTE-SIN-DECLARAR"])
    check("EJE: declarada sobre otra línea (el medio) sigue avisando la defensa",
          codigos(rr.avisos_eje_once({"alertas": [{"codigo": "EJE-DEBUTANTE", "equipo": "a",
                                                   "detalle": "doble pivote nuevo"}]}, pn))
          == ["EJE-DEBUTANTE-SIN-DECLARAR"])
    check("EJE: declarada sobre la zaga o nombrando a uno de la pareja, nada; sin parejas, nada",
          rr.avisos_eje_once({"alertas": [{"codigo": "EJE-DEBUTANTE", "equipo": "a",
                                           "detalle": "la zaga no repite 3 de 4"}]}, pn) == []
          and rr.avisos_eje_once({"alertas": [{"codigo": "EJE-DEBUTANTE", "equipo": "a",
                                               "detalle": "Gómez debuta junto a otro"}]}, pn) == []
          and rr.avisos_eje_once({"alertas": []}, {"a": []}) == [])

    # 6 · la nota de la F3
    f3 = [{"codigo": "F3", "equipo": "a", "detalle": "… opera degradado (zona MID en 🔴 (> 40 %)) …"}]
    eq = lambda nota: {"equipos": {"a": {"bloques": {"B": {"nota": nota}}, "plantel": [{"nombre": "Carlos Ruiz"}],  # noqa: E731
                                         "fuera": [{"nombre": "Pedro Sosa", "zona": "MID", "rol": "TF"}]}}}
    check("F3: sin nota que hable de la F3 → F3-NOTA-INCOMPLETA",
          codigos(rr.avisos_f3_nota(eq("B4 sin dato"), f3)) == ["F3-NOTA-INCOMPLETA"])
    _a1595 = rr.avisos_f3_nota(eq("B4 sin dato"), f3)[0]
    check("1595: el aviso pide la nota en un lugar que el POST acepta (notas.B, sensibilidad o `notas` del parte), "
          "nunca en la clave «F»",
          _a1595["bloque"] == "equipos.a.notas.B" and "A a la E" in _a1595["comoSeArregla"]
          and "sensibilidad" in _a1595["comoSeArregla"], _a1595)
    check("F3: la nota nombra la F3 sin la zona → avisa la zona",
          "la zona" in rr.avisos_f3_nota(eq("F3: entra Ruiz de oficio"), f3)[0]["costara"])
    check("F3: zona y quién la cubre (por nombre o «de oficio»), nada; sin F3, nada",
          rr.avisos_f3_nota(eq("F3 por el medio: lo cubre Ruiz"), f3) == []
          and rr.avisos_f3_nota(eq("F3 MID: cubierta de oficio"), f3) == []
          and rr.avisos_f3_nota(eq("nada"), []) == [])

    # 7 · B5 y el banco
    banco = {"a": {"fuente": "probable", "lista": [{"nombre": "Diego Torres"}, {"nombre": "Mario Vega"}]}}
    pb = lambda nota, **x: {"equipos": {"a": {"bloques": {"B": {"declarado": True, "nota": nota, **x}}}}}  # noqa: E731
    check("B5: la nota B sin nadie de bancoProbable → B5-SIN-BANCO",
          codigos(rr.avisos_b5(pb("B5 ✅ banco largo"), banco)) == ["B5-SIN-BANCO"])
    check("B5: 🔶 sin un nombre → B5-AMBAR-SIN-NOMBRE (a sinDato)",
          codigos(rr.avisos_b5(pb("B5 🔶 por las bajas"), banco)) == ["B5-AMBAR-SIN-NOMBRE"])
    check("B5: nombra a uno de la lista, nada; B5 en sinDato, nada; sin lista, nada",
          rr.avisos_b5(pb("B5 🔶: Torres entra para el balón largo"), banco) == []
          and rr.avisos_b5(pb("B5 sin dato", sinDato=["B5"]), banco) == []
          and rr.avisos_b5(pb("B5 🔶"), {"a": {"lista": []}}) == [])

    # 8 · EFE-D3-tope
    pd = lambda score, d3=None, nota="": {"equipos": {"a": {"bloques": {"D": {"declarado": True, "score": score,  # noqa: E731
                                                                              "nota": nota}},
                                                            **({"d3": d3} if d3 else {})}}}
    check("D3-tope: D3 ❌ declarado y D 3 → EFE-D3-TOPE",
          codigos(rr.avisos_d3_tope(pd(3.0, "no"))) == ["EFE-D3-TOPE"])
    check("D3-tope: D3 ❌ leído de la nota D y D 3,5 → EFE-D3-TOPE",
          codigos(rr.avisos_d3_tope(pd(3.5, nota="D3 ❌: no remonta"))) == ["EFE-D3-TOPE"])
    check("D3-tope: D 2,5 con ❌, nada; D 3,5 con 🔶, nada",
          rr.avisos_d3_tope(pd(2.5, "no")) == [] and rr.avisos_d3_tope(pd(3.5, "parcial")) == [])

    # 9 · «el empate le sirve» (TDE-D44f, DEUDA 55)
    te = lambda rama, **r: {"tde": {"bloques": [{"equipo": "b", "reasignacion": {rama: r}}]}}  # noqa: E731
    dice = "Si le empatan, de visita el punto le sirve y vuelve al bloque medio. Banco: Rayan (extremo)"
    a = rr.avisos_empate_le_sirve(te("siLeEmpatan", sob1=0.0, nota=dice))
    check("empate: se cierra porque el punto le sirve → EMPATE-LE-SIRVE, con su lado y su ficha",
          codigos(a) == ["EMPATE-LE-SIRVE"] and a[0]["equipo"] == "b" and a[0]["ficha"] == "TDE-D44f-si-iguala", a)
    check("empate: lo dice el porqué del desenlace, en siIguala y como ECHADA → suena",
          codigos(rr.avisos_empate_le_sirve(te("siIguala", sob1=0.5, tipologia="ECHADA-VOL", nota="",
                                               porqueDesenlace="el empate le alcanza: se repliega"))) == ["EMPATE-LE-SIRVE"])
    for caso, r in (
            ("sigue empujando", {"sob1": 0.0, "nota": "el empate le sirve, pero sigue empujando"}),
            ("no le sirve", {"sob1": 0.0, "nota": "el empate no le sirve: vuelve al bloque y sale"}),
            ("dice que no es motivo", {"sob1": 0.0, "nota": "el punto le sirve, pero eso no es motivo para cerrarse; "
                                                            "vuelve a su bloque"}),
            ("no se cierra", {"sob1": 0.0, "nota": "el empate le sirve, pero De Roeck no se cierra"}),
            ("antecedente nombrado", {"sob1": 0.0, "nota": "con el empate le alcanza: vuelve al bloque de cinco, como "
                                                           "el 08/11 ante este rival"}),
            ("SOB1 en 0,5 no afirma que se cierra", {"sob1": 0.5, "nota": dice}),
            ("sin nota", {"sob1": 0.0, "nota": None})):
        check(f"empate: {caso}, nada", rr.avisos_empate_le_sirve(te("siLeEmpatan", **r)) == [])
    check("empate: sin TDE, o con la rama en texto, nada",
          rr.avisos_empate_le_sirve({}) == [] and rr.avisos_empate_le_sirve(
              {"tde": {"bloques": [{"equipo": "a", "reasignacion": {"siIguala": "el punto le sirve, se cierra"}}]}}) == [])

    # 10 · la línea nueva como jugada del gol (EFE-AL-EJE-anuncia, DEUDA 55)
    mz = lambda g: {"matriz": {"a": {"perder": {"gatillo": g}}}}  # noqa: E731
    check("línea nueva: el gatillo de perder se apoya en ella → LINEA-NUEVA-DE-GATILLO",
          all(codigos(rr.avisos_linea_nueva(mz(g))) == ["LINEA-NUEVA-DE-GATILLO"] for g in (
              "centro de Iglesias al área contra una pareja central nueva",
              "transición por la espalda de un lateral de la línea nueva",
              "pelota larga contra una pareja central de un partido", "EJE-DEBUTANTE en el córner")))
    check("línea nueva: la vía con nombres, la línea a secas o sin matriz, nada",
          all(rr.avisos_linea_nueva(mz(g)) == [] for g in (
              "centro de Neto al segundo palo contra Mings", "balón a la espalda de la línea de Brujas, que juega alta",
              "", None)) and rr.avisos_linea_nueva({}) == [])

    # 11 · el goleador en la banca (EFEDASH-1-GOLEADOR-AL-BANCO, DEUDA 55)
    from backend import db as saddb
    from backend.analisis import banco as bn
    barry = [{"nombre": "T. Barry", "goles": 13}]
    a = rr.avisos_goleador_banco({"alertas": [{"codigo": "GOLEADOR-AL-BANCO", "equipo": "b"}]}, {"a": barry, "b": barry})
    check("goleador: en la banca y sin la alerta de SU equipo → GOLEADOR-SIN-DECLARAR, con el nombre",
          codigos(a) == ["GOLEADOR-SIN-DECLARAR"] and a[0]["equipo"] == "a" and "T. Barry (13 goles)" in a[0]["costara"], a)
    check("goleador: titular (lista vacía) o sin once (None), nada",
          rr.avisos_goleador_banco({}, {"a": [], "b": None}) == [])
    goles = [{"player_id": 9, "g": 13, "nombre": "T. Barry"}, {"player_id": 8, "g": 4, "nombre": "K. Hall"}]
    once = [{"player_id": 100 + n, "jugador": f"J{n}", "titular": 1} for n in range(11)]
    sup = [{"player_id": 200 + n, "jugador": f"S{n}", "titular": 0} for n in range(8)]
    nueve = lambda t: [{"player_id": 9, "jugador": "T. Barry", "titular": t}]  # noqa: E731
    orig = saddb.query
    try:
        saddb.query = lambda *a, **k: goles
        g = bn.goleador_al_banco
        check("goleador: la cuenta con la hoja: banca, titular, no convocado, sin once y banca sin publicar",
              g(1, 2026, once + sup + nueve(0)) == barry and g(1, 2026, once[:10] + nueve(1) + sup) == []
              and g(1, 2026, once + sup) == [] and g(1, 2026, sup + nueve(0)) is None and g(1, 2026, once) is None)
        goles[1]["g"] = 13
        check("goleador: dos máximos y uno titular, nada", g(1, 2026, once[:10] + nueve(0) + sup + [
            {"player_id": 8, "jugador": "K. Hall", "titular": 1}]) == [])
    finally:
        saddb.query = orig

    # 12 · el enganche: guardar() lo llama y un fallo no tumba el depósito
    src = open(os.path.join(os.path.dirname(__file__), "analisis", "parte.py"), encoding="utf-8").read()
    check("parte.guardar llama a recibo_reglas al depositar y tras leer, dentro de un try",
          "faltan.extend(_rr.al_depositar(parte, fx))" in src
          and 'faltan.extend(_rr.tras_leer(parte, fx, resumen["alertasAlLeer"]))' in src)

    print()
    print(f"{'TODO OK' if not fallos else f'{fallos} FALLAS'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
