# Inventario EFE (efe-clasificador v1.12 + efe-dashboard v1.15)

Ninguna regla ni número cambió; lo condensado con riesgo de sentido va en `duda`.

## Conteo

| tipo | EFE | EFEDASH | chars hoy | chars estimados |
|---|---|---|---|---|
| ficha | 108 | 26 | 68.838 | 56.666 |
| calculo | 26 | 3 | 21.672 | 9.942 |
| metodo | 9 | 3 | 10.716 | 2.124 |
| principio | 10 | 0 | 3.444 | 1.872 |
| historial | 7 | 0 | 5.293 | 0 |
| retirar | 1 | 3 | 5.779 | 0 |
| **total** | **161** | **35** | **115.742** | **70.604** |

- Las tres fuentes suman 119.191 caracteres. El total de «hoy» cuenta dos veces las líneas que
  sirven a dos entradas (la tabla resumen de alertas, la ventana de C, `S:46`).
- Estimado nuevo: método ~1.500 + principios ~1.900 + fichas ~47.400 + cálculos/referencia
  ~8.900 en el clasificador. Al analista le llegarían el método, los principios y solo las fichas
  que dispara el expediente. 94 de las 163 fichas y cálculos tienen `disparo: dato` y 29
  `siempre`.

## Método propuesto (esqueleto)

1. **Insumo**: expediente (`f1`, `bancoProbable`, `dt`, calendario), después la prensa: DT de la
   semana, bajas y once probable (EFE-MET-2-investigar). Antes de puntuar se mira la categoría:
   EFEDASH-0bis-categoria, EFEDASH-0bis-fecha-1, EFE-AL-RKT2.
2. **DT y bloque A**: EFE-A-indicadores, EFE-A-banco-que-dirige, EFE-AL-T54 (en los dos lados),
   EFE-AL-T54B, de EFE-AL-T54-heredado a -serie-corta.
3. **Tabla F1**: EFE-F1-tabla, -decisivo, -candidatos-puesto, -rotables-rama, -nombrados-prosa;
   estado por fuentes (EFE-F1-jerarquia-fuentes, -fuentes-fecha, -api-nivel4, -roja-base,
   -amarillas, -convocatoria-prensa, -redaccion, -vuelta-agregador).
4. **Sin once**: EFE-F-sin-xi, EFE-F-xi-referencia (las ramas EFE-F-ramas-AB las calcula la
   app). Si el calendario es exigente o hay un hecho: EFE-F4-rama-calendario,
   -rama-dos-lados-copa, -rama-por-hecho, -rama-tres-cosas, -rotables-lineas,
   -contraargumento, EFE-F4-t54-nivel-c, EFE-F4-d1-condicionado.
5. **Bloques B-E**: B5 (EFE-B5-*), B6 (EFE-B6-*), EFE-B-desmantelado, EFE-C-excluir,
   EFE-C4-*, EFE-D3-* (con `d3`), EFE-D3-tope, EFE-E-*.
6. **F calculado → nota**: la app pone IP, zonas, F3 y F4. El analista escribe la lectura:
   EFE-F2b-recambio, -zona-rol, EFE-F3-genera, -mid-eje, -anuncia-zona, -cubierta-oficio,
   -segunda-linea, -quien-cubre, -rol-del-dia, -otra-base. Después F5: EFE-F5-factor-x y
   EFE-F5-barrido.
7. **Alertas**: GK-DOWNGRADE, GK-FALLA-ACTIVA, EJE-DEBUTANTE (EFE-AL-EJE-*), G-*, FACTOR-X.
   COLAPSO sale de `d3`.
8. **H y caja**: EFE-H1-perfil, -H2-indicadores, -H3-diagnostico, -H-caja-rama, -H-zona-critica,
   EFE-CAJA-sensibilidad.
9. **Cierre**: EFE-PUNT-misma-base, EFE-PUNT-brecha-ordena, EFE-IMP-tabla y EFE-DN-parrafo.
10. **Con el once oficial**: EFE-F1-orden-rehacer, -once-titulares-fila, -recomputo,
    -once-tardio, EFE-B6-rehace-con-once, EFE-AL-EJE-grid.

## Principios propuestos

EFE-P-pre-ciego · EFE-P-sin-dato · EFE-P-contradicciones · EFE-P-confianza-no-ganador ·
EFE-P-amplia-rango · EFE-P-continuidad-no-via · EFE-P-condicion · EFE-P-rol-temporada ·
EFE-P-once-manda · EFE-P-no-sobreescribir (candidato a retirar: viene de las planillas).
Cuatro de ellos juntan reglas dispersas; su `duda` dice de cuáles salen.

