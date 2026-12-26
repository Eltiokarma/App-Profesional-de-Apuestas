"""La identidad de un jugador o un DT, en un solo lugar (backend/identidad.py).

Cada caso es una incidencia real. Un caso nuevo de nombres se agrega ACÁ y
vale para el bloque F, la tabla F1, contraElOnce, el DT del parte y la ingesta
a la vez; antes cada módulo tenía su versión y el mismo error volvía por otro.

    python -m backend.test_identidad
"""
import sys

from backend import identidad as idn

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


# ── normalización ─────────────────────────────────────────────────────────────
check("la ß se convierte, no se tira («Hoeneß» → hoeness)", idn.plano("Sebastian Hoeneß").split() == ["sebastian", "hoeness"])
check("la ø y la ł se convierten («Ødegaard», «Łukasz»)",
      idn.tokens("Martin Ødegaard") == ["martin", "odegaard"] and idn.tokens("Łukasz Fabiański") == ["lukasz", "fabianski"])
check("el apóstrofo une («N'Diaye» = «Ndiaye», 653)", idn.tokens("A. N'Diaye") == ["a", "ndiaye"])
check("las partículas no identifican («Alexis Mac Allister», «Van Dijk»)",
      idn.tokens("Virgil van Dijk") == ["virgil", "dijk"])
check("el mojibake de la API se limpia antes («R. ObriÄ\x87» = «R. Obrić»)",
      idn.tokens("R. ObriÄ\u0087") == idn.tokens("R. Obrić"), idn.tokens("R. ObriÄ\u0087"))
check("los dígitos se conservan (hojas de prueba «Jugador10»)", idn.tokens("A Jugador10") == ["a", "jugador10"])

# ── el apellido escrito distinto ─────────────────────────────────────────────
for a, b, caso in [("berrios", "berios", "856, Carabobo"), ("zampiero", "zampieri", "223, Torque"),
                   ("quiros", "quiroz", "seseo, Atlas"), ("bizans", "bisanz", "Huracán, letras cambiadas"),
                   ("balazar", "bazalar", "Los Chankas, DT"), ("hoeness", "hoeneb", "ß mal codificada, Stuttgart"),
                   ("emmanuel", "emanuel", "449, letra doble"),
                   ("barbopoulos", "barmpopoulos", "1306, μπ griega: mp ↔ b")]:
    check(f"apellido casi: «{a}» / «{b}» ({caso})", idn.apellido_casi(a, b))
for a, b, caso in [("martinez", "martino", "dos letras"), ("rojas", "rojo", "corto"), ("sosa", "sossa", "corto"),
                   ("berrios", "beros", "dos letras de menos"),
                   ("mientras", "martinez", "1256: un anagrama entero de una palabra de la prosa")]:
    check(f"apellido distinto: «{a}» / «{b}» ({caso})", not idn.apellido_casi(a, b))

# ── el mismo jugador ──────────────────────────────────────────────────────────
for a, b, caso in [("S. Peña", "S. Pena", "Nacional Potosí"), ("E. Griffa", "Emiliano Griffa", "Leones del Norte"),
                   ("Y. Guzmán", "Y. Guzman", "839, América"), ("Luan Patrick", "Patrick Luan", "502, Estrela"),
                   ("J. Berríos", "J. Berios", "856"),
                   ("Apostolos Barbopoulos", "Apostolos Barmpopoulos", "1306, Aris")]:
    check(f"mismo jugador: «{a}» / «{b}» ({caso})", idn.mismo_jugador(a, b))
for a, b, caso in [("J. Bisanz", "F. Bisanz", "otra inicial: la decide f1_base con más datos"),
                   ("Juan Bisanz", "Pedro Bisanz", "dos pilas enteras: hermanos"),
                   ("Neymar", "Neymar da Silva Santos Júnior", "una sola palabra no alcanza")]:
    check(f"no se afirma: «{a}» / «{b}» ({caso})", not idn.mismo_jugador(a, b))

# ── la hoja contra la tabla ──────────────────────────────────────────────────
T = idn.tokens
check("«A. Campos» casa con «Ángelo Campos»", idn.casa(T("Ángelo Campos"), T("A. Campos")))
check("«Campos» solo casa con «Ángelo Campos»", idn.casa(T("Ángelo Campos"), T("Campos")))
check("«Saúl» (solo la pila) casa con «Saúl Ñíguez»", idn.casa(T("Saúl Ñíguez"), T("Saúl")))
check("«PH Ganso» casa con «Paulo Henrique Ganso» (la pila en iniciales)",
      idn.casa(T("Paulo Henrique Ganso"), T("PH Ganso")))
check("937: «Fran Lopez» casa con «Francisco López» (diminutivo de la lista)",
      idn.casa(T("Francisco López"), T("Fran Lopez")) and idn.mismo_jugador("Fran Lopez", "Francisco López"))
check("887/893: «Rafa Llorente» es «Rafael Llorente» y «R. Llorente»",
      idn.mismo_jugador("Rafa Llorente", "Rafael Llorente") and idn.mismo_jugador("Rafa Llorente", "R. Llorente"))
check("el diminutivo es una lista cerrada: «Joselu Mato» no es «José Mato», «Juanjo Pérez» no es «Juan Pérez»",
      not idn.mismo_jugador("Joselu Mato", "José Mato") and not idn.mismo_jugador("Juanjo Pérez", "Juan Pérez"))
