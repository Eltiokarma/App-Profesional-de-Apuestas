# Cómo se repite la medición de la línea de base

Los scripts con que se midió `../LINEA_DE_BASE.md` (15/12/2026), para que la
etapa 5 mida igual. Corren contra la API de producción con el token acotado
(`SAD_API_BASE`, `SAD_TOKEN_COWORK`) y escriben en la carpeta donde se corren:
usá una del scratchpad, nunca el repo.

    cd <carpeta de trabajo>
    M=<repo>/docs/revisiones/reorganizacion_skills_2026-12-15/medicion
    export DESDE=2026-12-16 HASTA=2026-12-22
    python $M/listar.py      # ids.json, marcas.json, espejo.json, lecciones
    python $M/bajar.py       # partes/{id}.json
    python $M/cadenas.py     # cadenas/{equipo}.json (el recibo sellado en la apertura del DTP)
    python $M/cuotas.py      # cuotas/{id}.json (la casa del ciego)
    python $M/final.py       # salida.json con los mismos campos que LINEA_DE_BASE.json

`bajar.py`, `cadenas.py`, `cuotas.py` y `final.py` son los de la medición
original, sin cambios salvo la ventana por `DESDE`/`HASTA`. `listar.py`
reconstruye el paso que en la original se hizo a mano (sección 0 del documento).
La etapa 5 agrega lo que antes no existía: `fichasDisparadas` en el parte, la
lección con `reglaId` y `clase`, y los avisos del recibo por ficha.
