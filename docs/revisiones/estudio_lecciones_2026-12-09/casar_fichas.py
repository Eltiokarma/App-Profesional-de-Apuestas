"""Las 3.208 lecciones del estudio del 09/12 llevadas a la ficha de hoy (02/01/2027).

El estudio nombró cada regla en texto libre («66 · vía del empate renglón por
renglón»); desde el 15/12 la lección cita un id. Esto casa un nombre con UNA
ficha por patrones, en orden, y lo que no casa claro queda FUERA: mejor una
ficha sin historial que una con el de otra.

    python docs/revisiones/estudio_lecciones_2026-12-09/casar_fichas.py copas.json

`copas.json`: lista de fixtures de copa nacional (no cuentan en ninguna métrica).
Escribe backend/analisis/historial_estudio.json, que sí viaja a producción.
"""
import collections
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(AQUI)))

PATRONES = {
    "sad-analysis": [
        (r"^hecho que depende del once|hecho del once oficial|hecho de la hoja oficial", "SAD-1.6g-once-oficial"),
        (r"^entrar", "SAD-6F-entrar"),
        (r"^descarte", "SAD-6B-descarte"),
        (r"^falsador", "SAD-6C-mecanismo"),
        (r"DC alineados|perfiles DC alineados", "SAD-1.6-espina-hecho-dc-alineados"),
        (r"premio al empate", "SAD-1.6-espina-hecho-eliminatoria"),
        (r"diferencia de nivel", "SAD-1.6-espina-hecho-nivel-a-favor"),
        (r"DT nuevo como hecho", "SAD-1.6-espina-hecho-dt-nuevo"),
        (r"«sigue» con hecho contra riesgo", "SAD-1.6i-riesgo-sigue-hecho"),
        (r"sin hecho contra riesgo|corte sin hecho con riesgo", "SAD-1.6g-extremo-sin-hecho"),
        (r"por prudencia", "SAD-1.6-nohecho-prudencia"),
        (r"contra la tarjeta débil|tarjeta débil, deciden", "SAD-1.6-p3-debil-skills"),
        (r"tarjeta fuerte", "SAD-1.6-p1-tarjeta-fuerte"),
        (r"contra la tarjeta con un hecho", "SAD-1.6c-contra-tarjeta-hecho"),
        (r"guía con T\.54", "SAD-1.6e-condicion-t54-escala"),
        (r"^regla e: K de condición", "SAD-1.6e-condicion-extremo"),
        (r"perfil DC de un lado", "SAD-1.6-nohecho-dc-un-lado"),
        (r"^DESCONFIAR", "SAD-1.7g-desconfiar"),
        (r"^K-EXTREMO", "SAD-1.7e-extremo"),
        (r"riesgo alto", "SAD-1.7a-freno-no-lado"),
        (r"^ESCALA-LIGAS", "SAD-1.7c-escala"),
        (r"^marcador con FAMILIA", "SAD-3.5-record-marcador"),
        (r"^FAMILIA-RECORD", "SAD-1.7d-familia-record"),
        (r"gol del débil", "SAD-3.5-gol-debil"),
        (r"dentro del acotado", "SAD-3.5-dentro-acotado"),
        (r"rama de goleada", "SAD-3.5-goleada-rama"),
        (r"margen apretado", "SAD-3.5-margen-apretado"),
        (r"^DIV-MOTOR", "SAD-6A-div-motor-mercado"),
        (r"^1X2.*mercado", "SAD-6B-favorito-mercado"),
    ],
    "efe-clasificador": [
        (r"EJE.*(condicional)", "EFE-AL-EJE-condicional"),
        (r"EJE.*(grid|línea entera|con el once)", "EFE-AL-EJE-grid"),
        (r"^EJE-DEBUTANTE$", "EFE-AL-EJE-anuncia"),
        (r"rehacer con el once.*(B5|H\))|rehacer con el once|recómputo", "EFE-F1-recomputo"),
        (r"F3.*(segunda línea|por banco|ATK cubierta)", "EFE-F3-segunda-linea"),
        (r"F3.*confianza en la K", "EFE-F3-otra-base"),
        (r"F3.*nombrar zona", "EFE-F3-quien-cubre"),
        (r"F3.*relevo con rodaje", "EFE-F3-cubierta-oficio"),
        (r"^F3", "EFE-F3-anuncia-zona"),
        (r"^B5", "EFE-B5-por-rol"),
        (r"arco sin dueño", "EFE-B6-arco-sin-dueno"),
        (r"^B6", "EFE-B6-continuidad-no-via"),
        (r"once alternativo", "EFE-F4-rama-calendario"),
        (r"COLAPSO", "EFE-AL-COLAPSO-cuando"),
        (r"^D3", "EFE-D3-niveles"),
        (r"^C4", "EFE-C4-condicion"),
        (r"caja de sensibilidad", "EFE-CAJA-sensibilidad"),
        (r"jerarquía de fuentes", "EFE-F1-jerarquia-fuentes"),
        (r"T\.54 heredado", "EFE-AL-T54-heredado"),
        (r"T\.54.*amplía", "EFE-AL-T54-serie-corta"),
        (r"T\.54.*D1|D1 condicionado", "EFE-F4-d1-condicionado"),
        (r"^T\.54", "EFE-AL-T54"),
        (r"^G-BLOQUE", "EFE-AL-G-BLOQUE"),
        (r"^FACTOR-X", "EFE-AL-FACTOR-X"),
        (r"^Brecha.*EMPATE", "EFE-PUNT-misma-base"),
        (r"^Brecha", "EFE-PUNT-brecha-ordena"),
        (r"^Bloque E", "EFE-E-condicion"),
        (r"candidatos al puesto", "EFE-F1-candidatos-puesto"),
    ],
    "diagnostico-tactico": [
        (r"rehacer tardío|once tardío", "DTP-M5-rehacer-tardio"),
        (r"^M5.*(no viaja)", "DTP-POS-referencia"),
        (r"^M5.*(conversión)", "DTP-M5-volumen-conversion"),
        (r"^M5.*penales", "DTP-M5-penales-xg"),
        (r"^M5.*(numérica)", "DTP-M5-rama-diferencia-numerica"),
        (r"^M5.*lo concedido", "DTP-M5-contra-lo-concedido"),
        (r"MECANISMO-ABIERTO.*sin mecánica", "DTP-MEC-sin-mecanica"),
        (r"^MECANISMO-ABIERTO", "DTP-MEC-efecto"),
        (r"ejecutor de penales", "DTP-M2-viasGol-renglon10-fuente"),
        (r"lista de penales", "DTP-M2-viasGol-renglon10-lista"),
        (r"cuánto concede", "DTP-M2-cuanto-concede"),
        (r"banco sin minuto", "DTP-M2-banco-sin-minuto"),
        (r"banco", "DTP-M2-viasGol-renglon9"),
        (r"^M3.*(rearm|queda atrás)", "DTP-M3-rearme"),
        (r"reconvertido.*ataca", "DTP-M1-reconvertido-ataca"),
        (r"renglón 6|llegada", "DTP-M2-viasGol-renglon6"),
        (r"renglón 7|media distancia", "DTP-M2-viasGol-renglon7"),
        (r"aérea", "DTP-M2-viasGol-renglon1"),
        (r"pelota sucia", "DTP-M2-viasGol-renglon8"),
        (r"error en la salida", "DTP-M2-viasGol-renglon4"),
        (r"pelota parada.*origen y lanzador", "DTP-M2-viasGol-renglon2-origen"),
        (r"pelota parada", "DTP-M2-viasGol-renglon2-materia"),
        (r"expulsión", "DTP-M1-via-expulsion"),
        (r"sobrevive a los cambios|tras los cambios", "DTP-M2-via-sobrevive-cambios"),
        (r"su contrario|menos favorable", "DTP-M2-condicion-contrario"),
        (r"quién remata|FAVORABLE apoyado", "DTP-M2-favorable-quien-remata"),
        (r"ceda no es señal", "DTP-M2-ceder-no-es-senal"),
        (r"vía entera", "DTP-M2-rama-cita-renglones"),
        (r"veredicto de rama|veredicto por rama", "DTP-M2-veredicto-ramas"),
        (r"ramas por número", "DTP-M2-rama-uno-menos"),
        (r"vida útil", "DTP-CHK-vida-util-techo"),
        (r"la 6 mide sostener", "DTP-CHK-p6-sostener-no-arranque"),
        (r"pregunta 6", "DTP-CHK-p6-tipo"),
        (r"perfil del rival|perfil con sede", "DTP-POS-perfil-rival"),
        (r"posesión por rama", "DTP-POS-ramas"),
        (r"dos variantes", "DTP-M1-dos-variantes"),
        (r"mismatch", "DTP-M2-mismatch-reconvertido"),
        (r"duelos por carril", "DTP-M2-carriles"),
        (r"^M4 · autopsia", "DTP-M4-autopsia"),
        (r"^M6", "DTP-M6-rotacion"),
        (r"dos capas", "DTP-M2-dos-capas"),
        (r"^M1.*(grid)", "DTP-M1-sistema-del-grid"),
    ],
    "teorema-del-echado": [
        (r"\b63\b", "TDE-D63-relevo-pieza"),
        (r"\b66\b.*vía del empate", "TDE-D66-via-empate-dtp"),
        (r"\b66\b.*banco", "TDE-D66-banco-rival-lista"),
        (r"\b66\b.*ventaja temprana", "TDE-D66-ventaja-temprana-tardia"),
        (r"\b61\b.*(no por)", "TDE-D61-cobro-por-salida"),
        (r"\b61\b.*(vía del gol|otra_via)", "TDE-D61-via-del-gol"),
        (r"\b61\b.*salida", "TDE-D61-salidas-rama"),
        (r"\b44 ?\(?a\)?", "TDE-D44a-empate-posterior"),
        (r"\b44 ?\(?f\)?", "TDE-D44f-si-iguala"),
        (r"\b44 ?\(?b\)?.*sigue atacando", "TDE-D44b-amenaza-no-pelota"),
        (r"\b44 ?\(?b\)?.*en su plan", "TDE-D44b-en-su-plan"),
        (r"\b44 ?\(?b\)?.*DTP", "TDE-D44b-rama-y-dtp"),
        (r"\b44 ?\(?b\)?.*antecedente", "TDE-D44b-antecedente-cinco"),
        (r"\b44 ?\(?b\)?.*(tipología|motivo)", "TDE-D44b-administra-no-defecto"),
        (r"\b44\b.*(campo|reasignación)", "TDE-D44-cinco-ramas"),
        (r"\b65\b.*banco.*condicionado", "TDE-D65-banco-condicionado"),
        (r"\b65\b.*(hecho)", "TDE-D65-hecho-del-partido"),
        (r"\b65\b.*(desenlace|abierto)", "TDE-D65-desenlace"),
        (r"\b18\b|^SOB1", "TDE-D18-sob1-necesidad"),
        (r"\b43\b", "TDE-D43-dual-anula"),
        (r"\b16\b.*S1|^S1", "TDE-D16-s1-titulares-base"),
        (r"\b16\b", "TDE-D16-expulsion-desdoble"),
        (r"\b23\b", "TDE-D23-anadido"),
        (r"^17\b|disciplina 17\b", "TDE-D17-acierto-no-testeado"),
        (r"\b50\b", "TDE-D50-relevancia-baja"),
        (r"rama abandonada", "TDE-D24-rama-abandonada"),
        (r"\b24\b.*ventana", "TDE-D37-ventana-via-que-manda"),
    ],
}


