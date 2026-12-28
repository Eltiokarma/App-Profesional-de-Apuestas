"""El veredicto del parte — lo objetivo se calcula, el juicio lo escribe Cowork.

Fase B de docs/APRENDIZAJE.md. Doce horas después del partido, alguien tiene
que decir si el pronóstico acertó. La mitad de esa respuesta ya está en
nuestra base y no hace falta preguntársela a nadie:

  lo calcula este módulo          lo escribe Cowork
  ─────────────────────────────   ─────────────────────────────
  marcador final y ganador        por qué falló
  ¿acertó el 1X2 declarado?       qué mecanismo no vio
  ¿acertó el marcador exacto?     la lección, en una frase
  Brier del caso                  a qué skill le toca
  ¿cayó gol en la ventana del TDE? si el caso es ciego o está contaminado
  ¿reventó la burbuja de cada lado? si el falsador se cumplió
  la evidencia (goles con minuto)

La última línea es la frontera honesta del módulo. El falsador es prosa —"si
el visitante abre el marcador antes del 20'"— y verificar prosa arbitraria no
es algo que este código pueda hacer bien. Lo que sí hace es servir la
evidencia con la que se comprueba (los goles con su minuto y su lado) y dejar
que Cowork declare el resultado. Un verificador que acierte el 80% de las
veces sería peor que no tenerlo: nadie sabría de cuál 20% desconfiar.

La regla que ordena todo lo demás está en docs/APRENDIZAJE.md: los casos
contaminados fijan rúbrica pero NO acreditan. Este módulo no decide la
población —eso lo declara quien escribe el veredicto— pero la guarda con el
caso para que nadie pueda contar una tasa de acierto mezclada sin verlo.
"""
import re

from backend import db as saddb

# el resultado se liquida a los 90' (misma regla que el resto del backend)
_G90_LOCAL = "COALESCE(f.fulltime_home, f.goals_home)"
_G90_VISITA = "COALESCE(f.fulltime_away, f.goals_away)"

# el mismo padrón de estados terminados que usa el resto del backend
FIN_SHORT = {"FT", "AET", "PEN", "AWD", "WO"}
SELECCIONES = ("ciega", "por_resultado", "post_resultado")
MODOS = ("PRE", "COND")
VEREDICTOS = ("acierto", "parcial", "fallo")
# solo esta combinación acredita validación predictiva (CALIBRACION.md del TDE
# y el registro de la cadena del DTP dicen lo mismo con otras palabras)
def acredita(seleccion: str, modo: str) -> bool:
    return seleccion == "ciega" and modo == "PRE"


def _fixture(fixture_id: int):
    return saddb.query_one(
        "sad",
        f"SELECT f.id, f.date, f.status_short, f.status_long, "
        f"{_G90_LOCAL} AS g_local, {_G90_VISITA} AS g_visita, "
        "f.home_team_id, f.away_team_id, ht.name AS home_name, at.name AS away_name "
        "FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
        "JOIN teams at ON at.id=f.away_team_id WHERE f.id=?",
        (fixture_id,),
    )


def _goles(fixture_id: int, home_id: int) -> list[dict]:
    """Goles con minuto y lado.

    En API-Football el `team` de un autogol es el equipo BENEFICIADO, no el del
    jugador (Libertad–Guaraní 2-2 del 11/10/2026 sumaba 3-1 al invertirlo), así
    que el lado sale del equipo del evento tal cual, como en `dtp_cowork`. Un
    penal errado viaja como `Goal` / `Missed Penalty` y no es gol.

    Si la ficha del partido no se capturó, la lista sale vacía: el marcador
    sigue siendo bueno (viene del fixture) pero la ventana del TDE no se puede
    comprobar, y eso se dice en vez de darse por comprobada.
    """
    try:
        filas = saddb.query(
            "sad",
            "SELECT minuto, extra, detalle, equipo_id, jugador FROM fixture_eventos "
            "WHERE fixture_id=? AND tipo='Goal' ORDER BY minuto, id",
            (fixture_id,),
        )
    except Exception:
        return []  # DB anterior a la migración de eventos
    return goles_de_filas(filas, home_id)


def goles_cuadran_90(goles: list[dict], gl, gv) -> bool:
    """¿Los eventos de gol dan el marcador de los 90'? (11/11/2026, incidencias
    1381 y 1382, Inter de Bogotá 1-2 América: la ficha traía eventos solo hasta
    el 14' —un gol de tres— y el objetivo calculó tramos, la salida de la rama y
    la rama jugada del DTP como si el 1-0 hubiera durado hasta el final). Los
    goles de la prórroga no cuentan: el marcador es el de los 90 (la misma
    regla que `dtp_cowork.goles_cuadran`)."""
    if gl is None or gv is None:
        return False
    en_90 = [g for g in goles if (g["baseAnadido"] if g.get("enAnadido") else g["minuto"]) <= 90]
    return (sum(1 for g in en_90 if g["lado"] == "a") == gl
            and sum(1 for g in en_90 if g["lado"] == "b") == gv)


def goles_de_filas(filas: list, home_id: int) -> list[dict]:
    """Las filas `Goal` de `fixture_eventos` (minuto, extra, detalle,
    equipo_id, jugador) como goles del veredicto."""
    # EL REBOTE DE UN PENAL ERRADO ES LA VÍA DEL PENAL (incidencia 1136, Vega
    # al 87' en 1551026: «Missed Penalty» y «Normal Goal» del mismo equipo en el
    # mismo minuto; el gol salía como de juego y la salida de la rama lo cobraba
    # como «concedio»). La API no marca el rebote: se lee del par de eventos.
    errados = {(f["equipo_id"], f["minuto"] or 0) for f in filas if "missed" in (f["detalle"] or "").lower()}
    out = []
    for f in filas:
        detalle = (f["detalle"] or "").lower()
        if "missed" in detalle:
            continue
        autogol = "own" in detalle
        rebote = (not autogol and "penalty" not in detalle
                  and any((f["equipo_id"], (f["minuto"] or 0) - d) in errados for d in (0, 1)))
        penal = "penalty" in detalle or rebote
        de_local = f["equipo_id"] == home_id
        # `minuto` ya trae sumado el añadido (ficha_partido.guardar_eventos:
        # 90+4 se guarda como minuto 94, extra 4). Sumarlo otra vez ponía ese
        # gol en el 98 y lo sacaba de la ventana 75-90 en la que cayó.
        out.append({
            "minuto": f["minuto"] or 0,
            "lado": "a" if de_local else "b",
            "jugador": f["jugador"] or "",
            "autogol": autogol,
            "penal": penal,
            # EL AÑADIDO NO TIENE VENTANA (disciplina 23 del TDE): las seis
            # ventanas de 15' terminan en el 45 y en el 90. Un 45+2 guardado
            # como 47 caía en la 45-60 (Westerlo–Antwerp, Pumas–Cruz Azul).
            "enAnadido": bool(f["extra"]),
            # 45 o 90: el tiempo al que se sumó el añadido (45+4 → minuto 49,
            # extra 4 → base 45). Sirve para no listarlo en ventanas lejanas
            "baseAnadido": ((f["minuto"] or 0) - (f["extra"] or 0)) if f["extra"] else None,
            **({"rebotePenal": True} if rebote else {}),
        })
    # EN EL ORDEN EN QUE PASARON: un 45+2 (minuto 47) va antes de un gol al 46'
    # del segundo tiempo (el primer gol decide la rama, incidencia 1082)
    out.sort(key=lambda g: (reloj_gol(g), g["minuto"] - reloj_gol(g)))
    return out


def reloj_gol(g: dict) -> int:
    """El minuto del RELOJ de las ventanas: un evento del añadido se queda en el
    45 o el 90 al que se sumó (45+2 → 45). Es el ancla de una ventana relativa
    al gol: «desde el gol +15» de un 45+2 es 45-60, no 47-62 (incidencia 1082,
    1584456: el bloque daba gol en la ventana con el 61' y el tramo no)."""
    if g.get("enAnadido") and g.get("baseAnadido") is not None:
        return g["baseAnadido"]
    return g.get("minuto") or 0


def _en_cancha(fixture_id: int) -> dict:
    """{equipo_id: f(jugador_id, minuto) → ¿estaba en cancha?}: titular, o
    nombrado en un cambio (entra o sale) hasta ese minuto. Sin titulares
    capturados del equipo, no hay entrada (no se sabe)."""
    try:
        tit = saddb.query("sad", "SELECT team_id, player_id FROM alineaciones WHERE fixture_id=? AND titular=1",
                          (fixture_id,))
        cambios = saddb.query("sad", "SELECT equipo_id, minuto, jugador_id, asistente_id FROM fixture_eventos "
                                     "WHERE fixture_id=? AND lower(tipo)='subst'", (fixture_id,))
    except Exception:  # noqa: BLE001 — base sin la ficha
        return {}
    titulares: dict = {}
    for t in tit:
        if t["player_id"]:
            titulares.setdefault(t["team_id"], set()).add(t["player_id"])
    out = {}
    for equipo, ids in titulares.items():
        entradas = sorted(((c["minuto"] or 0, c["jugador_id"], c["asistente_id"]) for c in cambios
                           if c["equipo_id"] == equipo), key=lambda e: e[0])
        out[equipo] = (lambda ids, entradas: lambda jid, minuto: jid in _dentro(ids, entradas, minuto))(ids, entradas)
    return out


def _dentro(titulares: set, entradas: list, minuto: int) -> set:
    """Quiénes están en cancha al `minuto`: los titulares y, cambio por cambio,
    sale el que estaba dentro y entra el otro, en cualquiera de los dos campos
    de la API (que a veces los invierte). EL SUSTITUIDO YA NO ESTÁ (03/12/2026,
    incidencia 1561, FC Cartagena–Elche 1651668: Buonanotte salió al 63' y vio
    la roja al 89' desde el banco, y los tramos ponían al Elche con diez del 89'
    al 118'). Un cambio con los dos ids desconocidos los deja a los dos como
    estaban antes: dentro (655: lo que no se sabe no saca a nadie)."""
    dentro = set(titulares)
    for m, a, b in entradas:
        if m > minuto:
            break
        if a in dentro and b not in dentro:
            dentro.discard(a)
            dentro.add(b)
        elif b in dentro and a not in dentro:
            dentro.discard(b)
            dentro.add(a)
        elif a not in dentro and b not in dentro:
            dentro.update(x for x in (a, b) if x)
    return dentro


def _id_en_la_hoja(fixture_id: int, equipo_id, nombre) -> int | None:
    """LA ROJA SIN ID DE UN JUGADOR DE LA HOJA (incidencia 730, JPII–Huancayo:
    la de Labrador al 61' llegó con jugador_id null —su id en el once es uno
    negativo nuestro— y se descartaba como si fuera del cuerpo técnico; la
    ventana 60-75 se cobró con un gol posterior a la roja). El id del ÚNICO
    jugador de la hoja de ese equipo con el mismo apellido; si no hay uno solo,
    None (sin hoja la roja sin id sigue sin contar: puede ser del DT)."""
    from backend.analisis.f1_base import _tok_jugador
    from backend.analisis.f1_base import mismo_jugador
    tok = _tok_jugador(nombre or "")
    if not tok or len(tok[-1]) < 3:
        return None
    try:
        filas = saddb.query("sad", "SELECT player_id, jugador, entrenador FROM alineaciones "
                                   "WHERE fixture_id=? AND team_id=?", (fixture_id, equipo_id))
    except Exception:  # noqa: BLE001
        return None
    # el DT con el apellido de un jugador (Simeone, incidencia 155) no es un jugador
    if any(r["entrenador"] and mismo_jugador(r["entrenador"], nombre) for r in filas):
        return None

    def casa(hoja: str) -> bool:
        # «Labrador» con «J. Labrador»: el apellido solo; con pila, la pila tiene que casar
        th = _tok_jugador(hoja or "")
        return bool(th) and ((len(tok) == 1 and th[-1] == tok[0]) or mismo_jugador(nombre, hoja))
    ids = {r["player_id"] for r in filas if r["player_id"] and casa(r["jugador"])}
    return ids.pop() if len(ids) == 1 else None


def _var(fixture_id: int, home_id: int) -> list[dict]:
    """LAS DECISIONES DEL VAR (incidencia 1066, Nacional–ABB: un gol anulado en
    el 90+7 con diez, que cuenta para la disciplina 16 del TDE y solo se veía en
    los eventos de la ficha): gol anulado, penal confirmado o anulado, con su
    minuto y su lado. Evidencia para la autopsia, no cambia el marcador."""
    try:
        filas = saddb.query(
            "sad", "SELECT minuto, extra, detalle, equipo_id, jugador FROM fixture_eventos "
                   "WHERE fixture_id=? AND tipo='Var' ORDER BY minuto, id", (fixture_id,))
    except Exception:  # noqa: BLE001 — base sin eventos: sin VAR, no un 500
        return []
    return [{"minuto": f["minuto"], "extra": f["extra"] or 0, "detalle": f["detalle"] or "",
             "jugador": f["jugador"] or "", "lado": "a" if f["equipo_id"] == home_id else "b"} for f in filas]