## Conflictos, copias y reglas dispersas

**Conflictos**
1. **Amarillas.** `encargo-partes.md:66-70` manda poner en `fuera` con estado *baja* la «roja o
   amarillas» de la base. La rúbrica v1.10 dice que el ciclo de amarillas es Duda
   (EFE-F1-amarillas).
2. **EJE-DEBUTANTE.** `COWORK.md:953-955` todavía dice que «baja al DTP como vía del rival»
   (v1.7). La v1.12 la sacó: la vía la fija el DTP.
3. **Recómputo.** `COWORK.md:980` conserva «con ≥ 3 titulares fijos rotados». Desde la v1.11
   B y F se recomputan siempre, y el 3 es solo el corte desde el que la app lo exige.
4. **COLAPSO.** El encargo agrega «solo si el rival con D3 superior va a seguir atacando». Ni la
   rúbrica ni la app tienen esa condición.
5. **B6 por lesión corta.** El párrafo de la v1.6 lo baja al DTP «como vía del rival»; la
   v1.10-v1.11 lo deja como «vía a vigilar». El texto viejo no se corrigió.
6. **F2b DEF.** La v1.8 dice que la zona DEF «se paga en la vía, no en el volumen»; la F3 DEF
   v1.10 corrigió ese «no el volumen». El párrafo de F2b quedó como estaba.
7. **Caja de sensibilidad.** Para el dashboard, el EFE va en dos extremos y nunca en el punto
   medio. Para el clasificador y la app, el sin dato sale del denominador y queda un solo
   porcentaje.
8. **G-CLÁSICO e IMP-tabla** hablan de «módulos emocionales», Fe Perdida y H2H. El dashboard
   v1.9 dice que esos módulos no existen en la app.
9. **Candidatos.** El clasificador los declara «NO aplicados»; el dashboard manda ejecutarlos y
   reportarlos.
10. **G-BLOQUE.** La rúbrica da 55-65' sin distinguir el bloque; el dashboard exige clasificarlo
    antes (improvisado o estructural), y en la corrida eso lo hace el DTP.
11. **Umbrales que la app aproxima**:
    - roles: rúbrica 80/50/20 % de titularidades; `rolSugerido`, 75/50/25 % de minutos;
    - arquero cubierto: rúbrica ≥ 15 partidos en la categoría; `gk_cubierta`, ≥ 1 titularidad;
    - empate técnico: la app pide brecha ≥ 5 y cuenta T.54-B como T.54; la rúbrica no dice
      ninguna de las dos cosas.
12. **T.54-B.** El texto de la alerta pide dos condiciones y los criterios piden cuatro.
    «T.54 estándar» y «T.54 pleno» no se distinguen en ningún lado.

**Copias**
- `docs/COWORK.md` §4 copia unas 15 reglas: DT, tabla F1, fuentes, T.54, calendario, brecha,
  D3, matriz, sin dato.
- `encargo-partes.md` copia sancionados, `bancoProbable` y COLAPSO.
- `corrida-sad/modos/rehacer.md` copia el orden del rehacer.
- `sad-analysis` 6-A y 6-B copian la palanca del banco, lo que amplía el rango y la
  disciplina 33.
- Hay una copia vieja del protocolo, **`backend/analisis/prompts/EFE_v1_5_prompt.md`**, que
  usa la vía API (`cliente.py`).

**Reglas que solo viven en el dashboard, que la corrida no carga**
- Disciplina de categoría y FECHA-1.
- «Once probable nivel C».
- GOLEADOR-AL-BANCO. sad-analysis lo usa sin definirlo.
- Interino promovido y T.54-E.
- E-CUARENTENA, que publica el porcentaje sobre 23 y sobre 17.
- TRAMO TRAMPA.
- COLAPSO POR VENTAJA PERDIDA. Además contradice la v1.6.
- GK-SIN-CATEGORÍA, K-INV y CRISIS-EX. Por el encargo («solo códigos que existen») hoy quedan
  fuera de la corrida.
- La banda de goleada del 8-15 %.
- En copa, la confianza baja un nivel más.

**Sin sitio en el parte** («NUEVO»)
- El estado «banco probable» de la F1: `plantel` va sin estado y `fuera` no tiene ese valor.
- El párrafo G3.
- La marca «XI NO CONFIRMADO».
- El origen de EJE-DEBUTANTE (`calculado` o `declarado`).
- La regla de la caja no está definida en el clasificador (EFE-CAJA-sensibilidad).

