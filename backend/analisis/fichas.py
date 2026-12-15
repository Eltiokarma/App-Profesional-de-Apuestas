"""Las fichas de los skills, para el backend (DEUDA 51, etapa 3).

Los skills viven en `.claude/skills/<skill>/reglas.yaml`, pero la imagen de
Railway solo lleva `backend/`. Por eso este módulo tiene dos mitades:

- **el generador** (`python -m backend.analisis.fichas --generar`): lee los
  `reglas.yaml` (necesita pyyaml, solo en desarrollo y en CI) y escribe
  `backend/analisis/fichas.json`, que sí viaja a producción;
- **el catálogo** (`catalogo()`, `ficha()`, `skill_de()`): lee ese JSON en
  runtime, sin pyyaml.

`backend/test_fichas.py` comprueba que el JSON está al día con los YAML: si
alguien edita una ficha y no regenera, la CI falla.

La gramática del disparo estructurado (`dispara`) vive en las fichas:

    dispara:
      alerta: [CODIGO, ...]      # el parte o el expediente trae esa alerta
      campo: [ruta.del.parte]    # el parte trae ese campo no vacío
      condicion: [nombre, ...]   # predicado del expediente (CONDICIONES)

Basta con que se cumpla una cosa de cualquiera de las tres listas. Una ficha
con `disparo: siempre` no lleva `dispara`.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from functools import lru_cache

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS_DIR = os.path.join(RAIZ, ".claude", "skills")
JSON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fichas.json")
SKILLS = ("teorema-del-echado", "diagnostico-tactico", "efe-clasificador", "sad-analysis", "veredicto-sad")
# Lo que viaja de cada ficha. El resto (origen, chequeo propuesto) queda en el YAML.
CAMPOS = ("id", "titulo", "regla", "aplica_cuando", "disparo", "dato_disparo", "dispara",
          "se_escribe_en", "verifica", "chequeo", "ejemplo", "contraejemplo",
          "va_con", "cede_ante", "campo_nuevo")


# ── el generador ──────────────────────────────────────────────────────────────
def generar() -> dict:
    import yaml  # solo en desarrollo y en CI

    salida = {"nota": "GENERADO por `python -m backend.analisis.fichas --generar` desde "
                      ".claude/skills/*/reglas.yaml. No se edita a mano.",
              "fuentes": {}, "skills": {}}
    for skill in SKILLS:
        p = os.path.join(SKILLS_DIR, skill, "reglas.yaml")
        crudo = open(p, encoding="utf-8").read()
        d = yaml.safe_load(crudo) or {}
        salida["fuentes"][skill] = hashlib.sha256(crudo.encode("utf-8")).hexdigest()
        salida["skills"][skill] = {
            "principios": [{"id": x["id"], "texto": x.get("texto")} for x in d.get("principios") or []],
            "fichas": [{k: f.get(k) for k in CAMPOS if f.get(k) is not None} for f in d.get("fichas") or []],
        }
    return salida


def escribir() -> None:
    with open(JSON_PATH, "w", encoding="utf-8") as fh:
        json.dump(generar(), fh, ensure_ascii=False, indent=1, sort_keys=False)
        fh.write("\n")


# ── el catálogo, en runtime ──────────────────────────────────────────────────
@lru_cache(maxsize=1)
def _datos() -> dict:
    with open(JSON_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def skills() -> tuple[str, ...]:
    return tuple(_datos()["skills"])


@lru_cache(maxsize=1)
def catalogo() -> dict[str, dict]:
    """id → ficha (con `skill` agregado). Principios incluidos, con `principio: True`."""
    todo: dict[str, dict] = {}
    for skill, d in _datos()["skills"].items():
        for p in d["principios"]:
            todo[p["id"]] = {**p, "skill": skill, "principio": True}
        for f in d["fichas"]:
            todo[f["id"]] = {**f, "skill": skill}
    return todo


def ficha(fid: str) -> dict | None:
    return catalogo().get(fid)


def skill_de(fid: str) -> str | None:
    f = ficha(fid)
    return f["skill"] if f else None


def ids_de(skill: str) -> list[str]:
    d = _datos()["skills"].get(skill) or {}
    return [p["id"] for p in d.get("principios", [])] + [f["id"] for f in d.get("fichas", [])]


if __name__ == "__main__":
    if "--generar" in sys.argv:
        escribir()
        n = sum(len(d["fichas"]) for d in _datos.__wrapped__()["skills"].values())
        print(f"fichas.json escrito: {n} fichas")
    else:
        print(__doc__)