def _rojas(fixture_id: int, home_id: int) -> list[dict]:
    """Expulsiones de JUGADORES con minuto y lado. Una roja reordena el partido
    entero (disciplina 16 del TDE): un gol en la ventana que llega después ya
    no comprueba el mecanismo declarado (disciplina 24). La roja a un
    entrenador también viaja como `Card` y no reordena nada: sin jugador_id no
    se cuenta."""
    try:
        filas = saddb.query(
            "sad",
            "SELECT minuto, extra, detalle, equipo_id, jugador, jugador_id FROM fixture_eventos "
            "WHERE fixture_id=? AND tipo='Card' ORDER BY minuto, id",
            (fixture_id,),
        )
    except Exception:  # noqa: BLE001 — base anterior a la migración de eventos: sin tarjetas, no un 500
        return []
    # ...y la del DT que la API carga con el id de un homónimo del once (Diego
    # Simeone con el de Giuliano, incidencia 155) tampoco: se marca igual que
    # en la ficha (`ficha_tactica._cuerpo_tecnico_e_ids`)
    from backend.ficha_tactica import _cuerpo_tecnico_e_ids
    evs = [{"tipo": "Card", "equipoId": f["equipo_id"], "jugador": f["jugador"], "jugadorId": f["jugador_id"],
            "minuto": f["minuto"], "detalle": f["detalle"]} for f in filas]
    try:
        _cuerpo_tecnico_e_ids(fixture_id, evs)
    except Exception:  # noqa: BLE001 — sin la capa de jugadores queda como venía
        pass
    en_cancha = _en_cancha(fixture_id)
    out = []
    for f, e in zip(filas, evs):
        detalle = (f["detalle"] or "").lower()
        if "red" not in detalle and "second yellow" not in detalle:
            continue
        if e.get("cuerpoTecnico"):
            continue
        # LA ROJA QUE EL MISMO PARTIDO DESMIENTE (1587, Andorra–Tenerife: Alende
        # «expulsado» al 4' pateó en la tanda; los tramos ponían al Andorra con
        # diez 117 minutos y el objetivo del TDE quedaba sin testear)
        from backend.sanciones import roja_desmentida
        if roja_desmentida(fixture_id, f["minuto"], f["jugador_id"], f["jugador"]):
            continue
        jid = f["jugador_id"] or _id_en_la_hoja(fixture_id, f["equipo_id"], f["jugador"])
        if not jid:
            continue
        # LA ROJA A UN SUPLENTE QUE NO ENTRÓ NO CAMBIA EL NÚMERO (Once Caldas–
        # Pereira, incidencia 655: las rojas del 90+1 y 90+2 eran de suplentes
        # sin entrar y los tramos marcaban inferioridad y siExpulsion). Solo con
        # la hoja capturada: sin titulares, la roja cuenta como siempre.
        cancha = en_cancha.get(f["equipo_id"])
        # EL ID DEL EVENTO Y EL DE LA HOJA PUEDEN SER OTROS (incidencia 940,
        # Conquense: la roja de M. Koita llegó con su id real y en la hoja tenía
        # uno negativo nuestro; se daba «fuera de cancha» y los tramos decían
        # superioridad con 10 contra 10): se busca por nombre en la hoja
        if cancha is not None and not cancha(jid, f["minuto"] or 0):
            alt = _id_en_la_hoja(fixture_id, f["equipo_id"], f["jugador"])
            if alt and alt != jid and cancha(alt, f["minuto"] or 0):
                jid = alt
        if cancha is not None and not cancha(jid, f["minuto"] or 0):
            continue
        out.append({"minuto": f["minuto"] or 0, "lado": "a" if f["equipo_id"] == home_id else "b",
                    "jugador": f["jugador"] or "",
                    # el añadido como en los goles: 90+9 es 99 con extra 9 (tramos, incidencia 572)
                    "enAnadido": bool(f["extra"]),
                    "baseAnadido": ((f["minuto"] or 0) - (f["extra"] or 0)) if f["extra"] else None})
    return out


def _brier(reparto: dict, real: str) -> float | None:
    """Brier de tres resultados: Σ(pᵢ − oᵢ)². 0 es perfecto, 2 es el máximo.

    OJO con compararlo contra el objetivo del TDE (< 0.20): ese es un Brier
    BINARIO y este es de tres categorías. No están en la misma escala y
    ponerlos en la misma tabla sería un error de lectura, no de cálculo.
    """
    claves = ("local", "empate", "visita")
    total = sum(float(reparto.get(k) or 0) for k in claves)
    if total <= 0:
        return None
    return round(sum((float(reparto.get(k) or 0) / total - (1.0 if k == real else 0.0)) ** 2
                     for k in claves), 4)


# UNA VENTANA RELATIVA AL GOL NO SON MINUTOS DEL RELOJ. «15-30' desde la
# ventaja» se leía como 15-30 y Feyenoord–Como daba por buena la ventana con
# el gol del 18' (veredictos del 17/10/2026; Sarmiento–River igual).
# «desde el minuto 0» es reloj, no relativa (04/11/2026, incidencia 1218)
_RELATIVA = re.compile(r"desde (la|el(?! minuto \d)|que|su)|tras (el|la)|despu[eé]s de|luego de|del gol|de la ventaja|"
                       r"relativ|\+\s*\d+\s*(min|')|post[- ]gol|posteriores|siguientes", re.I)


def clase_ventana(goles: list[dict], desde: int, contra: str, echada: bool = False) -> tuple[str, int, int]:
    """(clase, goles recibidos por el foco, diferencia) ANTES de la ventana.
    `roto`: el foco ya recibió 3 (disciplina 3); `rama_abandonada`: el
    marcador ya estaba 3 arriba (disciplina 24) o, con una tipología de ECHADA,
    el foco ya iba perdiendo; "" si la ventana se juega.

    LA ECHADA DEL QUE YA PERSIGUE NO SE JUEGA (incidencia 1137, Auxerre en
    1552808: ECHADA-PSI 45-60 cobrable con el gol del 55' y Auxerre perdiendo
    desde el 41'). Echarse es replegar para sostener un resultado (disciplina
    16: la echada es «yendo empatado o ganando»); el que va abajo persigue, y
    la disciplina 24 dice que «el que iba a administrar pasó a perseguir» es
    `rama_abandonada` y no se cobra."""
    previos = [g for g in goles
               if (not g.get("enAnadido") and g["minuto"] < desde)
               or (g.get("enAnadido") and (g.get("baseAnadido") or 0) < desde)]
    recibidos = sum(1 for g in previos if contra and g["lado"] == contra)
    dif = abs(sum(1 for g in previos if g["lado"] == "a") - sum(1 for g in previos if g["lado"] == "b"))
    persigue = echada and bool(contra) and recibidos > len(previos) - recibidos
    return ("roto" if recibidos >= 3 else "rama_abandonada" if dif >= 3 or persigue else ""), recibidos, dif


def es_echada(tipologia) -> bool:
    return str(tipologia or "").strip().upper().startswith("ECHADA")


def ventana_a_cobrar(tde: dict, reasig: dict | None, minuto_reloj: int | None = None) -> tuple[str, bool, str]:
    """(texto de la ventana que se cobra, si es la de la rama, motivo para no
    cobrarla). La rama que jugó el partido reemplaza a la ventana base DESDE
    el gol que la abre; si su ventana termina ANTES de ese gol, la rama nunca
    estuvo viva en su tramo y no hay nada que evaluar (1549513, 19/10/2026: el
    primer gol al 89' abría una rama 60-75' y se evaluaba un tramo ya pasado)."""
    base = tde.get("ventana") or ""
    de_rama = ((reasig or {}).get("loDeclarado") or {}).get("ventana") or ""
    if not de_rama:
        return base, False, ""
    rango = _ventana(de_rama)
    minuto = minuto_reloj if minuto_reloj is not None else (reasig or {}).get("minuto")
    if rango and minuto is not None and rango[1] < minuto:
        return de_rama, True, (f"la rama se abrió al {minuto}' y su ventana ({de_rama}) ya había terminado: "
                               "la rama no tuvo tramo que evaluar; no se cobra")
    return de_rama, True, ""


def ventana_relativa(texto: str) -> bool:
    return bool(_RELATIVA.search(texto or ""))


_MAS_N = re.compile(r"\+\s*(\d{1,2})")
# «'los 15' posteriores al gol propio» (incidencia 114, 1549812): el largo
# escrito en palabras en vez de «+15»
_POSTERIORES = re.compile(r"(\d{1,2})\s*['’]*\s*(?:min\w*\s*)?(?:posteriores|siguientes)", re.I)
# «…; sin gol, 75-90'»: la ventana del reloj que vale SOLO si el gol no llega
_SIN_GOL = re.compile(r"sin gol[^0-9]{0,20}(\d{1,3})\s*[-–a]+\s*(\d{1,3})", re.I)


# «desde el gol hasta el empate»: la rama vale hasta que el marcador cambie,
# que en un tramo es su propio final (incidencia 695, América)
_HASTA_CAMBIO = re.compile(r"hasta (el|la|que) ?(empate|iguala|igualdad|final|pitazo|remontada|cambi)", re.I)


# «+15 y el régimen hasta el final» (17/11/2026, incidencia 1435, Cusco: la
# siExpulsion «desde la roja +15 y el régimen hasta el final», disciplina 16 del
# TDE v0.1.26, se medía [31,46] y el gol del 87' con diez salía fuera de la
# ventana). El régimen declarado manda sobre el +N: hasta el final es hasta el
# final; hasta el empate, hasta el próximo cambio del marcador (en los tramos).
_REGIMEN_HASTA = re.compile(r"r[ée]gimen\b[^.;]{0,40}?\bhasta (?:el |la |que )?([a-záéíóú]+)(?:[^.;]{0,30})", re.I)


def _regimen(texto: str) -> str:
    """'final' si el régimen declarado va hasta el final y nada más; 'cambio' si
    va hasta el empate (o el empate o el final); '' sin régimen declarado."""
    m = _REGIMEN_HASTA.search(texto or "")
    if not m:
        return ""
    trozo = m.group(0).lower()
    if re.search(r"empate|iguala|igualdad|remontada|cambi", trozo):
        return "cambio"
    return "final" if re.search(r"final|pitazo", trozo) else ""


def rango_relativo(texto: str, minuto, abierto: bool = False) -> tuple[int, int] | None:
    """«desde el gol +15» con el gol al 50' → (50, 65). El TDE v0.1.21 pide la
    ventana de cada rama RELATIVA al gol que la abre, y el veredicto la mandaba
    entera a la autopsia (incidencia 345, Levante–Athletic 21/10/2026). Sin el
    minuto del gol o sin un «+N», no hay tramo de reloj y sigue sin cobrarse."""
    if minuto is None or not ventana_relativa(texto):
        return None
    regimen = _regimen(texto)
    if regimen == "final" or (regimen == "cambio" and abierto):
        return int(minuto), 90
    m = _MAS_N.search(texto or "") or _POSTERIORES.search(texto or "")
    if not m:
        # `abierto` (solo en los tramos, que ya terminan en el próximo cambio
        # del marcador): «hasta el empate» va del gol al final del tramo
        return (int(minuto), 90) if abierto and _HASTA_CAMBIO.search(texto or "") else None
    return int(minuto), int(minuto) + int(m.group(1))


def rango_sin_gol(texto: str) -> tuple[int, int] | None:
    """La ventana del reloj escrita para cuando el gol no llega: «los 15
    posteriores al gol propio; sin gol, 75-90'» (incidencia 114)."""
    m = _SIN_GOL.search(texto or "")
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    return (a, b) if a <= b else (b, a)


_ANCLA_PROPIO = re.compile(r"propio|a favor|ventaja|marca", re.I)
_ANCLA_CONTRA = re.compile(r"en contra|recib|le marcan|le empatan", re.I)


def ancla_casa(texto: str, rama: str | None) -> bool:
    """¿La ventana BASE relativa a «el gol» se ancla en el gol que jugó? Si
    dice «gol propio» y el primero fue en contra (o al revés), no hay tramo
    que medir."""
    if rama not in ("siMarcaPrimero", "siRecibePrimero"):
        return False
    if _ANCLA_PROPIO.search(texto or "") and rama != "siMarcaPrimero":
        return False
    if _ANCLA_CONTRA.search(texto or "") and rama != "siRecibePrimero":
        return False
    return True


_RELOJ = re.compile(r"\breloj\b[^0-9;.]{0,20}(\d{1,3})\s*['’]?\s*[-–a]+\s*(\d{1,3})", re.I)


def _ventana(texto: str) -> tuple[int, int] | None:
    """"75-90'" → (75, 90). Sin dos números, o relativa a un gol, no hay
    ventana de reloj que comprobar."""
    # LA CLÁUSULA DEL RELOJ MANDA AUNQUE NO VAYA PRIMERA (04/11/2026, incidencia
    # 1218, Fenerbahçe: «desde el minuto 0 (SOB1 = 1); ventana del reloj 60-75'»
    # salía null y el gol del 69' no se cobró)
    r = _RELOJ.search(texto or "")
    if r:
        desde, hasta = int(r.group(1)), int(r.group(2))
        return (desde, hasta) if desde <= hasta else (hasta, desde)
    if ventana_relativa(texto):
        return None
    m = re.search(r"(\d{1,3})\s*[-–a]+\s*(\d{1,3})", texto or "")
    if not m:
        return None
    desde, hasta = int(m.group(1)), int(m.group(2))
    return (desde, hasta) if desde <= hasta else (hasta, desde)