check("893: «A. Torrez» es «A. W. Torrez Suarez» (el corto lleva el primer apellido)",
      idn.mismo_jugador("A. Torrez", "A. W. Torrez Suarez") and idn.mismo_jugador("A. W. Torrez Suarez", "A. Torrez"))
check("893: el apellido del corto tiene que estar en el largo y la pila cuadrar",
      not idn.mismo_jugador("A. Romero", "A. W. Torrez Suarez") and not idn.mismo_jugador("B. Torrez", "A. W. Torrez Suarez"))
check("«Fran» no es «Rafael» (diminutivo de otra pila)", not idn.mismo_jugador("Fran García", "Rafael García"))
check("«K. Álvarez» no casa con «Carlos Álvarez» (otra inicial, 390)", not idn.casa(T("Carlos Álvarez"), T("K. Álvarez")))
check("«Danilo» es solo la pila de «Danilo Santos» (855)", idn.solo_pila(T("Danilo Santos"), T("Danilo")))

# ── el mismo jugador con dos ids entre hojas (899) ──────────────────────────
_eq = idn.ids_equivalentes({1: "Lautaro Herrera", 2: "J. Pérez", 3: "Otro Uno"},
                           {9: "Lautaro Herrera", 2: "J. Pérez", 8: "Nuevo Dos"})
check("899: «Lautaro Herrera» con otro id en la hoja anterior es el mismo; el que se fue de verdad, no",
      _eq == {1: 9}, _eq)
check("899: con dos candidatos por nombre no se afirma nada",
      idn.ids_equivalentes({1: "J. Díaz"}, {5: "Juan Díaz", 6: "José Díaz"}) == {})

# ── el DT ────────────────────────────────────────────────────────────────────
check("DT: «M. Pellegrino» = «Mauricio Pellegrino»", idn.mismo_dt("M. Pellegrino", "Mauricio Pellegrino"))
check("DT: «S. Hoeneb» = «Sebastian Hoeneß» (ß corrupta)", idn.mismo_dt("S. Hoeneb", "Sebastian Hoeneß")
      and idn.mismo_nombre_dt("S. Hoeneb", "Sebastian Hoeneß"))
check("DT: «Manuel Luis Pellegrini Ripamonti» = «M. Pellegrini» (apellido materno al final)",
      idn.mismo_nombre_dt("Manuel Luis Pellegrini Ripamonti", "M. Pellegrini"))
check("DT: «J. Balazar» = «Juan Carlos Bazalar»", idn.mismo_nombre_dt("J. Balazar", "Juan Carlos Bazalar"))
check("951: «Pacheta» es «José Rojo Martín» (apodo conocido del DT)",
      idn.mismo_dt("Pacheta", "José Rojo Martín") and idn.mismo_nombre_dt("Pacheta", "José Rojo Martín"))
check("811: la «ð» es «d» en la normalización que usan todos (Guðmundsson = Gudmundsson)",
      idn.plano("A. Guðmundsson") == idn.plano("A. Gudmundsson"))
from backend.analisis import dtp_cowork as _dtp811  # noqa: E402
check("811: el ejecutor «A. Gudmundsson» se reconoce en una línea que dice «Guðmundsson»",
      _dtp811._nombra_ejecutor("penal: Guðmundsson (3 de 3)", ["A. Gudmundsson"]))
# 1397 (13/11/2026, Nations League): el apodo y la transliteración del azerí
check("1397: DT «Koldo» = «Jesús Luis Álvarez de Eulate Güergue» (Andorra: apodo)",
      idn.mismo_dt("Koldo", "Jesús Luis Álvarez de Eulate Güergue")
      and idn.mismo_nombre_dt("Koldo", "Jesús Luis Álvarez de Eulate Güergue"))
check("1397: DT «Aykhan Abbasov» = «Ayxan Abbasov» (Azerbaiyán: x ↔ kh)",
      idn.mismo_dt("Aykhan Abbasov", "Ayxan Abbasov") and idn.mismo_nombre_dt("Aykhan Abbasov", "Ayxan Abbasov"))
# 1567 (05/12/2026, Real Jaén–Valencia): la hoja «Manuel Herrero Galaso» y el
# parte «Manolo Herrero» son el mismo DT; DT-VS-BANCO sonaba falsa. Y «manolo»
# no es cualquier pila: con otro nombre sigue siendo otra persona.
check("1567: «Manolo Herrero» = «Manuel Herrero Galaso» (hipocorístico)",
      idn.mismo_dt("Manuel Herrero Galaso", "Manolo Herrero") and idn.mismo_nombre_dt("Manolo Herrero", "Manuel Herrero Galaso"))
check("1567: «Manolo» no es «Miguel»", not idn.misma_pila("manolo", "miguel"))
check("1397: la x ↔ kh es solo de la pila y no junta a dos personas («Aykhan» no es «Ayman»)",
      not idn.misma_pila("aykhan", "ayman") and not idn.mismo_nombre_dt("Aykhan Abbasov", "Ayman Abbasov"))
check("1510: DT «Guila Bossle» (banco de la hoja) = «Guilherme Bossle» (Coritiba: apodo); «Guila» solo no",
      idn.mismo_dt("Guila Bossle", "Guilherme Bossle") and idn.mismo_nombre_dt("Guilherme Bossle", "Guila Bossle")
      and not idn.mismo_dt("Guila Bossle", "Rafael Guanaes"))
