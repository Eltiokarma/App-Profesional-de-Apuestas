"""LA IDENTIDAD DE UNA PERSONA, EN UN SOLO LUGAR (30/10/2026).

Quién es quién —un jugador de la hoja contra la tabla F1, dos ids de la API
que son la misma persona, el DT de la base contra el de la prensa— se decidía
en CINCO módulos (bloque_f, f1_base, dtp_cowork, parte, ingesta/jugadores) con
cuatro versiones de «una letra de diferencia», dos listas de partículas y dos
formas de quitar tildes (una tiraba la «ß» y la «ø»: «Hoeneß» quedaba «hoene»
y «Ødegaard» «degaard»). Cada parche arreglaba un módulo y el mismo error
volvía por otro: la identidad del jugador se parchó ocho veces en un mes
(381, 423, 449, 582, 673, 741, 839, 856) y la 724 se reportó 11 veces.

Acá vive la regla UNA vez; los módulos la importan (sus nombres viejos quedan
como alias). Un caso nuevo se arregla acá, con su test en
`backend/test_identidad.py`, y vale para todos. `backend/test_arquitectura.py`
falla si alguien vuelve a escribir una comparación de letras fuera de este
archivo.
"""
from __future__ import annotations

import difflib
import re
import unicodedata
from functools import lru_cache

from backend.nombres import limpiar_nombre

# partículas que no identifican a nadie: «Alexis Mac Allister», «Van Dijk»,
# «De Paul», «Le Normand», «Jr.» (unión de las dos listas que había)
PARTICULAS = {"de", "del", "la", "las", "lo", "los", "da", "das", "do", "dos", "van", "von", "di", "el", "al",
              "san", "santa", "mc", "jr", "le"}

# letras que NFKD no descompone y el «ascii ignore» tiraba
_LETRAS = str.maketrans({"ß": "ss", "ø": "o", "Ø": "o", "æ": "ae", "Æ": "ae", "œ": "oe", "Œ": "oe",
                         "đ": "d", "Đ": "d", "ł": "l", "Ł": "l", "ı": "i", "þ": "th", "Þ": "th", "ð": "d"})


def plano(texto: str) -> str:
    """minúsculas, sin tildes, con la ß/ø/ł convertidas, el apóstrofo que UNE
    («N'Diaye» = «Ndiaye», Le Havre, incidencia 653) y todo lo que no es letra
    ni dígito hecho espacio."""
    t = (texto or "").translate(_LETRAS)
    t = re.sub(r"['’`´]", "", t)
    # LA RAYA SEPARA (10/11/2026, incidencia 1347, Olympiakos–PAOK: «Puerta–Freuler»
    # quedaba «puertafreuler» porque el «encode ascii ignore» tiraba la «–» antes
    # de hacerla espacio, y el DTP no vio a Puerta en el banco). Todo signo que no
    # es letra ni dígito se hace espacio ANTES de quitar las tildes.
    t = re.sub(r"[^\w\s]", " ", t)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", t)


def tokens(nombre: str) -> list[str]:
    """Las palabras útiles del nombre, en orden: sin partículas y con las
    iniciales como una letra («A. Campos» → ['a', 'campos']). El nombre se
    limpia antes (entidades HTML y mojibake de la API)."""
    return list(_tokens(nombre or ""))


# GUARDADO POR NOMBRE (21/11/2026, incidencia 1472: el escaneo preventivo pasó
# de responder a cortarse a los 200-280 s; la tabla F1 y su deduplicación cruzan
# cada par del plantel y `tokens` limpiaba el mismo nombre decenas de miles de
# veces). Es una función pura del texto: el mismo nombre da las mismas palabras.
@lru_cache(maxsize=65536)
def _tokens(nombre: str) -> tuple[str, ...]:
    return tuple(t for t in plano(limpiar_nombre(nombre) or "").split() if t and t not in PARTICULAS)


# EL DIMINUTIVO ES LA MISMA PILA (31/10/2026, incidencia 937: el once de Oriente
# Petrolero trae «Fran Lopez» y la tabla F1 «Francisco López»; sonó
# ONCE-SIN-FILA-F1 y no pesó en el IP; y 887/893, «Rafa Llorente»). Una lista
# CERRADA, no «el prefijo»: «jose» y «joselu», «juan» y «juanjo» pueden ser dos
# personas del mismo plantel.
HIPOCORISTICOS = {
    "fran": ("francisco", "franco", "francesc"), "paco": ("francisco",), "pancho": ("francisco",),
    "rafa": ("rafael",), "pepe": ("jose",), "pep": ("josep",), "nacho": ("ignacio",), "lucho": ("luis",),
    "toni": ("antonio",), "tony": ("antonio", "anthony"), "manu": ("manuel", "emmanuel"),
    "dani": ("daniel",), "santi": ("santiago",), "seba": ("sebastian",), "nico": ("nicolas",),
    "fede": ("federico",), "gonza": ("gonzalo",), "rodri": ("rodrigo",), "edu": ("eduardo",),
    "javi": ("javier",), "kike": ("enrique",), "quique": ("enrique",), "guille": ("guillermo",),
    "memo": ("guillermo",), "pipe": ("felipe",), "mati": ("matias",), "maxi": ("maximiliano",),
    "gabi": ("gabriel",), "tomi": ("tomas",), "agus": ("agustin",), "facu": ("facundo",),
    "nando": ("fernando",), "fer": ("fernando",), "migue": ("miguel",), "tincho": ("martin",),
    "joaco": ("joaquin",), "isma": ("ismael",), "moi": ("moises",), "pato": ("patricio",),
    "chucho": ("jesus",), "lalo": ("eduardo",), "alex": ("alejandro", "alexander", "alexis"),
    # 1567 (05/12/2026, Real Jaén–Valencia: la hoja trae «Manuel Herrero Galaso»
    # y el parte «Manolo Herrero»; DT-VS-BANCO sonó falsa)
    "manolo": ("manuel",),
}


def _hipocoristico(uno: str, otro: str) -> bool:
    return otro in HIPOCORISTICOS.get(uno, ()) or uno in HIPOCORISTICOS.get(otro, ())