**Solo en el historial**: que «campeón consagrado» no abre la rama (decisión 3 de la v1.12) y
el pedido a la app de cargar todos los arqueros convocables.

**Pendientes de la app en la rúbrica**: aviso por nombre de la prosa sin fila F1, recambio por
zona, `parejasNuevas` sobre el once oficial, arquero del día.

## Qué conviene que verifique la máquina (por lecciones mal aplicadas)

| ficha | mal aplicada / falló | hoy | propuesta |
|---|---|---|---|
| EFE-AL-EJE-DEBUTANTE / -grid | 20 / 9 | `parejasNuevas` solo sobre el XI de referencia | **dato**: correrlo sobre el once oficial y avisar la línea nueva no declarada |
| EFE-F3-alerta | 19 / 8 | calculada | **recibo**: que la nota de la F3 nombre la zona y quién la cubre |
| EFE-F1-orden-rehacer + -recomputo | 15 + 8 / 0 | EFE-RECOMPUTO-PENDIENTE | ya es recibo; falta medir si se atiende (escaneo) |
| EFE-F3-segunda-linea | 13 / 7 | criterio | **dato**: zona del goleador y del generador, y B5 por casilla |
| EFE-B5-por-rol | 9 / 3 | VIAS-SIN-BANCO | **recibo**: B5 nombra a alguien de `bancoProbable` |
| EFE-B5-por-lo-que-entra | 5 / 2 | ninguno | **recibo**: B5 🔶 sin nombre → `sinDato` |
| EFE-F4-rama-calendario / -dos-lados-copa | 4+3 / 2 | ninguno | **dato**: avisar el calendario exigente en los dos lados |
| EFE-B6-rehace-con-once | 4 / 0 | ninguno | **dato**: arquero de la hoja y sus minutos en la competición |
| EFE-D3-serie-condicion / -niveles | 1+1 / 8 | rechazo del valor | **dato**: la serie de D3 por condición (goles con minuto) |
| EFE-PUNT-misma-base | 0 / 3 | EFE-EMPATE-TECNICO | ya calcula; queda la medición A6 |

Otros deterministas sin chequeo:
- EFE-D3-tope: D > 2,5 con `d3` ❌.
- EFE-H3-diagnostico: el diagnóstico sale de h2a-c.
- EFE-B-desmantelado: necesita sub-scores por indicador.
- EFE-AL-RKT2: ascendido sin R-KT.2.
- EFEDASH-1-GOLEADOR-AL-BANCO: el goleador fuera del once.
- EFE-E-indicadores: E2-E4 son aritmética.
- EFE-A-indicadores: A1 y A2.
- EFE-AL-T54B: tres de los cuatro criterios.
- EFEDASH-2bis-extremos: el mínimo y el máximo del porcentaje.

## Preguntas para el usuario

1. Amarillas de la base: ¿Baja, como dice el encargo, o Duda, como dice la rúbrica v1.10?
2. Caja de sensibilidad: ¿un porcentaje sin el sin dato (app) o los dos extremos (dashboard)? ¿O
   los dos?
3. ¿Las reglas que solo viven en el dashboard entran como fichas del EFE o se retiran? Son
   GOLEADOR-AL-BANCO, FECHA-1, E-CUARENTENA, TRAMO TRAMPA, COLAPSO POR VENTAJA PERDIDA,
   T.54-E, GK-SIN-CATEGORÍA, K-INV, CRISIS-EX y la banda de goleada del 8-15 %.
4. ¿Se retira `efe-dashboard` como skill de la corrida? Hoy no se carga, pero sus reglas de la
   matriz viven copiadas en COWORK y en sad-analysis.
5. G-CLÁSICO, T.6 y «Formación fraccionada» no están en la lista de códigos del encargo y
   T.6 usa un ICF que no se define. ¿Se conservan?
6. ¿La app pasa a calcular B6, D1, E2-E4, A1-A2 y el diagnóstico H3? Son números ya
   definidos; cambiaría quién los escribe, no la fórmula.
7. Los umbrales que la app aproxima (roles por minutos, arquero con ≥ 1 titularidad, brecha
   ≥ 5): ¿se escriben en la ficha como la app los mide o como dice la rúbrica?
8. ¿Se borra `backend/analisis/prompts/EFE_v1_5_prompt.md` o se genera desde las fichas?