check("DT: «Gustavo Alfaro» no es «Ricardo Gareca»", not idn.mismo_dt("Gustavo Alfaro", "Ricardo Gareca")
      and not idn.mismo_nombre_dt("Gustavo Alfaro", "Ricardo Gareca"))
check("1096: «Héctor Ignacio Rodríguez Peña» no es «Andrés Rodríguez» (dos pilas enteras distintas)",
      not idn.mismo_dt("Héctor Ignacio Rodríguez Peña", "Andrés Rodríguez")
      and not idn.mismo_nombre_dt("Héctor Ignacio Rodríguez Peña", "Andrés Rodríguez"))
check("1096: con la inicial o la pila dentro de la otra sigue casando (A. Rodríguez, Pep/Josep, Ricardo Silva)",
      idn.mismo_dt("A. Rodríguez", "Andrés Rodríguez") and idn.mismo_nombre_dt("Pep Guardiola", "Josep Guardiola Sala")
      and idn.mismo_nombre_dt("Ricardo Silva", "Ricardo Jorge Ferreira Pinto da Silva")
      and idn.mismo_nombre_dt("Luis Enrique", "Enrique Luis")
      and idn.mismo_nombre_dt("Victor Manuel Vucetich", "Manuel Vucetich Rojas Victor"))
check("1428: una inicial que no es de ninguna pila del otro separa («A. Rodríguez» no es «Héctor Ignacio "
      "Rodríguez Peña»); la que sí es de una pila sigue casando (H., I., A. con Andrés, J. C. Oblitas)",
      not idn.mismo_dt("A. Rodríguez", "Héctor Ignacio Rodríguez Peña")
      and not idn.mismo_nombre_dt("A. Rodríguez", "Héctor Ignacio Rodríguez Peña")
      and not idn.mismo_nombre_dt("Héctor Ignacio Rodríguez Peña", "A. Rodríguez")
      and idn.mismo_dt("H. Rodríguez", "Héctor Ignacio Rodríguez Peña")
      and idn.mismo_dt("I. Rodríguez", "Héctor Ignacio Rodríguez Peña")
      and idn.mismo_nombre_dt("A. Rodríguez", "Andrés Rodríguez")
      and idn.mismo_nombre_dt("J. C. Oblitas", "Juan Carlos Oblitas")
      and idn.mismo_dt("M. Pellegrino", "Mauricio Pellegrino"))
check("1100/1123: la forma del nombre del DT (inicial o completo)",
      idn.forma_dt("W. Ribonetto") == "inicial" and idn.forma_dt("Davis Gonzalez") == "completo"
      and idn.forma_dt("Ribonetto") == "completo")

# ── los módulos usan ESTA regla, no una copia ────────────────────────────────
from backend.analisis import bloque_f, dtp_cowork, f1_base, parte  # noqa: E402
from backend.ingesta import jugadores  # noqa: E402
check("bloque_f, f1_base, dtp_cowork, parte e ingesta/jugadores apuntan a identidad",
      bloque_f._casa is idn.casa and bloque_f._tokens is idn.tokens and f1_base.mismo_jugador is idn.mismo_jugador
      and f1_base._casi_igual is idn.apellido_casi and dtp_cowork._casi is idn.apellido_casi
      and dtp_cowork._plano is idn.plano and parte.mismo_dt is idn.mismo_dt
      and jugadores.mismo_nombre_dt is idn.mismo_nombre_dt and jugadores._casi_igual is idn.apellido_casi)

# ── mantenimiento del 02/11/2026 (grupo identidad-jugador) ───────────────────
# 1077 (San Lorenzo): la pila compuesta, en la regla y en el bloque F
check("1077: «Nahuel Arias» es «Óscar Nahuel Arias» (la segunda pila del largo)",
      idn.mismo_jugador("Nahuel Arias", "Óscar Nahuel Arias") and idn.mismo_jugador("Óscar Nahuel Arias", "Nahuel Arias")
      and not idn.mismo_jugador("Pedro Arias", "Óscar Nahuel Arias"))
check("1077: «O. Arias» PUEDE ser «Nahuel Arias» (inicial de una primera pila que la tabla no escribe); "
      "«N. Arias» no entra por acá (ya casa) y otro apellido tampoco",
      idn.pila_compuesta_posible(T("Nahuel Arias"), T("O. Arias"))
      and not idn.pila_compuesta_posible(T("Nahuel Arias"), T("N. Arias"))
      and not idn.pila_compuesta_posible(T("Nahuel Arias"), T("O. Arce")))
_pl1077 = [{"nombre": "J. Devecchi", "jugadorId": 6595, "zona": "GK", "rol": "TF"},
           {"nombre": "Nahuel Arias", "zona": "MID", "rol": "TH"},
           {"nombre": "G. Alassia", "jugadorId": 296488, "zona": "MID", "rol": "TH"}]
