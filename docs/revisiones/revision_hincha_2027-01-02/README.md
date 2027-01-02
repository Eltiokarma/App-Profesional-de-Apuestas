# Revisión del «hincha» por equipo (02/01/2027)

**En una frase:** el hincha conoce bien los defectos de su equipo, pero avisa casi
siempre, así que su aviso todavía no dice cuándo no apostar.

Pedido del usuario: un solo hincha lógico, con el mismo razonamiento para
cualquier equipo, que sepa también cuándo pierde el suyo, y el cruce de los dos
hinchas en cada partido. Es una revisión y una propuesta: no se cambió nada.

## Con qué

Los 110 párrafos escritos antes de 63 partidos ya jugados, del 05 al 30/12/2026;
en 47 partidos hablan los dos lados. Hay entre 1 y 5 por equipo (se esperaban
15): **alcanza para juzgar el método, no a cada equipo**. Dos lectores
clasificaron cada párrafo sin ver el resultado y coincidieron en 105 de 110. Un
tercero, que sí lo vio, juzgó si lo avisado pasó.

## Qué salió

**1. Avisa casi siempre.** 84 de 110 párrafos dicen que su equipo puede no ganar
(solo 12, que gana). No se sesga a favor del propio, sino en contra. En 28 de los
47 partidos con dos voces, los dos hinchas avisan a la vez, y 21 de esos 28 los
ganó uno de los dos.

**2. El aviso no separa.** Sobre el equipo que nuestro análisis ponía arriba:

| El hincha del favorito… | Partidos | Ganó el favorito | Lo que esperaba nuestro número |
|---|---:|---:|---:|
| avisa con firmeza que puede no ganar | 25 | 17 (68 %) | 51 % |
| avisa leve | 18 | 12 (67 %) | 58 % |
| no avisa | 19 | 11 (58 %) | 60 % |

Si el aviso sirviera para no apostar, la primera fila tendría que ser la peor.

**3. El cruce de los dos lados tampoco ayuda hoy.** El favorito ganó 8 de 11
cuando solo avisa firme su hincha, 7 de 10 cuando avisan firme los dos, 10 de 16
cuando solo avisa firme el del rival, y 5 de 10 cuando no avisa firme ninguno.

**4. Lo que avisa, a veces pasa.** Sin contar los 12 en que no se dio la
condición: se cumplió en 43 de 98, en parte en 20 y no en 35. Depende del tipo:

| Aviso principal | Se cumplió | En parte | No | No se dio la condición |
|---|---:|---:|---:|---:|
| Si recibe primero, no gana | 11 | 2 | 4 | 3 |
| Bajas o línea nueva propia | 7 | 4 | 3 | 1 |
| Suele tropezar fuera | 4 | 0 | 3 | 0 |
| Se le escapa la ventaja | 5 | 3 | 6 | 5 |
| **«Tropieza con rivales cerrados»** | **1** | 4 | **11** | 1 |

El último es el que más falla, y fue el argumento principal de 17 párrafos: esos
equipos ganaron 13 de 17. El primero se cumple, pero le pasa a casi cualquier
equipo: no distingue a este.

**Ojo con esos grupos**: se armaron mirando este mismo material y son chicos.
Son una pista, no una regla.

## Por qué pasa

- **Se lo pedimos.** El encargo dice: «si la memoria dice que este es de los
  partidos en que el equipo suele tropezar, decilo claro: lo que se busca es
  cuándo NO apostar». Y la ficha del equipo tiene un apartado para «en qué
  partidos tropieza», ninguno para cuándo cumple.
- **Cuenta las veces que pasó, sin comparar.** «Le pasó seis veces» no dice si es
  mucho: faltan de cuántas, y cuánto le pasa a los demás.
- **Está escrito para contar, no para decidir.** No termina en una respuesta, y
  nadie anota después si acertó.

## Propuesta: un solo hincha, las mismas cinco preguntas

Para cualquier equipo, en el mismo orden:

1. **¿Cuánto cumple mi equipo cuando es favorito, parejo o inferior?** Lo calcula
   la app con todos los partidos de la base, no con la memoria escrita. Es el
   punto de partida, no el aviso.
2. **¿Qué tiene de distinto de los demás?** Un patrón solo vale con tres números:
   cuántas veces, de cuántas ocasiones, y cuánto le pasa a la liga. Si le pasa
   como a todos, no se dice.
3. **¿Está hoy la causa?** El hecho concreto de este partido. «Es un rival
   cerrado» no alcanza.
4. **¿Cuándo no me pasó?** El caso en contra, siempre.
5. **Entonces: gana, no gana o no sé**, y qué se vería en la cancha. «No sé» es
   lo normal; un aviso firme tiene que ser raro.

**El cruce:** los dos responden lo mismo y por separado. Solo hay señal si
apuntan al mismo lado: el hincha del favorito dice «no gana» y el del rival dice
por dónde se lo hace. Si los dos avisan contra sí mismos, no hay señal.

**Que aprenda:** el veredicto anota si acertó y si fue por lo que dijo, igual que
se hace desde hoy con la razón del parte.

**La prueba antes de usarlo:** los mismos 63 partidos dicen si el método nuevo
deja de avisar siempre, pero no si acierta (de ahí salió). Para eso hacen falta
unos 60 partidos nuevos; el hincha no pesa en la conclusión hasta entonces, y
pesa solo si el favorito gana claramente menos cuando él avisa.

## Límites

Los resultados son de diciembre y de dos ligas; los de copa también cuentan acá,
porque se juzga al hincha y no al pronóstico. El tercer lector es uno solo y
muchas crónicas no dicen cómo nació el gol. `cruce.py` rehace las cuentas a
partir de los tres `lector_*.json` y de los textos, que están en la app.
