# Encargo: inventario de las reglas de un skill (etapa 1, DEUDA 51)

Repo: /home/user/App-Profesional-de-Apuestas, en SOLO LECTURA. No edites el repo,
no hagas commits y no llames a la API. Escribe todo en español.

## Para qué sirve

Los skills del sistema SAD se van a reorganizar. Hoy son documentos largos donde
la regla vigente, su caso, su fecha y su versión van mezclados. Nadie lee las
reglas enteras, y el veredicto juzga sin leerlas. Lee primero el punto 51 de
`docs/DEUDA.md`: tiene el diagnóstico y la forma nueva.

La forma nueva tiene cuatro piezas:

- **Método** (`SKILL.md`): prosa corta, en el orden en que se trabaja. Nombra las
  reglas por su id; no las enuncia.
- **Principios**: 8 a 10 por skill, al frente. Valen en cualquier partido y no
  tienen disparador.
- **Fichas** (`reglas.yaml`): cada obligación del tipo «si pasa X, escribe Y».
- **Historial**: casos, versiones y mediciones. El analista no lo carga.

Tu trabajo es el INVENTARIO de tu fuente. Cada regla vigente recibe un id y un
destino. **No cambies ninguna regla ni ningún número.** Puedes condensar el texto,
pero si al condensar cambia el sentido, anótalo en `duda`. Una regla que no
encuentres no existe para el inventario: no inventes ninguna.

## Qué es una «regla»

Es toda instrucción vigente que cambia lo que el analista escribe o cómo lo
decide: obligaciones, prohibiciones, umbrales, definiciones operativas, alertas
con su condición, pasos de cálculo y plantillas de campos.

No son reglas, y van a historial:

- los casos de ejemplo (más allá de un ejemplo y un contraejemplo por ficha);
- las marcas «NUEVO vX»;
- los changelogs;
- las mediciones que justifican una regla.

Las reglas «SUSPENDIDAS» o reemplazadas se inventarían con `tipo: retirar` y
su motivo.

## Formato de salida

Escribe dos archivos en `/tmp/claude-0/s/572338141272/scratchpad/inv/`.

### 1. `inventario_<parte>.json`

Es una lista. Cada entrada es un objeto con estas claves:

| Clave | Contenido |
|---|---|
| `id` | Estable, con la forma `PREFIJO-sección-slug`: `TDE-D65-desenlace`, `DTP-M3-seguro`, `EFE-F3-cubierta`, `SAD-1.6-espina-hecho`. Usa el prefijo que te doy. |
| `origen` | Archivo, sección y líneas de hoy (`SKILL.md:414-433`). |
| `titulo` | Una línea. |
| `tipo` | `metodo` · `principio` · `ficha` · `calculo` (tabla o fórmula que el backend podría calcular o que va a una referencia) · `retirar` · `historial`. |
| `regla` | La regla en 1 a 3 oraciones completas, sin casos ni versiones. Para `metodo`, el paso en una línea. |
| `aplica_cuando` | El disparador en palabras. |
| `disparo` | `siempre` · `dato` (lo puede saber el backend antes: once oficial, llave, copa, línea nueva, cuotas…) · `parte` (depende de lo que el parte ya dice) · `null`. |
| `dato_disparo` | Si el disparo es `dato`, qué dato lo decide. |
| `se_escribe_en` | El campo del parte donde se ve que se cumplió. Usa el campo real si existe (busca en `docs/openapi.yaml` y `backend/analisis/parte.py`). Si no existe, «NUEVO: …». Si no tiene campo, «prosa: …». |
| `verifica` | `recibo` (ya hay un chequeo en código) · `recibo_posible` (se podría comprobar de forma determinista) · `dato` (el backend debería entregarlo calculado) · `criterio`. |
| `chequeo_recibo` | El código del aviso existente en `backend/analisis/parte.py` si lo hay, y si es `tipo: dato` o bloquea. |
| `ejemplo` | Un caso real del texto, en una línea. |
| `contraejemplo` | Un caso de borde del texto, en una línea. |
| `va_con` | Ids relacionados. |
| `cede_ante` | Ids que mandan sobre esta. |
| `ancla` | La frase de `scripts/nucleo_reglas.json` que corresponde, si la hay. |
| `chars_hoy` | Caracteres que ocupa hoy, contando los casos. |
| `chars_ficha` | Caracteres estimados de la ficha nueva. |
| `lecciones` | De `inv/lecciones_<skill>.json`, si el grupo corresponde: `{grupo, sostuvo, mal_aplicada, regla_fallo}`. |
| `duplicada_en` | Otras copias de la regla que veas (`docs/COWORK.md`, otro skill…). |
| `duda` | Contradicciones, sentido dudoso, regla dispersa en varios lugares. |
| `motivo_retiro` | Si el tipo es `retirar`. |

### 2. `resumen_<parte>.md`

Máximo 10 KB, con esto:

- **Conteo.** Por tipo, `chars_hoy` totales, y `chars_ficha` más método y principios estimados.
- **El método propuesto.** El esqueleto de los pasos en orden, con los ids que cada paso nombra.
- **Los principios propuestos**, con su id.
- **Reglas en conflicto, duplicadas, dispersas o que solo viven en una referencia o en el historial.**
- **Cuáles conviene que verifique la máquina** (recibo o dato), ordenadas por las lecciones mal aplicadas.
- **Preguntas para el usuario.**

Al terminar, verifica con python que el JSON carga, que los ids son únicos y que
cada frase ancla de tu skill en `scripts/nucleo_reglas.json` aparece en alguna
entrada. Responde en 150 palabras como máximo: conteo por tipo, chars de hoy
contra los estimados, y los 3 hallazgos principales.
