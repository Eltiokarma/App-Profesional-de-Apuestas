"""Lo que el recibo verifica de las fichas de los skills (DEUDA 51, etapa 3).

El inventario de la reorganización (docs/revisiones/reorganizacion_skills_2026-12-15/
inventario/resumen_sad.md y resumen_efe.md, «Qué conviene que verifique la
máquina») ordenó por lecciones mal aplicadas las reglas de sad-analysis y del
EFE que hoy nadie comprueba al depositar. Este módulo las comprueba.

Cada aviso es TIPO DATO: va a `faltan` del recibo con su `codigo` y la `ficha`
de `reglas.yaml` que lo pide, y nunca rechaza un campo ni tumba el depósito.
El parte entra igual; el aviso dice qué falta mientras todavía se puede
arreglar sin mirar el resultado.

Las funciones de cada regla son PURAS (reciben lo que necesitan y devuelven
la lista de avisos) para poder probarlas sin base; `al_depositar` y
`tras_leer` buscan los datos (acotado, cuotas, banco, once) y las llaman.

Desde el 02/01/2027 (DEUDA 55) también EMPATE-LE-SIRVE, LINEA-NUEVA-DE-GATILLO
y GOLEADOR-SIN-DECLARAR, aprobados por el usuario tras leer las lecciones.

FUERA, a propósito (DEUDA 51): la espina de sad-analysis (1.6) y el TDE 65.
No se miden todavía, así que no se chequean.
"""
import re

from backend import identidad as _identidad

LADOS = ("a", "b")
CLAVES_1X2 = ("local", "empate", "visita")

# ── utilidades ──────────────────────────────────────────────────────────────


def _txt(v) -> str:
    return v.strip() if isinstance(v, str) else ""


def _aviso(codigo: str, ficha: str, bloque: str, costara: str, como: str, **extra) -> dict:
    return {"bloque": bloque, "codigo": codigo, "ficha": ficha, "tipo": "dato",
            "costara": costara, "comoSeArregla": como, **extra}


def elegido(probs: dict) -> str | None:
    """El resultado elegido del 1X2 (el más probable); None sin 1X2 o con dos
    empatados arriba (ese caso ya lo pide `faltan` en parte.py)."""
    vals = {k: probs.get(k) for k in CLAVES_1X2 if isinstance(probs.get(k), (int, float))}
    if len(vals) < 3 or not sum(vals.values()):
        return None
    top = max(vals.values())
    arriba = [k for k, v in vals.items() if v == top]
    return arriba[0] if len(arriba) == 1 else None


_MARCADOR = re.compile(r"(\d+)\s*[-–:]\s*(\d+)")


def marcador(texto) -> tuple[int, int] | None:
    """El PRIMER N-N del marcador declarado (local-visita), como el veredicto."""
    m = _MARCADOR.search(_txt(texto))
    return (int(m.group(1)), int(m.group(2))) if m else None


def _texto_de(obj) -> str:
    """Todo el texto de un objeto del parte, plano, para buscar palabras."""
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        return "\n".join(_texto_de(v) for v in obj.values())
    if isinstance(obj, list):
        return "\n".join(_texto_de(v) for v in obj)
    return ""


def _plano(t: str) -> str:
    return _identidad.plano(t or "")


# ── sad-analysis · 1 · el descarte (SAD-6B-descarte) ───────────────────────


def aviso_descarte(pron: dict) -> list[dict]:
    """Con 1X2 declarado, `pronostico.descarte` lleva la frase que sostiene el
    resultado descartado (el menos probable, lo calcula la app)."""
    probs = (pron or {}).get("probabilidades") or {}
    if not any(isinstance(probs.get(k), (int, float)) and probs.get(k) for k in CLAVES_1X2):
        return []
    if _txt((pron or {}).get("descarte")):
        return []
    return [_aviso(
        "DESCARTE-SIN-FRASE", "SAD-6B-descarte", "pronostico.descarte",
        "el 1X2 está y el descarte no tiene frase: el resultado descartado lo calcula la app (el menos "
        "probable), pero nadie escribió qué hecho de este partido lo sostiene, y el veredicto no tiene "
        "contra qué juzgar el descarte",
        '"descarte": "<el resultado menos probable> no sale: <un hecho de ESTE partido>" — si la lectura '
        "excluye otro resultado que el menos probable, mové el número o escribí los dos")]


# ── sad-analysis · 2 · el marcador (SAD-3.5, SAD-6C-fuera-acotado, SAD-1.6h) ─

# las palabras con que un falsador nombra una vía de gol (SAD-6C-fuera-acotado)
_VIA = re.compile(
    r"\b(via|vias|pelota parada|balon parado|corner|corners|tiro libre|penal|penales|penalti|cabeza|cabezazo|"
    r"aereo|aerea|centro|centros|de contra|contragolpe|contraataque|transicion|transiciones|segunda jugada|"
    r"rebote|rechace|error|banda|carril|desborde|suplente|banco|robo|presion alta|media distancia|"
    r"juego abierto)\b")