# LAS DOS GRAFÍAS DE UNA PILA TRANSLITERADA (19/12/2026, incidencia 1591,
# Volos–Levadiakos 1593393: el DT es Ηλίας Χαραλάμπους, «Ilias» o «Elias»
# Charalambous según la prensa, y el banco trae «I. Charalambous»; con «Elias»
# la inicial no era de ninguna pila y `mismo_dt` daba dos personas). Lista
# cerrada, con su caso, como HIPOCORISTICOS.
TRANSLITERACIONES = {
    "ilias": ("elias",),
}


def variantes_pila(pila: str) -> set[str]:
    """La pila y sus otras grafías de `TRANSLITERACIONES` (en los dos sentidos)."""
    return {pila, *TRANSLITERACIONES.get(pila, ()), *(k for k, v in TRANSLITERACIONES.items() if pila in v)}


def misma_pila(uno: str, otro: str) -> bool:
    """Nombre de pila igual, con una letra doble de más o de menos («Emmanuel» /
    «Emanuel», incidencia 449), uno es la inicial del otro («a» ↔ «ángelo») o el
    diminutivo de la lista cerrada («fran» ↔ «francisco», 937). Nada más:
    «jose» y «joselu» son personas distintas."""
    if uno == otro or _hipocoristico(uno, otro) or otro in variantes_pila(uno):
        return True
    # LA I Y LA J INICIALES DE LA PILA VASCA (11/11/2026, incidencia 1385,
    # Amorebieta: «Ion Etxaniz» en la tabla F1 y «Jon Etxaniz» en la hoja; salía
    # de baja siendo titular). Solo esa letra y con el resto igual.
    if len(uno) >= 3 and len(uno) == len(otro) and uno[1:] == otro[1:] and {uno[0], otro[0]} == {"i", "j"}:
        return True
    # LA «X» DEL AZERÍ SE TRANSLITERA «KH» (13/11/2026, incidencia 1397,
    # Azerbaiyán: «Aykhan Abbasov» en la hoja y «Ayxan Abbasov» en la base).
    # Solo si uno trae «kh» donde el otro trae «x», con el resto igual.
    if "kh" in uno + otro and uno.replace("kh", "x") == otro.replace("kh", "x"):
        return True
    if len(uno) > 3 and len(otro) > 3 and re.sub(r"(.)\1", r"\1", uno) == re.sub(r"(.)\1", r"\1", otro):
        return True
    if len(uno) == 1:
        return otro.startswith(uno)
    if len(otro) == 1:
        return uno.startswith(otro)
    return False


def apellido_casi(uno: str, otro: str, minimo: int = 5) -> bool:
    """EL MISMO APELLIDO ESCRITO DISTINTO por dos fuentes. Iguales tras el
    seseo («Quirós»/«Quiroz») o la ß mal codificada («Hoeneß»/«Hoeneb»); y,
    en apellidos de `minimo` letras o más: una letra cambiada («Zampiero»/
    «Zampieri»), una de más o de menos («Berríos»/«Berios», 856), una letra
    doble («Emmanuel»/«Emanuel») o dos letras que cambiaron de lugar («Bizans»/
    «Bisanz», «Balazar»/«Bazalar»; un anagrama entero no: «mientras» no es
    «Martínez», 1256). En uno corto, una letra ya es otra persona
    (Martínez/Martino no: son dos letras)."""
    a, b = (uno or "").replace("z", "s"), (otro or "").replace("z", "s")
    if a == b:
        return bool(a)
    if a.replace("ss", "b") == b.replace("ss", "b"):
        return True
    if min(len(a), len(b)) < minimo:
        return False
    # LA «μπ» GRIEGA SE TRANSLITERA «mp» O «b» (07/11/2026, incidencia 1306,
    # Aris–Panetolikos: «Barbopoulos» en la hoja y «Barmpopoulos» en la
    # plantilla; el arquero suplente quedaba de baja y la zona GK subía 14,3 %).
    # Solo si uno trae «mp» donde el otro trae «b», y en apellidos largos.
    if "mp" in a + b and a.replace("mp", "b") == b.replace("mp", "b"):
        return True
    # LA GRAFÍA VASCA Y LA CASTELLANA DEL MISMO APELLIDO (11/11/2026, incidencia
    # 1385, Amorebieta: «Agirregomezkorta» en la tabla F1 y «Aguirregomezcorta»
    # en la hoja). k ↔ c ante a/o/u, «gui/gue» ↔ «gi/ge», «tx» ↔ «ch». En
    # apellidos de 6 letras o más.
    if min(len(a), len(b)) >= 6 and _castellano(a) == _castellano(b):
        return True
    # LAS MISMAS LETRAS EN OTRO ORDEN ES UN INTERCAMBIO, NO UN ANAGRAMA
    # (06/11/2026, incidencia 1256, Barracas–Racing: «mientras» de la prosa del
    # DTP es anagrama de «martines» y casaba con D. Martínez, y el DTP pedía
    # rehacer por un titular que no cambió). «Bizans»/«Bisanz» y «Balazar»/
    # «Bazalar» son dos letras que cambiaron de lugar: a lo sumo dos posiciones
    # distintas, como cualquier errata.
    if len(a) == len(b) and sorted(a) == sorted(b) and sum(x != y for x, y in zip(a, b)) <= 2:
        return True
    if re.sub(r"(.)\1", r"\1", a) == re.sub(r"(.)\1", r"\1", b):
        return True
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if abs(len(a) - len(b)) == 1:
        largo, corto = (a, b) if len(a) > len(b) else (b, a)
        return any(largo[:k] + largo[k + 1:] == corto for k in range(len(largo)))
    return False


def _castellano(apellido: str) -> str:
    """El apellido con la grafía vasca llevada a la castellana (1385)."""
    t = apellido.replace("tx", "ch")
    t = re.sub(r"gu(?=[ie])", "g", t)
    return re.sub(r"k(?=[aou])", "c", t)