_r1077 = bloque_f.resolver(_pl1077, [], ["J. Devecchi", "O. Arias"], [], {"J. Devecchi": 6595, "O. Arias": 414527})
_e1077 = {x["nombre"]: (x["estado"], x.get("hoja"), x.get("porPilaCompuesta")) for x in _r1077["jugadores"]}
check("1077: el bloque F casa «O. Arias» con «Nahuel Arias» (sin id, apellido único) y no suena ONCE-SIN-FILA-F1",
      _e1077["Nahuel Arias"] == ("disponible", "titular", "O. Arias") and not _r1077["noReconocidosOnce"], _r1077)
_r1077b = bloque_f.resolver([*_pl1077, {"nombre": "Martín Arias", "zona": "DEF", "rol": "ROT"}], [],
                            ["J. Devecchi", "O. Arias"], [], {"J. Devecchi": 6595})
check("1077: con dos Arias en la tabla no se adivina (390: «K. Álvarez» no es «Carlos Álvarez»)",
      _r1077b["noReconocidosOnce"] == ["O. Arias"], _r1077b["noReconocidosOnce"])
_r1077c = bloque_f.resolver([{**_pl1077[1], "jugadorId": 999}], [], ["O. Arias"], [], {"O. Arias": 414527})
check("1077: una fila CON otro id no casa por la pila compuesta", _r1077c["noReconocidosOnce"] == ["O. Arias"], _r1077c)
_r1077d = bloque_f.resolver(_pl1077, [], ["J. Devecchi", "O. Arias"], ["N. Arias"], {"J. Devecchi": 6595})
check("1077: si la hoja trae también a «N. Arias», «Nahuel Arias» es ese y «O. Arias» queda sin fila",
      {x["nombre"]: x.get("hoja") for x in _r1077d["jugadores"]}["Nahuel Arias"] == "banca"
      and _r1077d["noReconocidosOnce"] == ["O. Arias"], _r1077d)

# 1107 (Los Chankas): dos pilas enteras distintas no se funden por la inicial
check("1107: «Ángel Gonzales» y «D. Gonzáles» (hoja «David Gonzales») tienen pilas enteras distintas",
      idn.pilas_enteras_distintas(["Ángel Gonzales"], ["D. Gonzáles", "David Gonzales"])
      and not idn.pilas_enteras_distintas(["Ángel Gonzales"], ["D. Gonzáles"])
      and not idn.pilas_enteras_distintas(["Juan Bizans"], ["F. Bisanz", "Juan Francisco Bisanz"]))
_gz = [{"id": 101280, "nombre": "Ángel Gonzales", "minutos": 1800, "partidos": 22, "goles": 1, "asistencias": 0},
       {"id": 107017, "nombre": "D. Gonzáles", "minutos": 213, "partidos": 4, "goles": 1, "asistencias": 0}]
_g1, _ = f1_base.deduplicar(_gz, {}, lambda a, b: False, lambda a, b: True)
_g2, _ = f1_base.deduplicar(_gz, {}, lambda a, b: False, lambda a, b: True,
                            nombres={107017: ["David Gonzales"], 101280: ["Ángel Gonzales"]})
check("1107: sin el nombre de la hoja la inicial funde (673); con «David Gonzales» en la hoja quedan dos filas",
      len(_g1) == 1 and len(_g2) == 2 and not any(r.get("fundidoPorInicial") for r in _g2), (_g1, _g2))

# 1111 (Boston River) y 1094 (Cercle, Twente): el aviso de `equipos.fuera`
check("1241: «Gabriel Justino» nombra a «João Gabriel Castro Santos» solo como pila de otro; «Gabriel» suelto o «Castro Santos», no",
      idn.solo_como_pila_de_otro("João Gabriel Castro Santos", "Gabriel Justino")
      and not idn.solo_como_pila_de_otro("João Gabriel Castro Santos", "entra Gabriel por la izquierda")
      and not idn.solo_como_pila_de_otro("João Gabriel Castro Santos", "João Gabriel Castro Santos de central")
      and not idn.solo_como_pila_de_otro("João Gabriel Castro Santos", "Gabriel, Justino y Scarpa")
      and not idn.solo_como_pila_de_otro("João Gabriel Castro Santos", "Scarpa en el balón parado"))
check("1390: «Pedro Porro» (titular) no nombra a Pedri por una letra; «Pedro» suelto, «Pedri» y «Pedro Gómez» sin titular, sí",
      idn.casi_solo_como_pila_de("Pedri", "Pedro Porro contra Provod", ["Pedro Porro", "Lamine Yamal"])
      and not idn.casi_solo_como_pila_de("Pedri", "entra Pedro por la derecha", ["Pedro Porro"])
      and not idn.casi_solo_como_pila_de("Pedri", "Pedri y Pedro Porro", ["Pedro Porro"])
      and not idn.casi_solo_como_pila_de("Pedri", "Pedro Gómez contra Provod", ["Pedro Porro"])
      and not idn.casi_solo_como_pila_de("Pedri", "Pedro Porro contra Provod", []))
check("1236: «Felipe Anderson» no menciona a «Matheus Felipe»; «Felipe» suelto, «Matheus Felipe» y «Felipe, Anderson» sí",
      not idn.menciona("Matheus Felipe", "Flaco López y Felipe Anderson en el banco")
      and not idn.menciona("Matheus Felipe", "Felipe Anderson entra por la izquierda")
      and idn.menciona("Matheus Felipe", "entra Felipe por la derecha")
      and idn.menciona("Matheus Felipe", "Matheus Felipe desde el banco")
      and idn.menciona("Matheus Felipe", "en el banco Felipe, Anderson y Gómez")
      and idn.menciona("Matheus Felipe", "recambio: Felipe."))