def avisos_marcador(pron: dict, acotado: dict | None, lectura: dict | None) -> list[dict]:
    """El marcador declarado contra el acotado y contra el elegido del 1X2."""
    pron = pron or {}
    m = marcador(pron.get("marcador"))
    if not m:
        return []
    out = []
    lectura_txt = _plano(_texto_de(lectura or {}))
    # (a) fuera de los cuatro del acotado sin la vía en el falsador
    marcs = ((acotado or {}).get("marcadorAcotado") or {}).get("marcadores") or []
    if marcs and not (acotado or {}).get("sinDato"):
        texto = f"{m[0]}-{m[1]}"
        legit_ventana = bool((acotado or {}).get("porVentana")) and "ventana" in lectura_txt
        if texto not in marcs and not legit_ventana and not _VIA.search(_plano(_txt(pron.get("falsador")))):
            out.append(_aviso(
                "MARCADOR-FUERA-ACOTADO", "SAD-6C-fuera-acotado", "pronostico.falsador",
                f"el marcador declarado {texto} sale del acotado ({' · '.join(marcs)}) y el falsador no nombra "
                "la vía de gol que lo saca de ahí: el veredicto no va a poder decir si salir fue un hecho del "
                "partido o una sensación (SAD-3.5-dentro-acotado)",
                "o el marcador vuelve a uno de los cuatro del acotado, o la lectura escribe el hecho de ESTE "
                "partido que lo saca (con su fuente) y el falsador nombra la vía (pelota parada, transición, "
                "el banco…)", marcador=texto, acotado=list(marcs)))
    # (b) el ganador del marcador contra el elegido del 1X2
    ele = elegido(pron.get("probabilidades") or {})
    if ele:
        gana = "local" if m[0] > m[1] else "visita" if m[1] > m[0] else "empate"
        uxd = _plano(_txt(((lectura or {}).get("unXDos") or {}).get("texto")))
        if gana != ele and "marcador" not in uxd:
            out.append(_aviso(
                "MARCADOR-CONTRA-1X2", "SAD-1.6h-marcador-1x2", "pronostico.marcador",
                f"el marcador {m[0]}-{m[1]} da {gana} y el 1X2 elige {ele}: el parte dice dos cosas y la "
                "lectura no dice cuál manda",
                "que el marcador lo gane el elegido, o que la lectura del 1X2 (`lecturaSad.unXDos.texto`) "
                "diga cuál de los dos manda (el marcador o el 1X2) y por qué",
                marcador=f"{m[0]}-{m[1]}", elegido=ele))
    return out


# ── sad-analysis · 3 · el falsador (SAD-6C-*) ──────────────────────────────

_ETIQ = re.compile(r"\(\s*(1\s*x\s*2|marcador)\s*\)", re.I)
_SEPARA = re.compile(r"\n+|;|\s·\s|•|\s\|\s")
# dos condiciones atadas en una cláusula (SAD-6C-2-una-condicion): «… y si …»,
# «… y además …», «… y también …», «… y a la vez …»
_A_Y_B = re.compile(r"\by\s+(si|ademas|tambien|a la vez|al mismo tiempo|encima)\b")
# volumen: no separa el resultado (SAD-6C-no-volumen, SAD-6C-1-ficha)
_VOLUMEN = re.compile(r"\b(xg|xga|goles esperados|remate|remates|tiro|tiros|posesion)\b")
# LA PELOTA PARADA NO ES VOLUMEN (20/12/2026, incidencia 1613, Nottingham
# Forest–Everton 1557525 y Arsenal–Manchester United 1557517: «gol de tiro
# libre» sonaba como remates y el subagente reescribía «falta directa» para
# callarlo). Un tiro libre, de esquina o penal es la VÍA de gol que la ficha
# pide nombrar: se saca antes de buscar el volumen
_PELOTA_PARADA = re.compile(r"\b(?:tiros?|remates?)\s+(?:libres?|de\s+esquina|penal(?:es)?|de\s+penal(?:es|ti|tis)?)\b")


def clausulas(falsador: str) -> list[dict]:
    """Las cláusulas del falsador con su etiqueta: [{texto, etiqueta}] con
    etiqueta "1x2", "marcador" o None. Un renglón (o «;», «·») es una cláusula;
    un renglón con dos etiquetas se parte en cada una."""
    out = []
    for trozo in _SEPARA.split(falsador or ""):
        trozo = trozo.strip(" -–—*\t")
        if len(trozo) < 8:
            continue
        etiq = list(_ETIQ.finditer(trozo))
        if len(etiq) <= 1:
            partes = [trozo]
        elif etiq[0].start() <= 2:          # «(1X2) si …, (marcador) si …»: la etiqueta abre
            cortes = [e.start() for e in etiq] + [len(trozo)]
            partes = [trozo[cortes[i]:cortes[i + 1]] for i in range(len(etiq))]
        else:                                # «si … (1X2), si … (marcador)»: la etiqueta cierra
            cortes = [0] + [e.end() for e in etiq]
            partes = [trozo[cortes[i]:cortes[i + 1]] for i in range(len(etiq))]
            if trozo[cortes[-1]:].strip(" ,.;"):
                partes.append(trozo[cortes[-1]:])
        for p in partes:
            p = p.strip(" ,.;-–—")
            if len(p) < 8 or p.endswith(":"):
                continue
            e = _ETIQ.search(p)
            out.append({"texto": p, "etiqueta": (None if not e else
                                                 "1x2" if "1" in e.group(1) else "marcador")})
    return out