def apellido_truncado(corto: str, largo: str) -> bool:
    """LA API CORTA EL APELLIDO (11/11/2026, incidencia 1385: «Javi Entreca» por
    Javier Entrecanales en Amorebieta, «Manu Pedre» por Manuel Pedreño en el
    Logroñés). El corto es el comienzo del largo, con 5 letras o más y al menos
    dos menos que el largo. Solo sirve CON la pila entera y la misma: «Martín» y
    «Martínez» son dos apellidos, y por eso esto no va en `apellido_casi`."""
    # el patronímico no es un corte: Martín/Martínez, Gonzalo/González
    return (len(corto) >= 5 and len(largo) - len(corto) >= 2 and largo.startswith(corto)
            and largo[len(corto):] not in ("ez", "es", "is", "iz", "ss"))


# EL APELLIDO CON GUION ES UNO SOLO (21/11/2026, incidencia 1466, Coventry–Palace:
# «B. Thomas», central titular, y «B. Thomas-Asante», punta del banco, casaban por
# la regla del primer apellido de 893 y FUERA-EN-LA-HOJA sonaba con el banco
# correcto). La mitad de un compuesto con guion no nombra al compuesto; el mismo
# compuesto pegado o con espacio sí («Asta-Buruaga» = «Astaburuaga», 1331). Solo
# el guion: la raya «–» separa a dos personas (1347).
_GUIONES = "-\u2010\u2011"
_COMPUESTO = re.compile(rf"[^\W_][\w'’]*(?:[{_GUIONES}][^\W_][\w'’]*)+")


def compuestos(nombre: str) -> list[tuple[str, ...]]:
    """Los apellidos con guion del nombre, cada uno como sus palabras planas."""
    return list(_compuestos(nombre or ""))


@lru_cache(maxsize=65536)
def _compuestos(nombre: str) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(plano(m.group(0)).split()) for m in _COMPUESTO.finditer(limpiar_nombre(nombre) or ""))


def _puede_tener_guion(nombre: str) -> bool:
    """El atajo de 1472: sin guion (ni una entidad HTML que lo traiga) no hay
    compuesto que mirar, y la mayoría de los pares no lo tiene."""
    return bool(nombre) and ("&" in nombre or any(g in nombre for g in _GUIONES))


def sin_pila(palabras: list[str], nombre: str) -> list[str]:
    """Las palabras de `nombre` (ya en orden, sin partículas) que pueden ser
    apellido: todas menos la primera, que es la pila o su inicial… salvo que
    la primera ABRA un apellido con guion. «Williams-Barnett» es UN apellido,
    no la pila «Williams» y el apellido «Barnett» (26/12/2026, incidencia 1623,
    Tottenham–Bournemouth 1557536: el DTP leía «Williams» como pila, el titular
    no tapaba esa palabra y la tolerancia de una letra la casaba con Harold
    William, del plantel rival y fuera de la hoja: DTP-REHACER no se callaba)."""
    if len(palabras) <= 1:
        return list(palabras)
    if not _puede_tener_guion(nombre):
        return list(palabras[1:])
    del_compuesto = {w for g in compuestos(nombre) for w in g}
    return [p for i, p in enumerate(palabras) if i > 0 or p in del_compuesto]


def mitad_de_compuesto(corto: str, largo: str) -> bool:
    """¿`corto` lleva como apellido solo una PARTE de un apellido con guion de
    `largo` («B. Thomas» contra «B. Thomas-Asante»)? Entonces no es él."""
    tc = tokens(corto)
    resto = set(tc[1:]) if len(tc) > 1 else set(tc)
    propios = set(compuestos(corto))
    for g in compuestos(largo):
        if g in propios or set(g) <= set(tc):
            continue
        if resto & set(g):
            return True
    return False


def mismo_jugador(uno: str, otro: str) -> bool:
    """¿Dos nombres de la API son la misma persona? El mismo apellido (o casi:
    `apellido_casi`) y la misma pila o su inicial: «S. Peña»/«S. Pena»,
    «E. Griffa»/«Emiliano Griffa», «Y. Guzmán»/«Y. Guzman». O el mismo nombre
    al revés con las palabras enteras («Luan Patrick»/«Patrick Luan», 502).
    Un nombre de una sola palabra no alcanza para afirmarlo."""
    a, b = tokens(uno), tokens(otro)
    if len(a) < 2 or len(b) < 2:
        return False
    if ((_puede_tener_guion(uno) or _puede_tener_guion(otro))
            and (mitad_de_compuesto(uno, otro) or mitad_de_compuesto(otro, uno))):   # 1466
        return False
    if all(len(t) > 1 for t in a + b) and sorted(a) == sorted(b):
        return True
    if not misma_pila(a[0], b[0]):
        # LA PILA COMPUESTA (02/11/2026, incidencia 1077: «Nahuel Arias» de la
        # tabla y «Óscar Nahuel Arias» de la prensa, San Lorenzo): el nombre
        # corto usa la SEGUNDA pila del largo. Con la pila entera y el mismo
        # apellido.
        corto, largo = (a, b) if len(a) <= len(b) else (b, a)
        return (len(corto) == 2 and len(largo) >= 3 and len(corto[0]) > 1
                and any(misma_pila(corto[0], p) for p in largo[1:-1] if len(p) > 1)
                and (corto[-1] == largo[-1] or apellido_casi(corto[-1], largo[-1])))
    if a[-1] == b[-1] or apellido_casi(a[-1], b[-1]) or apellidos_juntos(a, b):
        return True
    # el apellido truncado por la API, con la pila ENTERA de los dos lados (1385)
    if len(a[0]) > 1 and len(b[0]) > 1 and (apellido_truncado(a[-1], b[-1]) or apellido_truncado(b[-1], a[-1])):
        return True
    # EL NOMBRE CORTO LLEVA EL PRIMER APELLIDO (31/10/2026, incidencia 893: «A.
    # Torrez» y «A. W. Torrez Suarez» de Oriente, el mismo arquero con dos ids):
    # una pila y UN apellido contra el nombre largo con dos o más, el apellido
    # corto casa con cualquiera de los del largo, no solo con el último.
    corto, largo = (a, b) if len(a) <= len(b) else (b, a)
    return (len(corto) == 2 and len(largo) >= 3
            and any(corto[-1] == x or apellido_casi(corto[-1], x) for x in largo[1:] if len(x) > 1))