def casar(skill: str, nombre: str) -> str | None:
    for patron, ficha in PATRONES[skill]:
        if re.search(patron, nombre, re.I):
            return ficha
    return None


def main() -> None:
    copas = set(json.load(open(sys.argv[1], encoding="utf-8")))
    catalogo = json.load(open(os.path.join(RAIZ, "backend", "analisis", "fichas.json"), encoding="utf-8"))["skills"]
    por_id, total, fuera_copa, sin_casar = {}, 0, 0, collections.Counter()
    for skill, patrones in PATRONES.items():
        ids = {f["id"] for f in catalogo[skill]["fichas"]}
        malas = [i for _, i in patrones if i not in ids]
        assert not malas, malas
        for x in json.load(open(os.path.join(AQUI, f"clasif_{skill}.json"), encoding="utf-8")):
            total += 1
            if int(x["clave"].split(":")[0]) in copas:
                fuera_copa += 1
                continue
            i = casar(skill, x["regla"])
            if not i:
                sin_casar[skill] += 1
                continue
            c = por_id.setdefault(i, collections.Counter())
            c[x["clase"]] += 1
    salida = {
        "de": "docs/revisiones/estudio_lecciones_2026-12-09 (casar_fichas.py)",
        "desde": "2026-11-24", "hasta": "2026-12-08",
        "lecciones": total, "fueraPorCopa": fuera_copa, "sinCasar": dict(sin_casar),
        "porId": {i: dict(sorted(c.items())) for i, c in sorted(por_id.items())},
    }
    with open(os.path.join(RAIZ, "backend", "analisis", "historial_estudio.json"), "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
        f.write("\n")
    casadas = sum(sum(c.values()) for c in por_id.values())
    print(f"{total} lecciones · {fuera_copa} de copa · {casadas} casadas en {len(por_id)} fichas · sin casar {dict(sin_casar)}")


if __name__ == "__main__":
    main()