def avisos_falsador(pron: dict) -> list[dict]:
    fal = _txt((pron or {}).get("falsador"))
    if not fal:
        return []          # el falsador ausente ya lo pide parte.py
    cl = clausulas(fal)
    out = []
    sin = [c["texto"] for c in cl if not c["etiqueta"]]
    if sin:
        out.append(_aviso(
            "FALSADOR-SIN-ETIQUETA", "SAD-6C-5-que-refuta", "pronostico.falsador",
            f"{len(sin)} cláusula(s) del falsador no dicen qué refutan ({' | '.join(x[:80] for x in sin[:3])}): "
            "si suena, el veredicto no sabe si cae el 1X2 o solo el marcador",
            "cada cláusula en su renglón, con «(1X2)» si cae el pronóstico o «(marcador)» si cae el marcador "
            "o una rama", clausulas=sin[:6]))
    atadas = [c["texto"] for c in cl if _A_Y_B.search(_plano(c["texto"]))]
    if atadas:
        out.append(_aviso(
            "FALSADOR-A-Y-B", "SAD-6C-2-una-condicion", "pronostico.falsador",
            f"cláusula(s) con dos condiciones atadas por «y» ({' | '.join(x[:80] for x in atadas[:3])}): "
            "tienen que darse las dos para sonar y casi nunca suena (Xerez–Cádiz 1644386)",
            "una condición por cláusula: dos vías son dos renglones, cada uno con su etiqueta",
            clausulas=atadas[:6]))
    vol = [c["texto"] for c in cl if c["etiqueta"] == "1x2" and _VOLUMEN.search(_PELOTA_PARADA.sub(" ", _plano(c["texto"])))]
    if vol:
        out.append(_aviso(
            "FALSADOR-VOLUMEN-1X2", "SAD-6C-no-volumen", "pronostico.falsador",
            f"cláusula(s) «(1X2)» sobre volumen ({' | '.join(x[:80] for x in vol[:3])}): el xG, los remates "
            "o la posesión no separan el resultado (Sporting–Viseu: medía xG y no sonó con el favorito perdiendo)",
            "escribir la cláusula del 1X2 sobre la conversión o la vía de gol que la lectura da por cerrada "
            "(gol con minuto, autor, tipo); el volumen, si va, como «(marcador)» o fuera del falsador",
            clausulas=vol[:6]))
    return out


# ── sad-analysis · 4 · DIV-MOTOR-MERCADO y DC-TRAMPA (umbrales de la ficha) ─

# SAD-6A-div-motor-mercado: «mercado y motor se separan 20 puntos o más sobre el favorito»
DIV_MOTOR_MERCADO_PTS = 20.0
# SAD-2-dc-trampa: «la cuota de doble oportunidad del favorito (1X o X2) está por encima de 1,05»
DC_TRAMPA_CUOTA = 1.05


def aviso_div_motor_mercado(mercado: dict | None, motor: dict | None, parte: dict) -> list[dict]:
    """`mercado`: 1X2 sin margen en % ({local, empate, visita}); `motor`: el
    `unXDos` de /predicciones en %. Con la separación de la ficha sobre el
    favorito del mercado, el parte declara DIV-MOTOR-MERCADO con las dos cifras."""
    if not mercado or not motor or not all(isinstance(mercado.get(k), (int, float)) and
                                           isinstance(motor.get(k), (int, float)) for k in CLAVES_1X2):
        return []
    fav = max(("local", "visita"), key=lambda k: mercado[k])
    dif = float(mercado[fav]) - float(motor[fav])
    if abs(dif) < DIV_MOTOR_MERCADO_PTS:
        return []
    if any(_txt(a.get("codigo")).upper() == "DIV-MOTOR-MERCADO" for a in parte.get("alertas") or []
           if isinstance(a, dict)) or "DIV-MOTOR-MERCADO" in _texto_de(parte).upper():
        return []
    return [_aviso(
        "DIV-MOTOR-MERCADO", "SAD-6A-div-motor-mercado", "alertas",
        f"el mercado da al favorito ({fav}) {mercado[fav]:.0f} % y el motor {motor[fav]:.0f} % "
        f"({dif:+.0f} puntos): la separación pasa los {DIV_MOTOR_MERCADO_PTS:.0f} de la ficha y el parte no la "
        "declara. Documenta, no ordena apostar",
        'declarar {"codigo": "DIV-MOTOR-MERCADO", "equipo": "global", "tipo": "fecha", "detalle": "mercado '
        'NN % · motor NN % sobre <favorito>"} y nombrarla en el porqué del 1X2',
        favorito=fav, mercado=round(float(mercado[fav]), 1), motor=round(float(motor[fav]), 1))]


_DC_NOMBRA = re.compile(r"\b(doble oportunidad|dc trampa|1x|x2)\b")


def aviso_dc_trampa(mercado: dict | None, dc: dict | None, parte: dict) -> list[dict]:
    """`dc`: la cuota media de la doble oportunidad por selección ({"1X", "X2"});
    el favorito sale del 1X2 del mercado. Con la cuota del favorito sobre la
    de la ficha, la lectura del 1X2 la nombra."""
    if not mercado or not dc or not all(isinstance(mercado.get(k), (int, float)) for k in ("local", "visita")):
        return []
    fav = max(("local", "visita"), key=lambda k: mercado[k])
    sel = "1X" if fav == "local" else "X2"
    cuota = dc.get(sel)
    if not isinstance(cuota, (int, float)) or cuota <= DC_TRAMPA_CUOTA:
        return []
    lectura = _plano(_texto_de((parte.get("lecturaSad") or {})))
    if _DC_NOMBRA.search(lectura) or "DC-TRAMPA" in _texto_de(parte).upper():
        return []
    return [_aviso(
        "DC-TRAMPA", "SAD-2-dc-trampa", "lecturaSad.unXDos.texto",
        f"la doble oportunidad del favorito ({fav}, {sel}) paga {cuota:.2f}, sobre el {DC_TRAMPA_CUOTA:.2f} de la "
        "ficha, y la lectura del 1X2 no la nombra: con una K en techo amplifica que el favorito puede no ganar",
        f"nombrar en el porqué del 1X2 la doble oportunidad trampa ({sel} a {cuota:.2f}) y qué dice junto a la K",
        favorito=fav, seleccion=sel, cuota=round(float(cuota), 2))]