def _id(x) -> int | None:
    try:
        return int(x) if x not in (None, "", 0, "0") else None
    except (TypeError, ValueError):
        return None


def misma_persona(nombre_uno: str, id_uno, nombre_otro: str, id_otro) -> bool:
    """¿El mismo jugador, con el id cuando lo hay en LOS DOS lados? (20/11/2026,
    incidencia 1455, Cerro–Nacional 1650503: «L. Rodríguez» 634053, de baja por
    el cruzado, y el titular «L. Rodríguez» 51343 de la hoja, el volante que
    volvía de la sanción. FUERA-EN-LA-HOJA los casaba por el nombre). Con los
    dos ids, el id manda y el nombre no funde a dos personas (como en
    `id_cruzado`, 1307); con uno solo o ninguno, el nombre (`mismo_jugador`).
    El mismo jugador con dos registros de la API se casa antes con
    `ids_equivalentes`, no con el nombre."""
    a, b = _id(id_uno), _id(id_otro)
    if a and b:
        return a == b
    return mismo_jugador(nombre_uno or "", nombre_otro or "")


def puede_ser(nombre_uno: str, id_uno, nombre_otro: str, id_otro) -> bool:
    """¿PODRÍA ser la misma persona? Para afirmar que alguien NO está (en la
    hoja, en una lista) hace falta que nadie de ahí pueda ser él, y eso es más
    ancho que `misma_persona`, que exige dos palabras para afirmar que SÍ
    (02/12/2026, incidencia 1549, Rayo Majadahonda–Mallorca 1651675: el parte
    tenía «Manin» en el plantel y la hoja «Manin Gonzaga» en el banco;
    noConvocado lo dio por fuera de la hoja). Con los dos ids manda el id; sin
    ellos, `misma_persona` o un nombre de UNA palabra (4 letras o más: un apodo
    o un nombre de pila suelto) que es una de las palabras del otro."""
    a, b = _id(id_uno), _id(id_otro)
    if a and b:
        return a == b
    if mismo_jugador(nombre_uno or "", nombre_otro or ""):
        return True
    t1, t2 = tokens(nombre_uno), tokens(nombre_otro)
    for corto, largo in ((t1, t2), (t2, t1)):
        if len(corto) == 1 and len(corto[0]) >= 4 and corto[0] in largo:
            return True
        # EN OTRO ORDEN Y CON UN APELLIDO MÁS (03/12/2026, incidencia 1554,
        # Bragantino–Fluminense 1492482: «Sales Ruan» de la base y «Ruan Sales
        # Oliveira» de la hoja): todas las palabras enteras del corto están en el largo
        if len(corto) >= 2 and all(len(x) > 1 for x in corto) and set(corto) <= set(largo):
            return True
    return False


def id_cruzado(nombre_hoja: str, pid: int, plantel: dict) -> int | None:
    """LA HOJA TRAE EL ID DE UNO CON EL NOMBRE DE OTRO (10/11/2026, incidencia
    1330, aprobada por el usuario): Pasto con 305596 —Paraszhidisz en la
    plantilla— escrito «P. Preciado», que es el 527180; St. Truiden con 406784
    —Zalán— escrito «I. Atrok». Si el nombre de la hoja NO es el del dueño del
    id (`plantel[pid]`) y casa con UN solo otro jugador de la plantilla
    (`plantel`: id → nombre), devuelve el id de ese otro: es a quien la hoja
    nombra. Con el dueño desconocido, dos candidatos o ninguno: None (el id
    manda, como siempre; 1307)."""
    dueno = plantel.get(pid)
    if not dueno or not nombre_hoja or len(tokens(nombre_hoja)) < 2:
        return None
    if mismo_jugador(nombre_hoja, dueno) or tokens(nombre_hoja) == tokens(dueno):
        return None
    otros = [q for q, n in plantel.items() if q != pid and n and mismo_jugador(nombre_hoja, n)]
    return otros[0] if len(otros) == 1 else None


def mismo_apellido(uno: str, otro: str) -> bool:
    """El mismo último apellido (o casi: `apellido_casi`), sin mirar la pila.
    Solo para MARCAR una posibilidad, nunca para fundir: «Jose Sagredo» /
    «Jesús Sagredo» (1330)."""
    a, b = tokens(uno), tokens(otro)
    return len(a) >= 2 and len(b) >= 2 and len(a[-1]) > 1 and (a[-1] == b[-1] or apellido_casi(a[-1], b[-1]))


def ids_equivalentes(antes: dict, ahora: dict) -> dict:
    """{id de `antes` → id de `ahora`} para el MISMO jugador con otro id entre
    dos hojas (incidencia 899: «Lautaro Herrera» en entraron y en salieron de
    `cambiosXi`, dos registros de la API). Solo ids que no están en la otra
    hoja y con UN candidato por nombre (`mismo_jugador`): dos posibles, nada."""
    sueltos = {i: n for i, n in ahora.items() if i not in antes}
    out = {}
    for i, n in antes.items():
        if i in ahora or not n:
            continue
        cand = [j for j, m in sueltos.items() if m and mismo_jugador(n, m)]
        if len(cand) == 1:
            out[i] = cand[0]
    return out


def apellidos_juntos(uno: list[str], otro: list[str]) -> bool:
    """EL APELLIDO CON GUION ES EL MISMO PEGADO (08/11/2026, incidencia 1331,
    U. Católica–Deportes Limache: «Tomas Astaburuaga» de la ficha y «T.
    Asta-Buruaga» de la tabla F1; sonó ONCE-SIN-FILA-F1 y el titular quedaba en
    `fuera`). El guion se hace espacio en `plano`, así que «asta buruaga» no
    casaba con «astaburuaga». Los apellidos (todo después de la pila) pegados
    son iguales, con 6 letras o más, y con dos o más palabras en un lado: dos
    apellidos de una palabra distinta no entran por acá."""
    if len(uno) < 2 or len(otro) < 2 or max(len(uno), len(otro)) < 3:
        return False
    a, b = "".join(uno[1:]), "".join(otro[1:])
    return len(a) >= 6 and a == b