check("1111: «N. da Silva» no menciona a «K. Silva»; «K. Silva», «Kevin Silva» y «Silva» suelto sí",
      not idn.menciona("K. Silva", "N. da Silva desde el banco")
      and idn.menciona("K. Silva", "K. Silva desde el banco") and idn.menciona("K. Silva", "entra Kevin Silva")
      and idn.menciona("K. Silva", "entra Silva por la derecha") and idn.menciona("K. Silva", "Silva entra"))
_p1111 = {"equipos": {"a": {"fuera": [{"nombre": "K. Silva", "estado": "baja"}]}},
          "dtp": {"bloques": [{"equipo": "a", "apertura": {"m6": {"recambio": "N. da Silva en el banco"}}}]}}
check("1111: el sancionado «K. Silva» no se avisa por el «N. da Silva» del banco", parte.fuera_en_el_banco(_p1111) == [])
_p1094 = {"equipos": {"a": {"fuera": [{"nombre": "A. Vanzeir", "estado": "baja"}]}},
          "dtp": {"bloques": [{"equipo": "a", "apertura": {"m1": {
              "senalXi": "entra Mondele por Vanzeir (roja directa ante el Genk)"}}}]}}
_p1094b = {"equipos": {"a": {"fuera": [{"nombre": "A. Vanzeir", "estado": "baja"}]}},
           "dtp": {"bloques": [{"equipo": "a", "apertura": {"m1": {"senalXi": "entra Vanzeir desde el banco"}}}]}}
check("1094: «entra Mondele por Vanzeir» no cuenta con Vanzeir (el que sale); «entra Vanzeir» sí se avisa",
      parte.fuera_en_el_banco(_p1094) == [] and len(parte.fuera_en_el_banco(_p1094b)) == 1,
      (parte.fuera_en_el_banco(_p1094), parte.fuera_en_el_banco(_p1094b)))

# 1076 (Monagas): dos «A. Romero» en la misma hoja son dos personas
_r1076 = bloque_f.resolver([{"nombre": "A. Romero", "jugadorId": 159161, "zona": "MID", "rol": "TH"}], [],
                           ["A. Romero"], ["A. Romero"], {"A. Romero": [159161, 53129]})
check("1076: el titular casa por su id (159161) y el suplente homónimo (53129) no se suma a su fila",
      [(x["estado"], x.get("hoja")) for x in _r1076["jugadores"]] == [("disponible", "titular")]
      and _r1076["noReconocidos"] == ["A. Romero"], _r1076)
_rm, _ = f1_base.deduplicar([{"id": 159161, "nombre": "A. Romero", "minutos": 900, "partidos": 10},
                             {"id": 53129, "nombre": "A. Romero", "minutos": 0, "partidos": 0}], {},
                            lambda a, b: True)
check("1076: la copia sin minutos que COMPARTIÓ hoja con el otro id no se funde (1039)", len(_rm) == 2, _rm)

# 1331 (08/11/2026, U. Católica–Deportes Limache): el apellido con guion es el mismo pegado
check("1331: «T. Asta-Buruaga» de la tabla casa con «Tomas Astaburuaga» de la ficha, en los dos sentidos",
      idn.casa(idn.tokens("T. Asta-Buruaga"), idn.tokens("Tomas Astaburuaga"))
      and idn.casa(idn.tokens("Tomas Astaburuaga"), idn.tokens("T. Asta-Buruaga"))
      and idn.mismo_jugador("T. Asta-Buruaga", "Tomas Astaburuaga"))
check("1331: con otra pila no casa, y dos apellidos sueltos distintos tampoco",
      not idn.casa(idn.tokens("T. Asta-Buruaga"), idn.tokens("Mario Astaburuaga"))
      and not idn.mismo_jugador("Juan Perez", "Juan Lopez"))
_r1331 = bloque_f.resolver([{"nombre": "T. Asta-Buruaga", "zona": "DEF", "rol": "TH"}], [],
                           ["Tomas Astaburuaga"], ["Tomas Astaburuaga"], {})
check("1331: el bloque F lo cuenta titular, no «no figura en la hoja»",
      [(x["estado"], x.get("hoja")) for x in _r1331["jugadores"]] == [("disponible", "titular")], _r1331)

# 1337 (08/11/2026, La Guaira–Carabobo): «Loureins Martínez» del rival no es el sancionado «L. Martinez»
_p1337 = {"equipos": {"a": {"fuera": [{"nombre": "L. Martinez", "estado": "baja"}]},
                      "b": {"plantel": [{"nombre": "Loureins Martínez", "zona": "ATK"}]}},
          "dtp": {"bloques": [{"equipo": "a", "apertura": {"m2": {"duelos": "entra Loureins Martínez desde el banco"}}}]}}
_p1337b = {"equipos": {"a": {"fuera": [{"nombre": "L. Martinez", "estado": "baja"}]}, "b": {"plantel": []}},
           "dtp": {"bloques": [{"equipo": "a", "apertura": {"m2": {"duelos": "entra L. Martinez desde el banco"}}}]}}