# ── EFE · 5 · EJE-DEBUTANTE sobre el once oficial (EFE-AL-EJE-DEBUTANTE) ────

_LINEA_PALABRAS = {
    "defensa": ("defensa", "zaga", "central", "centrales", "linea de fondo", "fondo", "lateral", "laterales",
                "dupla central", "pareja central"),
    "medio": ("medio", "mediocampo", "pivote", "doble pivote", "volante", "volantes", "eje", "mediocentro"),
}


def avisos_eje_once(parte: dict, parejas: dict, nombres: dict | None = None) -> list[dict]:
    """`parejas`: por lado, `parejasNuevas` corridas sobre el ONCE OFICIAL
    ([{linea, jugadores, vecesJuntos}]). Cada línea nueva que ninguna
    EJE-DEBUTANTE del parte nombra (por la línea o por un jugador) se avisa."""
    out = []
    declaradas = [a for a in parte.get("alertas") or [] if isinstance(a, dict)
                  and "EJE-DEBUTANTE" in _txt(a.get("codigo")).upper()]
    for lado in LADOS:
        ps = (parejas or {}).get(lado) or []
        if not ps:
            continue
        suyas = [a for a in declaradas if _txt(a.get("equipo")).lower() in (lado, "ambos", "global", "")]
        texto = "\n".join(_txt(a.get("detalle")) or _txt(a.get("texto")) for a in suyas)
        tplano = _plano(texto)
        sin = []
        for linea in sorted({p["linea"] for p in ps}):
            de_linea = [p for p in ps if p["linea"] == linea]
            jugadores = sorted({j for p in de_linea for j in p.get("jugadores") or []})
            por_linea = any(re.search(rf"\b{w}\b", tplano) for w in _LINEA_PALABRAS.get(linea, ()))
            por_nombre = any(_identidad.menciona(j, texto, nombre_suelto=True) for j in jugadores)
            if suyas and (por_linea or por_nombre):
                continue
            sin.append({"linea": linea, "parejas": [" – ".join(p["jugadores"]) for p in de_linea][:6]})
        if not sin:
            continue
        quien = (nombres or {}).get(lado, lado)
        out.append(_aviso(
            "EJE-DEBUTANTE-SIN-DECLARAR", "EFE-AL-EJE-DEBUTANTE", "alertas",
            f"{quien}: el once oficial trae línea(s) nueva(s) que el parte no declara: "
            + "; ".join(f"{s['linea']} ({', '.join(s['parejas'])})" for s in sin)
            + " — parejas con como mucho un partido juntos de titulares (parejasNuevas sobre la hoja)",
            "declarar EJE-DEBUTANTE del lado sobre la línea que salió (la línea entera del grid, no la pareja "
            "que nombró la apertura) o decir con el grid por qué no aplica; en el rehacer, el DTP la baja como "
            "línea a vigilar", equipo=lado, lineas=sin))
    return out


# ── EFE · 6 · la nota de la F3 nombra la zona y quién la cubre ─────────────

_ZONA_PALABRAS = {
    "GK": ("gk", "arquero", "arco", "portero", "porteria"),
    "DEF": ("def", "defensa", "zaga", "central", "centrales", "lateral", "laterales", "linea de fondo"),
    "MID": ("mid", "medio", "mediocampo", "pivote", "volante", "volantes", "eje", "mediocentro"),
    "ATK": ("atk", "ataque", "delantera", "delantero", "delanteros", "extremo", "extremos", "punta", "9"),
}
_CUBRE = re.compile(r"\b(cubre|cubren|cubierta|cubierto|de oficio|reconvertid\w*|filial|recambio|reemplaz\w*|"
                    r"suple|suplente|en su lugar|entra|entraria|ocupa|sustitut\w*)\b")
_ZONA_DETALLE = re.compile(r"zona ([A-Z]{2,3}(?:/[A-Z]{2,3})*) en")
_F3 = re.compile(r"\bF3\b")


def _parrafos_f3(parte: dict, lado: str) -> list[str]:
    eq = (parte.get("equipos") or {}).get(lado) or {}
    fuentes = [b.get("nota") or "" for b in (eq.get("bloques") or {}).values() if isinstance(b, dict)]
    fuentes += [f"{_txt(s.get('supuesto'))} {_txt(s.get('efecto'))}" for s in eq.get("sensibilidad") or []
                if isinstance(s, dict)]
    fuentes += [_txt(a.get("detalle")) for a in parte.get("alertas") or [] if isinstance(a, dict)
                and _txt(a.get("equipo")).lower() in (lado, "ambos", "global", "")]
    fuentes.append(_txt(parte.get("notas")))
    fuentes += [_txt(d.get("cuerpo")) for d in parte.get("documentos") or [] if isinstance(d, dict)]
    return [p for f in fuentes for p in re.split(r"\n\s*\n|\n(?=\s*[-*#])", f or "") if _F3.search(p)]