def casa(tokens_plantel: list[str], tokens_hoja: list[str]) -> bool:
    """¿La hoja nombra a este jugador de la tabla? API-Football escribe
    «A. Campos»; la prensa «Ángelo Campos»; un pantallazo solo «Campos». El
    apellido es obligatorio y la pila, si la hoja la trae, tiene que cuadrar.
    La hoja con SOLO la pila («Saúl», «Breno», Flamengo y Corinthians
    11/10/2026) casa con la pila del jugador; si dos la comparten, quien llama
    lo manda a dudas. «PH Ganso» = Paulo Henrique Ganso: la pila en iniciales."""
    if not tokens_plantel or not tokens_hoja:
        return False
    apellidos = set(tokens_plantel[1:]) or set(tokens_plantel)
    if not set(tokens_hoja) & apellidos:
        if apellidos_juntos(tokens_plantel, tokens_hoja):  # «Asta-Buruaga» = «Astaburuaga» (1331)
            return misma_pila(tokens_plantel[0], tokens_hoja[0])
        return len(tokens_hoja) == 1 and len(tokens_plantel) > 1 and tokens_hoja[0] == tokens_plantel[0]
    pila_plantel = tokens_plantel[0] if len(tokens_plantel) > 1 else ""
    pila_hoja = [t for t in tokens_hoja if t not in apellidos]
    if not pila_hoja or not pila_plantel:
        return True
    iniciales = "".join(t[0] for t in tokens_plantel[:-1])
    return any(misma_pila(t, pila_plantel) or (1 < len(t) <= 3 and t == iniciales[:len(t)])
               for t in pila_hoja)


def pila_compuesta_posible(tokens_plantel: list[str], tokens_hoja: list[str]) -> bool:
    """¿La inicial de la hoja puede ser la de una PRIMERA pila que la tabla no
    escribe? «O. Arias» (Óscar Nahuel Arias) contra «Nahuel Arias» de la tabla
    (San Lorenzo, incidencia 1077): el mismo apellido, la hoja con una inicial
    y la tabla con una sola pila entera de otra letra. Es una POSIBILIDAD, no
    la misma persona («K. Álvarez» no es «Carlos Álvarez», 390): quien llama
    la usa solo como último recurso, con la fila sin `jugadorId` y el apellido
    único en la tabla y en la hoja."""
    return (len(tokens_plantel) == 2 and len(tokens_hoja) == 2
            and len(tokens_plantel[0]) > 1 and len(tokens_hoja[0]) == 1 and tokens_hoja[0].isalpha()
            and tokens_hoja[0] != tokens_plantel[0][0]
            and len(tokens_plantel[1]) > 1 and tokens_plantel[1] == tokens_hoja[1])


def pilas_enteras_distintas(nombres_uno, nombres_otro) -> bool:
    """¿Dos registros tienen, en alguno de sus nombres conocidos (la plantilla y
    las hojas), la pila ENTERA y distinta? Entonces son dos personas aunque la
    plantilla escriba a uno con inicial: «Ángel Gonzales» 101280 y «D.
    Gonzáles» 107017, que la hoja escribe «David Gonzales» (Los Chankas,
    incidencia 1107). Una pila del uno que está entre las del otro no es
    distinta (la pila compuesta: «Juan Bizans» / «Juan Francisco Bisanz»)."""
    def pilas(nombres):
        out = []
        for n in nombres or ():
            t = tokens(n)
            if len(t) >= 2 and len(t[0]) > 1:
                out.append(t[:-1])
        return out
    pu, po = pilas(nombres_uno), pilas(nombres_otro)
    if not pu or not po:
        return False
    return all(not any(misma_pila(x, y) for x in a for y in b if len(x) > 1 and len(y) > 1)
               for a in pu for b in po)


# UN LUGAR QUE EMPIEZA POR UN APELLIDO NO NOMBRA AL JUGADOR (21/12/2026,
# incidencia 1619, Famalicão–Porto 1575576: «el 2-2 en Moreira de Cónegos» se
# leía como Paulo Moreira, de `fuera`, y sonaba de recambio). Cuando el apellido
# va DESPUÉS («Paços de Ferreira», «Lomas de Zamora») ya lo tapa la pila de otro;
# este es el caso del apellido primero, que no se distingue por la forma de «X de
# <su club>»: por eso va con nombre, uno por lugar, en minúsculas y sin tildes.
TOPONIMOS = ("moreira de conegos", "oliveira de azemeis", "oliveira do hospital", "oliveira do bairro",
             "ferreira do zezere", "campos dos goytacazes", "villanueva de la serena")


def con_mayuscula(crudo: str):
    """Las palabras (planas) que el texto escribe con mayúscula, o None si el
    texto no usa mayúsculas (ahí no se puede decir cuál es un nombre). La misma
    regla que `menciona` (1546), para quien compara por la letra de tolerancia
    (21/12/2026, incidencia 1618, Chelsea–Aston Villa 1557521: «el rest defense
    queda…» casaba con Quenda, suplente, por una letra)."""
    palabras = re.findall(r"[^\W_][\w'’]*", limpiar_nombre(crudo or "") or "")
    if not any(w[:1].isupper() for w in palabras):
        return None
    return {plano(w).replace(" ", "") for w in palabras if w[:1].isupper()}


