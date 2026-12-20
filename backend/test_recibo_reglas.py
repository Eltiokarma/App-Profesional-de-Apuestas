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

    # 9 · el enganche: guardar() lo llama y un fallo no tumba el depósito
    src = open(os.path.join(os.path.dirname(__file__), "analisis", "parte.py"), encoding="utf-8").read()
    check("parte.guardar llama a recibo_reglas al depositar y tras leer, dentro de un try",
          "faltan.extend(_rr.al_depositar(parte, fx))" in src
          and 'faltan.extend(_rr.tras_leer(parte, fx, resumen["alertasAlLeer"]))' in src)

    print()
    print(f"{'TODO OK' if not fallos else f'{fallos} FALLAS'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
