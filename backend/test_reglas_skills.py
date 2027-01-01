"""Las fichas de los skills — la guardia de DEUDA 51 (la reorganización de los skills).

Desde el 15/12/2026 cada skill del análisis vive en `.claude/skills/<skill>/` con
su método (`SKILL.md`), sus fichas (`reglas.yaml`), sus cálculos (`calculos.md`)
y su historia (`HISTORIAL.md`). Las reglas se escribían en prosa, crecían por
capas y vivían en seis copias, y una regla sin sitio no se cumplía ni se veía
que faltaba. Este test impide volver a eso:

1. el formato de `docs/revisiones/reorganizacion_skills_2026-12-15/FORMATO.md`:
   ids únicos, `disparo` y `verifica` de su lista, `va_con`/`cede_ante` a ids
   que existen, `regla` de 600 caracteres como máximo y sin marcas de versión,
   `SKILL.md` de 10.000 como máximo;
2. la trazabilidad con el inventario de la etapa 1: cada regla vigente tiene
   su destino, y ninguna ancla termina solo en el historial.

    python -m backend.test_reglas_skills            # todos
    python -m backend.test_reglas_skills sad-analysis
"""
import json
import os
import re
import sys

import yaml

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(RAIZ, "docs", "revisiones", "reorganizacion_skills_2026-12-15", "inventario")
SKILLS = {
    "teorema-del-echado": ["inventario_tde_skill.json", "inventario_tde_refs.json"],
    "diagnostico-tactico": ["inventario_dtp.json"],
    "efe-clasificador": ["inventario_efe.json"],
    "sad-analysis": ["inventario_sad.json"],
    "veredicto-sad": [],
}
DISPARO = {"siempre", "dato", "parte"}
VERIFICA = {"recibo", "recibo_posible", "dato", "criterio"}
TOPE_REGLA = 600
TOPE_SKILL = 10_000
# «v1.8», «v0.1.20», «(nuevo)», «desde la v…»: la versión va al HISTORIAL.
VERSION = re.compile(r"\bv\d+\.\d+|\(nuevo\)|\bdesde la v\d", re.I)
fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def leer(base, nombre):
    p = os.path.join(base, nombre)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def revisar(skill):
    base = os.path.join(RAIZ, ".claude", "skills", skill)
    check(f"{skill}: existe la carpeta del skill", os.path.isdir(base), base)
    if not os.path.isdir(base):
        return
    skill_md = leer(base, "SKILL.md") or ""
    calculos = leer(base, "calculos.md") or ""
    historial = leer(base, "HISTORIAL.md") or ""
    check(f"{skill}: tiene SKILL.md, reglas.yaml, calculos.md y HISTORIAL.md",
          all(leer(base, n) is not None for n in ("SKILL.md", "reglas.yaml", "calculos.md", "HISTORIAL.md")))
    check(f"{skill}: SKILL.md con frontmatter y name: {skill}",
          skill_md.startswith("---") and f"name: {skill}" in skill_md.split("---")[1] if skill_md.count("---") >= 2 else False)
    cuerpo = skill_md.split("---", 2)[2] if skill_md.count("---") >= 2 else skill_md
    check(f"{skill}: SKILL.md pesa {len(skill_md)} caracteres, debajo de {TOPE_SKILL}", len(skill_md) <= TOPE_SKILL, len(skill_md))
    check(f"{skill}: el método no trae marcas de versión", not VERSION.search(cuerpo),
          VERSION.findall(cuerpo)[:5])

    try:
        reglas = yaml.safe_load(leer(base, "reglas.yaml") or "") or {}
    except yaml.YAMLError as e:
        check(f"{skill}: reglas.yaml carga", False, str(e)[:200])
        return
    principios = reglas.get("principios") or []
    fichas = reglas.get("fichas") or []
    check(f"{skill}: reglas.yaml tiene principios (5-12) y fichas",
          5 <= len(principios) <= 12 and len(fichas) > 0, (len(principios), len(fichas)))
    ids = [x.get("id") for x in principios + fichas]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    check(f"{skill}: los ids no se repiten", not repetidos, repetidos[:10])
    todos = set(ids)

    malos = {"disparo": [], "verifica": [], "largo": [], "version": [], "refs": [], "vacios": []}
    for f in fichas:
        i = f.get("id")
        if f.get("disparo") not in DISPARO:
            malos["disparo"].append(i)
        if f.get("verifica") not in VERIFICA:
            malos["verifica"].append(i)
        regla = str(f.get("regla") or "")
        if len(regla) > TOPE_REGLA:
            malos["largo"].append((i, len(regla)))
        if VERSION.search(regla):
            malos["version"].append(i)
        if not regla.strip() or not str(f.get("aplica_cuando") or "").strip() or not str(f.get("se_escribe_en") or "").strip():
            malos["vacios"].append(i)
        for r in (f.get("va_con") or []) + (f.get("cede_ante") or []):
            if r not in todos:
                malos["refs"].append((i, r))
    check(f"{skill}: disparo es siempre, dato o parte", not malos["disparo"], malos["disparo"][:10])
    check(f"{skill}: verifica es recibo, recibo_posible, dato o criterio", not malos["verifica"], malos["verifica"][:10])
    check(f"{skill}: cada regla pesa {TOPE_REGLA} caracteres como máximo", not malos["largo"], malos["largo"][:10])
    check(f"{skill}: ninguna regla trae marcas de versión", not malos["version"], malos["version"][:10])
    check(f"{skill}: cada ficha dice la regla, cuándo aplica y dónde se escribe", not malos["vacios"], malos["vacios"][:10])
    check(f"{skill}: va_con y cede_ante apuntan a ids que existen", not malos["refs"], malos["refs"][:10])

    inventario = []
    for nombre in SKILLS[skill]:
        inventario += json.load(open(os.path.join(INV, nombre), encoding="utf-8"))
    if not inventario:
        return
    en_fichas = set()
    for x in fichas:
        en_fichas.add(x.get("id"))
        en_fichas.update(x.get("origen") or [])
    en_principios = set()
    for x in principios:
        en_principios.add(x.get("id"))
        en_principios.update(x.get("origen") or [])
    texto = "\n".join([skill_md, calculos, historial])
    sin_destino, ancla_fuera = [], []
    for e in inventario:
        i = e["id"]
        donde = i in en_fichas or i in en_principios or re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", texto)
        if not donde:
            sin_destino.append(i)
        if e.get("ancla") and i not in en_fichas and i not in en_principios:
            ancla_fuera.append(i)
    check(f"{skill}: las {len(inventario)} entradas del inventario tienen su destino",
          not sin_destino, f"{len(sin_destino)}: {sin_destino[:15]}")
    check(f"{skill}: toda ancla termina en una ficha o en un principio", not ancla_fuera, ancla_fuera)