def menciona(nombre: str, frase: str, nombre_suelto: bool = False) -> bool:
    """¿La frase nombra a ESTE jugador? Una mención de su apellido (4 letras o
    más) que no vaya pegada a la inicial o la pila de OTRO: «N. da Silva» no
    es «K. Silva» (Boston River, incidencia 1111: el aviso de `equipos.fuera`
    tomaba al sancionado K. Silva por el N. da Silva del banco). Las
    partículas entre la pila y el apellido se saltan; una mención suelta
    («Silva») sí cuenta, porque no se sabe de quién es. Tampoco cuenta el
    apellido que es la pila de otro: «Felipe Anderson» no es «Matheus Felipe»
    (1236)."""
    t = tokens(nombre)
    apell = [x for x in sin_pila(t, nombre) if len(x) >= 4] or [x for x in t if len(x) >= 4][-1:]
    if not apell:
        return False
    pila = t[0] if len(t) > 1 else ""
    limpio = limpiar_nombre(frase or "") or ""
    hallados = list(re.finditer(r"[^\W_][\w'’]*", limpio))
    crudo = [m.group(0) for m in hallados]
    palabras = [plano(w).replace(" ", "") for w in crudo]
    # EL APELLIDO SE ESCRIBE CON MAYÚSCULA (02/12/2026, incidencia 1546,
    # Sabadell–Sporting 1651678: «banco (fuente: hoja)» nombraba a Konrad de la
    # Fuente, y lo mismo pasa con Campos, Ramos, Fuentes o Torres). En una
    # frase que usa mayúsculas, la palabra en minúscula es la palabra común, no
    # el apellido. Un texto entero en minúsculas no dice nada: ahí cuenta igual.
    con_mayusculas = any(c.isupper() for c in limpio)
    for k, w in enumerate(palabras):
        if w not in apell:
            continue
        if con_mayusculas and not crudo[k][:1].isupper():
            continue
        if any(palabras[k:k + len(lugar.split())] == lugar.split() for lugar in TOPONIMOS):
            continue        # 1619: «Moreira de Cónegos» es el lugar
        # la mitad de un apellido con guion de OTRO no lo nombra (1466:
        # «Thomas-Asante entra» no es «B. Thomas»)
        i0, i1 = k, k
        while i0 > 0 and limpio[hallados[i0 - 1].end():hallados[i0].start()] in tuple(_GUIONES):
            i0 -= 1
        while i1 + 1 < len(crudo) and limpio[hallados[i1].end():hallados[i1 + 1].start()] in tuple(_GUIONES):
            i1 += 1
        if i1 > i0 and not set(palabras[i0:i1 + 1]) <= set(t):
            continue
        j = k - 1
        while j >= 0 and (palabras[j] in PARTICULAS or palabras[j] in t[1:]):
            j -= 1
        # la palabra de antes es una pila si es una inicial o va con mayúscula
        # en medio de la frase («Entra Silva» al empezar no nombra a otro)
        # …salvo que la frase SEA un nombre suelto (un trozo de una lista de
        # banco: «Josep Díaz»): ahí la primera palabra con mayúscula es una pila
        # (11/11/2026, incidencia 1386, Amorebieta: FUERA-EN-LA-HOJA tomaba el
        # «Josep Díaz» del banco del DTP por el titular Ekain Díaz)
        otra_pila = j >= 0 and crudo[j][:1].isupper() and (len(palabras[j]) == 1 or j > 0 or nombre_suelto)
        propia = j >= 0 and bool(pila) and misma_pila(palabras[j], pila)
        # Y AL REVÉS: el «apellido» es la PILA de otro si lo sigue, pegado y con
        # mayúscula, un apellido que no es de este jugador (05/11/2026,
        # incidencia 1236, Palmeiras–Remo: «Flaco López y Felipe Anderson en el
        # banco» se leía como Matheus Felipe, baja de Remo, nombrado de
        # recambio). Solo con un espacio en medio: «Felipe, Anderson» o
        # «Felipe. Anderson» son dos menciones.
        n = k + 1
        otro_apellido = (n < len(crudo) and crudo[n][:1].isupper() and len(palabras[n]) >= 3
                         and palabras[n] not in t and palabras[n] not in PARTICULAS
                         and limpio[hallados[k].end():hallados[n].start()] == " ")
        if otro_apellido and not propia:
            continue
        if not pila or not otra_pila or propia:
            return True
    return False


def mencion_compartida(nombre: str, otros, frase: str, nombre_suelto: bool = False) -> bool:
    """¿La frase nombra a `nombre` pero también podría ser OTRO de `otros` con
    su mismo apellido? «Castillo» suelto con E. Castillo titular y J. Castillo
    en el banco no dice de cuál habla: no se afirma nada (10/11/2026,
    incidencia 1225, FUERA-EN-LA-HOJA: un titular nombrado de banco).

    `otros` son OTRAS personas (quien llama no se pone a sí mismo): un nombre
    IDÉNTICO ahí es un homónimo y también deja la mención sin dueño (19/11/2026,
    incidencia 1448, Peñarol–Cerro Largo: «A. Hernández» de banco de Peñarol, id
    844, se avisaba como el «A. Hernández» titular de Cerro Largo, id 406656,
    porque el nombre igual se salteaba como si fuera el mismo)."""
    t = tokens(nombre)
    if not t:
        return False
    for otro in otros or ():
        o = tokens(otro)
        if not o or not menciona(otro, frase, nombre_suelto):
            continue
        if o[-1] == t[-1] or apellido_casi(o[-1], t[-1]):
            return True
    return False


def solo_como_pila_de_otro(nombre: str, frase: str) -> bool:
    """¿Toda mención de las palabras de `nombre` en la frase es la PILA de otro
    jugador? Cada vez que aparece la sigue, con un solo espacio y mayúscula,
    un apellido que no es de `nombre`.

    Pieza «Gabriel Justino» contra «João Gabriel Castro Santos», del banco
    (05/11/2026, incidencia 1241, Botafogo–Atlético MG: saltó DTP-REHACER por
    «Gabriel»); la misma regla que `menciona` aplica desde la 1236. Sin
    ninguna mención exacta, False: no se tapa un cruce por tolerancia."""
    t = tokens(nombre)
    if not t:
        return False
    limpio = limpiar_nombre(frase or "") or ""
    hallados = list(re.finditer(r"[^\W_][\w'’]*", limpio))
    palabras = [plano(m.group(0)).replace(" ", "") for m in hallados]
    vistas = 0
    for k, w in enumerate(palabras):
        if w not in t or len(w) < 3:
            continue
        vistas += 1
        n = k + 1
        if not (n < len(hallados) and hallados[n].group(0)[:1].isupper() and len(palabras[n]) >= 3
                and palabras[n] not in t and palabras[n] not in PARTICULAS
                and limpio[hallados[k].end():hallados[n].start()] == " "):
            return False
    return vistas > 0