def declarado_1x2(reparto: dict | None) -> tuple[str, float]:
    """El 1X2 declarado es la selección con más probabilidad; un empate técnico
    entre dos no se desempata a ojo: se declara y no cuenta como acierto.
    Devuelve (selección o "", su probabilidad)."""
    reparto = reparto or {}
    try:
        ordenadas = sorted(("local", "empate", "visita"),
                           key=lambda k: float(reparto.get(k) or 0), reverse=True)
        top = float(reparto.get(ordenadas[0]) or 0)
        empatadas = [k for k in ordenadas if float(reparto.get(k) or 0) == top]
    except (TypeError, ValueError):
        return "", 0.0
    return (ordenadas[0], top) if (top > 0 and len(empatadas) == 1) else ("", 0.0)


def resultados(fixture_ids: list[int]) -> dict[int, str]:
    """local · empate · visita de los partidos TERMINADOS, en una consulta (la
    marca de la lista de partidos no puede rehacer el objetivo de cada uno)."""
    ids = sorted({int(i) for i in fixture_ids})
    if not ids:
        return {}
    try:
        filas = saddb.query("sad", f"SELECT f.id, f.status_short, {_G90_LOCAL} AS gl, {_G90_VISITA} AS gv "
                                   f"FROM fixtures f WHERE f.id IN ({','.join('?' * len(ids))})", tuple(ids))
    except Exception:  # noqa: BLE001 — sin la base de partidos no hay resultado
        return {}
    return {r["id"]: ("local" if r["gl"] > r["gv"] else "visita" if r["gv"] > r["gl"] else "empate")
            for r in filas if (r["status_short"] or "") in FIN_SHORT and r["gl"] is not None and r["gv"] is not None}


def goles_totales(fixture_ids: list[int]) -> dict[int, int]:
    """Los goles del partido (90 minutos, como el 1X2) de los TERMINADOS, en una consulta."""
    ids = sorted({int(i) for i in fixture_ids})
    if not ids:
        return {}
    try:
        filas = saddb.query("sad", f"SELECT f.id, f.status_short, {_G90_LOCAL} AS gl, {_G90_VISITA} AS gv "
                                   f"FROM fixtures f WHERE f.id IN ({','.join('?' * len(ids))})", tuple(ids))
    except Exception:  # noqa: BLE001 — sin la base de partidos no hay goles
        return {}
    return {r["id"]: int(r["gl"]) + int(r["gv"]) for r in filas
            if (r["status_short"] or "") in FIN_SHORT and r["gl"] is not None and r["gv"] is not None}


def objetivo(fixture_id: int, parte: dict) -> dict:
    """Todo lo que la base puede responder sola sobre cómo salió el pronóstico."""
    fx = _fixture(fixture_id)
    if not fx:
        return {"jugado": False, "motivo": f"el fixture {fixture_id} no está en nuestra base"}
    gl, gv = fx["g_local"], fx["g_visita"]
    if gl is None or gv is None:
        return {"jugado": False, "motivo": "el partido todavía no tiene marcador en nuestra base"}

    real = "local" if gl > gv else ("visita" if gv > gl else "empate")
    pron = parte.get("pronostico") or {}
    reparto = pron.get("probabilidades") or {}
    declarado, top = declarado_1x2(reparto if isinstance(reparto, dict) else None)

    goles = _goles(fixture_id, fx["home_team_id"])
    terminado = (fx["status_short"] or "") in FIN_SHORT
    marcador_texto = f"{gl}-{gv}"
    exacto = marcador_declarado(pron.get("marcador"))

    out = {
        "jugado": True,
        "marcador": {
            "local": gl, "visitante": gv, "texto": marcador_texto,
            "ganador": "a" if real == "local" else ("b" if real == "visita" else "empate"),
            # un marcador de un partido en curso NO es un resultado: se sirve
            # igual (para eso existe el modo COND) pero se dice cuál es
            "terminado": (fx["status_short"] or "") in FIN_SHORT,
        },
        "unXDos": {
            "declarado": declarado, "real": real,
            "acerto": bool(declarado) and declarado == real,
            "probabilidadDeclarada": top if declarado else 0.0,
            "reparto": {k: float(reparto.get(k) or 0) for k in ("local", "empate", "visita")},
            "nota": ("" if declarado else
                     "sin 1X2 declarado (o con dos selecciones empatadas): no se cuenta acierto"),
        },
        "marcadorExacto": {"declarado": exacto, "real": marcador_texto,
                           "acerto": bool(exacto) and exacto == marcador_texto},
        "brier": {"valor": _brier(reparto, real),
                  "escala": "0 perfecto · 2 máximo · tres resultados (NO comparable con un Brier binario)"},
        "evidencia": {
            "goles": goles,
            "primerGol": goles[0] if goles else None,
            "var": _var(fixture_id, fx["home_team_id"]),
            # LA FICHA SIRVE SI SUS GOLES DAN EL MARCADOR (1381/1382): con un
            # gol de tres, los tramos, las salidas y las ramas se calculaban
            # sobre un partido que no fue. Sin cuadrar, no se calcula nada de
            # eso y se dice; el marcador y el 1X2 siguen (vienen del fixture).
            # (solo con el partido TERMINADO: en juego, el marcador de la base y
            # los eventos pueden ir desfasados de verdad —modo COND—)
            "conFicha": (gl + gv == 0) or (bool(goles) and (not terminado or goles_cuadran_90(goles, gl, gv))),
            "golesCuadran": (gl + gv == 0) or goles_cuadran_90(goles, gl, gv),
            "nota": ("" if gl + gv == 0 or (goles and (not terminado or goles_cuadran_90(goles, gl, gv))) else
                     "el partido tuvo goles pero la ficha no está capturada: "
                     "corre `python -m backend.ingesta.ficha_partido` si quieres comprobar minutos"
                     if not goles else
                     f"los eventos de gol de la ficha ({len(goles)}) no dan el marcador {gl}-{gv}: "
                     "la ventana, los tramos, la salida de la rama y la rama jugada no se calculan "
                     "(evidencia incompleta); se juzgan en la autopsia con la crónica"),
        },
    }

    # ── la ventana del TDE: esto SÍ se comprueba ────────────────────────────
    # UNA COMPROBACIÓN POR BLOQUE. El índice es por equipo: si el parte declaró
    # los dos, son dos ventanas y dos veredictos. Antes solo se miraba uno y el
    # otro no existía para ninguna métrica.
    from backend.analisis.parte import bloques_tde
    # LA LLAVE SE MIRA ANTES: en una vuelta, quién va arriba sale del global (1247)
    from backend import eliminatoria
    try:
        llave = eliminatoria.desenlace(fixture_id)
    except Exception:  # noqa: BLE001 — sin la tabla de la llave no se afirma nada: queda como antes
        llave = None
    ventaja = ventaja_de_la_ida(llave)
    # EL EMPATE EN EL GLOBAL TIENE DUEÑO (1535, Liga MX): el lado que pasa con el
    # global empatado; el otro, empatado, persigue
    if ventaja:
        try:
            _pasa = eliminatoria.pasa_si_empata(fixture_id)
        except Exception:  # noqa: BLE001 — sin la regla el empate queda como siempre (igualado)
            _pasa = None
        if _pasa:
            ventaja["empatePasa"] = "a" if _pasa == fx["home_team_id"] else "b"
    rojas = _rojas(fixture_id, fx["home_team_id"])
    creado = _creado_en(fixture_id)
    sin_ramas = servidor_sin_ramas(creado)
    con_defecto = regimen_desenlace(creado)
    bloques = []
    # SE COBRA EL TDE QUE MUESTRA EL PARTE: CON LA HERENCIA DEL DTP (11/11/2026,
    # incidencia 1387, Tavernes 0-6: la rama siRecibePrimero se cobraba con el
    # SOB2 0.5 que se había escrito y el parte, tras HERENCIA-DTP, mostraba 1.0 e
    # ISE de rama 8.33). Manda el DTP (skill teorema-del-echado: C1 y SOB2 no se
    # re-estiman); lo escrito sigue en el parte, al lado, para auditar.
    from backend.analisis.parte import _heredar
    from backend.analisis import dtp_cowork as _dtpc
    try:
        _her = _dtpc.herencia_tde(parte.get("dtp") or {})
    except Exception:  # noqa: BLE001 — un DTP ilegible no hereda nada: se cobra lo escrito
        _her = {}
    for tde in [_heredar(b, (_her or {}).get(b.get("equipo") or "")) for b in bloques_tde(parte.get("tde") or {})]:
        reasig = rama_jugada(tde, goles, gl + gv, out["evidencia"]["conFicha"], rojas, sin_ramas)
        # LA VENTANA DE LA RAMA QUE SE JUGÓ, si la declaró (disciplina 44)
        minuto_r, rama_r = (reasig or {}).get("minuto"), (reasig or {}).get("rama")
        # la ventana relativa al primer gol se ancla en el RELOJ: un 45+2 abre
        # 45-60, como en los tramos (incidencia 1082)
        if minuto_r is not None and goles and rama_r in ("siMarcaPrimero", "siRecibePrimero"):
            minuto_r = reloj_gol(goles[0])
        texto_v, de_rama, vencida = ventana_a_cobrar(tde, reasig, minuto_r)
        # una ventana BASE relativa al gol («los 15 posteriores al gol propio;
        # sin gol, 75-90'») se ancla en el gol que jugó si casa con lo escrito,
        # y sin goles vale la del reloj (incidencia 114: se cobraba 75-90 con
        # el gol propio al 68')
        anclada = de_rama or (ventana_relativa(texto_v) and ancla_casa(texto_v, rama_r))
        rango = (_ventana(texto_v)
                 or (rango_relativo(texto_v, minuto_r) if anclada else None)
                 or (rango_sin_gol(texto_v) if rama_r == "sinGoles" else None))
        if not rango:
            rel = ventana_relativa(texto_v)
            bloques.append({"ventana": texto_v, "equipo": tde.get("equipo") or "",
                            "comprobable": False, "golEnVentana": None, "reasignacion": reasig,
                            "ventanaDeRama": bool(de_rama),
                            "nota": ("la ventana es relativa a un gol, no al reloj: no se cobra en minutos; "
                                     "se juzga en la autopsia" if rel else
                                     "la ventana declarada no trae dos minutos: no hay nada que comprobar"),
                            # LOS TRAMOS Y EL RELOJ SE MIDEN IGUAL (incidencia 695: América
                            # con «desde el gol hasta el empate» perdía los tres tramos, su
                            # desenlace y la base 75-90 del reloj)
                            **_por_tramo(tde, goles, rojas, out["evidencia"]["conFicha"], bool(de_rama),
                                         con_defecto)})
            continue
        desde, hasta = rango
        foco = tde.get("equipo") or ""
        # la echada del equipo foco se observa en los goles que RECIBE
        contra = "b" if foco == "a" else ("a" if foco == "b" else "")
        en_ventana = [g for g in goles if desde <= g["minuto"] <= hasta and not g.get("enAnadido")
                      and (not contra or g["lado"] == contra)]
        # EL GOL QUE ABRE LA RAMA NO SE COBRA EN ELLA (1493189, 19/10/2026): la
        # rama «si recibe primero» empieza DESPUÉS de ese gol; contarlo como
        # gol en su ventana es cobrar el disparador como si fuera el mecanismo.
        if anclada and goles and minuto_r is not None:
            en_ventana = [g for g in en_ventana if g is not goles[0]]
        # el añadido se anota aparte, y solo en la ventana que cierra ESE tiempo
        # (la que termina en el 45 o en el 90): un 45+4 aparecía también en la
        # 60-75 (Chankas–ADT, 17/10/2026)
        # …y en la ventana de RAMA que pasa del 90 o del 45 («81-96», 07/11/2026,
        # incidencia 1310, Caracas: el 90+3 estaba en `anadido.concedidos` y en
        # ninguna lista de la ventana). Se anota, no se cobra (disciplina 23).
        en_anadido = [g for g in goles if g.get("enAnadido") and (not contra or g["lado"] == contra)
                      and (g.get("baseAnadido") is None or g["baseAnadido"] == hasta
                           or (desde <= g["baseAnadido"] < hasta and g["minuto"] <= hasta))]
        # UN GOL EN LA VENTANA DESPUÉS DE UNA ROJA NO COMPRUEBA EL MECANISMO
        # (disciplinas 16 y 24): Liverpool 0-3 City, Pumas 3-3 Cruz Azul y
        # América 1-2 Medellín se contaban como acierto de ventana con goles
        # que llegaron con un hombre menos. Se sigue diciendo que hubo gol en la
        # ventana, pero no se cobra.
        primera = min((g["minuto"] for g in en_ventana), default=None)
        # SIN GOL TAMBIÉN: una roja antes de que termine la ventana reordena el
        # partido (disciplinas 16 y 17) y el «no hubo gol» deja de ser un
        # acierto limpio. ABB (roja al 45+3) y Mirassol (roja al 14') se
        # cobraban como ventana sin gol (17/10/2026).
        corte = primera if primera is not None else hasta
        rojas_antes = [r for r in rojas if r["minuto"] < corte]
        # ROTO O RESUELTO ANTES DE LA VENTANA (disciplinas 3 y 24): el equipo
        # que ya recibió 3 no está echado, está roto; un marcador 3 arriba
        # antes de la ventana abandona la rama. City–PSG, LASK–Liverpool y
        # Villa–Fenerbahçe se cobraban igual (17/10/2026).
        # ...Y DENTRO DE LA VENTANA ANTES DEL GOL QUE SE COBRA (1644705, 19/10/2026:
        # Nacional 3-0 al 81' y el 3-1 del 86' se cobraba en la 75-90; con 3 arriba
        # la rama ya estaba abandonada cuando llegó ese gol)
        # la echada de la BASE con el foco ya abajo no se juega (1137); la de una
        # rama la escribió el analista para ese marcador
        clase, recibidos, dif = clase_ventana(goles, primera if primera is not None else desde, contra,
                                              echada=not de_rama and es_echada(tde.get("tipologia")))
        cobrable = (None if not out["evidencia"]["conFicha"] else
                    False if vencida else (not rojas_antes and not clase))
        bloques.append({
            # la etiqueta es la de la ventana QUE SE COBRA (la de la rama si
            # la hubo); la base viaja aparte (Rayo, Monza… 19/10/2026: decía
            # «75-90'» con desde 60 / hasta 75)
            "ventana": texto_v, "ventanaBase": tde.get("ventana") or "", "desde": desde, "hasta": hasta,
            "equipo": foco,
            "comprobable": out["evidencia"]["conFicha"],
            "golEnVentana": bool(en_ventana) if out["evidencia"]["conFicha"] else None,
            "goles": en_ventana,
            "golesEnAnadido": en_anadido,
            "rojasAntes": rojas_antes,
            "cobrable": cobrable,
            "clase": clase or None,
            "ventanaDeRama": bool(de_rama),
            "reasignacion": reasig,
            # LA VENTANA DEL RELOJ SE SIGUE PUNTUANDO (TDE v0.1.21, disciplina 44c
            # y 45): cuando se cobra la de la rama, la base va aparte para no
            # romper la serie del sesgo tardío (incidencia 367: el 77' en la
            # 75-90 quedaba sin puntuar porque la rama ya estaba vencida)
            "reloj": (ventana_reloj(tde.get("ventana") or "", goles, rojas, contra,
                                    out["evidencia"]["conFicha"], es_echada(tde.get("tipologia")))
                      if de_rama else None),
            # TRAMO POR TRAMO (TDE v0.1.22, disciplina 64): en cada tramo manda
            # la rama del marcador de ese momento, no la del primer gol
            "tramos": (tramos_por_marcador(tde, goles, foco, rojas, con_defecto)
                       if out["evidencia"]["conFicha"] else []),
            # LOS TRAMOS VAN CON EL MARCADOR DE HOY (la rama que manda en cada uno es
            # la disciplina 64 del TDE); en la vuelta de una llave se dice con qué
            # global arrancó el foco, para que «perdiendo» no se cobre a quien iba
            # arriba en la llave (1247)
            **({"llave": (f"vuelta de una llave: el foco arrancó {(ventaja or {}).get(foco, 0):+d} en el global; "
                          "los tramos se etiquetan con el marcador de hoy, y un tramo «perdiendo» con el "
                          "global a favor no es perseguir")}
               if (ventaja or {}).get(foco) else {}),
            # TDE v0.1.23: el añadido es una casilla del cierre, no una ventana
            "anadido": anadido_del_cierre(goles, rojas, foco) if out["evidencia"]["conFicha"] else None,
            "nota": ("sin ficha de eventos no se puede comprobar la ventana: queda sin veredicto"
                     if not out["evidencia"]["conFicha"] else vencida if vencida else
                     f"el equipo recibió {recibidos} goles antes de la ventana: no se echó, se rompió "
                     "(disciplina 3); no se cobra en ninguna métrica"
                     if clase == "roto" else
                     f"el marcador ya estaba {dif} goles arriba antes de la ventana: la rama quedó abandonada "
                     "(disciplina 24); no se cobra en ninguna métrica"
                     if clase == "rama_abandonada" and dif >= 3 else
                     "el equipo ya iba perdiendo antes de la ventana de su echada: persiguió, no administró "
                     "(disciplinas 16 y 24); la rama quedó abandonada y no se cobra en ninguna métrica"
                     if clase == "rama_abandonada" else
                     "hubo una roja antes del gol de la ventana: el mecanismo declarado no se puso a "
                     "prueba (disciplina 24, acierto no testeado) y no cuenta en ninguna métrica"
                     if rojas_antes and en_ventana else
                     "hubo una roja antes de que terminara la ventana y no hubo gol en ella: el partido "
                     "se jugó con otro mecanismo (disciplinas 16 y 17), queda no testeada y no cuenta "
                     "en ninguna métrica"
                     if rojas_antes else
                     "gol(es) en el añadido: no tienen ventana (disciplina 23), se anotan aparte"
                     if en_anadido and not en_ventana else ""),
        })
    if bloques:
        out["tde"] = {"bloques": bloques}

    # ── el reventón de la burbuja: lo que se dijo antes y lo que pasó ───────
    out["reventon"] = reventon_objetivo(fixture_id, fx, declarado)
    # ── las OTRAS burbujas que este partido cortó: lo que hay que rastrear ──
    out["otrasFamilias"] = familias_objetivo(fx)
    # ── la buena espina de la burbuja: la lectura del analista, contra el resultado
    _esp = (parte.get("lecturaSad") or {}).get("espina") or {}
    _calc = {l: {"condicion": ((out.get("reventon") or {}).get(l) or {}).get("condicion")} for l in ("a", "b")}
    out["espina"] = espina_objetivo(_esp, real, out.get("reventon"), _calc)
    out["tarjetas"] = tarjetas_partido(out["espina"], real)
    # ── la matriz: qué escenario se jugó y qué se había escrito para él ────
    out["matriz"] = matriz_objetivo(parte.get("matriz") or {}, real)
    # ── el veredicto del M2 del DTP: la rama que se jugó (DTP v1.6) ─────────
    if (parte.get("dtp") or {}).get("bloques"):
        out["dtp"] = dtp_objetivo(parte.get("dtp") or {}, goles, sin_eventos=not out["evidencia"]["conFicha"],
                                  ventaja_ida=ventaja)
    # ── la llave: el 1X2 es a 90' y el «ganador» de arriba también; quién PASÓ
    # sale aparte, con la tanda y el global (incidencia 774: «ganador b» y
    # Palmeiras había pasado a la final por penales) ─────────────────────────
    # ── los goles acotados: ¿los goles reales cayeron en el intervalo? ───────
    from backend.analisis import goles as goles_acotados
    try:
        ga = goles_acotados.objetivo(goles_acotados.acotar_fixture(fx), gl, gv)
    except Exception:  # noqa: BLE001 — sin historia o sin modelo, no se mide
        ga = None
    if ga:
        out["golesAcotados"] = ga
    if llave:
        lado = ("a" if llave["avanza"] == fx["home_team_id"] else "b") if llave.get("avanza") else None
        out["eliminatoria"] = {**llave, "avanzaLado": lado,
                               "nota": "el 1X2 y `marcador.ganador` son a 90'; quién pasa la llave es `avanzaLado`"}
    return out