def avisos_f3_nota(parte: dict, alertas: list[dict], nombres: dict | None = None) -> list[dict]:
    """`alertas`: las calculadas que el GET le pone al parte (alertasAlLeer).
    Por cada lado con F3, la nota que habla de la F3 nombra la zona y quién la
    cubre (de oficio, reconvertido, del filial o el recambio por su nombre)."""
    out = []
    for lado in LADOS:
        f3 = [a for a in alertas or [] if a.get("codigo") == "F3" and a.get("equipo") == lado]
        if not f3:
            continue
        eq = (parte.get("equipos") or {}).get(lado) or {}
        zonas = {z for a in f3 for m in _ZONA_DETALLE.finditer(_txt(a.get("detalle"))) for z in m.group(1).split("/")}
        zonas |= {(_txt(f.get("zona")) or "").upper() for f in eq.get("fuera") or []
                  if isinstance(f, dict) and (_txt(f.get("rol")).upper() == "TF") and _txt(f.get("zona"))}
        zonas &= set(_ZONA_PALABRAS)
        parrafos = _parrafos_f3(parte, lado)
        texto = "\n".join(parrafos)
        tplano = _plano(texto)
        palabras = [w for z in (zonas or _ZONA_PALABRAS) for w in _ZONA_PALABRAS[z]]
        con_zona = any(re.search(rf"\b{w}\b", tplano) for w in palabras)
        fuera = {_plano(_txt(f.get("nombre"))) for f in eq.get("fuera") or [] if isinstance(f, dict)}
        recambios = [_txt(j.get("nombre")) for j in eq.get("plantel") or [] if isinstance(j, dict)
                     and _txt(j.get("nombre")) and _plano(_txt(j.get("nombre"))) not in fuera]
        con_quien = bool(_CUBRE.search(tplano)) or any(_identidad.menciona(n, re.sub(r"\b[A-H]\d\w*\b", " ", texto)) for n in recambios)
        if parrafos and con_zona and con_quien:
            continue
        falta = ("la nota de la F3 no está (ningún párrafo del lado la nombra)" if not parrafos else
                 " y ".join(x for x, ok in (("la zona", con_zona), ("quién la cubre", con_quien)) if not ok))
        quien = (nombres or {}).get(lado, lado)
        out.append(_aviso(
            # EL LUGAR QUE EL AVISO PIDE TIENE QUE ACEPTARLO EL POST (19/12/2026,
            # incidencia 1595, Bournemouth–Coventry: decía `equipos.b.notas` y el
            # rehacer la mandó como lista y con clave «F», que el POST rechaza
            # —solo A-E—; la falta quedó abierta). La nota de la F3 va en la
            # letra del bloque donde pesa (B, la disponibilidad)
            "F3-NOTA-INCOMPLETA", "EFE-F3-quien-cubre", f"equipos.{lado}.notas.B",
            f"{quien} tiene F3{' (zona ' + '/'.join(sorted(zonas)) + ')' if zonas else ''} y falta {falta}: "
            "la F3 se lee por la zona que pierde, y una zona en rojo sin quien la cubre se lee como si faltara "
            "el equipo entero",
            f"una nota que diga «F3», la zona (GK/DEF/MID/ATK) y quién la cubre (de oficio, reconvertido, del "
            f"filial o el recambio por su nombre): en `equipos.{lado}.notas` con la letra de un bloque de la A a la "
            "E (la B, la disponibilidad; `notas` es un objeto y la «F» no es clave: el POST la rechaza), en "
            f"`equipos.{lado}.sensibilidad` o en `notas` del parte",
            equipo=lado, zonas=sorted(zonas)))
    return out


# ── EFE · 7 · B5 nombra el banco de `bancoProbable` ────────────────────────

_B5 = re.compile(r"B5\s*(?:[:=→(]|es|en)?\s*\(?\s*(✅|🔶|❌|sin dato)", re.I)


def b5_valor(nota: str) -> str | None:
    m = _B5.search((nota or "").replace("️", ""))
    return m.group(1).lower() if m else None


def avisos_b5(parte: dict, banco: dict | None, nombres: dict | None = None) -> list[dict]:
    """Con `bancoProbable` del lado (fuente probable u hoja), la nota del bloque B
    que puntúa B5 nombra a alguien de esa lista (EFE-B5-por-rol). Un B5 🔶 sin un
    solo nombre va a `sinDato` (EFE-B5-por-lo-que-entra)."""
    out = []
    for lado in LADOS:
        b = (((parte.get("equipos") or {}).get(lado) or {}).get("bloques") or {}).get("B") or {}
        if not b.get("declarado") or b.get("excluido") or "B5" in (b.get("sinDato") or []):
            continue
        lista = [x.get("nombre") or "" for x in ((banco or {}).get(lado) or {}).get("lista") or []
                 if isinstance(x, dict) and x.get("nombre")]
        if not lista:
            continue
        nota = b.get("nota") or ""
        # «B5 🔶: Torres…»: el código del indicador pegado al apellido pasaría por la
        # pila de otro en `menciona`; se saca antes de buscar
        sin_codigos = re.sub(r"\b[A-H]\d\b", " ", nota)
        if any(_identidad.menciona(n, sin_codigos, nombre_suelto=True) for n in lista):
            continue
        quien = (nombres or {}).get(lado, lado)
        fuente = ((banco or {}).get(lado) or {}).get("fuente") or "probable"
        muestra = ", ".join(lista[:6]) + ("…" if len(lista) > 6 else "")
        if b5_valor(nota) == "🔶":
            out.append(_aviso(
                "B5-AMBAR-SIN-NOMBRE", "EFE-B5-por-lo-que-entra", f"equipos.{lado}.bloques.B",
                f"{quien}: B5 🔶 sin nombrar a un suplente de impacto ({'la hoja' if fuente == 'hoja' else 'banco probable'}: "
                f"{muestra}). B5 lo baja la falta de un suplente con impacto documentado, no la cantidad de bajas",
                'o la nota B nombra quién entra y para qué (de `bancoProbable`), o B5 va a `"sinDato": ["B5"]`',
                equipo=lado, banco=lista[:6]))
        else:
            out.append(_aviso(
                "B5-SIN-BANCO", "EFE-B5-por-rol", f"equipos.{lado}.bloques.B",
                f"{quien}: la nota del bloque B no nombra a nadie de {'la hoja' if fuente == 'hoja' else 'banco probable'} "
                f"({muestra}): B5 se puntúa por rol, quién entra y para qué, y de esa lista toman el banco el DTP, "
                "el TDE y la palanca del reloj",
                "nombrar en la nota B, por rol, a quien puede entrar a cambiar el partido, tomado de `bancoProbable`",
                equipo=lado, banco=lista[:6]))
    return out