def casi_solo_como_pila_de(nombre: str, frase: str, otros) -> bool:
    """¿El nombre casa con la frase SOLO por la tolerancia de una letra, y cada
    palabra que casa así es la PILA de uno de `otros`? La sigue, con un solo
    espacio y mayúscula, el apellido de ese otro.

    «Pedri» (banco) contra «Pedro Porro» (titular) en un duelo del M2: «pedro»
    está a una letra de «pedri» y el DTP pedía rehacer porque Pedri «arrancó
    en el banco» (12/11/2026, incidencia 1390, Chequia–España 1528961). La
    pila sola no basta: tiene que ir pegada al apellido de alguien de `otros`
    («Pedro suelto» sigue casando). Con una mención exacta, False: eso ya lo
    decide `solo_como_pila_de_otro`."""
    t = tokens(nombre)
    if not t:
        return False
    apellidos_otros = {x for o in (otros or ()) for x in sin_pila(tokens(o), o) if len(x) >= 3}
    if not apellidos_otros:
        return False
    limpio = limpiar_nombre(frase or "") or ""
    hallados = list(re.finditer(r"[^\W_][\w'’]*", limpio))
    palabras = [plano(m.group(0)).replace(" ", "") for m in hallados]
    vistas = 0
    for k, w in enumerate(palabras):
        if w in t:
            return False
        if len(w) < 3 or not any(apellido_casi(a, w) for a in t if len(a) >= 3):
            continue
        vistas += 1
        n = k + 1
        if not (n < len(hallados) and hallados[n].group(0)[:1].isupper()
                and palabras[n] in apellidos_otros
                and limpio[hallados[k].end():hallados[n].start()] == " "):
            return False
    return vistas > 0


def solo_pila(tokens_plantel: list[str], tokens_hoja: list[str]) -> bool:
    """¿La hoja casa con este jugador solo por el nombre de pila (sin apellido)?"""
    apellidos = set(tokens_plantel[1:]) or set(tokens_plantel)
    return not set(tokens_hoja) & apellidos


# ── el DT: laxo a propósito ──────────────────────────────────────────────────
# Una cuarentena falsa por «DT equivocado» saca un caso bueno de la métrica, y
# la base escribe al entrenador con letras rotas: acá basta un apellido en
# común (con tolerancia), no el nombre entero.

# EL APODO DEL DT ES SU NOMBRE (31/10/2026, incidencia 951: la base marcó un
# cambio de DT en el Granada de «Pacheta» a «José Rojo Martín», que es la misma
# persona). Lista CERRADA, con el caso que la pidió: apodo → nombre civil.
# «Koldo» (13/11/2026, incidencia 1397, Andorra en la Nations League: la hoja
# trae el apodo y la base el nombre civil; DT-DISCREPANCIA sonaba en falso).
# «Guila Bossle» (26/11/2026, incidencia 1510, Bahia–Coritiba 1492462: el banco de la
# hoja trae el apodo de Guilherme Bossle y DT-VS-BANCO sonaba en falso: «guila» no
# está contenida en «guilherme» y `pilas_distintas_dt` los separaba).
APODOS_DT = {"pacheta": "jose rojo martin", "koldo": "jesus luis alvarez de eulate guergue",
             "guila bossle": "guilherme bossle"}


def tokens_dt(nombre: str) -> list[str]:
    """Las palabras de 3 letras o más del nombre de un DT (las iniciales no
    cuentan); un apodo conocido se lee como su nombre civil."""
    t = " ".join(plano(nombre).split())
    return [x for x in APODOS_DT.get(t, t).split() if len(x) >= 3]


def apellido_dt(x: str, y: str) -> bool:
    """El mismo apellido de DT: `apellido_casi`, o —la base trae letras
    corruptas («S. Hoeneb» por «S. Hoeneß», Stuttgart 23/09)— las mismas 5
    primeras letras o un parecido ≥ 80 % en apellidos de 4 letras o más."""
    if x == y or apellido_casi(x, y):
        return True
    if min(len(x), len(y)) >= 5 and x[:5] == y[:5]:
        return True
    return min(len(x), len(y)) >= 4 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.8


def pilas_distintas_dt(a: str, b: str) -> bool:
    """¿Los dos nombres traen la PILA ENTERA y no es la misma? Entonces son dos
    personas aunque compartan apellido (incidencia 1096, Defensor 02/11/2026:
    la base tenía a «Héctor Ignacio Rodríguez Peña» y dirigía el interino
    «Andrés Rodríguez»; como bastaba el apellido, DT-DISCREPANCIA no sonó y
    /burbujas lo dio por «asentado, 1826 días»). La pila de cada uno son las
    palabras ANTES de la primera que comparte con el otro; las iniciales no
    cuentan (`tokens_dt` las saca: «A. Rodríguez» sigue casando con «Andrés»),
    y una contenida en la otra es la misma («Pep» / «Josep»)."""
    ta, tb = tokens_dt(a), tokens_dt(b)

    def pila(t: list[str], otro: list[str]) -> list[str]:
        for i, x in enumerate(t):
            if any(apellido_dt(x, y) for y in otro):
                return t[:i]
        return []
    pa, pb = pila(ta, tb), pila(tb, ta)
    # UNA INICIAL QUE NO ES DE NINGUNA PILA DEL OTRO también separa (1428,
    # Defensor 15/11/2026, la misma persona de la 1096: la hoja trae «A.
    # Rodríguez», el interino Andrés, y /coachs a «Héctor Ignacio Rodríguez
    # Peña»; como la inicial no contaba, `elegir_dt` casaba la hoja con Héctor y
    # la base lo registraba «desde la alineación» con la llegada del interino).
    ia, ib = _iniciales_dt(a, tb), _iniciales_dt(b, ta)
    # (la inicial vale para cualquier grafía de la pila: «I.» es de «Elias», 1591)
    if ia and pb and not any(v.startswith(l) for l in ia for w in pb for v in variantes_pila(w)):
        return True
    if ib and pa and not any(v.startswith(l) for l in ib for w in pa for v in variantes_pila(w)):
        return True
    if not pa or not pb:
        return False
    return not any(misma_pila(x, y) or x in y or y in x for x in pa for y in pb)