def rama_del_foco(goles: list[dict], lado: str, inicial: int = 0, empate_pierde: bool = False) -> dict:
    """Minutos del foco igualado o arriba y persiguiendo, de los minutos de gol
    (0-90; el añadido no suma minutos). La rama jugada es la de más minutos.
    `inicial` es la diferencia con la que el foco arranca: en la vuelta de una
    llave, la de la ida (1247). `empate_pierde`: con el global empatado el foco
    queda eliminado (el rival pasa por mejor ubicado, 1535), así que el empate
    es perseguir."""
    t, dif, acc = 0, inicial, {"igualadoOArriba": 0, "persiguiendo": 0}

    def rama(d: int) -> str:
        return "persiguiendo" if d < 0 or (d == 0 and empate_pierde) else "igualadoOArriba"
    for g in sorted(goles, key=lambda g: g["minuto"] or 0):
        m = min(max(int(g["minuto"] or 0), t), 90)
        acc[rama(dif)] += m - t
        t, dif = m, dif + (1 if g["lado"] == lado else -1)
    acc[rama(dif)] += 90 - t
    # EMPATE DE MINUTOS (incidencia 1057, Dortmund: 45 y 45): la regla resuelve a
    # igualadoOArriba, pero lo dice; las dos ramas se juzgan con la misma vara
    if acc["igualadoOArriba"] == acc["persiguiendo"]:
        return {"minutos": acc, "rama": "igualadoOArriba", "empateDeMinutos": True}
    return {"minutos": acc, "rama": max(acc, key=acc.get)}


def ventaja_de_la_ida(llave: dict | None) -> dict | None:
    """Con cuánto arrancó cada lado la vuelta de una llave: el global menos el
    marcador de hoy. None si no es una vuelta con la ida en la base.

    05/11/2026, incidencia 1247, Bolívar 1-0 Real Potosí (vuelta de cuartos,
    global 2-3): la rama jugada salía «persiguiendo» para Potosí, que fue
    arriba en la llave todo el partido. Quién va ganando una vuelta sale del
    global, nunca del marcador (misma clase que 774)."""
    if not llave or not llave.get("global") or not llave.get("marcador"):
        return None
    try:
        gh, ga = (int(x) for x in str(llave["global"]).split("-"))
        th, ta = (int(x) for x in str(llave["marcador"]).split("-"))
    except ValueError:  # un marcador ilegible no se adivina
        return None
    d = (gh - th) - (ga - ta)
    return {"a": d, "b": -d}


def dtp_objetivo(dtp: dict, goles: list[dict], sin_eventos: bool = False,
                 ventaja_ida: dict | None = None) -> dict:
    """DTP v1.6 (cambio 1): por bloque, la rama del estado de marcador en que se
    jugó el partido para el foco y el veredicto del M2 escrito para ESA rama.
    Sin acierto: si el veredicto se cumplió lo juzga el cierre, por lo que
    generó la rama (volumen), con la conversión aparte (cambio 7)."""
    out = {"nota": "la rama jugada es la de más minutos para el foco (igualado o arriba · persiguiendo), "
                   "desde los minutos de gol; el cierre juzga el veredicto de ESA rama por lo que generó, "
                   "con la conversión y el arquero rival aparte",
           "porBloque": []}
    for b in dtp.get("bloques") or []:
        lado = b.get("equipo")
        if lado not in ("a", "b"):
            continue
        m2 = ((b.get("apertura") or {}).get("m2") or {})
        ramas = m2.get("veredictoRamas") or {}
        if sin_eventos:
            # hubo goles y la ficha no trae sus minutos: la rama no se puede decir
            out["porBloque"].append({"equipo": lado, "ramaJugada": None, "minutos": None,
                                     "veredictoDeLaRama": "", "razonDeLaRama": "",
                                     "veredictoUnico": m2.get("veredicto") or "",
                                     "sinEventos": ("la ficha no trae los minutos de gol (o sus goles no dan "
                                                    "el marcador, 1382): la rama no se calcula")})
            continue
        ida = (ventaja_ida or {}).get(lado) or 0
        pasa = (ventaja_ida or {}).get("empatePasa")
        rj = rama_del_foco(goles, lado, ida, empate_pierde=bool(pasa) and pasa != lado)
        escrito = (ramas.get(rj["rama"]) or {})
        # decisión 17 (DEUDA 51, etapa 3): con la rama «arriba» escrita, dentro de
        # igualadoOArriba se juzga la de más minutos (arriba o igualado)
        fino = {}
        if (ramas.get("arriba") or {}).get("veredicto"):
            from backend.analisis.sitio_reglas import subrama_del_foco
            mf = subrama_del_foco(goles, lado, ida, empate_pierde=bool(pasa) and pasa != lado)
            sub = ("arriba" if mf["arriba"] > mf["igualado"] else "igualado") \
                if rj["rama"] == "igualadoOArriba" else "persiguiendo"
            fino = {"subRama": sub, "minutosFinos": mf}
            if sub == "arriba":
                escrito = ramas["arriba"]
        out["porBloque"].append({
            "equipo": lado, "ramaJugada": rj["rama"], "minutos": rj["minutos"],
            # EN LA VUELTA MANDA EL GLOBAL (1247): la rama del marcador de hoy viaja
            # al lado, para que se vea qué cambió
            **({"ramaDelPartido": rama_del_foco(goles, lado)["rama"],
                "llave": (f"vuelta de una llave: el foco arrancó {ida:+d} en el global por la ida, así que la "
                          "rama jugada se mide con el global, no con el marcador de hoy")} if ida else {}),
            **({"empateDeMinutos": "las dos ramas jugaron los mismos minutos: se juzga igualadoOArriba y "
                                   "el veredicto de persiguiendo también vale (1057)"}
               if rj.get("empateDeMinutos") else {}),
            **fino,
            "veredictoDeLaRama": escrito.get("veredicto") or "",
            "razonDeLaRama": escrito.get("razon") or "",
            "veredictoUnico": m2.get("veredicto") or "",
            # SIN NINGÚN VEREDICTO NO ES «UN SOLO VEREDICTO» (incidencia 1308, Always
            # Ready–ABB: el bloque llegó sin veredicto ni ramas y el objetivo decía
            # «un solo veredicto (anterior a la v1.6)»)
            **({"sinRamas": ("el parte trae un solo veredicto (anterior a la v1.6): se juzga ese y se "
                             "dice en qué rama se jugó") if m2.get("veredicto") else
                            "el bloque no trae ningún veredicto del DTP (ni único ni por rama): no hay qué juzgar"}
               if not any((ramas.get(r) or {}).get("veredicto")
                          for r in ("igualadoOArriba", "persiguiendo")) else {}),
        })
    return out