# ── EFE · 8 · el tope del bloque D con D3 ❌ (EFE-D3-tope) ──────────────────

# calculos.md de efe-clasificador: «si D3 es ❌, el bloque D no pasa de 2,5 sobre 4»
D3_TOPE = 2.5


def avisos_d3_tope(parte: dict, nombres: dict | None = None) -> list[dict]:
    from backend.analisis.parte import d3_de
    out = []
    for lado in LADOS:
        eq = (parte.get("equipos") or {}).get(lado) or {}
        d = (eq.get("bloques") or {}).get("D") or {}
        if not d.get("declarado") or d.get("excluido"):
            continue
        valor, fuente = d3_de(eq)
        if valor != "no" or float(d.get("score") or 0) <= D3_TOPE:
            continue
        quien = (nombres or {}).get(lado, lado)
        out.append(_aviso(
            "EFE-D3-TOPE", "EFE-D3-tope", f"equipos.{lado}.bloques.D",
            f"{quien}: D3 ❌ ({fuente}) y el bloque D en {d.get('score'):g}: con D3 ❌ el bloque D no pasa de "
            f"{D3_TOPE:g} sobre 4, sean cuales sean D1, D2 y D4",
            f"bajar D a {D3_TOPE:g} o menos, o revisar el D3 (✅ recupera, 🔶 reacciona sin sostener, ❌ no recupera)",
            equipo=lado, score=d.get("score")))
    return out


# ── TDE · 9 · «el empate le sirve» no es motivo para cerrarse (TDE-D44f) ────

_LE_SIRVE = re.compile(r"\b(?:empate|punto|igualdad|resultado|definicion|penales|prorroga)\b[^.;|]{0,45}?\ble (?:sirven?|alcanza|vale|conviene)\b"
                       r"|\bcon (?:el |un )?(?:empate|punto) le (?:sirve|alcanza)\b")
# lo que da vuelta el sentido en la misma frase: no le sirve, o dice que no es motivo
_NO_LE_SIRVE = re.compile(r"\b(?:no|ni|tampoco|menos)\b[^.;|]{0,12}\ble (?:sirve|alcanza|vale|conviene)\b"
                          r"|\ble (?:sirve|alcanza|vale|conviene) (?:menos|poco)\b"
                          r"|\bno (?:se|lo hace|la hace) (?:cierra|repliega|conforma|mete|sosten\w*)"
                          r"|\bno (?:es|hay|acepta|cuenta|vale)\b[^.;|]{0,40}\b(?:motivo|hecho)\b|\bsin (?:un )?hecho\b")
_SE_CIERRA = re.compile(r"\b(?:vuelve (?:a|al) (?:su |un )?(?:plan de )?(?:bloque|replegar|cerrar|esperar|\d-\d|plan)"
                        r"|se (?:cierra|repliega|conforma|mete|queda con el)|cierra|repliega|administra|"
                        r"sostiene el (?:punto|empate)|cuida(?:r)? el (?:punto|empate)|baja la exposicion|"
                        r"mete centrales|sin (?:empujar|volcarse))\b")
_SIGUE = re.compile(r"\b(?:sigue (?:empujando|cargando|atacando|buscando)|vuelve a (?:empujar|cargar|buscarlo|atacar)|"
                    r"vuelve a abrirse|mete atacantes)\b")
# el antecedente con nombre o fecha sí es motivo (TDE-D44b-antecedente-cinco)
_ANTECEDENTE = re.compile(r"\bcomo (?:el|ante|en|contra|hizo|con)\b|\bantecedente\b|\bya lo hizo\b")