check("1337: la mención que también nombra a un jugador del rival no se avisa; sin ese rival, sí",
      parte.fuera_en_el_banco(_p1337) == [] and len(parte.fuera_en_el_banco(_p1337b)) == 1,
      (parte.fuera_en_el_banco(_p1337), parte.fuera_en_el_banco(_p1337b)))

# 1347 (10/11/2026, Olympiakos–PAOK): la raya «–» entre dos nombres los separa
check("1347: «Puerta–Freuler» son dos palabras y menciona a Puerta",
      idn.plano("Puerta–Freuler").split() == ["puerta", "freuler"]
      and idn.menciona("D. Puerta", "doble pivote Puerta–Freuler fijo")
      and idn.plano("Asta-Buruaga").split() == ["asta", "buruaga"] and idn.plano("Hoeneß") == "hoeness")

# 1225 (10/11/2026, FUERA-EN-LA-HOJA): «Castillo» suelto con E. Castillo titular y
# J. Castillo en el banco no tiene dueño; «J. Castillo» o «Adamo» sí
check("1225: la mención de un apellido que también es de otro de la hoja queda sin dueño",
      idn.mencion_compartida("E. Castillo", ["J. Castillo"], "Castillo")
      and not idn.mencion_compartida("E. Castillo", ["J. Castillo"], "E. Castillo")
      and not idn.mencion_compartida("V. Adamo", ["J. Castillo"], "Adamo"))
# 1448 (19/11/2026, Peñarol–Cerro Largo): el homónimo EXACTO del otro equipo
# («A. Hernández» en las dos hojas, ids 844 y 406656) también deja la mención sin dueño
check("1448: un nombre idéntico de otra persona en la hoja deja la mención sin dueño",
      idn.mencion_compartida("A. Hernández", ["A. Hernández"], "banco: A. Hernández, Angulo")
      and not idn.mencion_compartida("A. Hernández", ["L. Angulo"], "banco: A. Hernández, Angulo"))
# 1330 (10/11/2026, aprobada): la hoja trae el id de uno con el nombre de OTRO de la plantilla
_pl1330 = {305596: "Krisztian Paraszhidisz", 527180: "P. Preciado", 64215: "S. Córdoba"}
check("1330: «P. Preciado» con el id 305596 (Paraszhidisz) es el 527180",
      idn.id_cruzado("P. Preciado", 305596, _pl1330) == 527180)
check("1330: el nombre del dueño, otro nombre que nadie lleva, un dueño desconocido o una sola palabra: el id manda",
      idn.id_cruzado("K. Paraszhidisz", 305596, _pl1330) is None
      and idn.id_cruzado("Dayan Pérez", 305596, _pl1330) is None
      and idn.id_cruzado("P. Preciado", 999, _pl1330) is None
      and idn.id_cruzado("Preciado", 305596, _pl1330) is None)
check("1330: dos candidatos por nombre no se afirman",
      idn.id_cruzado("P. Preciado", 305596, {**_pl1330, 1: "Pablo Preciado"}) is None)
check("1330: mismo apellido sin mirar la pila («Jose» / «Jesús Sagredo»); otro apellido, no",
      idn.mismo_apellido("Jose Sagredo", "Jesús Sagredo") and not idn.mismo_apellido("Jose Sagredo", "Jose Sagasti"))

# 1385 (11/11/2026, Amorebieta y Logroñés): grafía vasca, pila I/J y apellido truncado por la API
check("1385: «Eder Agirregomezkorta» (F1) y «Eder Aguirregomezcorta» (hoja) son el mismo",
      idn.mismo_jugador("Eder Agirregomezkorta", "Eder Aguirregomezcorta")
      and idn.apellido_casi("etxaniz", "echaniz"))
check("1385: «Ion Etxaniz» y «Jon Etxaniz» son el mismo; «Ion» y «Jan», no",
      idn.mismo_jugador("Ion Etxaniz", "Jon Etxaniz") and not idn.misma_pila("ion", "jan"))
check("1385: el apellido truncado por la API casa con la pila entera («Javi Entreca», «Manu Pedre»)",
      idn.mismo_jugador("Javier Entrecanales", "Javi Entreca") and idn.mismo_jugador("Manuel Pedreño", "Manu Pedre"))
check("1385: …pero no con una inicial, ni con otra pila, ni «Martín» por «Martínez» con pilas distintas, "
      "ni un corte de menos de 5 letras",
      not idn.mismo_jugador("J. Entrecanales", "J. Entreca")
      and not idn.mismo_jugador("Pedro Entrecanales", "Javi Entreca")
      and not idn.mismo_jugador("Juan Martinez", "Pedro Martin")
      and not idn.mismo_jugador("Manuel Pedreño", "Manu Pedr"))
check("1385: el patronímico no es un apellido truncado: «Juan Martín» no es «Juan Martínez», ni «Luis Gonzalo» «Luis González»",
      not idn.mismo_jugador("Juan Martin", "Juan Martinez") and not idn.mismo_jugador("Luis Gonzalo", "Luis Gonzalez"))
check("1385: la grafía vasca no funde dos apellidos distintos («Urkiza» no es «Urquiola»)",
      not idn.apellido_casi("urkiza", "urquiola"))
from backend.analisis import bloque_f as _bf
_pl1385 = [{"nombre": "Javier Entrecanales"}, {"nombre": "Eder Agirregomezkorta"}, {"nombre": "Ion Etxaniz"},
           {"nombre": "Javier Martin"}]