_ESCENARIO_DE = {"gana": "ganar", "empata": "empatar", "pierde": "perder"}


def matriz_objetivo(matriz: dict, real: str) -> dict:
    """Por lado, el escenario que el marcador dice que se jugó (ganar · empatar
    · perder) y lo que la matriz había escrito para ese escenario. No hay
    acierto: la matriz es narrativa. Si lo escrito apareció lo juzga quien
    cierra el caso (`porLado.*.escenario`)."""
    out = {"nota": "la matriz es narrativa: el escenario lo da el marcador; si la palanca o el "
                   "gatillo escrito fue el que apareció es juicio de la autopsia, sin tasa"}
    if not any((matriz or {}).get(l) for l in ("a", "b")):
        # no es un fallo del depósito: los partes anteriores al 15/10/2026
        # (12:05 UTC) traían la matriz solo en prosa, en `documentos`
        out["sinMatriz"] = ("el parte no trae la matriz estructurada (`matriz`): si se depositó antes "
                            "del 15/10/2026 la tenía solo en prosa (`documentos`); el escenario se "
                            "juzga contra esa prosa y no cuenta como «no declarada»")
    for lado in ("a", "b"):
        gana = (real == "local") if lado == "a" else (real == "visita")
        esc = _ESCENARIO_DE["gana" if gana else ("empata" if real == "empate" else "pierde")]
        escrito = ((matriz or {}).get(lado) or {}).get(esc) or {}
        out[lado] = {"escenario": esc, "escrito": escrito, "declarado": bool(escrito)}
    return out


_MOVIMIENTO_DE = {"gana": "positiva", "empata": "cero", "pierde": "negativa"}


def _tarjeta_lado(reventon: dict | None, lado: str, movimiento_real: str,
                  condicion: dict | None = None) -> dict | None:
    """La espina de la tarjeta de ESE día y si se cumplió. Sin burbuja abierta
    no hay tarjeta.

    CON LA GUÍA DE LA CONDICIÓN, LA TARJETA ES LA DE LA CONDICIÓN. Monza 4-0
    Cagliari (19/10/2026): la K total del Cagliari estaba en 0 tras un 1-1, el
    parte leyó con razón su K de VISITA (+8.97, tres victorias, récord) y esa
    tarjeta decía «pierde» (cambio 38 %). Cagliari perdió 4-0, pero el
    veredicto buscaba la tarjeta en la total, no la encontraba y el acierto de
    la tarjeta no se contaba. `condicion` es el bloque `condicion` del reventón
    calculado al día del partido."""
    from backend.analisis import burbuja
    if condicion and condicion.get("espinaTarjeta"):
        t = condicion["espinaTarjeta"]
        return {**t, "nivel": (condicion.get("riesgo") or {}).get("nivel"),
                "signo": (condicion.get("actual") or {}).get("signo"), "guia": "condicion",
                "cumplida": t["lectura"] == movimiento_real}
    dec = ((reventon or {}).get(lado) or {}).get("declarado") or {}
    nivel = (dec.get("riesgo") or {}).get("nivel")
    t = burbuja.espina_tarjeta(dec.get("signo"), burbuja._movimiento_esperado("total", dec.get("signo"), nivel)
                               if nivel else None)
    if not t:
        return None
    return {**t, "nivel": nivel, "signo": dec.get("signo"), "cumplida": t["lectura"] == movimiento_real}


def espina_objetivo(espina: dict, real: str, reventon: dict | None = None,
                    calculado: dict | None = None) -> dict:
    """Por lado: adónde dijo el analista que iba la K total (positiva · cero ·
    negativa) y adónde fue. Después de un partido la K total es positiva si el
    equipo ganó, 0 si empató y negativa si perdió (MOTOR_SAD_EXTRACCION §3.3:
    la victoria suma o arranca k⁺, el empate resetea las dos, la derrota abre
    k⁻), así que se comprueba con el marcador. `neutra` no se juzga. La K de la
    condición (`guia: condicion`) se mueve en la misma dirección: el marcador
    la comprueba igual."""
    out = {"nota": "positiva = la K creció o arrancó (ganó) · cero = se reinició (empató) · negativa = "
                   "perdió · neutra no se juzga. Lo que mide si la lectura sirve es la tasa en las "
                   "lecciones contra la frecuencia de cada movimiento, no un caso suelto"}
    for lado in ("a", "b"):
        e = espina.get(lado) or {}
        lectura = e.get("lectura") or ""
        gana = (real == "local") if lado == "a" else (real == "visita")
        resultado = "gana" if gana else ("empata" if real == "empate" else "pierde")
        movimiento = _MOVIMIENTO_DE[resultado]
        # LA TARJETA AL LADO DEL ANALISTA (19/10/2026): la espina que da la guía
        # calibrada sola y si el analista la siguió o fue contra ella. Es lo que
        # dice, con casos, si leer los skills encima de la tarjeta suma o resta.
        cond = (((calculado or {}).get(lado) or {}).get("condicion")
                if (e.get("guia") or "total") == "condicion" else None)
        tarjeta = _tarjeta_lado(reventon, lado, movimiento, cond)
        vs = (None if not tarjeta or not lectura or lectura == "neutra" else
              "sigue" if lectura == tarjeta["lectura"] else "contra")
        if not lectura:
            out[lado] = {"lectura": None, "resultado": resultado, "movimiento": movimiento, "cumplida": None,
                         "tarjeta": tarjeta, "vsTarjeta": None}
            continue
        out[lado] = {"lectura": lectura, "guia": e.get("guia") or "total",
                     "porque": e.get("porque") or "", "resultado": resultado,
                     "movimiento": movimiento,
                     "cumplida": None if lectura == "neutra" else lectura == movimiento,
                     "tarjeta": tarjeta, "vsTarjeta": vs}
    return out


_DE_TARJETA = {"a": {"positiva": "local", "cero": "empate", "negativa": "visita"},
               "b": {"positiva": "visita", "cero": "empate", "negativa": "local"}}


def tarjetas_partido(espina_obj: dict, real: str) -> dict:
    """Las dos tarjetas del partido leídas como un 1X2 y si CONCUERDAN.

    Monza 4-0 Cagliari (19/10/2026): las dos tarjetas eran débiles (38 %), pero
    una decía «el local gana» y la otra «el visitante pierde» —el mismo
    resultado visto desde los dos lados— y acertaron. ¿Dos tarjetas débiles
    que coinciden valen más que cada una sola? Esto lo deja medible: por
    partido, el resultado que da cada tarjeta, si concuerdan, discrepan o hay
    una sola, y si acertaron. La tarjeta de cada lado es la que mide la espina
    (la de la condición si el parte leyó con esa guía; si no, la total)."""
    res = {lado: _DE_TARJETA[lado].get(((espina_obj.get(lado) or {}).get("tarjeta") or {}).get("lectura"))
           for lado in ("a", "b")}
    fuerzas = [((espina_obj.get(l) or {}).get("tarjeta") or {}).get("fuerza") for l in ("a", "b")]
    hay = [r for r in res.values() if r]
    if not hay:
        return {"estado": "sin tarjetas", "a": None, "b": None, "real": real}
    if len(hay) == 1:
        estado, dicen = "una sola", hay[0]
    elif res["a"] == res["b"]:
        estado, dicen = "concuerdan", res["a"]
    else:
        estado, dicen = "discrepan", None
    return {"estado": estado, "a": res["a"], "b": res["b"], "dicen": dicen, "real": real,
            "ambasDebiles": len(hay) == 2 and all(f == "debil" for f in fuerzas),
            "cumplida": (dicen == real) if dicen else None,
            "aciertaA": (res["a"] == real) if res["a"] else None,
            "aciertaB": (res["b"] == real) if res["b"] else None}


def marcador_declarado(texto) -> str:
    """El marcador exacto del pronóstico, como «N-N»: el PRIMERO del texto.
    Una aclaración al lado no lo hace fallar (incidencia 392: «1-2 (2-2 al
    lado)» con un 1-2 real salía fallado). Sin un N-N, el texto tal cual."""
    t = str(texto or "").strip()
    m = re.search(r"(\d+)\s*[-–:]\s*(\d+)", t)
    return f"{m.group(1)}-{m.group(2)}" if m else t.replace(" ", "")


# EL SERVIDOR NO ACEPTABA LA LÍNEA DEL EMPATE (incidencia 393, decisión del
# usuario 23/10/2026). Railway estuvo caído del 21/10 09:28 UTC hasta el
# despliegue del #185 (22/10 ~14:00 UTC) y producción siguió en el #171: el
# POST rechazaba `reasignacion.siLeEmpatan`/`siExpulsion` aunque main ya las
# aceptaba (69483b3). Un parte creado en esa ventana que no la trae no se
# saltó la disciplina 44a —el servidor no lo dejaba—: sale «no evaluable», no
# «sin declarar». Si la trae, se evalúa como siempre.
SIN_RAMAS_SERVIDOR = ("2026-10-21 09:28:00", "2026-10-22 14:00:00")


def servidor_sin_ramas(creado_en: str | None) -> bool:
    t = str(creado_en or "").replace("T", " ")[:19]
    return bool(t) and SIN_RAMAS_SERVIDOR[0] <= t < SIN_RAMAS_SERVIDOR[1]


def _creado_en(fixture_id: int) -> str | None:
    try:
        from backend.analisis.parte import _conectar
        with _conectar() as con:
            f = con.execute("SELECT creado_en FROM parte_cowork WHERE fixture_id=?", (fixture_id,)).fetchone()
        return f["creado_en"] if f else None
    except Exception:  # noqa: BLE001 — sin la fila se evalúa como siempre
        return None