def avisos_empate_le_sirve(parte: dict, nombres: dict | None = None) -> list[dict]:
    """Un equipo que se cierra después del empate «porque el punto le sirve»: la
    ficha lo excluye como motivo en `siIguala` y en `siLeEmpatan`."""
    out = []
    for b in ((parte.get("tde") or {}).get("bloques") or []):
        ramas = []
        for rama in ("siIguala", "siLeEmpatan"):
            r = (b.get("reasignacion") or {}).get(rama)
            # solo la rama que se cierra de verdad: SOB1 en 0 o tipología de echada.
            # Con SOB1 en 0,5 la nota duda y no afirma que sostiene el punto
            if not isinstance(r, dict) or not (r.get("sob1") == 0 or "ECHADA" in _txt(r.get("tipologia")).upper()):
                continue
            for campo in ("nota", "porqueDesenlace"):
                frases = re.split(r"(?<=[a-z)»])\.\s|;|\|", _plano_puntuado(r.get(campo)))
                for n, f in enumerate(frases):
                    if not _LE_SIRVE.search(f) or _NO_LE_SIRVE.search(f):
                        continue
                    junto = " ".join(frases[max(0, n - 1):n + 2])
                    if _NO_LE_SIRVE.search(junto) or _SIGUE.search(junto) or _ANTECEDENTE.search(junto):
                        continue
                    if _SE_CIERRA.search(junto) and rama not in ramas:
                        ramas.append(rama)
        if ramas:
            lado = b.get("equipo") or ""
            quien = (nombres or {}).get(lado, lado)
            out.append(_aviso(
                "EMPATE-LE-SIRVE", "TDE-D44f-si-iguala", f"tde.bloques[{lado}].reasignacion.{ramas[0]}",
                f"{quien}: {' y '.join(ramas)} dice que se cierra porque el empate le sirve, y eso no es motivo: "
                "en la cancha esos equipos siguieron empujando o recibieron el gol igual",
                "o la rama va por defecto («sigue empujando», con sus tres SOB), o nombra un antecedente de ESTE "
                "equipo con rival y fecha, sostenido por el bloque y con la pieza disponible hoy",
                equipo=lado, ramas=ramas))
    return out