check("1385: la tabla F1 casa a los tres titulares de Amorebieta con la hoja (sin bajas falsas)",
      [_bf._buscar(_pl1385, n) for n in ("Javi Entreca", "Eder Aguirregomezcorta", "Jon Etxaniz")] == [[0], [1], [2]],
      [_bf._buscar(_pl1385, n) for n in ("Javi Entreca", "Eder Aguirregomezcorta", "Jon Etxaniz")])
# 1386 (Amorebieta): en una lista de banco del DTP «Josep Díaz» nombra a Josep, no al titular Ekain Díaz
check("1386: el trozo «Josep Díaz» (nombre suelto) no menciona a «Ekain Diaz»; «Díaz» suelto sí",
      not idn.menciona("Ekain Diaz", "Josep Díaz", nombre_suelto=True)
      and idn.menciona("Ekain Diaz", "Díaz", nombre_suelto=True)
      and idn.menciona("Ekain Diaz", "Ekain Díaz", nombre_suelto=True))
check("1386: sin la marca, la frase que arranca con mayúscula se sigue leyendo como antes («Entra Silva»)",
      idn.menciona("K. Silva", "Entra Silva"))

check("1455: con los dos ids el id manda («L. Rodríguez» 634053 no es 51343); con uno solo, el nombre",
      not idn.misma_persona("L. Rodríguez", 634053, "L. Rodríguez", 51343)
      and idn.misma_persona("L. Rodríguez", 634053, "Luis Rodríguez", "634053")
      and idn.misma_persona("L. Rodríguez", None, "L. Rodriguez", 51343)
      and not idn.misma_persona("L. Rodríguez", None, "M. Rodríguez", 51343))
check("1573: «S. Mosquera» 13359 no es «Sebastián Mosquera» 514629 (el id manda); sin el id de la tabla, el nombre casa",
      not idn.misma_persona("S. Mosquera", 13359, "Sebastián Mosquera", 514629)
      and idn.misma_persona("Sebastián Mosquera", None, "Sebastián Mosquera", 514629))

# 1466 (21/11/2026, Coventry–Palace 1557471): «B. Thomas», central titular, no es
# «B. Thomas-Asante», punta del banco; la mitad de un apellido con guion no lo nombra
check("1466: «B. Thomas» no es «B. Thomas-Asante» ni «Brandon Thomas-Asante»",
      not idn.mismo_jugador("B. Thomas", "B. Thomas-Asante")
      and not idn.mismo_jugador("Brandon Thomas-Asante", "B. Thomas")
      and not idn.misma_persona("B. Thomas", 1, "B. Thomas-Asante", None))
check("1466: el mismo compuesto con guion sigue casando (inicial, pegado o con espacio)",
      idn.mismo_jugador("B. Thomas-Asante", "Brandon Thomas-Asante")
      and idn.mismo_jugador("T. Asta-Buruaga", "Tomas Astaburuaga")
      and idn.mismo_jugador("J. Pérez-García", "Juan Pérez García")
      and idn.mismo_jugador("A. Torrez", "A. W. Torrez Suarez"))
check("1466: «Thomas-Asante entra» no menciona a «B. Thomas»; sí al compuesto y «Thomas» suelto a Thomas",
      not idn.menciona("B. Thomas", "Thomas-Asante entra desde el banco", nombre_suelto=True)
      and idn.menciona("B. Thomas-Asante", "Thomas-Asante entra", nombre_suelto=True)
      and idn.menciona("B. Thomas", "Thomas cierra atrás"))
check("1466: la raya «–» separa a dos personas, no arma un compuesto (1347)",
      idn.compuestos("Puerta–Freuler") == [] and idn.compuestos("Thomas-Asante") == [("thomas", "asante")])

# 1472 (21/11/2026): el escaneo preventivo se cortaba a los 200-280 s porque la
# tabla F1 cruza cada par del plantel. `tokens` va guardado por nombre y el
# compuesto con guion solo se mira si algún nombre trae guion; el resultado es
# el mismo, y lo que devuelve `tokens` es una lista nueva (mutarla no ensucia).
_t = idn.tokens("Ángelo Campos"); _t.append("x")
check("1472: tokens devuelve una lista nueva cada vez (la caché no se ensucia)",
      idn.tokens("Ángelo Campos") == ["angelo", "campos"], idn.tokens("Ángelo Campos"))
idn._compuestos.cache_clear()
idn.mismo_jugador("Emiliano Griffa", "E. Griffa")
check("1472: sin guion en ningún nombre, mismo_jugador no busca compuestos",
      idn._compuestos.cache_info().misses == 0, idn._compuestos.cache_info())
check("1472: con guion en uno de los dos, sí (y el resultado de 1466 se mantiene)",
      not idn.mismo_jugador("B. Thomas", "B. Thomas-Asante") and idn._compuestos.cache_info().misses > 0)
check("1472: una entidad HTML que trae el guion también se mira",
      idn._puede_tener_guion("B. Thomas&#45;Asante") and not idn._puede_tener_guion("B. Thomas"))