def rama_jugada(tde: dict, goles: list[dict], total_goles: int, con_ficha: bool,
                rojas: list[dict] | None = None, sin_ramas: bool = False) -> dict:
    """Qué rama de la reasignación (disciplina 44) jugó el partido para el
    equipo del bloque, y si estaba declarada. Es observación: no hay acierto
    —la rama no es un pronóstico—, pero un lado sin la rama que se dio es la
    lección que la autopsia del 11/10 encontró once veces."""
    foco = tde.get("equipo") or ""
    declarada = tde.get("reasignacion") or {}
    if not foco:
        return {"rama": None, "declarada": bool(declarado_ok(declarada)), "nota": "bloque sin lado"}
    if total_goles == 0:
        return {"rama": "sinGoles", "minuto": None, "declarada": bool(declarado_ok(declarada)),
                "loDeclarado": None, "nota": "sin goles: ninguna rama se activó"}
    if not con_ficha or not goles:
        return {"rama": None, "minuto": None, "declarada": bool(declarado_ok(declarada)),
                "loDeclarado": None, "nota": "sin ficha de eventos no se sabe quién marcó primero"}
    primero = goles[0]
    rama = "siMarcaPrimero" if primero["lado"] == foco else "siRecibePrimero"
    lo = declarada.get(rama)
    out = {"rama": rama, "minuto": primero["minuto"], "declarada": lo is not None, "loDeclarado": lo,
           "nota": "" if lo is not None else
                   "la rama que jugó el partido no estaba declarada (disciplina 44): "
                   "el bloque P quedó viejo desde ese minuto sin nada escrito"}
    # EL SEGUNDO GIRO (TDE v0.1.21, disciplina 44a): el que marcó primero recibe
    # el empate y su rama de ventaja caduca. AEK, Angers, Estudiantes, Aucas.
    if rama == "siMarcaPrimero":
        a_favor = contra = 0
        for g in goles:
            if g["lado"] == foco:
                a_favor += 1
            else:
                contra += 1
            if contra and contra == a_favor:
                le = declarada.get("siLeEmpatan")
                exento = le is None and sin_ramas
                out["segundoGiro"] = {"rama": "siLeEmpatan", "minuto": g["minuto"],
                                      "declarada": None if exento else le is not None,
                                      "loDeclarado": le,
                                      "nota": "la ventaja se perdió: la rama de ventaja caducó en este minuto"
                                              + ("" if le is not None else
                                                 " y la línea del empate no se evalúa: el servidor desplegado "
                                                 "la rechazaba cuando se depositó el parte (caída de Railway "
                                                 "del 21-22/10); no se cobra la disciplina 44a" if exento else
                                                 " y la línea del empate no estaba declarada (disciplina 44a)")}
                if exento:
                    out["segundoGiro"]["noEvaluable"] = "servidor sin la rama (21-22/10)"
                break
    # LA RAMA DEL QUE PERSIGUE SE CIERRA POR EL RÉGIMEN, NO POR EL DESENLACE
    # (TDE v0.1.21, disciplina 61): qué pasó después del gol en contra.
    # «El rival administró» (disciplina 14) es juicio de la autopsia: acá
    # `sinMasGoles` lo deja abierto.
    # Manda el PRIMER gol posterior, no «alguno»: con el empate o la remontada
    # propia el régimen de persecución terminó y lo que venga es otro tramo
    # (incidencias 389 y 391: Toluca recibió al 38', dio vuelta al 61' y 65',
    # y el 2-2 del 75' lo marcaba «concedió persiguiendo»).
    else:
        # TDE v0.1.23 (disciplina 61, cuarta salida): un penal o un autogol no
        # es la vía de la exposición; la pelota parada y el error individual los
        # dice la autopsia (la API no los marca). Y NO CIERRA EL RÉGIMEN: la
        # rama se cobra «desde el gol hasta el empate o el final» y el que
        # recibe un penal sigue persiguiendo (28/11/2026, incidencia 1518:
        # Chelsea en Nottingham, penal al 51' y otro gol en juego al 72'; la
        # salida quedaba otra_via con la vía pagada después). Decide el primer
        # gol posterior que no sea de otra vía; solo esos goles, otra_via.
        siguiente, otras = None, []
        for g in goles[1:]:
            if g["lado"] != foco and (g.get("penal") or g.get("autogol")):
                otras.append(g["minuto"])
                continue
            siguiente = g
            break
        if siguiente is None:
            salida = "otra_via" if otras else "sinMasGoles"
        elif siguiente["lado"] != foco:
            salida = "concedio"
        else:
            salida = "marco"
        if otras and salida != "otra_via":
            out["otraViaAntes"] = otras
        out["salida"] = salida
        out["notaSalida"] = {"otra_via": "concedió por otra vía (penal o autogol): no es el régimen de "
                                         "exposición el que se pagó (disciplina 61, v0.1.23)",
                             "concedio": "la vía se pagó: concedió de nuevo persiguiendo",
                             "marco": "la exposición rindió a favor (disciplina 61: no cuenta contra la rama)",
                             "sinMasGoles": "no hubo más goles: si el rival administró es la disciplina 14 "
                                            "(lo dice la autopsia), no un fallo de la rama"}[salida]
        # Una roja PROPIA antes de ese gol cambió el mecanismo (disciplina 16):
        # con diez no hubo régimen de exposición que pagar (incidencia 388:
        # Pumas, roja al 2', el 2-0 del 80' fue penal en un córner).
        roja = next((r for r in rojas or [] if r["lado"] == foco and r["minuto"] < siguiente["minuto"]),
                    None) if salida == "concedio" else None
        # LA ETIQUETA DICE LO MISMO QUE LA NOTA (29/11/2026, incidencia 1526, Le
        # Havre 1-3 Strasbourg: roja de Samatta al 49' con 0-1 y el 0-2 al 58' con
        # diez). La salida quedaba «concedio» y solo la nota decía que no contaba;
        # Aprendizaje mostraba «volvió a conceder». Con la cuenta de jugadores
        # cambiada antes del gol regía otra rama (siExpulsion / siExpulsionRival):
        # la salida es `otro_regimen`, y el minuto de la roja viaja al lado.
        if roja:
            out["rojaPrevia"] = roja["minuto"]
            out["salida"] = "otro_regimen"
            out["notaSalida"] = (f"concedió con una roja propia del {roja['minuto']}': el mecanismo cambió "
                                 "(disciplina 16), no cuenta como concesión persiguiendo")
        # ...Y CON LA DEL RIVAL, si su línea estaba escrita (incidencia 1140,
        # Chicó en 1549846: roja de Benedetti al 59' y el 0-2 del 79' se cobraba
        # «la vía se pagó» con Chicó en superioridad). Manda la cuenta de
        # jugadores (disciplinas 16 y 64): desde esa roja regía siExpulsionRival,
        # igual que en los tramos; sin la línea escrita manda el marcador.
        elif salida == "concedio" and declarada.get("siExpulsionRival") is not None:
            antes = [r for r in rojas or [] if r["minuto"] < siguiente["minuto"]]
            ajenas = [r for r in antes if r["lado"] != foco]
            if len(ajenas) > len(antes) - len(ajenas):
                out["rojaRivalPrevia"] = ajenas[0]["minuto"]
                out["salida"] = "otro_regimen"
                out["notaSalida"] = (f"concedió con el rival en inferioridad desde el {ajenas[0]['minuto']}': "
                                     "regía siExpulsionRival (disciplinas 16 y 64), no cuenta como concesión "
                                     "persiguiendo")
    return out


def _por_tramo(tde: dict, goles: list[dict], rojas: list[dict], con_ficha: bool, de_rama: bool,
               con_defecto: bool = True) -> dict:
    """El reloj, los tramos y el añadido de un bloque cuya ventana de rama no
    se pudo pasar a minutos: lo que no depende de esa ventana se mide igual."""
    foco = tde.get("equipo") or ""
    contra = "b" if foco == "a" else ("a" if foco == "b" else "")
    return {"reloj": (ventana_reloj(tde.get("ventana") or "", goles, rojas, contra, con_ficha,
                                    es_echada(tde.get("tipologia"))) if de_rama else None),
            "tramos": tramos_por_marcador(tde, goles, foco, rojas, con_defecto) if con_ficha else [],
            "anadido": anadido_del_cierre(goles, rojas, foco) if con_ficha else None}


def _otra_via(g: dict) -> bool:
    """Penal o autogol: la vía que marca la API y que no es la exposición
    (disciplinas 24 y 61 del TDE)."""
    return bool(g.get("penal") or g.get("autogol"))


def ventana_reloj(texto: str, goles: list[dict], rojas: list[dict], contra: str, con_ficha: bool,
                  echada: bool = False) -> dict | None:
    """La ventana base del reloj medida sola, con el gol que abre la rama
    incluido: es la serie del sesgo tardío (disciplinas 44c y 45)."""
    rango = _ventana(texto)
    if not rango:
        return None
    desde, hasta = rango
    en = [g for g in goles if desde <= g["minuto"] <= hasta and not g.get("enAnadido")
          and (not contra or g["lado"] == contra)]
    primera = min((g["minuto"] for g in en), default=None)
    corte = primera if primera is not None else hasta
    rojas_antes = [r for r in rojas if r["minuto"] < corte]
    # con una ECHADA de base y el foco ya abajo, la ventana no se jugó (1137)
    clase, _, _ = clase_ventana(goles, primera if primera is not None else desde, contra, echada)
    # UN GOL DE OTRA VÍA EN LA VENTANA NO SE COBRA (TDE v0.1.25, disciplina 24:
    # «extenderla a penal y autogol está aprobado y pendiente de la app»;
    # 07/11/2026, incidencia 1271, Venezia–Udinese: el autogol de Moreno al 57'
    # dejaba cobrable la ventana 53-68). Si TODOS los goles de la ventana son
    # penal o autogol, ni a favor ni en contra; la vía declarada en el cierre
    # (pelota parada, error individual) la dice la autopsia.
    if not clase and en and all(_otra_via(g) for g in en):
        clase = "otra_via"
    return {"ventana": texto, "desde": desde, "hasta": hasta,
            "golEnVentana": bool(en) if con_ficha else None, "goles": en,
            "cobrable": None if not con_ficha else (not rojas_antes and not clase), "clase": clase or None}


def tramos_por_marcador(tde: dict, goles: list[dict], foco: str, rojas: list[dict] | None = None,
                        con_defecto: bool = True) -> list[dict]:
    """El partido partido en tramos por cada gol, con la rama que MANDA en
    cada uno según el marcador de ese momento (TDE v0.1.22, disciplina 64):
    ganando → siMarcaPrimero; perdiendo → siRecibePrimero (aunque haya ido
    ganando); empatado tras ir ganando → siLeEmpatan; empatado tras ir
    perdiendo → siIguala (candidato, casi nunca escrito); 0-0 → la base.
    Por tramo: si la rama estaba escrita, su ventana (relativa al gol que abre
    el tramo) y si el foco concedió dentro de ella. Observación, no métrica:
    12 de 44 derrotas del favorito tuvieron un segundo giro (22/10/2026).

    EL GOL DEL AÑADIDO TAMBIÉN CORTA (incidencia 453: el único gol, un 45+5,
    no abría tramo y el partido salía «0-0 · base» de punta a punta): corta en
    el 45 o el 90 al que se sumó, que es donde el reloj de las ventanas lo
    pone. Los eventos van en el ORDEN en que pasaron (reloj y añadido) y cada
    gol cae en el tramo que cierra (Westerlo 4-4 Beveren, incidencia 572: con
    el 90+7, la roja del 90+9 y el 90+12 salían tramos con hasta < desde y el
    gol del 102 en el tramo del 3-3); un gol del añadido no cuenta en la
    ventana del tramo, igual que en la del reloj (disciplina 23, 555).

    LAS ROJAS DE LOS DOS LADOS (446, 448, 560, 563, 568: TDE v0.1.21, 44d y
    disciplina 16): con el foco en INFERIORIDAD manda `siExpulsion`, declarada
    o no, con la rama del marcador al lado (`ramaMarcador`); con la roja del
    rival el tramo dice `numerico` superioridad, y si las dos rojas se
    compensan, paridad —y vuelve la rama del marcador—."""
    if not foco:
        return []
    decl = tde.get("reasignacion") or {}
    contra = "b" if foco == "a" else "a"

    def reloj(g: dict) -> int:
        return g["baseAnadido"] if g.get("enAnadido") and g.get("baseAnadido") is not None else g["minuto"]

    def orden(e: dict) -> tuple:
        return (reloj(e), (e["minuto"] - reloj(e)) if e.get("enAnadido") else 0)

    eventos = [(orden(g), 0, k, "gol", g) for k, g in enumerate(goles)]
    eventos += [(orden(r), 1, k, "roja", r) for k, r in enumerate(rojas or []) if r.get("lado") in ("a", "b")]
    eventos.sort(key=lambda e: e[:3])
    out, gf, gc, inicio, previo = [], 0, 0, 0, ""
    abre_anadido = False   # el evento que abrió el tramo fue del añadido
    # UN DESENLACE POR RÉGIMEN (disciplina 65): resuelto en un tramo, el
    # siguiente de la MISMA rama no lo vuelve a juzgar (incidencias 687 y 689)
    resuelta = None
    propias, ajenas, roja_propia, roja_rival, inferior_desde = 0, 0, None, None, None
    # LA VENTANA «DESDE EL GOL» SE ANCLA EN EL GOL, NO EN LA ROJA (11/11/2026,
    # incidencia 1388, Once Caldas 1-1 Nacional: tras la roja del 80' el tramo
    # 80-82 volvía a siMarcaPrimero con la ventana anclada en [80,95] y daba gol
    # en ventana por el 82', mientras el bloque la tenía en 38-53 sin gol)
    ultimo_gol = 0
    # CON PRÓRROGA EL PARTIDO TERMINA EN EL 120 (incidencia 854, SS Reyes–Coria:
    # el último tramo salía «desde 118 hasta 90»): un evento con reloj pasado el
    # 90 que no es del añadido es de la prórroga
    final = 120 if any(reloj(e[4]) > 90 for e in eventos) else 90

    # EL MINUTO COMO SE ESCRIBE (incidencia 1078, Sarmiento: el añadido salía
    # como tramos «desde 90 hasta 90» con el gol del 90+5 pegado al 90). El
    # reloj de la ventana se queda en el 90; el texto dice el minuto real.
    def texto_min(e: dict) -> str:
        return f"{reloj(e)}+{e['minuto'] - reloj(e)}" if e.get("enAnadido") else str(e["minuto"])
    inicio_txt = "0"
    for i in range(len(eventos) + 1):
        fin = reloj(eventos[i][4]) if i < len(eventos) else final
        fin_txt = texto_min(eventos[i][4]) if i < len(eventos) else "final"
        if gf == gc == 0:
            estado, rama = "inicio", "base"
        elif gf > gc:
            estado, rama = "ganando", "siMarcaPrimero"
        elif gf < gc:
            estado, rama = "perdiendo", "siRecibePrimero"
        else:
            estado = "empatado"
            rama = "siLeEmpatan" if previo == "ganando" else "siIguala"
        rama_marcador = rama
        if propias > ajenas:
            rama = "siExpulsion"
        elif ajenas > propias and decl.get("siExpulsionRival") is not None:
            # TDE v0.1.23 (disciplina 16): la roja del rival tiene su línea; sin
            # escribir, manda la rama del marcador (no se cobra lo que no se pidió)
            rama = "siExpulsionRival"
        lo = tde if rama == "base" else decl.get(rama)
        texto = (lo or {}).get("ventana") or "" if isinstance(lo, dict) else ""
        ancla = (inferior_desde if rama == "siExpulsion" else
                 roja_rival if rama == "siExpulsionRival" and roja_rival is not None else ultimo_gol)
        rango = _ventana(texto) or (rango_relativo(texto, ancla, abierto=True) if rama != "base" else None)
        # el gol que CIERRA el tramo es el evento i (si es un gol del rival)
        concedio = ([eventos[i][4]] if i < len(eventos) and eventos[i][3] == "gol"
                    and eventos[i][4]["lado"] == contra else [])
        en_ventana = None
        # LOS GOLES DE LA PRÓRROGA NO SE COBRAN A NINGUNA VENTANA (disciplina 23;
        # 22/11/2026, incidencia 1486, Vélez–Belgrano 1649571: el tramo 100-110 de
        # Belgrano salía `golEnVentana: true` por el gol del 110', aunque el bloque
        # no lo cobraba). Con el reloj pasado el 90 y fuera del añadido, es prórroga.
        en_prorroga = final == 120 and inicio >= 90
        cobrables = [g for g in concedio if not (reloj(g) > 90 and not g.get("enAnadido"))]
        if rango and not en_prorroga:
            a, b = max(rango[0], inicio), min(rango[1], fin)
            en_ventana = (any(a <= reloj(g) <= b and not g.get("enAnadido") for g in cobrables)
                          if a <= b else None)
        tramo = {"desde": inicio, "hasta": fin, "marcador": f"{gf}-{gc}", "estado": estado, "rama": rama,
                 **({"prorroga": True} if en_prorroga else {}),
                 "declarada": lo is not None if rama != "base" else bool(texto),
                 "ventana": texto, "rango": list(rango) if rango else None,
                 "concedio": [g["minuto"] for g in concedio], "golEnVentana": en_ventana,
                 "desdeTexto": inicio_txt, "hastaTexto": fin_txt}
        # ROTO O CON TRES DE DIFERENCIA AL ABRIR EL TRAMO, LA RAMA NO SE COBRA
        # (incidencia 1079, Juárez en 1551021: tramo 83-89 con 3-0, gol en la
        # ventana por el 3-1 del 89' y sin clase; disciplinas 3 y 24), con la
        # misma clase que la ventana del bloque
        if gc >= 3 or abs(gf - gc) >= 3:
            tramo["clase"] = "roto" if gc >= 3 else "rama_abandonada"
            tramo["cobrable"] = False
        # …y el que cierra el tramo con un penal o un autogol tampoco (1271,
        # disciplina 24 v0.1.25): no es la vía de la rama
        elif en_ventana and concedio and all(_otra_via(g) for g in concedio):
            tramo["clase"] = "otra_via"
            tramo["cobrable"] = False
        # el régimen lo define el MARCADOR: una roja que corta el tramo (y la que
        # después iguala el número) no abre uno nuevo (incidencia 943: tras la
        # roja de Antonini se volvía a medir un se_rompe ya cumplido)
        if resuelta and resuelta != rama_marcador:
            resuelta = None
        # roto (3 recibidos) o con 3 de diferencia, la rama ya no se juega
        # (disciplinas 3 y 24); y el tramo que abre un gol del añadido final
        # dura segundos: no pone a prueba la rama (incidencias 693 y 692)
        sin_prueba = gc >= 3 or abs(gf - gc) >= 3 or (abre_anadido and i == len(eventos) and inicio >= 90)
        # UN TRAMO DENTRO DEL AÑADIDO DURA SEGUNDOS (incidencia 745: Lebrijana
        # 45-45, Los Chankas 90-90 entre la roja del 92 y el gol del 98): abre y
        # cierra en el mismo añadido, no pone a prueba la rama
        if abre_anadido and fin == inicio and i < len(eventos) and eventos[i][4].get("enAnadido"):
            sin_prueba = True
            tramo["enElAnadido"] = True
        if rama in RAMAS_DESENLACE and resuelta != rama and not sin_prueba \
                and (lo is None or _rama_empuja(rama, lo)):
            d = desenlace_del_tramo(lo, eventos[i] if i < len(eventos) else None, foco, gf, gc, con_defecto,
                                    desde=inicio)
            if d:
                tramo["desenlace"] = d
                if d.get("observado") in ("se_rompe", "rescata"):
                    resuelta = rama
        if roja_propia is not None or roja_rival is not None:
            tramo["numerico"] = ("inferioridad" if propias > ajenas else
                                 "superioridad" if ajenas > propias else "paridad")
            if roja_propia is not None:
                tramo["rojaPropia"] = roja_propia
            if roja_rival is not None:
                tramo["rojaRival"] = roja_rival
            # LA CUENTA DE JUGADORES, no solo el signo (1078: con la segunda
            # roja de Sarmiento al 90' quedó con 9 y el tramo decía lo mismo
            # que con 10)
            tramo["enCancha"] = {"foco": 11 - propias, "rival": 11 - ajenas}
            if rama in ("siExpulsion", "siExpulsionRival"):
                tramo["ramaMarcador"] = rama_marcador
        out.append(tramo)
        if i < len(eventos):
            e = eventos[i][4]
            if eventos[i][3] == "roja":
                if e["lado"] == foco:
                    propias += 1
                    roja_propia = roja_propia if roja_propia is not None else reloj(e)
                    if propias == ajenas + 1:
                        inferior_desde = reloj(e)
                else:
                    ajenas += 1
                    roja_rival = roja_rival if roja_rival is not None else reloj(e)
                inicio, abre_anadido, inicio_txt = reloj(e), bool(e.get("enAnadido")), texto_min(e)
                continue
            if estado in ("ganando", "perdiendo"):
                previo = estado
            gf, gc = gf + (e["lado"] == foco), gc + (e["lado"] != foco)
            inicio, abre_anadido, inicio_txt = reloj(e), bool(e.get("enAnadido")), texto_min(e)
            ultimo_gol = inicio
    return out