def _plano_puntuado(t) -> str:
    """Minúsculas y sin acentos, CON la puntuación (la frase importa)."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", _txt(t).lower()) if unicodedata.category(c) != "Mn")


# ── EFE · 10 · la línea nueva no es la jugada del gol (EFE-AL-EJE-anuncia) ──

_LINEA_NUEVA = re.compile(r"\b(?:linea|pareja|zaga|dupla|pivote|centrales|defensa)\b[^.;,]{0,30}\b(?:nuev[ao]s?|"
                          r"inedit[ao]s?|debutantes?|estren\w*|sin partidos)\b"
                          r"|\b(?:pareja|zaga|dupla|linea)\b[^.;,]{0,20}\bde un partido\b|\beje[- ]debutante\b")


def avisos_linea_nueva(parte: dict, nombres: dict | None = None) -> list[dict]:
    """`matriz.{lado}.perder.gatillo` que pone la línea estrenada como la jugada
    del gol: EJE-DEBUTANTE anuncia volumen concedido, no el carril ni el gol."""
    out = []
    for lado in LADOS:
        g = (((parte.get("matriz") or {}).get(lado) or {}).get("perder") or {}).get("gatillo")
        m = _LINEA_NUEVA.search(_plano_puntuado(g))
        if not m:
            continue
        quien = (nombres or {}).get(lado, lado)
        out.append(_aviso(
            "LINEA-NUEVA-DE-GATILLO", "EFE-AL-EJE-anuncia", f"matriz.{lado}.perder.gatillo",
            f"{quien}: el gatillo de perder se apoya en que la línea es nueva («{m.group(0)}»), y eso anuncia "
            "más remates en contra, no por dónde llega el gol",
            "escribir la vía del rival que el DTP ya nombró (quién, por dónde y contra quién) sin apoyarla en que "
            "la línea es nueva; lo de la línea va a la caja como rango", equipo=lado))
    return out


# ── EFE · 11 · el goleador en la banca (EFEDASH-1-GOLEADOR-AL-BANCO) ────────


def avisos_goleador_banco(parte: dict, goleadores: dict, nombres: dict | None = None) -> list[dict]:
    """Con la hoja: el máximo goleador arranca en la banca y `alertas` no trae
    GOLEADOR-AL-BANCO de ese equipo. `goleadores` = {a|b: banco.goleador_al_banco}."""
    declaradas = {a.get("equipo") for a in parte.get("alertas") or []
                  if isinstance(a, dict) and str(a.get("codigo") or "").upper().startswith("GOLEADOR-AL-BANCO")}
    out = []
    for lado in LADOS:
        lista = goleadores.get(lado)
        if not lista or lado in declaradas:
            continue
        quien = (nombres or {}).get(lado, lado)
        txt = ", ".join(f"{g['nombre']} ({g['goles']} {'gol' if g['goles'] == 1 else 'goles'})" for g in lista)
        out.append(_aviso(
            "GOLEADOR-SIN-DECLARAR", "EFEDASH-1-GOLEADOR-AL-BANCO", "alertas",
            f"{quien}: su máximo goleador arranca en la banca de la hoja oficial, {txt}, y `alertas` no lo dice",
            f'agregar a `alertas` {{"codigo": "GOLEADOR-AL-BANCO", "equipo": "{lado}", "detalle": "<quién y quién '
            'juega en su lugar>"}: amplía el rango del pronóstico y no mueve su centro',
            equipo=lado, goleadores=lista))
    return out


# ── los datos y el orden ───────────────────────────────────────────────────


def _dc_cuotas(fixture_id: int) -> dict:
    """La cuota media de la doble oportunidad por selección, sin la que no cuadra
    con el 1X2 de su casa (la misma limpieza que /cuotas)."""
    from backend import db as saddb
    from backend.cuota_mercados import cuota_key, sin_dc_incoherente
    filas = saddb.query("sad", "SELECT bookmaker_name, bet_name, value, odd FROM odds WHERE fixture_id=? "
                               "AND odd IS NOT NULL AND (bet_name LIKE '%match winner%' OR bet_name LIKE "
                               "'%fulltime result%' OR bet_name LIKE '1x2' OR bet_name LIKE '%double chance%')",
                        (fixture_id,))
    fs = []
    for r in filas:
        k = cuota_key(r["bet_name"], r["value"])
        if k and k[0] in ("1x2", "dc"):
            fs.append({"casa": (r["bookmaker_name"] or "").strip().lower(), "mercado": k[0],
                       "seleccion": k[1], "cuota": float(r["odd"])})
    acc: dict[str, list[float]] = {}
    for f in sin_dc_incoherente(fs):
        if f["mercado"] == "dc" and f["cuota"] > 1:
            acc.setdefault(f["seleccion"], []).append(f["cuota"])
    return {k: sum(v) / len(v) for k, v in acc.items()}


def _parejas_once(fx) -> dict:
    """`parejasNuevas` sobre el once OFICIAL de cada lado, si ya está capturado."""
    from backend.analisis import dtp_cowork as _dtp
    from backend.ficha_tactica import tactica_de
    tac = tactica_de(fx["id"], fx["home_team_id"], fx["away_team_id"])
    ali = tac.get("alineaciones") or {}
    out = {}
    for lado, clave, tid in (("a", "local", fx["home_team_id"]), ("b", "visitante", fx["away_team_id"])):
        xi = (ali.get(clave) or {}).get("titulares") or []
        if len(xi) >= 11:
            out[lado] = _dtp._parejas_nuevas(tid, str(fx["date"]), xi)
    return out


def _goleadores_banco(fx) -> dict:
    """{a|b: los máximos goleadores en la banca de la hoja} (None sin once)."""
    from backend import db as saddb
    from backend.analisis.banco import goleador_al_banco
    fila = saddb.query_one("sad", "SELECT league_season FROM fixtures WHERE id=?", (fx["id"],))
    temporada = fila["league_season"] if fila else None
    out = {}
    for lado, tid in (("a", fx["home_team_id"]), ("b", fx["away_team_id"])):
        hoja = [dict(f) for f in saddb.query(
            "sad", "SELECT player_id, jugador, titular FROM alineaciones WHERE fixture_id=? AND team_id=?",
            (fx["id"], tid))]
        out[lado] = goleador_al_banco(tid, temporada, hoja)
    return out


def al_depositar(parte: dict, fx) -> list[dict]:
    """Los avisos que se calculan con el parte normalizado y la base, al
    depositar. Cada dato que falta apaga solo su chequeo: un aviso nunca
    tumba el depósito."""
    nombres = {"a": fx["home_name"], "b": fx["away_name"]}
    pron = parte.get("pronostico") or {}
    out = []
    out += aviso_descarte(pron)
    try:
        from backend.analisis.goles import acotar_fixture
        acotado = acotar_fixture(fx)
    except Exception:  # noqa: BLE001 — sin acotado no se mide el marcador contra él; el resto sigue
        acotado = None
    out += avisos_marcador(pron, acotado, parte.get("lecturaSad") or {})
    out += avisos_falsador(pron)
    # DIV-MOTOR-MERCADO y DC-TRAMPA leen la cuota: solo con el 1X2 ciego sellado,
    # para no abrirle la casa a Cowork por el recibo antes del sello
    try:
        from backend.analisis import ciego as _ciego
        sellado = _ciego.vigente(fx["id"]) is not None
    except Exception:  # noqa: BLE001 — sin saber si hay sello, la cuota no se muestra
        sellado = False
    if sellado:
        try:
            from backend.analisis.lecciones import cuotas_mercado
            m = cuotas_mercado([fx["id"]]).get(fx["id"])
            mercado = m["prob"] if m else None
        except Exception:  # noqa: BLE001 — sin cuotas no hay umbral que mirar
            mercado = None
        try:
            from backend.app import prediccion
            motor = (prediccion(fx["id"]) or {}).get("unXDos")
        except Exception:  # noqa: BLE001 — sin motor no hay divergencia que medir
            motor = None
        out += aviso_div_motor_mercado(mercado, motor, parte)
        try:
            dc = _dc_cuotas(fx["id"])
        except Exception:  # noqa: BLE001 — sin doble oportunidad no hay trampa que mirar
            dc = {}
        out += aviso_dc_trampa(mercado, dc, parte)
    try:
        out += avisos_eje_once(parte, _parejas_once(fx), nombres)
    except Exception:  # noqa: BLE001 — sin hoja legible no hay once contra qué cruzar
        pass
    try:
        from backend.analisis.banco import banco_probable
        banco = banco_probable(fx["id"]) or {}
    except Exception:  # noqa: BLE001 — sin la lista del banco no hay nombres que pedir
        banco = {}
    out += avisos_b5(parte, banco, nombres)
    out += avisos_d3_tope(parte, nombres)
    out += avisos_empate_le_sirve(parte, nombres)
    out += avisos_linea_nueva(parte, nombres)
    try:
        out += avisos_goleador_banco(parte, _goleadores_banco(fx), nombres)
    except Exception:  # noqa: BLE001 — sin hoja o sin goles de la temporada no hay goleador que mirar
        pass
    return out


def tras_leer(parte: dict, fx, alertas_al_leer: list[dict]) -> list[dict]:
    """Los avisos que dependen de las alertas que calcula la lectura (la F3)."""
    return avisos_f3_nota(parte, alertas_al_leer, {"a": fx["home_name"], "b": fx["away_name"]})