# 1530 (Union SG–Gent 1558694, 29/11/2026): la partícula pegada es el mismo DT
check("1530: «R. Demil» = «Rik De Mil» (mismo_dt y mismo_nombre_dt, en los dos sentidos)",
      idn.mismo_dt("R. Demil", "Rik De Mil") and idn.mismo_dt("Rik De Mil", "R. Demil")
      and idn.mismo_nombre_dt("R. Demil", "Rik De Mil") and idn.mismo_nombre_dt("Rik De Mil", "R. Demil"))
check("1530: «Van der Sar» pegado («E. Vandersar») y con espacio siguen casando",
      idn.mismo_dt("E. Vandersar", "Edwin van der Sar") and idn.mismo_dt("E. van der Sar", "Edwin van der Sar"))
check("1530: la partícula no junta a dos personas («R. Demil» no es «Rik De Boer»; «Demichelis» no es «De Mil»)",
      not idn.mismo_dt("R. Demil", "Rik De Boer") and not idn.mismo_dt("Martín Demichelis", "Rik De Mil")
      and not idn.mismo_nombre_dt("R. Demil", "Rik De Boer"))
check("1530: con el apellido pegado, dos pilas enteras distintas siguen siendo dos (1096)",
      not idn.mismo_dt("Andrés Demil", "Rik De Mil"))

# 1546 (Sabadell–Sporting 1651678, 02/12/2026): la palabra común en minúscula no es el apellido
check("1546: «fuente: hoja» no menciona a Konrad de la Fuente; «Fuente» con mayúscula sí; un texto todo en "
      "minúsculas cuenta igual",
      not idn.menciona("Konrad de la Fuente", "banco (fuente: hoja): Manin", nombre_suelto=True)
      and idn.menciona("Konrad de la Fuente", "banco: Fuente y Gaspar", nombre_suelto=True)
      and idn.menciona("Konrad de la Fuente", "entra fuente por la izquierda"))
# 1549 (Rayo Majadahonda–Mallorca 1651675, 02/12/2026): para decir que NO está alcanza con que pueda ser
check("1549: «Manin» puede ser «Manin Gonzaga» (puede_ser), aunque mismo_jugador no lo afirme",
      idn.puede_ser("Manin", None, "Manin Gonzaga", 184233) and not idn.mismo_jugador("Manin", "Manin Gonzaga"))
check("1549: con los dos ids manda el id; una palabra corta (<4) o que no está en el otro nombre no alcanza",
      not idn.puede_ser("Manin", 1, "Manin Gonzaga", 184233) and not idn.puede_ser("Leo", None, "Leo Messi", 154)
      and not idn.puede_ser("Kalumba", None, "Manin Gonzaga", 184233) and idn.puede_ser("Choco", None, "Choco", None))

# 1554 (Bragantino–Fluminense 1492482, 03/12/2026): el mismo nombre en otro orden y con un apellido más
check("1554: «Sales Ruan» puede ser «Ruan Sales Oliveira»; «J. Sales» (una inicial) no alcanza",
      idn.puede_ser("Sales Ruan", None, "Ruan Sales Oliveira", 681309)
      and not idn.puede_ser("J. Sales", None, "Ruan Sales Oliveira", 681309))

# 1591 (Volos–Levadiakos 1593393, 19/12/2026): «Elias» e «Ilias» son la misma pila griega
check("1591: «Elias Charalambous» es el DT del banco «I. Charalambous», y al revés con «E.»; otra pila no",
      idn.mismo_dt("Elias Charalambous", "I. Charalambous") and idn.mismo_dt("Ilias Charalambous", "E. Charalambous")
      and idn.mismo_dt("Elias Charalambous", "Ilias Charalambous")
      and not idn.mismo_dt("Andreas Charalambous", "I. Charalambous"))

# 1619 (Famalicão–Porto 1575576, 21/12/2026): un lugar que empieza por el apellido no nombra al jugador
check("1619: «en Moreira de Cónegos» no menciona a Paulo Moreira; «Moreira de recambio» y «Moreira, de "
      "Famalicão» sí",
      not idn.menciona("Paulo Moreira", "el 2-2 en Moreira de Cónegos, de recambio")
      and idn.menciona("Paulo Moreira", "Moreira de recambio")
      and idn.menciona("Paulo Moreira", "Moreira, de Famalicão, entra"))
# 1618 (Chelsea–Aston Villa 1557521, 21/12/2026): la tolerancia de una letra, solo con la palabra en mayúscula
check("1618: con_mayuscula da las palabras con mayúscula («Quenda», no «queda»); None si el texto no usa mayúsculas",
      idn.con_mayuscula("El rest defense queda con Quenda") == {"el", "quenda"}
      and idn.con_mayuscula("entra quenda") is None)

# 1623 (Tottenham–Bournemouth 1557536, 26/12/2026): la primera mitad de un apellido con guion no es la pila
check("1623: sin_pila deja las dos mitades de «Williams-Barnett»; sin guion, quita la pila como siempre",
      idn.sin_pila(idn.tokens("Williams-Barnett"), "Williams-Barnett") == ["williams", "barnett"]
      and idn.sin_pila(idn.tokens("L. Williams-Barnett"), "L. Williams-Barnett") == ["williams", "barnett"]
      and idn.sin_pila(idn.tokens("Harold William"), "Harold William") == ["william"]
      and idn.sin_pila(["solo"], "Solo") == ["solo"])

print("\nTODO OK" if not fallos else f"\n{fallos} FALLA(S)")
sys.exit(1 if fallos else 0)