# TDE v0.1.24 (disciplina 65): las ramas del que persigue declaran su desenlace
# (la regla de cuáles empujan vive en parte.rama_empuja: recibo y veredicto)
RAMAS_DESENLACE = ("siRecibePrimero", "siLeEmpatan", "siIguala")


def _rama_empuja(rama: str, lo: dict) -> bool:
    from backend.analisis.parte import rama_empuja
    return rama_empuja(rama, lo)
ISE_RAMA_SE_ROMPE = 7.0
# LA LECTURA POR DEFECTO NO SE COBRA HACIA ATRÁS (27/10/2026, Chapecoense 2-1
# Fluminense, parte del 24/10): el defecto por ISE de rama nació con la
# v0.1.24 (merge del 26/10 a las 03:59 UTC). Un parte creado antes no podía
# saberlo: su desenlace por defecto sale «no evaluable», como la 44a en los
# partes de la caída de Railway. Lo DECLARADO se mide siempre.
DESENLACE_DEFECTO_DESDE = "2026-10-26 04:00:00"


# TDE v0.1.25 (01/11/2026, aprobada por el usuario): el corte en 7 no separó
# —220 tramos, remontó el 39 % con ISE de rama ≥ 7 y el 41 % con < 7— y el
# defecto `se_rompe` se retira: desde acá la lectura por defecto es `abierto`
# con cualquier ISE, que no se cobra. Los partes de la v0.1.24 se cobran con su
# regla (una regla no se cobra hacia atrás, ni hacia adelante).
DESENLACE_ABIERTO_DESDE = "2026-11-01 06:00:00"


def regla_desenlace_vigente(creado_en: str | None) -> bool:
    t = str(creado_en or "").replace("T", " ")[:19]
    return not t or t >= DESENLACE_DEFECTO_DESDE


def regimen_desenlace(creado_en: str | None):
    """Con qué regla se cobra el desenlace POR DEFECTO de un parte: False
    (anterior a la v0.1.24: no evaluable), True (v0.1.24: ISE de rama ≥ 7 →
    `se_rompe`) o "abierto" (v0.1.25 en adelante, y sin fecha)."""
    t = str(creado_en or "").replace("T", " ")[:19]
    if not t or t >= DESENLACE_ABIERTO_DESDE:
        return "abierto"
    return regla_desenlace_vigente(creado_en)


# EL DESENLACE CONDICIONADO SE LEE CON SU CONDICIÓN (28/12/2026, incidencia
# 1627, Genk–Lommel 0-1: el parte escribió «rescata» para Genk «si recibe antes
# del 70' con cambios por hacer»; recibió al 74' y el objetivo lo cobraba como
# «rescata» no cumplido). TDE-D65-banco-condicionado: el banco ofensivo se
# escribe como hecho condicionado y, si el gol llega después, la lectura es
# `abierto`, que no se cobra. El minuto sale del texto del parte, no de un
# número de la app.
_CONDICION_MINUTO = re.compile(r"\bsi\b[^.;]{0,60}?\bantes\s+del?\s+(?:minuto\s+|min\.?\s*)?(\d{2,3})(?!\d)",
                               re.IGNORECASE)


def condicion_de_minuto(texto: str | None) -> int | None:
    """El NN de un «si … antes del NN» escrito en `porqueDesenlace`, o None."""
    m = _CONDICION_MINUTO.search(str(texto or ""))
    n = int(m.group(1)) if m else None
    return n if n is not None and 1 <= n <= 120 else None


def desenlace_del_tramo(lo: dict | None, evento: tuple | None, foco: str,
                        gf: int | None = None, gc: int | None = None, con_defecto: bool = True,
                        desde: int | None = None) -> dict | None:
    """Cómo terminó el régimen de una rama del que persigue, contra lo leído.

    Lo observado lo da el evento que CIERRA el tramo: un gol del rival es
    `se_rompe` (concedió otro antes de igualar), uno propio es `rescata`
    (igualó o volvió a ponerse adelante), el final sin goles es `sin_mas_goles`
    y una roja no cierra el régimen por el marcador (`null`: cambió el número,
    disciplina 16). Lo declarado es el `desenlace` de la rama o, si no vino, la
    lectura por defecto de su ISE (≥ 7 → `se_rompe`, si no `abierto`; desde la
    v0.1.25, `con_defecto="abierto"`: siempre `abierto`), dicha como
    `defecto`. `abierto` no se cobra."""
    if not isinstance(lo, dict):
        return None
    declarado = lo.get("desenlace") or None
    defecto = None
    ise = lo.get("iseRama")
    if isinstance(ise, (int, float)):
        defecto = ("abierto" if con_defecto == "abierto" or ise < ISE_RAMA_SE_ROMPE else "se_rompe")
    if not declarado and not defecto:
        return None
    if evento is None:
        observado = "sin_mas_goles"
    elif evento[3] != "gol":
        observado = None
    elif evento[4]["lado"] != foco:
        observado = "se_rompe"
    elif gf is not None and gc is not None and gf + 1 < gc:
        # UN DESCUENTO NO RESCATA (incidencia 710, Los Chankas 1-4 al 90+2):
        # rescatar es igualar o volver adelante; el régimen sigue abierto
        observado = None
    else:
        observado = "rescata"
    lectura = declarado or defecto
    # la condición escrita del desenlace declarado: el tramo que abre en el NN o
    # después queda fuera de ella y se lee `abierto` (TDE-D65-banco-condicionado)
    antes_de = condicion_de_minuto(lo.get("porqueDesenlace")) if declarado in ("se_rompe", "rescata") else None
    fuera_de_condicion = antes_de is not None and desde is not None and desde >= antes_de
    if fuera_de_condicion:
        lectura = "abierto"
    cumplido = None if lectura == "abierto" or observado is None else observado == lectura
    # EL DESENLACE QUE CIERRA UN PENAL O UN AUTOGOL ES POR OTRA VÍA (17/11/2026,
    # incidencia 1436, Grau: siLeEmpatan salía `se_rompe` por el penal del
    # 90+14). TDE, «cumplido por otra vía»: marcar `porOtraVia` sin cobrarlo ni
    # a favor ni en contra del hecho (aprobado y pendiente de la app); la misma
    # vía que ya no cobra la ventana (1271, disciplina 24)
    por_otra_via = bool(evento is not None and evento[3] == "gol" and observado in ("se_rompe", "rescata")
                        and _otra_via(evento[4]))
    if por_otra_via:
        cumplido = None
    out = {"declarado": declarado, "defecto": defecto, "lectura": lectura, "deDefecto": not declarado,
           "observado": observado, "cumplido": cumplido, "iseRama": ise,
           "porque": lo.get("porqueDesenlace") or ""}
    if por_otra_via:
        out["porOtraVia"] = "penal" if evento[4].get("penal") else "autogol"
    if antes_de is not None and desde is not None:
        out["condicion"] = {"antesDe": antes_de, "abrioEn": desde, "cumplida": not fuera_de_condicion}
    if not declarado and not con_defecto:
        out["cumplido"] = None
        out["noEvaluable"] = ("el parte es anterior a la lectura por defecto (TDE v0.1.24, 26/10/2026): "
                              "no se le cobra")
    return out


def anadido_del_cierre(goles: list[dict], rojas: list[dict] | None, foco: str) -> dict:
    """TDE v0.1.23 (cambio 6): lo que pasó en el AÑADIDO de cada tiempo, para
    el foco. No es una ventana modal (el 75-90 estricto no se toca): es la
    casilla que dice si un gol o una roja del descuento cambió el tramo final.
    14 de 151 goles concedidos del 22-24/10 cayeron ahí."""
    if not foco:
        return {}
    ev = [g for g in goles if g.get("enAnadido")]
    rj = [r for r in rojas or [] if r.get("enAnadido")]
    return {"concedidos": [g["minuto"] for g in ev if g["lado"] != foco],
            "marcados": [g["minuto"] for g in ev if g["lado"] == foco],
            "rojas": [{"minuto": r["minuto"], "propia": r["lado"] == foco} for r in rj],
            "cambioElTramo": bool(ev or rj)}


def declarado_ok(reasig: dict) -> bool:
    return all(r in (reasig or {}) for r in ("siMarcaPrimero", "siRecibePrimero"))


