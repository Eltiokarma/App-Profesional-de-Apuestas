# El formato de los skills nuevos (DEUDA 51, etapa 2)

Cada skill vive en `.claude/skills/<skill>/` y tiene cinco archivos. El test
`backend/test_reglas_skills.py` comprueba este formato contra los inventarios de
`inventario/`.

```
.claude/skills/<skill>/
  SKILL.md         frontmatter + método en prosa corta que cita ids + la lista de principios
  reglas.yaml      principios y fichas (lo único que el analista consulta por id)
  calculos.md      lo que calcula el backend: id, qué es, dónde vive (función o endpoint)
  HISTORIAL.md     versiones, casos fundadores, reglas retiradas con su motivo; NO se carga
  candidatos.yaml  candidatos abiertos (no son regla); solo si el skill tiene
```

## SKILL.md

```
---
name: <skill>
description: <una o dos oraciones: qué hace y cuándo se usa>
---
```

Desde la etapa 4 (15/12/2026) el frontmatter no lleva
`disable-model-invocation`: la corrida carga estos skills por su nombre, sin
prefijo, y nunca los `anthropic-skills:*` de la cuenta, que son la versión vieja.

El cuerpo lleva tres partes:

- **Qué es el skill**, en un párrafo.
- **Los principios**: sus ids y una línea cada uno. El texto entero está en `reglas.yaml`.
- **El método**: pasos numerados en prosa corta. Cada paso nombra las fichas por id, como
  `TDE-D65-desenlace`, y no repite su texto.

El cuerpo no lleva marcas de versión del tipo «v1.8», «desde la v0.1.20» o «(nuevo)». Pesa
como máximo 10.000 caracteres.

## reglas.yaml

```yaml
skill: teorema-del-echado
principios:
  - id: TDE-P-...
    texto: una o dos oraciones
    origen: [ids del inventario que resume]
fichas:
  - id: TDE-D65-desenlace          # estable; se conserva el id del inventario
    titulo: frase corta
    regla: 2-3 oraciones, como máximo 600 caracteres
    aplica_cuando: la condición que la dispara, en palabras
    disparo: siempre | dato | parte
    dato_disparo: qué dato del expediente o qué campo del parte la dispara (si no es siempre)
    se_escribe_en: el campo del parte donde se cumple (o «prosa: <campo>»)
    verifica: recibo | recibo_posible | dato | criterio
    chequeo: el código del recibo o el chequeo propuesto (si verifica es recibo o recibo_posible)
    ejemplo: un caso real, con partido y fecha cuando lo hay
    contraejemplo: un caso en que NO aplica o se aplicó mal (null si no hay)
    va_con: [ids]
    cede_ante: [ids]
    origen: [ids del inventario fundidos en esta ficha; incluye el propio]
    campo_nuevo: el campo del parte que falta (solo si el inventario lo marcó NUEVO)
```

Las reglas de edición son las del punto 51 y el test las hace cumplir:

- Una regla por ficha.
- Ampliar una regla es editar su `aplica_cuando`, no agregar una ficha.
- El campo `regla` no lleva marcas de versión y pesa como máximo 600 caracteres.
- Los ids no se repiten, y `va_con` y `cede_ante` apuntan a ids que existen.
- Una lección `mal_aplicada` no cambia el texto de la ficha: va a un campo, a un dato o al
  recibo.

## Trazabilidad con el inventario

Cada id de los inventarios de su skill tiene que aparecer en la carpeta del skill:

| Tipo en el inventario | Dónde va |
|---|---|
| `ficha` | como `id` o en `origen` de una ficha de `reglas.yaml` |
| `principio` | como `id` o en `origen` de un principio |
| `metodo` | en `SKILL.md` |
| `calculo` | en `calculos.md` |
| `historial` y `retirar` | en `HISTORIAL.md` |

Una entrada que cambia de destino por una decisión de `DECISIONES_FABLE.md` (por ejemplo,
una ficha que se retira) va al destino nuevo, y `HISTORIAL.md` cita el número de la
decisión. Toda entrada con `ancla` del inventario tiene que terminar en una ficha o en un
principio, nunca solo en el historial.
