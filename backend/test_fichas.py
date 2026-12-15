"""El catálogo de fichas del backend está al día con los skills (DEUDA 51, etapa 3).

`backend/analisis/fichas.json` se genera de `.claude/skills/*/reglas.yaml`
porque la imagen de Railway solo lleva `backend/`. Si alguien edita una ficha
y no regenera, el backend juzgaría con reglas viejas: este test lo impide.

    python -m backend.analisis.fichas --generar   # después de editar un reglas.yaml
    python -m backend.test_fichas
"""
import sys

from backend.analisis import fichas

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def main():
    vivo = fichas.generar()
    guardado = fichas._datos()
    distintos = [s for s in vivo["fuentes"] if vivo["fuentes"][s] != guardado["fuentes"].get(s)]
    check("fichas.json está al día con los reglas.yaml (si no: python -m backend.analisis.fichas --generar)",
          not distintos and vivo["skills"] == guardado["skills"], distintos)
    cat = fichas.catalogo()
    check("el catálogo trae los cinco skills", set(fichas.skills()) == set(fichas.SKILLS), fichas.skills())
    check("cada id del catálogo tiene un solo dueño",
          len(cat) == sum(len(fichas.ids_de(s)) for s in fichas.skills()))
    check("una ficha se encuentra por id y sabe de qué skill es",
          fichas.skill_de("ENC-V-empate-tecnico") == "veredicto-sad")
    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