# ── el reventón, comprobado ─────────────────────────────────────────────────
#
# El parte trae, por lado, la burbuja abierta y su riesgo (`reventonCalculado`,
# docs/REVENTON.md). Eso se recalcula al leer, así que después del partido ya
# no dice lo que decía antes: el «declarado» de acá se reconstruye con la
# vista «al día del partido» (§9: historia ESTRICTAMENTE anterior al fixture y
# el fixture como próximo), que es la misma construcción anti-hindsight del
# backtest y da exactamente los números que el parte mostraba antes del pitazo.
# Lo observado sale de la K fusionada de ESE partido, con la misma función que
# detecta los reventones en la historia (`burbuja.episodios`): si el fixture
# figura como el que cerró la burbuja, reventó; si no, siguió.
#
# Lo que esto NO dice: si Cowork leyó bien. Un riesgo alto que revienta no es
# «acierto» y uno bajo que revienta no es «fallo» —el riesgo es una tasa, no
# un pronóstico—; por eso acá no hay veredicto, hay observación, y la tasa se
# arma en las lecciones sobre los casos ciegos, contra la del backtest.

def reventon_objetivo(fixture_id: int, fx, declarado_1x2: str = "") -> dict:
    """Por lado: la burbuja total tal como estaba ANTES del partido (signo, K,
    racha, riesgo, extremo) y si ese partido la reventó. `comprobable` es
    False cuando el pipeline aún no calculó la constante del partido; sin
    burbuja abierta antes no hay nada que observar (`sinBurbuja`).

    Y, por lado, si el 1X2 declarado FUE A FAVOR de la racha o en contra
    (`pronosticoVsRacha`) y, cuando el riesgo era alto, si el pronóstico lo
    respetó (`respetoRiesgo`). Es lo que hace medible la pregunta que importa:
    ¿el Brier es mejor cuando Cowork le hace caso al riesgo que cuando no?"""
    out = {"nota": ("declarado = la burbuja total con la historia anterior al partido (vista "
                    "«al día del partido», §9 de docs/REVENTON.md); observado = si la K "
                    "fusionada de ESTE partido cerró la burbuja. Es observación, no veredicto: "
                    "el riesgo es una tasa, y la tasa se compara con la del backtest en las lecciones. "
                    "pronosticoVsRacha = si el 1X2 declarado apostó a que la racha SIGUE (aFavor) "
                    "o se corta (enContra); respetoRiesgo solo se juzga con riesgo alto o muy alto")}
    fecha = str(fx["date"])
    gl, gv = fx["g_local"], fx["g_visita"]
    lados = (("a", fx["home_team_id"], fx["away_team_id"], fx["away_name"], "L", gl, gv),
             ("b", fx["away_team_id"], fx["home_team_id"], fx["home_name"], "V", gv, gl))
    for lado, tid, rid, rival, cond, gf, gc in lados:
        try:
            out[lado] = _reventon_lado(fixture_id, fecha, tid, rid, rival, cond, gf, gc)
        except Exception as e:  # noqa: BLE001 — se declara, no tumba el veredicto
            out[lado] = {"comprobable": False, "sinBurbuja": False, "declarado": None,
                         "observado": None, "nota": f"no se pudo calcular: {e}"}
        out[lado].update(pronostico_vs_racha(lado, out[lado].get("declarado"), declarado_1x2))
    return out


# LAS OTRAS BURBUJAS, DESPUÉS DEL PARTIDO (usuario, 17/10/2026: «un 0 a 2 para
# alguien que al menos marca gol de local debe ser entendible y rastreable»).
# Se reconstruyen las destacadas con la historia ESTRICTAMENTE anterior al
# fixture (la misma vista del parte) y se mira si el marcador las cortó. Un
# corte de una burbuja grande o en su récord queda `porExplicar`: como el
# récord no se corta más que lo normal (REVENTON §15), algo lo causó, y quien
# cierra el caso lo escribe en `porLado.*.cortes` con un mecanismo de la lista
# cerrada del estudio de reventones. Observación, sin acierto ni tasa.
POR_EXPLICAR_DESDE = 5


def familias_objetivo(fx) -> dict:
    out = {"nota": ("las burbujas de doble oportunidad, márgenes y goles destacadas ANTES del partido "
                    "(vista «al día del partido») y cuáles cortó este marcador; `porExplicar` = grande o en "
                    "su récord, y rara para su frecuencia (una sequía habitual no pide causa): el corte tiene una causa que va en porLado.*.cortes (mecanismo de la lista "
                    "del estudio de reventones). Observación, sin tasa")}
    fecha = str(fx["date"])
    lados = (("a", fx["home_team_id"], fx["home_name"], "L", fx["g_local"], fx["g_visita"]),
             ("b", fx["away_team_id"], fx["away_name"], "V", fx["g_visita"], fx["g_local"]))
    for lado, tid, nombre, cond, gf, gc in lados:
        try:
            out[lado] = _familias_lado(tid, nombre, cond, fecha, int(gf), int(gc))
        except Exception as e:  # noqa: BLE001 — se declara, no tumba el veredicto
            out[lado] = {"cortadas": [], "siguieron": 0, "nota": f"no se pudo calcular: {e}"}
    return out


def _familias_lado(tid: int, nombre: str, cond: str, fecha: str, gf: int, gc: int) -> dict:
    from backend.analisis import familias
    from backend.app import constantes_de
    from backend.backtest_familias import FAMILIAS
    previas = list(reversed(constantes_de(tid, 500, antes=fecha)))
    desc = familias.describir(previas, cond, nombre)
    cortadas, siguieron = [], 0
    for f in desc["familias"]:
        if not f["destacada"]:
            continue
        if bool(FAMILIAS[f["familia"]](gf, gc)) == f["valor"]:
            siguieron += 1
            continue
        cortadas.append({
            "familia": f["familia"], "ambito": f["ambito"], "partidos": f["partidos"],
            "record": f["record"], "cuidado": f["cuidado"], "improbable": f["improbable"], "antes": f["texto"],
            # grande Y rara para el equipo (24/10/2026, incidencia 450): cortar una sequía
            # que su frecuencia hace habitual no pide causa
            "porExplicar": f["cuidado"] or (f["partidos"] >= POR_EXPLICAR_DESDE and f["improbable"]),
        })
    return {"cortadas": cortadas, "siguieron": siguieron,
            "porExplicar": sum(1 for c in cortadas if c["porExplicar"])}


def pronostico_vs_racha(lado: str, declarado: dict | None, unxdos: str) -> dict:
    """¿El 1X2 declarado apostó a que la racha de este lado SIGUE o se corta?

    Una burbuja «+» es una racha de resultados por encima del nivel (el equipo
    viene ganando más de lo que le toca); «−», por debajo. Seguir la racha es
    pronosticar que el equipo gana con «+» o pierde con «−»; ir en contra, lo
    opuesto; el empate es neutro. Sin 1X2 declarado no hay nada que juzgar.

    `respetoRiesgo` se juzga SOLO con riesgo alto o muy alto: ahí «no seguir
    la racha» es lo que el protocolo pide (prompt v2.5, lecturaSad.reventon).
    Con riesgo bajo o medio seguirla no es un error, así que queda en None,
    no en False: un None es «no aplica», no «falló».
    """
    if not declarado or not unxdos or unxdos not in ("local", "empate", "visita"):
        return {"pronosticoVsRacha": None, "respetoRiesgo": None}
    signo = declarado.get("signo")
    if unxdos == "empate":
        vs = "neutro"
    else:
        gana = (unxdos == "local") if lado == "a" else (unxdos == "visita")
        sigue = gana if signo == "+" else (not gana)
        vs = "aFavor" if sigue else "enContra"
    nivel = (declarado.get("riesgo") or {}).get("nivel") or ""
    respeto = (vs != "aFavor") if nivel in ("alto", "muy alto") else None
    return {"pronosticoVsRacha": vs, "respetoRiesgo": respeto}


def observado_por_marcador(declarado: dict, gf, gc) -> dict | None:
    """Si la burbuja total reventó, leído del marcador. Después de un partido la
    K total es positiva si el equipo ganó, 0 si empató y negativa si perdió
    (MOTOR_SAD_EXTRACCION §3.3, la misma regla con la que se juzga la espina):
    una burbuja + sigue solo si gana y una − solo si pierde. La K exacta la da
    el pipeline cuando corre; esto evita cerrar el veredicto sin la observación
    (incidencias 100 y 373: en Champions la constante tardaba más de 6 h)."""
    if gf is None or gc is None or declarado.get("signo") not in ("+", "-"):
        return None
    gana, pierde = int(gf) > int(gc), int(gf) < int(gc)
    sigue = gana if declarado["signo"] == "+" else pierde
    return {
        "revento": not sigue, "kDespues": None,
        "signoDespues": "+" if gana else "-" if pierde else "0",
        "kPico": declarado.get("k") if not sigue else None,
        "partidos": declarado.get("partidos") if not sigue else (declarado.get("partidos") or 0) + 1,
        "fuente": "marcador",
    }


def _reventon_lado(fixture_id: int, fecha: str, tid: int, rid: int, rival: str, cond: str,
                   gf=None, gc=None) -> dict:
    from backend.analisis import burbuja
    from backend.app import constantes_de, niveles_de
    # antes del partido: estrictamente anterior (la constante del partido lleva su misma fecha)
    previas = list(reversed(constantes_de(tid, 500, antes=fecha)))
    nv, nr = niveles_de(tid, 1, antes=fecha), niveles_de(rid, 1, antes=fecha)
    prox = {"fixtureId": fixture_id, "fecha": fecha[:10], "rivalId": rid, "rival": rival,
            "condicion": cond, "nivelRival": nr[0]["nivel"] if nr else 1.0}
    fams = burbuja.analizar(previas, equipo_id=tid, nivel=nv[0]["nivel"] if nv else 0.5,
                            bin_=nv[0]["bin"] if nv else 0, proximo=prox, plantilla=None,
                            hoy=fecha[:10])["familias"]
    pre = fams["total"]
    # LA K DE LA CONDICIÓN DE ESE DÍA, del MISMO cálculo: la espina leída con
    # guía de la condición se mide con esta tarjeta (Monza 4-0 Cagliari). Antes
    # se rehacía el reventón entero por caso y Aprendizaje tardaba 25 s (20/10)
    fc = fams.get("local" if cond == "L" else "visita") or {}
    condicion = {"actual": fc.get("actual"), "riesgo": {"nivel": (fc.get("riesgo") or {}).get("nivel")},
                 "espinaTarjeta": burbuja.espina_tarjeta((fc.get("actual") or {}).get("signo"),
                                                         (fc.get("riesgo") or {}).get("movimiento"))}
    actual = pre.get("actual")
    if not actual:
        return {"comprobable": False, "sinBurbuja": True, "declarado": None, "observado": None,
                "condicion": condicion,
                "nota": "sin burbuja abierta antes del partido: no había nada que reventar"}
    riesgo = pre.get("riesgo") or {}
    declarado = {
        "signo": actual["signo"], "k": actual["k"], "partidos": actual["partidos"],
        "riesgo": {"nivel": riesgo.get("nivel", "sin base"), "puntos": riesgo.get("puntos", 0)},
        "rivalTramo": (pre.get("rival") or {}).get("tramo"),
        "extremo": bool((pre.get("extremo") or {}).get("activo")),
    }
    # después: la constante de ESTE partido, si el pipeline ya la calculó
    hasta_hoy = list(reversed(constantes_de(tid, 500, hasta=fecha)))
    fila = next((f for f in hasta_hoy if f["fixtureId"] == fixture_id), None)
    if not fila:
        obs = observado_por_marcador(declarado, gf, gc)
        if obs:
            return {"comprobable": True, "sinBurbuja": False, "declarado": declarado, "observado": obs,
                    "condicion": condicion,
                    "nota": ("reventó" if obs["revento"] else "siguió")
                            + " (leído del marcador: la K del partido todavía no la calculó el pipeline; "
                              "la K exacta llega cuando corra, y el resultado no cambia)"}
        return {"comprobable": False, "sinBurbuja": False, "declarado": declarado, "observado": None,
                "condicion": condicion,
                "nota": "el pipeline todavía no calculó la constante de este partido: "
                        "corre `python -m backend.ingesta.pipeline` y vuelve a leer"}
    cerrados, abierta, _n = burbuja.episodios(hasta_hoy, "total")
    cerro = next((r for r in cerrados if r["fixtureId"] == fixture_id), None)
    k_despues = float(fila["fusion"]["k"])
    revento = cerro is not None
    return {
        "comprobable": True, "sinBurbuja": False,
        "declarado": declarado, "condicion": condicion,
        "observado": {
            "revento": revento,
            "kDespues": burbuja._r2(k_despues),
            "signoDespues": "+" if k_despues > 0 else "-" if k_despues < 0 else "0",
            "kPico": cerro["kPico"] if cerro else None,
            "partidos": cerro["partidos"] if cerro else (abierta or {}).get("partidos"),
        },
        "nota": (f"reventó: la burbuja {declarado['signo']} de {declarado['partidos']} partidos "
                 f"(K {declarado['k']:+.2f}) cerró con este partido"
                 if revento else
                 f"siguió: la burbuja {declarado['signo']} llega a "
                 f"{(abierta or {}).get('partidos', '?')} partidos (K {k_despues:+.2f})"),
    }