def _iniciales_dt(nombre: str, otro: list[str]) -> list[str]:
    """Las iniciales («A.», «J. M.») antes de la primera palabra que comparte
    con el otro nombre (el apellido). Un apodo conocido no trae iniciales."""
    t = " ".join(plano(nombre).split())
    if t in APODOS_DT:
        return []
    out = []
    for x in t.split():
        if len(x) >= 3 and any(apellido_dt(x, y) for y in otro):
            return out
        if len(x) == 1:
            out.append(x)
    return []


# LA PARTÍCULA PEGADA ES EL MISMO APELLIDO (29/11/2026, incidencia 1530,
# Union SG–Gent 1558694: la hoja trae «R. Demil» y /coachs «Rik De Mil»; como
# «de» no llega a 3 letras, `tokens_dt` dejaba ['rik', 'mil'] contra ['demil'],
# el TDE leyó un DT nuevo desde el 26/11 y dejó F1 y C2 sin dato, y la tira
# sonó DT-DISCREPANCIA). La partícula se pega a la palabra que sigue y esa
# forma cuenta como apellido, solo por igualdad exacta.
PARTICULAS_DT = frozenset({"de", "da", "di", "do", "du", "del", "der", "den", "van", "von",
                           "la", "le", "el", "ter", "ten", "mac", "mc", "st"})


def _pegar_particulas(a: str, b: str) -> tuple[str, str]:
    """Cada nombre con su partícula pegada a la palabra siguiente («Rik De Mil»
    → «Rik Demil») SOLO si esa forma pegada es una palabra del otro nombre; si
    no, el nombre queda como vino. Así el resto de la regla (apellido, pilas
    distintas de la 1096) compara las mismas palabras."""
    def pegar(x: str, otro: str) -> str:
        t = " ".join(plano(x).split())
        p = APODOS_DT.get(t, t).split()
        o = set(" ".join(plano(otro).split()).split())
        out, i = [], 0
        while i < len(p):
            j = i
            while j < len(p) and p[j] in PARTICULAS_DT:
                j += 1
            if j > i and j < len(p) and len(p[j]) >= 3 and "".join(p[i:j + 1]) in o:
                out.append("".join(p[i:j + 1]))
                i = j + 1
                continue
            out.append(p[i])
            i += 1
        return " ".join(out) if out != p else x
    if not (PARTICULAS_DT & set(plano(a).split()) or PARTICULAS_DT & set(plano(b).split())):
        return a, b
    return pegar(a, b), pegar(b, a)


def mismo_dt(a: str, b: str) -> bool:
    """¿Nombran al mismo entrenador? («M. Pellegrino» · «Mauricio Pellegrino» ·
    «Hernán Torres Oliveros» · «H. Torres» · «S. Hoeneß» / «S. Hoeneb» ·
    «Rik De Mil» / «R. Demil»): basta un apellido en común con la tolerancia de
    `apellido_dt` (con la partícula pegada si el otro la escribe junta, 1530), salvo que las dos
    pilas enteras sean distintas (`pilas_distintas_dt`, 1096)."""
    a, b = _pegar_particulas(a, b)
    ta, tb = tokens_dt(a), tokens_dt(b)
    return any(apellido_dt(x, y) for x in ta for y in tb) and not pilas_distintas_dt(a, b)


def forma_dt(nombre: str) -> str:
    """Cómo escribe la fuente al DT: «inicial» («W. Ribonetto», «G. Huerta») o
    «completo» («Davis Gonzalez», «Gustavo Huerta»). Un cambio de forma en el
    banco de un equipo es un cambio de FUENTE de la API, no una llegada
    (incidencias 1100 y 1123: la liga chilena pasó el 10/10/2026 de «Gustavo
    Huerta» a «G. Huerta», y en Everton y La Serena el nombre de antes era
    otro: Ribonetto y Gutiérrez salían «DT nuevo desde 2026-10-11»)."""
    partes = plano(nombre).split()
    if not partes:
        return ""
    return "inicial" if len(partes) > 1 and len(partes[0]) == 1 else "completo"


def ultima_palabra_dt(nombre: str) -> str:
    """La última palabra de 2+ letras (el apellido como lo comparaba la ingesta)."""
    partes = [p for p in plano(nombre).split() if len(p) > 1]
    return partes[-1] if partes else plano(nombre).strip()


def mismo_nombre_dt(a: str, b: str) -> bool:
    """¿Nombran al mismo DT? Más estricta que `mismo_dt`: la ÚLTIMA palabra de
    uno está entre las del otro (en cualquier sentido) —en España la última es
    el apellido materno: «Manuel Luis Pellegrini Ripamonti» contra
    «Pellegrini» de la alineación (11/10/2026)—, o la última casa con una del
    otro salvo una letra (`apellido_casi`: «Hoeneß»/«Hoeneb», «Bazalar»/
    «Balazar»), o comparten dos palabras. Las iniciales no cuentan; la
    partícula se pega si el otro la escribe junta («R. Demil», 1530)."""
    a, b = _pegar_particulas(a, b)
    ta, tb = tokens_dt(a), tokens_dt(b)
    if not ta or not tb:
        return ultima_palabra_dt(a) == ultima_palabra_dt(b)
    if pilas_distintas_dt(a, b):
        return False   # dos pilas enteras distintas son dos personas (1096)
    if ta[-1] in tb or tb[-1] in ta:
        return True
    if any(apellido_casi(x[-1], y) for x, ys in ((ta, tb), (tb, ta)) for y in ys):
        return True
    return len(set(ta) & set(tb)) >= 2