def main():
    pedidos = sys.argv[1:] or list(SKILLS)
    for skill in pedidos:
        if skill not in SKILLS:
            check(f"{skill}: es un skill conocido", False, list(SKILLS))
            continue
        revisar(skill)
    if not sys.argv[1:]:
        dueno = {}
        repetidos = []
        for skill in SKILLS:
            p = os.path.join(RAIZ, ".claude", "skills", skill, "reglas.yaml")
            if not os.path.exists(p):
                continue
            d = yaml.safe_load(open(p, encoding="utf-8")) or {}
            for x in (d.get("principios") or []) + (d.get("fichas") or []):
                if x.get("id") in dueno:
                    repetidos.append((x.get("id"), dueno[x.get("id")], skill))
                dueno[x.get("id")] = skill
        check("un id no se repite entre skills (la lección cita un id y tiene un solo dueño)",
              not repetidos, repetidos[:10])
        # etapa 4: la corrida carga los skills del repo; el de la cuenta con el
        # mismo nombre es la versión vieja y cargar los dos mezcla reglas.
        viejos = []
        corrida = os.path.join(RAIZ, ".claude", "skills", "corrida-sad")
        for base, _, archivos in os.walk(corrida):
            for a in archivos:
                if a.endswith(".md"):
                    txt = open(os.path.join(base, a), encoding="utf-8").read()
                    viejos += [f"{a}: {m}" for m in re.findall(r"anthropic-skills:([\w-]+)", txt)]
        # 1631 (31/12/2026): encargo-historia.md mandaba cargar
        # `anthropic-skills:escribidor-escribano`, que no es del repo y que la
        # sesión de la rutina no tenía. Ningún archivo de la corrida nombra un
        # skill con ese prefijo; solo la prohibición `anthropic-skills:*`.
        check("la corrida no carga ningún skill de la cuenta (anthropic-skills:<nombre>)", not viejos, viejos[:10])
    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
