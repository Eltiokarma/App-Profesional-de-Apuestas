// Generado con backend.analisis.simulacion.simular sobre apuestas inventadas:
// la demo usa la MISMA cuenta que el backend (no una copia en TS).
// Se rehace con: python scripts/generar_simulacion_demo.py
import type { SimulacionApuesta } from '../api/types'

export const SIMULACION_DEMO: SimulacionApuesta = {
 "trasFallos": {
  "base": {
   "n": 19,
   "aciertos": 10,
   "tasa": 0.5263,
   "intervalo": [
    0.3171,
    0.7267
   ]
  },
  "porK": [
   {
    "k": 1,
    "n": 9,
    "aciertos": 6,
    "tasa": 0.6667,
    "intervalo": [
     0.3542,
     0.8794
    ]
   },
   {
    "k": 2,
    "n": 3,
    "aciertos": 3,
    "tasa": 1.0,
    "intervalo": [
     0.4385,
     1.0
    ]
   },
   {
    "k": 3,
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   },
   {
    "k": 4,
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   }
  ],
  "contacto": {
   "k": 3,
   "nMinimo": 100,
   "tasaMinima": 0.65,
   "n": 0,
   "tasa": null,
   "intervalo": null,
   "faltan": 100,
   "cumple": false,
   "estado": "en_observacion",
   "texto": "en observación: 0 de 100 casos tras 3 fallos"
  }
 },
 "desde": "2026-10-28 05:00:00",
 "bancaInicial": 100.0,
 "unidad": 1.0,
 "cerradas": 19,
 "pendientes": 1,
 "aciertos": 10,
 "estrategias": [
  {
   "clave": "proporcional",
   "nombre": "Proporcional con freno",
   "descripcion": "1 % de la banca a nuestro elegido; un tramo de confianza se pausa si en sus últimos 50 partidos acertó menos de lo que pedía la cuota, y vuelve cuando se recupera",
   "banca": 99.22,
   "ganancia": -0.78,
   "apostado": 19.05,
   "apuestas": 19,
   "ganadas": 10,
   "roi": -0.0408,
   "caidaMaxima": 0.0479,
   "quebro": null,
   "exposicionMaxima": 3.02,
   "montoMaximo": 1.03,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.8
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 102.69
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 101.67
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.65
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 101.76
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.75
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 101.36
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.34
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.34
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.76
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.76
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.77
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.9
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.22
    }
   ]
  },
  {
   "clave": "metodoVerde",
   "nombre": "Método solo en verde",
   "descripcion": "el método (1 % de la banca y el mismo freno por tramo) apostando solo cuando el semáforo del elegido está en verde: la espina del elegido lo acompaña y la del rival no dice que siga",
   "banca": 105.02,
   "ganancia": 5.02,
   "apostado": 9.24,
   "apuestas": 9,
   "ganadas": 8,
   "roi": 0.5432,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 2.07,
   "montoMaximo": 1.05,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 102.06
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 102.06
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 102.83
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.83
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 103.53
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 102.49
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 102.49
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 103.62
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 103.62
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 105.02
    }
   ]
  },
  {
   "clave": "metodo55",
   "nombre": "Método 55 %+",
   "descripcion": "el método (1 % de la banca y el mismo freno por tramo) apostando solo cuando le damos al elegido 55 % o más: guiado por el número, no por el color",
   "banca": 97.77,
   "ganancia": -2.23,
   "apostado": 9.87,
   "apuestas": 10,
   "ganadas": 5,
   "roi": -0.2259,
   "caidaMaxima": 0.0255,
   "quebro": null,
   "exposicionMaxima": 1.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 98.01
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.01
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.01
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 98.02
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 98.43
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 97.77
    }
   ]
  },
  {
   "clave": "metodo55SinAlertas",
   "nombre": "Método 55 %+ sin alertas",
   "descripcion": "el método 55 %+ y además sin la alerta DESCONFIAR sobre el elegido ni su burbuja en riesgo alto: las alertas del verde sin alertas, sin mirar el color",
   "banca": 97.77,
   "ganancia": -2.23,
   "apostado": 9.87,
   "apuestas": 10,
   "ganadas": 5,
   "roi": -0.2259,
   "caidaMaxima": 0.0255,
   "quebro": null,
   "exposicionMaxima": 1.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 98.01
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.42
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.01
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.01
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 98.02
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 98.43
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 97.45
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 97.77
    }
   ]
  },
  {
   "clave": "golesMas25",
   "nombre": "Más de 2,5 goles",
   "descripcion": "1 % de la banca a más de 2,5 goles cuando la casa le da 60 % o más, salvo el partido parejo (ningún lado pasa del 50 % en la casa) y salvo los equipos flojos (el nivel de 3 años de los dos suma menos de 5,18); no mira nuestro 1X2",
   "banca": 100.46,
   "ganancia": 0.46,
   "apostado": 4.0,
   "apuestas": 4,
   "ganadas": 3,
   "roi": 0.1156,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 1.01,
   "montoMaximo": 1.01,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.55
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.55
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.55
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 99.54
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 99.54
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 99.96
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 100.46
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 100.46
    }
   ]
  },
  {
   "clave": "metodoFueraMedio",
   "nombre": "Método fuera del medio",
   "descripcion": "el método (1 % de la banca y el mismo freno por tramo) sin apostar cuando la casa le da al elegido entre 45 % y 60 % (sin margen): ahí no le sacamos nada a la cuota",
   "banca": 99.07,
   "ganancia": -0.93,
   "apostado": 7.92,
   "apuestas": 8,
   "ganadas": 4,
   "roi": -0.1175,
   "caidaMaxima": 0.0394,
   "quebro": null,
   "exposicionMaxima": 1.01,
   "montoMaximo": 1.01,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.19
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.19
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.19
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.19
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.19
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 98.19
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 97.21
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 97.62
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 97.62
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.62
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.74
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.07
    }
   ]
  },
  {
   "clave": "plana",
   "nombre": "Apuesta plana (control)",
   "descripcion": "1 unidad a nuestro elegido en cada partido",
   "banca": 99.28,
   "ganancia": -0.72,
   "apostado": 19.0,
   "apuestas": 19,
   "ganadas": 10,
   "roi": -0.0379,
   "caidaMaxima": 0.0475,
   "quebro": null,
   "exposicionMaxima": 3.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.8
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 102.68
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 101.68
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.68
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 101.78
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.78
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 101.38
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.38
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.38
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.8
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.8
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.8
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.95
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.28
    }
   ]
  },
  {
   "clave": "plana60",
   "nombre": "Plana solo 60 %+",
   "descripcion": "1 unidad a nuestro elegido solo cuando le damos 60 % o más",
   "banca": 98.5,
   "ganancia": -1.5,
   "apostado": 6.0,
   "apuestas": 6,
   "ganadas": 3,
   "roi": -0.25,
   "caidaMaxima": 0.0225,
   "quebro": null,
   "exposicionMaxima": 1.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 97.75
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 98.17
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.17
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 98.17
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.17
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 98.5
    }
   ]
  },
  {
   "clave": "planaSinOcasional",
   "nombre": "Plana sin favorito ocasional",
   "descripcion": "1 unidad a nuestro elegido salvo cuando fue favorito por nivel en menos del 20 % de sus 40 partidos de liga anteriores. El corte salió de 5 años de partidos: vale lo que pase desde el 02/12",
   "banca": 99.28,
   "ganancia": -0.72,
   "apostado": 19.0,
   "apuestas": 19,
   "ganadas": 10,
   "roi": -0.0379,
   "caidaMaxima": 0.0475,
   "quebro": null,
   "exposicionMaxima": 3.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.8
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 102.68
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 101.68
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.68
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 101.78
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.78
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 101.38
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.38
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.38
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.8
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.8
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.8
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.95
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.28
    }
   ]
  },
  {
   "clave": "planaHabitual",
   "nombre": "Plana solo favorito habitual",
   "descripcion": "1 unidad a nuestro elegido solo cuando fue favorito por nivel en el 50 % o más de sus 40 partidos de liga anteriores. El corte salió de 5 años de partidos: vale lo que pase desde el 02/12",
   "banca": 99.13,
   "ganancia": -0.87,
   "apostado": 13.0,
   "apuestas": 13,
   "ganadas": 7,
   "roi": -0.0669,
   "caidaMaxima": 0.0296,
   "quebro": null,
   "exposicionMaxima": 2.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 98.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 98.75
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 99.95
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.63
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.63
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.63
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.63
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.63
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.23
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.23
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 98.23
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 98.65
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.65
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.65
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.8
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.13
    }
   ]
  },
  {
   "clave": "kelly",
   "nombre": "Kelly completo",
   "descripcion": "f* = (p·c − 1)/(c − 1) de la banca a la selección con más ventaja; sin ventaja no apuesta",
   "banca": 103.23,
   "ganancia": 3.23,
   "apostado": 17.13,
   "apuestas": 7,
   "ganadas": 3,
   "roi": 0.1888,
   "caidaMaxima": 0.0507,
   "quebro": null,
   "exposicionMaxima": 11.01,
   "montoMaximo": 6.88,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.29
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 103.26
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 103.26
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 108.42
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 104.29
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 104.29
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 103.88
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 103.88
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 103.88
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 103.88
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 102.93
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 102.93
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 103.23
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 103.23
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 103.23
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 103.23
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 103.23
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 103.23
    }
   ]
  },
  {
   "clave": "kellyMedio",
   "nombre": "Kelly ½",
   "descripcion": "la mitad de la fracción de Kelly",
   "banca": 101.63,
   "ganancia": 1.63,
   "apostado": 8.47,
   "apuestas": 7,
   "ganadas": 3,
   "roi": 0.1921,
   "caidaMaxima": 0.026,
   "quebro": null,
   "exposicionMaxima": 5.42,
   "montoMaximo": 3.39,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.65
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 101.64
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 101.64
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 104.18
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.15
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 102.15
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 101.94
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 101.94
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 101.94
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 101.94
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 101.47
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 101.47
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 101.63
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 101.63
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 101.63
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 101.63
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 101.63
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 101.63
    }
   ]
  },
  {
   "clave": "kellyCuarto",
   "nombre": "Kelly ¼",
   "descripcion": "un cuarto de la fracción de Kelly",
   "banca": 100.82,
   "ganancia": 0.82,
   "apostado": 4.21,
   "apuestas": 7,
   "ganadas": 3,
   "roi": 0.1937,
   "caidaMaxima": 0.0131,
   "quebro": null,
   "exposicionMaxima": 2.69,
   "montoMaximo": 1.68,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.82
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 102.08
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 101.07
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 101.07
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.97
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.97
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 100.97
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.97
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 100.74
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.74
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 100.82
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 100.82
    }
   ]
  },
  {
   "clave": "martingala",
   "nombre": "Martingala",
   "descripcion": "por líneas: cada línea va 1 unidad a nuestro elegido, se duplica tras perder y vuelve a 1 al ganar; con todas en juego se abre otra",
   "banca": 106.02,
   "ganancia": 6.02,
   "apostado": 33.0,
   "apuestas": 19,
   "ganadas": 10,
   "roi": 0.1824,
   "caidaMaxima": 0.0447,
   "quebro": null,
   "exposicionMaxima": 6.0,
   "montoMaximo": 4.0,
   "lineas": {
    "abiertas": 3,
    "perdiendo": 1,
    "proximoMayor": 2.0
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 99.05
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 99.8
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 104.6
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 105.28
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 104.28
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 103.28
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 105.48
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 104.48
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 105.08
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 103.08
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 102.08
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 103.76
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 101.76
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 100.76
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 105.36
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 106.02
    }
   ]
  },
  {
   "clave": "martingala60",
   "nombre": "Martingala 60 %+",
   "descripcion": "la misma martingala por líneas, solo cuando nuestro elegido tiene 60 % o más",
   "banca": 99.51,
   "ganancia": -0.49,
   "apostado": 11.0,
   "apuestas": 6,
   "ganadas": 3,
   "roi": -0.0445,
   "caidaMaxima": 0.0299,
   "quebro": null,
   "exposicionMaxima": 4.0,
   "montoMaximo": 4.0,
   "lineas": {
    "abiertas": 1,
    "perdiendo": 0,
    "proximoMayor": 1.0
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.5
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.5
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.5
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.5
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 97.5
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.18
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 99.18
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 99.18
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 99.18
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.51
    }
   ]
  },
  {
   "clave": "martingala60Ajustada",
   "nombre": "Martingala 60 %+ ajustada",
   "descripcion": "por líneas, solo con nuestro elegido a 60 % o más; tras perder apuesta 1 + lo perdido en la línea / (cuota − 1): recupera todo y gana lo de 1 u, con cualquier cuota",
   "banca": 101.5,
   "ganancia": 1.5,
   "apostado": 18.24,
   "apuestas": 6,
   "ganadas": 3,
   "roi": 0.0822,
   "caidaMaxima": 0.0379,
   "quebro": null,
   "exposicionMaxima": 10.09,
   "montoMaximo": 10.09,
   "lineas": {
    "abiertas": 1,
    "perdiendo": 0,
    "proximoMayor": 1.0,
    "perdidaMayor": 0.0
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.75
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.75
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.75
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.75
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 96.93
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 101.17
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 101.17
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 101.17
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 101.17
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 101.5
    }
   ]
  },
  {
   "clave": "martingalaFueraMedio",
   "nombre": "Martingala fuera del medio, recupera ⅓",
   "descripcion": "por líneas, sin apostar cuando la casa le da al elegido entre 45 % y 60 %; tras perder apuesta 1 + (lo perdido en la línea / 3) / (cuota − 1): cada acierto descuenta lo que gana de la deuda",
   "banca": 100.37,
   "ganancia": 0.37,
   "apostado": 19.82,
   "apuestas": 8,
   "ganadas": 4,
   "roi": 0.0186,
   "caidaMaxima": 0.0705,
   "quebro": null,
   "exposicionMaxima": 6.67,
   "montoMaximo": 6.67,
   "lineas": {
    "abiertas": 1,
    "perdiendo": 1,
    "proximoMayor": 1.0,
    "perdidaMayor": 0.83
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.2
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.99
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.99
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.99
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 98.99
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 97.38
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 94.06
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 96.86
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 96.86
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 96.86
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 99.46
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 100.37
    }
   ]
  },
  {
   "clave": "martingalaCuidada",
   "nombre": "Martingala cuidada",
   "descripcion": "por líneas, sin apostar cuando la casa le da al elegido entre 45 % y 60 %; cada ciclo de la línea empieza con el 1 % de la banca, se duplica tras perder y tras 3 derrotas seguidas acepta la pérdida y vuelve a empezar",
   "banca": 95.36,
   "ganancia": -4.64,
   "apostado": 12.8,
   "apuestas": 8,
   "ganadas": 4,
   "roi": -0.3626,
   "caidaMaxima": 0.0793,
   "quebro": null,
   "exposicionMaxima": 4.05,
   "montoMaximo": 4.05,
   "lineas": {
    "abiertas": 1,
    "perdiendo": 0,
    "proximoMayor": 0.0,
    "cortes": 1
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 101.2
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.19
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.16
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.16
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.16
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 98.16
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 94.12
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 93.17
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 93.97
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 93.97
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 93.97
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 95.05
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 95.36
    }
   ]
  },
  {
   "clave": "mixtaFueraMedio",
   "nombre": "Mixta fuera del medio al 3 %",
   "descripcion": "al favorito (cuota hasta 2) el 3 % de la banca; a la sorpresa, lo que gana ese 3 %: 3 % / (cuota − 1). Sin apostar cuando la casa le da entre 45 % y 60 % y sin freno: no mira lo que pasó antes, así que no depende del orden",
   "banca": 97.66,
   "ganancia": -2.34,
   "apostado": 20.91,
   "apuestas": 8,
   "ganadas": 4,
   "roi": -0.1119,
   "caidaMaxima": 0.0998,
   "quebro": null,
   "exposicionMaxima": 3.09,
   "montoMaximo": 3.09,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 103.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 103.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.91
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 98.04
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 98.04
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 98.04
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 98.04
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 95.59
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 92.72
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 93.89
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 93.89
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 93.89
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 96.7
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 97.66
    }
   ]
  },
  {
   "clave": "metodoVerdeSinAlertas",
   "nombre": "Método verde sin alertas",
   "descripcion": "el método (1 % de la banca y el mismo freno por tramo) apostando solo en verde, sin la alerta DESCONFIAR sobre el elegido y sin su burbuja en riesgo alto. La regla salió de los partidos hasta el 24/11: vale lo que pase desde el 25/11",
   "banca": 105.02,
   "ganancia": 5.02,
   "apostado": 9.24,
   "apuestas": 9,
   "ganadas": 8,
   "roi": 0.5432,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 2.07,
   "montoMaximo": 1.05,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 101.05
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 102.06
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 102.06
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 102.83
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 102.83
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 103.53
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 102.49
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 102.49
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 103.62
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 103.62
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 104.24
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 104.68
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 105.02
    }
   ]
  },
  {
   "clave": "metodoVerdeSinAlertasFueraMedio",
   "nombre": "Método verde sin alertas fuera del medio",
   "descripcion": "el método verde sin alertas, y además sin apostar cuando la casa le da al elegido entre 45 % y 60 %. La regla salió de los partidos hasta el 24/11: vale lo que pase desde el 25/11",
   "banca": 99.74,
   "ganancia": -0.26,
   "apostado": 2.98,
   "apuestas": 3,
   "ganadas": 2,
   "roi": -0.0858,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 1.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.74
    }
   ]
  },
  {
   "clave": "metodoVerdeSinAlertasFueraMedioSinCierre",
   "nombre": "Método verde sin alertas, casa 60 %+, sin cierre americano",
   "descripcion": "el método verde sin alertas apostando solo cuando la casa le da al elegido 60 % o más (ni el medio ni el elegido bajo 45 %), y sin apostar cuando al elegido le quedan 3 partidos o menos de su torneo en una liga de Sudamérica o México. Busca acierto: las reglas salieron de los partidos hasta el 30/11 y vale lo que pase desde el 03/12",
   "banca": 99.42,
   "ganancia": -0.58,
   "apostado": 1.99,
   "apuestas": 2,
   "ganadas": 1,
   "roi": -0.2936,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 1.0,
   "montoMaximo": 1.0,
   "lineas": null,
   "tramos": [
    {
     "tramo": "<40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "pide": 0.3846,
     "z": -0.79,
     "pausado": false
    },
    {
     "tramo": "40-49",
     "n": 6,
     "aciertos": 4,
     "tasa": 0.6667,
     "pide": 0.471,
     "z": 0.96,
     "pausado": false
    },
    {
     "tramo": "50-59",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.5684,
     "z": -0.34,
     "pausado": false
    },
    {
     "tramo": "60+",
     "n": 6,
     "aciertos": 3,
     "tasa": 0.5,
     "pide": 0.658,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 99.42
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 99.42
    }
   ]
  },
  {
   "clave": "martingalaCuidadaSinAlertas",
   "nombre": "Martingala cuidada verde sin alertas",
   "descripcion": "la martingala cuidada (1 % de la banca por ciclo, duplica y corta a 3 derrotas, sin el medio) apostando solo en verde, sin DESCONFIAR y sin la burbuja del elegido en riesgo alto: una derrota filtrada no abre ni carga una línea",
   "banca": 100.17,
   "ganancia": 0.17,
   "apostado": 4.0,
   "apuestas": 3,
   "ganadas": 2,
   "roi": 0.0424,
   "caidaMaxima": 0.01,
   "quebro": null,
   "exposicionMaxima": 2.0,
   "montoMaximo": 2.0,
   "lineas": {
    "abiertas": 1,
    "perdiendo": 0,
    "proximoMayor": 0.0,
    "cortes": 0
   },
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 99.0
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 99.84
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 99.84
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 99.84
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 99.84
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 100.17
    }
   ]
  },
  {
   "clave": "ganarFijo",
   "nombre": "Ganar fijo",
   "descripcion": "cada apuesta busca ganar el 2.5 % de la banca: apuesta 2.5 % / (cuota − 1), sin pasar del 5 %. No apuesta cuando la casa le da al elegido entre 45 % y 60 %, ni cuando le damos más de 2 puntos sobre la casa, ni con el semáforo fuera de verde; sorpresas y favoritos se pausan por separado si en sus últimos 50 partidos acertaron menos de lo que pedía la cuota",
   "banca": 98.8,
   "ganancia": -1.2,
   "apostado": 14.43,
   "apuestas": 3,
   "ganadas": 2,
   "roi": -0.0835,
   "caidaMaxima": 0.0481,
   "quebro": null,
   "exposicionMaxima": 4.86,
   "montoMaximo": 4.86,
   "lineas": null,
   "tramos": [
    {
     "tramo": "sorpresa",
     "n": 4,
     "aciertos": 2,
     "tasa": 0.5,
     "pide": 0.4397,
     "z": 0.24,
     "pausado": false
    },
    {
     "tramo": "favorito",
     "n": 4,
     "aciertos": 2,
     "tasa": 0.5,
     "pide": 0.6898,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 98.8
    }
   ]
  },
  {
   "clave": "conclusion",
   "nombre": "Plana por la conclusión",
   "descripcion": "lo que dice la conclusión del parte, sin mirar el número: «gana X» 1 u a X; «con todo» 2 u; «X no gana» 1 u a la doble oportunidad contraria (1X o X2) cuando hay su cuota; «no ir» no apuesta. Cuenta desde el 20/12, sin partes de antes",
   "banca": 104.62,
   "ganancia": 4.62,
   "apostado": 5.0,
   "apuestas": 4,
   "ganadas": 4,
   "roi": 0.924,
   "caidaMaxima": 0.0,
   "quebro": null,
   "exposicionMaxima": 2.0,
   "montoMaximo": 2.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 100.84
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 101.79
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 104.29
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 104.29
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 104.62
    }
   ]
  },
  {
   "clave": "conclusionReconstruida",
   "nombre": "Plana por la conclusión reconstruida",
   "descripcion": "la misma plana por la conclusión, con la conclusión reconstruida a ciegas (escrita el 20/12 sobre el parte de antes del pitazo, sin el resultado) en los partes del skill nuevo que no la traían. Va aparte de la del analista",
   "banca": 98.6,
   "ganancia": -1.4,
   "apostado": 3.0,
   "apuestas": 2,
   "ganadas": 1,
   "roi": -0.4667,
   "caidaMaxima": 0.0199,
   "quebro": null,
   "exposicionMaxima": 2.0,
   "montoMaximo": 2.0,
   "lineas": null,
   "tramos": null,
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 100.6
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 100.6
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 98.6
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 98.6
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 98.6
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 98.6
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 98.6
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 98.6
    }
   ]
  },
  {
   "clave": "ganarFijoSinAlertas",
   "nombre": "Ganar fijo verde sin alertas",
   "descripcion": "ganar fijo (busca ganar el 2.5 % de la banca, sin el medio, sin pasarse de la casa y con su freno por franja) y además sin DESCONFIAR sobre el elegido ni su burbuja en riesgo alto",
   "banca": 98.8,
   "ganancia": -1.2,
   "apostado": 14.43,
   "apuestas": 3,
   "ganadas": 2,
   "roi": -0.0835,
   "caidaMaxima": 0.0481,
   "quebro": null,
   "exposicionMaxima": 4.86,
   "montoMaximo": 4.86,
   "lineas": null,
   "tramos": [
    {
     "tramo": "sorpresa",
     "n": 4,
     "aciertos": 2,
     "tasa": 0.5,
     "pide": 0.4397,
     "z": 0.24,
     "pausado": false
    },
    {
     "tramo": "favorito",
     "n": 4,
     "aciertos": 2,
     "tasa": 0.5,
     "pide": 0.6898,
     "z": -0.82,
     "pausado": false
    }
   ],
   "serie": [
    {
     "fixtureId": null,
     "pitazo": null,
     "banca": 100.0
    },
    {
     "fixtureId": 900001,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900002,
     "pitazo": "2026-10-28 15:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900003,
     "pitazo": "2026-10-28 19:45:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900004,
     "pitazo": "2026-10-28 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900005,
     "pitazo": "2026-10-29 19:30:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900006,
     "pitazo": "2026-10-29 20:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900007,
     "pitazo": "2026-11-11 19:00:00",
     "banca": 100.0
    },
    {
     "fixtureId": 900008,
     "pitazo": "2026-11-11 21:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900009,
     "pitazo": "2026-11-12 01:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900012,
     "pitazo": "2026-11-13 19:45:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900013,
     "pitazo": "2026-11-13 21:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900019,
     "pitazo": "2026-12-16 20:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900020,
     "pitazo": "2026-12-17 20:00:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900021,
     "pitazo": "2026-12-18 19:30:00",
     "banca": 95.19
    },
    {
     "fixtureId": 900014,
     "pitazo": "2026-12-20 15:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900015,
     "pitazo": "2026-12-20 17:30:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900016,
     "pitazo": "2026-12-20 20:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900017,
     "pitazo": "2026-12-21 15:00:00",
     "banca": 97.19
    },
    {
     "fixtureId": 900018,
     "pitazo": "2026-12-21 20:00:00",
     "banca": 98.8
    }
   ]
  }
 ],
 "porVersion": [
  {
   "version": "v4.1",
   "partidos": 2,
   "aciertos": 1,
   "estrategias": {
    "proporcional": {
     "apostado": 2.0,
     "ganancia": 0.05,
     "apuestas": 2,
     "roi": 0.025
    },
    "metodoVerde": {
     "apostado": 1.0,
     "ganancia": 1.05,
     "apuestas": 1,
     "roi": 1.05
    },
    "metodo55": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "metodo55SinAlertas": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "golesMas25": {
     "apostado": 1.0,
     "ganancia": 0.55,
     "apuestas": 1,
     "roi": 0.55
    },
    "metodoFueraMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "plana": {
     "apostado": 2.0,
     "ganancia": 0.05,
     "apuestas": 2,
     "roi": 0.025
    },
    "plana60": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "planaSinOcasional": {
     "apostado": 2.0,
     "ganancia": 0.05,
     "apuestas": 2,
     "roi": 0.025
    },
    "planaHabitual": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "kelly": {
     "apostado": 0.7097,
     "ganancia": -0.7097,
     "apuestas": 1,
     "roi": -1.0
    },
    "kellyMedio": {
     "apostado": 0.3548,
     "ganancia": -0.3548,
     "apuestas": 1,
     "roi": -1.0
    },
    "kellyCuarto": {
     "apostado": 0.1774,
     "ganancia": -0.1774,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingala": {
     "apostado": 2.0,
     "ganancia": 0.05,
     "apuestas": 2,
     "roi": 0.025
    },
    "martingala60": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingala60Ajustada": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingalaFueraMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "martingalaCuidada": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "mixtaFueraMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "metodoVerdeSinAlertas": {
     "apostado": 1.0,
     "ganancia": 1.05,
     "apuestas": 1,
     "roi": 1.05
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "martingalaCuidadaSinAlertas": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijo": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "conclusion": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "conclusionReconstruida": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijoSinAlertas": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    }
   }
  },
  {
   "version": "v4.2",
   "partidos": 4,
   "aciertos": 3,
   "estrategias": {
    "proporcional": {
     "apostado": 4.002,
     "ganancia": 1.951,
     "apuestas": 4,
     "roi": 0.4875
    },
    "metodoVerde": {
     "apostado": 2.0311,
     "ganancia": 1.7759,
     "apuestas": 2,
     "roi": 0.8744
    },
    "metodo55": {
     "apostado": 1.9701,
     "ganancia": -0.2549,
     "apuestas": 2,
     "roi": -0.1294
    },
    "metodo55SinAlertas": {
     "apostado": 1.9701,
     "ganancia": -0.2549,
     "apuestas": 2,
     "roi": -0.1294
    },
    "golesMas25": {
     "apostado": 1.0055,
     "ganancia": -1.0055,
     "apuestas": 1,
     "roi": -1.0
    },
    "metodoFueraMedio": {
     "apostado": 1.0,
     "ganancia": 1.2,
     "apuestas": 1,
     "roi": 1.2
    },
    "plana": {
     "apostado": 4.0,
     "ganancia": 1.95,
     "apuestas": 4,
     "roi": 0.4875
    },
    "plana60": {
     "apostado": 1.0,
     "ganancia": 0.75,
     "apuestas": 1,
     "roi": 0.75
    },
    "planaSinOcasional": {
     "apostado": 4.0,
     "ganancia": 1.95,
     "apuestas": 4,
     "roi": 0.4875
    },
    "planaHabitual": {
     "apostado": 3.0,
     "ganancia": 0.95,
     "apuestas": 3,
     "roi": 0.3167
    },
    "kelly": {
     "apostado": 14.9862,
     "ganancia": 5.0042,
     "apuestas": 3,
     "roi": 0.3339
    },
    "kellyMedio": {
     "apostado": 7.4136,
     "ganancia": 2.501,
     "apuestas": 3,
     "roi": 0.3374
    },
    "kellyCuarto": {
     "apostado": 3.6867,
     "ganancia": 1.2502,
     "apuestas": 3,
     "roi": 0.3391
    },
    "martingala": {
     "apostado": 8.0,
     "ganancia": 4.55,
     "apuestas": 4,
     "roi": 0.5687
    },
    "martingala60": {
     "apostado": 2.0,
     "ganancia": 1.5,
     "apuestas": 1,
     "roi": 0.75
    },
    "martingala60Ajustada": {
     "apostado": 2.3333,
     "ganancia": 1.75,
     "apuestas": 1,
     "roi": 0.75
    },
    "martingalaFueraMedio": {
     "apostado": 1.0,
     "ganancia": 1.2,
     "apuestas": 1,
     "roi": 1.2
    },
    "martingalaCuidada": {
     "apostado": 1.0,
     "ganancia": 1.2,
     "apuestas": 1,
     "roi": 1.2
    },
    "mixtaFueraMedio": {
     "apostado": 2.5,
     "ganancia": 3.0,
     "apuestas": 1,
     "roi": 1.2
    },
    "metodoVerdeSinAlertas": {
     "apostado": 2.0311,
     "ganancia": 1.7759,
     "apuestas": 2,
     "roi": 0.8744
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "martingalaCuidadaSinAlertas": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijo": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "conclusion": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "conclusionReconstruida": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijoSinAlertas": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    }
   }
  },
  {
   "version": "v4.5",
   "partidos": 5,
   "aciertos": 2,
   "estrategias": {
    "proporcional": {
     "apostado": 5.0766,
     "ganancia": -1.2493,
     "apuestas": 5,
     "roi": -0.2461
    },
    "metodoVerde": {
     "apostado": 3.0885,
     "ganancia": 0.7913,
     "apuestas": 3,
     "roi": 0.2562
    },
    "metodo55": {
     "apostado": 1.9817,
     "ganancia": -0.3227,
     "apuestas": 2,
     "roi": -0.1628
    },
    "metodo55SinAlertas": {
     "apostado": 1.9817,
     "ganancia": -0.3227,
     "apuestas": 2,
     "roi": -0.1628
    },
    "golesMas25": {
     "apostado": 1.995,
     "ganancia": 0.9179,
     "apuestas": 2,
     "roi": 0.4601
    },
    "metodoFueraMedio": {
     "apostado": 2.0139,
     "ganancia": -2.0139,
     "apuestas": 2,
     "roi": -1.0
    },
    "plana": {
     "apostado": 5.0,
     "ganancia": -1.22,
     "apuestas": 5,
     "roi": -0.244
    },
    "plana60": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "planaSinOcasional": {
     "apostado": 5.0,
     "ganancia": -1.22,
     "apuestas": 5,
     "roi": -0.244
    },
    "planaHabitual": {
     "apostado": 3.0,
     "ganancia": -1.32,
     "apuestas": 3,
     "roi": -0.44
    },
    "kelly": {
     "apostado": 0.4172,
     "ganancia": -0.4172,
     "apuestas": 1,
     "roi": -1.0
    },
    "kellyMedio": {
     "apostado": 0.2043,
     "ganancia": -0.2043,
     "apuestas": 1,
     "roi": -1.0
    },
    "kellyCuarto": {
     "apostado": 0.1011,
     "ganancia": -0.1011,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingala": {
     "apostado": 6.0,
     "ganancia": -0.12,
     "apuestas": 5,
     "roi": -0.02
    },
    "martingala60": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingala60Ajustada": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingalaFueraMedio": {
     "apostado": 2.2083,
     "ganancia": -2.2083,
     "apuestas": 2,
     "roi": -1.0
    },
    "martingalaCuidada": {
     "apostado": 3.036,
     "ganancia": -3.036,
     "apuestas": 2,
     "roi": -1.0
    },
    "mixtaFueraMedio": {
     "apostado": 4.9633,
     "ganancia": -4.9633,
     "apuestas": 2,
     "roi": -1.0
    },
    "metodoVerdeSinAlertas": {
     "apostado": 3.0885,
     "ganancia": 0.7913,
     "apuestas": 3,
     "roi": 0.2562
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "martingalaCuidadaSinAlertas": {
     "apostado": 1.0,
     "ganancia": -1.0,
     "apuestas": 1,
     "roi": -1.0
    },
    "ganarFijo": {
     "apostado": 4.8077,
     "ganancia": -4.8077,
     "apuestas": 1,
     "roi": -1.0
    },
    "conclusion": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "conclusionReconstruida": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijoSinAlertas": {
     "apostado": 4.8077,
     "ganancia": -4.8077,
     "apuestas": 1,
     "roi": -1.0
    }
   }
  },
  {
   "version": "v5.0",
   "partidos": 6,
   "aciertos": 2,
   "estrategias": {
    "proporcional": {
     "apostado": 6.0031,
     "ganancia": -2.9805,
     "apuestas": 6,
     "roi": -0.4965
    },
    "metodoVerde": {
     "apostado": 2.0786,
     "ganancia": 1.0595,
     "apuestas": 2,
     "roi": 0.5097
    },
    "metodo55": {
     "apostado": 3.9388,
     "ganancia": -0.9722,
     "apuestas": 4,
     "roi": -0.2468
    },
    "metodo55SinAlertas": {
     "apostado": 3.9388,
     "ganancia": -0.9722,
     "apuestas": 4,
     "roi": -0.2468
    },
    "golesMas25": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "metodoFueraMedio": {
     "apostado": 2.9459,
     "ganancia": -1.5655,
     "apuestas": 3,
     "roi": -0.5314
    },
    "plana": {
     "apostado": 6.0,
     "ganancia": -2.98,
     "apuestas": 6,
     "roi": -0.4967
    },
    "plana60": {
     "apostado": 2.0,
     "ganancia": -0.58,
     "apuestas": 2,
     "roi": -0.29
    },
    "planaSinOcasional": {
     "apostado": 6.0,
     "ganancia": -2.98,
     "apuestas": 6,
     "roi": -0.4967
    },
    "planaHabitual": {
     "apostado": 4.0,
     "ganancia": -0.98,
     "apuestas": 4,
     "roi": -0.245
    },
    "kelly": {
     "apostado": 1.0152,
     "ganancia": -0.6435,
     "apuestas": 2,
     "roi": -0.6339
    },
    "kellyMedio": {
     "apostado": 0.4983,
     "ganancia": -0.3148,
     "apuestas": 2,
     "roi": -0.6317
    },
    "kellyCuarto": {
     "apostado": 0.2468,
     "ganancia": -0.1559,
     "apuestas": 2,
     "roi": -0.6317
    },
    "martingala": {
     "apostado": 11.0,
     "ganancia": -3.72,
     "apuestas": 6,
     "roi": -0.3382
    },
    "martingala60": {
     "apostado": 6.0,
     "ganancia": -0.32,
     "apuestas": 2,
     "roi": -0.0533
    },
    "martingala60Ajustada": {
     "apostado": 12.9092,
     "ganancia": 1.42,
     "apuestas": 2,
     "roi": 0.11
    },
    "martingalaFueraMedio": {
     "apostado": 11.5946,
     "ganancia": -2.1303,
     "apuestas": 3,
     "roi": -0.1837
    },
    "martingalaCuidada": {
     "apostado": 6.8715,
     "ganancia": -4.1986,
     "apuestas": 3,
     "roi": -0.611
    },
    "mixtaFueraMedio": {
     "apostado": 8.1,
     "ganancia": -4.1503,
     "apuestas": 3,
     "roi": -0.5124
    },
    "metodoVerdeSinAlertas": {
     "apostado": 2.0786,
     "ganancia": 1.0595,
     "apuestas": 2,
     "roi": 0.5097
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "apostado": 0.99,
     "ganancia": 0.4158,
     "apuestas": 1,
     "roi": 0.42
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "apostado": 0.99,
     "ganancia": 0.4158,
     "apuestas": 1,
     "roi": 0.42
    },
    "martingalaCuidadaSinAlertas": {
     "apostado": 2.0,
     "ganancia": 0.84,
     "apuestas": 1,
     "roi": 0.42
    },
    "ganarFijo": {
     "apostado": 4.7596,
     "ganancia": 1.999,
     "apuestas": 1,
     "roi": 0.42
    },
    "conclusion": {
     "apostado": 4.0,
     "ganancia": 4.29,
     "apuestas": 3,
     "roi": 1.0725
    },
    "conclusionReconstruida": {
     "apostado": 3.0,
     "ganancia": -1.4,
     "apuestas": 2,
     "roi": -0.4667
    },
    "ganarFijoSinAlertas": {
     "apostado": 4.7596,
     "ganancia": 1.999,
     "apuestas": 1,
     "roi": 0.42
    }
   }
  },
  {
   "version": "v5.1",
   "partidos": 2,
   "aciertos": 2,
   "estrategias": {
    "proporcional": {
     "apostado": 1.9667,
     "ganancia": 1.4508,
     "apuestas": 2,
     "roi": 0.7377
    },
    "metodoVerde": {
     "apostado": 1.0468,
     "ganancia": 0.3454,
     "apuestas": 1,
     "roi": 0.33
    },
    "metodo55": {
     "apostado": 0.9745,
     "ganancia": 0.3216,
     "apuestas": 1,
     "roi": 0.33
    },
    "metodo55SinAlertas": {
     "apostado": 0.9745,
     "ganancia": 0.3216,
     "apuestas": 1,
     "roi": 0.33
    },
    "golesMas25": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "metodoFueraMedio": {
     "apostado": 1.9636,
     "ganancia": 1.4484,
     "apuestas": 2,
     "roi": 0.7376
    },
    "plana": {
     "apostado": 2.0,
     "ganancia": 1.48,
     "apuestas": 2,
     "roi": 0.74
    },
    "plana60": {
     "apostado": 1.0,
     "ganancia": 0.33,
     "apuestas": 1,
     "roi": 0.33
    },
    "planaSinOcasional": {
     "apostado": 2.0,
     "ganancia": 1.48,
     "apuestas": 2,
     "roi": 0.74
    },
    "planaHabitual": {
     "apostado": 2.0,
     "ganancia": 1.48,
     "apuestas": 2,
     "roi": 0.74
    },
    "kelly": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "kellyMedio": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "kellyCuarto": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "martingala": {
     "apostado": 6.0,
     "ganancia": 5.26,
     "apuestas": 2,
     "roi": 0.8767
    },
    "martingala60": {
     "apostado": 1.0,
     "ganancia": 0.33,
     "apuestas": 1,
     "roi": 0.33
    },
    "martingala60Ajustada": {
     "apostado": 1.0,
     "ganancia": 0.33,
     "apuestas": 1,
     "roi": 0.33
    },
    "martingalaFueraMedio": {
     "apostado": 5.0176,
     "ganancia": 3.507,
     "apuestas": 2,
     "roi": 0.6989
    },
    "martingalaCuidada": {
     "apostado": 1.8902,
     "ganancia": 1.3944,
     "apuestas": 2,
     "roi": 0.7377
    },
    "mixtaFueraMedio": {
     "apostado": 5.3503,
     "ganancia": 3.774,
     "apuestas": 2,
     "roi": 0.7054
    },
    "metodoVerdeSinAlertas": {
     "apostado": 1.0468,
     "ganancia": 0.3454,
     "apuestas": 1,
     "roi": 0.33
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "apostado": 0.9942,
     "ganancia": 0.3281,
     "apuestas": 1,
     "roi": 0.33
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "martingalaCuidadaSinAlertas": {
     "apostado": 0.9984,
     "ganancia": 0.3295,
     "apuestas": 1,
     "roi": 0.33
    },
    "ganarFijo": {
     "apostado": 4.8596,
     "ganancia": 1.6037,
     "apuestas": 1,
     "roi": 0.33
    },
    "conclusion": {
     "apostado": 1.0,
     "ganancia": 0.33,
     "apuestas": 1,
     "roi": 0.33
    },
    "conclusionReconstruida": {
     "apostado": 0.0,
     "ganancia": 0.0,
     "apuestas": 0,
     "roi": null
    },
    "ganarFijoSinAlertas": {
     "apostado": 4.8596,
     "ganancia": 1.6037,
     "apuestas": 1,
     "roi": 0.33
    }
   }
  }
 ],
 "alertaConfianza": {
  "desde": "2026-11-10 05:00:00",
  "sobreCasa": 2.0,
  "conAlerta": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "pide": null,
   "roiPlano": null,
   "dobleOportunidad": null,
   "intervalo": null
  },
  "sinAlerta": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "pide": null,
   "roiPlano": null,
   "dobleOportunidad": null,
   "intervalo": null
  },
  "porMotivo": {},
  "descarte": null,
  "nota": "la alerta no cambia el elegido ni ninguna estrategia: se registra por apuesta desde el 10/11/2026 y se mide hacia adelante (docs/revisiones/ESTUDIO_ECHADOS_2026-11.md). Con 100+ partidos con alerta se decide si frena la carga del método"
 },
 "semaforo": {
  "desde": "2026-11-13 05:00:00",
  "regla": "espinas",
  "todo": {
   "verde": {
    "n": 9,
    "aciertos": 8,
    "tasa": 0.8889,
    "intervalo": [
     0.565,
     0.9801
    ],
    "pide": 0.5966,
    "ventaja": 0.2923,
    "roiPlano": 0.5478
   },
   "amarillo": {
    "n": 8,
    "aciertos": 2,
    "tasa": 0.25,
    "intervalo": [
     0.0715,
     0.5907
    ],
    "pide": 0.5377,
    "ventaja": -0.2877,
    "roiPlano": -0.4562
   },
   "rojo": {
    "n": 2,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.6576
    ],
    "pide": 0.4487,
    "ventaja": -0.4487,
    "roiPlano": -1.0
   },
   "sinDato": {
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null,
    "pide": null,
    "ventaja": null,
    "roiPlano": null
   }
  },
  "nuevo": {
   "verde": {
    "n": 4,
    "aciertos": 4,
    "tasa": 1.0,
    "intervalo": [
     0.5101,
     1.0
    ],
    "pide": 0.6393,
    "ventaja": 0.3607,
    "roiPlano": 0.6125
   },
   "amarillo": {
    "n": 5,
    "aciertos": 1,
    "tasa": 0.2,
    "intervalo": [
     0.0362,
     0.6245
    ],
    "pide": 0.5317,
    "ventaja": -0.3317,
    "roiPlano": -0.57
   },
   "rojo": {
    "n": 1,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.7935
    ],
    "pide": 0.5128,
    "ventaja": -0.5128,
    "roiPlano": -1.0
   },
   "sinDato": {
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null,
    "pide": null,
    "ventaja": null,
    "roiPlano": null
   }
  },
  "criterio": {
   "escalon": 0,
   "proximoEscalon": 30,
   "escalones": [
    30,
    60
   ],
   "faltan": 24,
   "n": 6,
   "verdes": {
    "n": 4,
    "tasa": 1.0
   },
   "noVerdes": {
    "n": 6,
    "tasa": 0.1667,
    "intervalo": [
     0.0301,
     0.5635
    ]
   },
   "separacion": 0.8333,
   "nMinimo": 60,
   "separacionMinima": 0.1,
   "noVerdesDebajo": true,
   "cumple": false,
   "estado": "en_observacion",
   "texto": "en observación: 6 amarillos o rojos nuevos, el elegido gana 100.0 % en verde (4) y 16.7 % en amarillo o rojo (6, IC 3-56 %): +83.3 pts · faltan 24 no-verdes para el escalón 30"
  },
  "nota": "verde = la espina del elegido lo acompaña y la del rival no dice que siga; amarillo = la espina del elegido dice empate o la del rival dice que gana o empata; rojo = la espina del elegido dice que pierde (no apostar). Sale de las espinas del parte, no de la cuota. Calculado, nunca declarado, y fuera de la vista del analista (no va al recibo ni a un endpoint del token de Cowork). El criterio cuenta solo los partidos desde el 13/11/2026"
 },
 "marcador": {
  "desde": "2026-11-14 05:00:00",
  "todo": {
   "alineado": {
    "n": 6,
    "aciertos": 3,
    "tasa": 0.5,
    "intervalo": [
     0.1876,
     0.8124
    ],
    "pide": 0.5816,
    "ventaja": -0.0816,
    "roiPlano": -0.0783
   },
   "resto": {
    "n": 5,
    "aciertos": 3,
    "tasa": 0.6,
    "intervalo": [
     0.2307,
     0.8824
    ],
    "pide": 0.468,
    "ventaja": 0.132,
    "roiPlano": 0.25
   },
   "sinMarcador": {
    "n": 8,
    "aciertos": 4,
    "tasa": 0.5,
    "intervalo": [
     0.2152,
     0.7848
    ],
    "pide": 0.5925,
    "ventaja": -0.0925,
    "roiPlano": -0.1875
   },
   "verdeAlineado": {
    "n": 4,
    "aciertos": 3,
    "tasa": 0.75,
    "intervalo": [
     0.3006,
     0.9544
    ],
    "pide": 0.5752,
    "ventaja": 0.1748,
    "roiPlano": 0.3825
   }
  },
  "nuevo": {
   "alineado": {
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null,
    "pide": null,
    "ventaja": null,
    "roiPlano": null
   },
   "resto": {
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null,
    "pide": null,
    "ventaja": null,
    "roiPlano": null
   },
   "sinMarcador": {
    "n": 8,
    "aciertos": 4,
    "tasa": 0.5,
    "intervalo": [
     0.2152,
     0.7848
    ],
    "pide": 0.5925,
    "ventaja": -0.0925,
    "roiPlano": -0.1875
   },
   "verdeAlineado": {
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null,
    "pide": null,
    "ventaja": null,
    "roiPlano": null
   }
  },
  "criterio": {
   "escalon": 0,
   "proximoEscalon": 30,
   "escalones": [
    30,
    60
   ],
   "faltan": 30,
   "n": 0,
   "alineados": {
    "n": 0,
    "tasa": null,
    "intervalo": null
   },
   "resto": {
    "n": 0,
    "tasa": null
   },
   "separacion": null,
   "nMinimo": 60,
   "separacionMinima": 0.1,
   "alineadosEncima": false,
   "cumple": false,
   "estado": "en_observacion",
   "texto": "en observación: 0 alineados nuevos · faltan 30 alineados para el escalón 30"
  },
  "nota": "el marcador más probable del modelo de goles (el de la lista de Partidos), con la historia anterior al partido: el mismo al minuto 0. Se juzga el win rate; la cuota es información"
 },
 "medio": {
  "desde": "2026-11-14 05:00:00",
  "medio": [
   45.0,
   60.0
  ],
  "todo": {
   "puntaBaja": {
    "n": 4,
    "aciertos": 2,
    "tasa": 0.5,
    "intervalo": [
     0.15,
     0.85
    ],
    "pide": 0.4397,
    "ventaja": 0.0603,
    "roiPlano": 0.0875
   },
   "medio": {
    "n": 11,
    "aciertos": 6,
    "tasa": 0.5455,
    "intervalo": [
     0.2801,
     0.7873
    ],
    "pide": 0.5501,
    "ventaja": -0.0046,
    "roiPlano": 0.0164
   },
   "puntaAlta": {
    "n": 4,
    "aciertos": 2,
    "tasa": 0.5,
    "intervalo": [
     0.15,
     0.85
    ],
    "pide": 0.6898,
    "ventaja": -0.1898,
    "roiPlano": -0.3125
   },
   "puntas": {
    "n": 8,
    "aciertos": 4,
    "tasa": 0.5,
    "intervalo": [
     0.2152,
     0.7848
    ],
    "pide": 0.5647,
    "ventaja": -0.0647,
    "roiPlano": -0.1125
   }
  },
  "nuevo": {
   "puntaBaja": {
    "n": 2,
    "aciertos": 1,
    "tasa": 0.5,
    "intervalo": [
     0.0945,
     0.9055
    ],
    "pide": 0.4598,
    "ventaja": 0.0402,
    "roiPlano": 0.075
   },
   "medio": {
    "n": 3,
    "aciertos": 1,
    "tasa": 0.3333,
    "intervalo": [
     0.0615,
     0.7923
    ],
    "pide": 0.573,
    "ventaja": -0.2396,
    "roiPlano": -0.4667
   },
   "puntaAlta": {
    "n": 3,
    "aciertos": 2,
    "tasa": 0.6667,
    "intervalo": [
     0.2077,
     0.9385
    ],
    "pide": 0.7004,
    "ventaja": -0.0338,
    "roiPlano": -0.0833
   },
   "puntas": {
    "n": 5,
    "aciertos": 3,
    "tasa": 0.6,
    "intervalo": [
     0.2307,
     0.8824
    ],
    "pide": 0.6042,
    "ventaja": -0.0042,
    "roiPlano": -0.02
   }
  },
  "criterio": {
   "escalon": 0,
   "proximoEscalon": 30,
   "escalones": [
    30,
    60
   ],
   "faltan": 27,
   "n": 3,
   "puntas": {
    "n": 5,
    "ventaja": -0.0042,
    "roiPlano": -0.02
   },
   "medio": {
    "n": 3,
    "ventaja": -0.2396,
    "roiPlano": -0.4667
   },
   "separacion": 0.2354,
   "nMinimo": 60,
   "separacionMinima": 0.05,
   "cumple": false,
   "estado": "en_observacion",
   "texto": "en observación: 3 partidos nuevos del medio, la ventaja sobre la cuota es -0.4 pts en las puntas (5, plana -2.0 %) y -24.0 pts en el medio (3, plana -46.7 %): +23.5 pts · faltan 27 partidos del medio para el escalón 30"
  },
  "nota": "lo que la casa le da al elegido, sin margen. La ventaja es el acierto menos lo que pedía la cuota: acá el criterio SÍ mira la cuota, porque el hallazgo es dónde le sacamos algo"
 },
 "costumbre": {
  "desde": "2026-12-02 05:00:00",
  "ventana": 40,
  "minimo": 20,
  "ocasional": 20.0,
  "habitual": 50.0,
  "todo": {
   "bandas": [
    {
     "banda": "0-20",
     "n": 0,
     "aciertos": 0,
     "tasa": null,
     "intervalo": null,
     "casa": null
    },
    {
     "banda": "20-40",
     "n": 1,
     "aciertos": 0,
     "tasa": 0.0,
     "intervalo": [
      0.0,
      0.7935
     ],
     "casa": 35.9
    },
    {
     "banda": "40-60",
     "n": 13,
     "aciertos": 7,
     "tasa": 0.5385,
     "intervalo": [
      0.2914,
      0.7679
     ],
     "casa": 50.2
    },
    {
     "banda": "60-100",
     "n": 5,
     "aciertos": 3,
     "tasa": 0.6,
     "intervalo": [
      0.2307,
      0.8824
     ],
     "casa": 64.3
    }
   ],
   "sinNumero": 0
  },
  "nuevo": {
   "bandas": [
    {
     "banda": "0-20",
     "n": 0,
     "aciertos": 0,
     "tasa": null,
     "intervalo": null,
     "casa": null
    },
    {
     "banda": "20-40",
     "n": 0,
     "aciertos": 0,
     "tasa": null,
     "intervalo": null,
     "casa": null
    },
    {
     "banda": "40-60",
     "n": 5,
     "aciertos": 2,
     "tasa": 0.4,
     "intervalo": [
      0.1176,
      0.7693
     ],
     "casa": 49.8
    },
    {
     "banda": "60-100",
     "n": 3,
     "aciertos": 2,
     "tasa": 0.6667,
     "intervalo": [
      0.2077,
      0.9385
     ],
     "casa": 66.9
    }
   ],
   "sinNumero": 0
  }
 },
 "cierreTorneo": {
  "desde": "2026-12-03 05:00:00",
  "fechas": 3,
  "todo": {
   "enCierre": {
    "n": 6,
    "aciertos": 4,
    "tasa": 0.6667,
    "intervalo": [
     0.3,
     0.9032
    ]
   },
   "fueraDelCierre": {
    "n": 1,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.7935
    ]
   },
   "otrasLigas": {
    "n": 12,
    "aciertos": 6,
    "tasa": 0.5,
    "intervalo": [
     0.2538,
     0.7462
    ]
   }
  },
  "nuevo": {
   "enCierre": {
    "n": 2,
    "aciertos": 1,
    "tasa": 0.5,
    "intervalo": [
     0.0945,
     0.9055
    ]
   },
   "fueraDelCierre": {
    "n": 1,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.7935
    ]
   },
   "otrasLigas": {
    "n": 5,
    "aciertos": 3,
    "tasa": 0.6,
    "intervalo": [
     0.2307,
     0.8824
    ]
   }
  }
 },
 "ciego": {
  "desde": "2026-11-22 05:00:00",
  "n": 0,
  "sinCiego": 8,
  "ciego": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "intervalo": null
  },
  "publicado": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "intervalo": null
  },
  "casa": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "intervalo": null
  },
  "brier": null,
  "distanciaCasa": null,
  "desacuerdo": {
   "n": 0,
   "ciego": 0,
   "casa": 0,
   "ninguno": 0
  },
  "publicadoCambio": {
   "n": 0,
   "ciego": 0,
   "publicado": 0
  },
  "calibracion": [
   {
    "tramo": "<40",
    "n": 0,
    "dijo": null,
    "paso": null,
    "intervalo": null
   },
   {
    "tramo": "40-49",
    "n": 0,
    "dijo": null,
    "paso": null,
    "intervalo": null
   },
   {
    "tramo": "50-59",
    "n": 0,
    "dijo": null,
    "paso": null,
    "intervalo": null
   },
   {
    "tramo": "60-69",
    "n": 0,
    "dijo": null,
    "paso": null,
    "intervalo": null
   },
   {
    "tramo": "70+",
    "n": 0,
    "dijo": null,
    "paso": null,
    "intervalo": null
   }
  ],
  "texto": "Todavía no hay partidos cerrados con 1X2 ciego: cuenta desde los del 22/11/2026. Se juzga por acierto contra la casa en los mismos partidos."
 },
 "conclusion": {
  "desde": "2026-12-20 05:00:00",
  "partidos": 5,
  "porValor": [
   {
    "valor": "localConTodo",
    "dice": "gana el local, y es para ir con todo",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "local",
    "dice": "gana el local",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "noLocal",
    "dice": "el local no gana: por ahí no ir",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   },
   {
    "valor": "noIr",
    "dice": "no sé: no apostar",
    "n": 1,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.7935
    ]
   },
   {
    "valor": "noVisita",
    "dice": "el visitante no gana: por ahí no ir",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "visita",
    "dice": "gana el visitante",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "visitaConTodo",
    "dice": "gana el visitante, y es para ir con todo",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   }
  ],
  "conTodo": {
   "n": 1,
   "aciertos": 1,
   "tasa": 1.0,
   "intervalo": [
    0.2065,
    1.0
   ]
  },
  "gana": {
   "n": 2,
   "aciertos": 2,
   "tasa": 1.0,
   "intervalo": [
    0.3424,
    1.0
   ]
  },
  "noGana": {
   "n": 1,
   "aciertos": 1,
   "tasa": 1.0,
   "intervalo": [
    0.2065,
    1.0
   ]
  },
  "noIr": {
   "n": 1,
   "aciertos": 0,
   "tasa": 0.0,
   "intervalo": [
    0.0,
    0.7935
   ]
  },
  "tropiezoFuera": {
   "n": 4,
   "aciertos": 2,
   "tasa": 0.5,
   "intervalo": [
    0.15,
    0.85
   ]
  },
  "contraNumero": {
   "n": 2,
   "conclusion": 2,
   "numero": 0
  }
 },
 "conclusionReconstruida": {
  "desde": "2026-12-15 03:18:00",
  "jugadasAlSellar": 3,
  "partidos": 3,
  "porValor": [
   {
    "valor": "localConTodo",
    "dice": "gana el local, y es para ir con todo",
    "n": 1,
    "aciertos": 0,
    "tasa": 0.0,
    "intervalo": [
     0.0,
     0.7935
    ]
   },
   {
    "valor": "local",
    "dice": "gana el local",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "noLocal",
    "dice": "el local no gana: por ahí no ir",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   },
   {
    "valor": "noIr",
    "dice": "no sé: no apostar",
    "n": 1,
    "aciertos": 1,
    "tasa": 1.0,
    "intervalo": [
     0.2065,
     1.0
    ]
   },
   {
    "valor": "noVisita",
    "dice": "el visitante no gana: por ahí no ir",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   },
   {
    "valor": "visita",
    "dice": "gana el visitante",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   },
   {
    "valor": "visitaConTodo",
    "dice": "gana el visitante, y es para ir con todo",
    "n": 0,
    "aciertos": 0,
    "tasa": null,
    "intervalo": null
   }
  ],
  "conTodo": {
   "n": 1,
   "aciertos": 0,
   "tasa": 0.0,
   "intervalo": [
    0.0,
    0.7935
   ]
  },
  "gana": {
   "n": 1,
   "aciertos": 1,
   "tasa": 1.0,
   "intervalo": [
    0.2065,
    1.0
   ]
  },
  "noGana": {
   "n": 0,
   "aciertos": 0,
   "tasa": null,
   "intervalo": null
  },
  "noIr": {
   "n": 1,
   "aciertos": 1,
   "tasa": 1.0,
   "intervalo": [
    0.2065,
    1.0
   ]
  },
  "tropiezoFuera": {
   "n": 2,
   "aciertos": 1,
   "tasa": 0.5,
   "intervalo": [
    0.0945,
    0.9055
   ]
  },
  "contraNumero": {
   "n": 0,
   "conclusion": 0,
   "numero": 0
  }
 },
 "apuestas": [
  {
   "fixtureId": 900018,
   "pitazo": "2026-12-21 20:00:00",
   "partido": {
    "local": "Man City",
    "visita": "Everton",
    "liga": "Premier League"
   },
   "depositadoEn": "2026-12-21 12:30:00",
   "versiones": {
    "sad-analysis": "v5.1",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 72.0,
    "empate": 17.0,
    "visita": 11.0
   },
   "cuotas": {
    "local": 1.33,
    "empate": 5.4,
    "visita": 9.0
   },
   "mercado": {
    "local": 71.9,
    "empate": 17.7,
    "visita": 10.4
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 0.7,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 62.5,
    "rival": 7.5,
    "partidos": 40,
    "banda": "60-100"
   },
   "cuotasDc": {},
   "conclusion": {
    "valor": "local",
    "frase": "Gana el City.",
    "porque": "el Everton no le hizo gol a nadie de arriba en la temporada",
    "contraNumero": false
   },
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 0,
    "activo": true
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0013,
    "valor": -0.01
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 0.989,
     "ganancia": 0.3264,
     "banca": 99.22,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0468,
     "ganancia": 0.3454,
     "banca": 105.02,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9745,
     "ganancia": 0.3216,
     "banca": 97.77,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9745,
     "ganancia": 0.3216,
     "banca": 97.77,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 0.9874,
     "ganancia": 0.3258,
     "banca": 99.07,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 99.28,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 98.5,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 99.28,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 99.13,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.23,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.63,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": 0.66,
     "banca": 106.02,
     "linea": 3,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 99.51,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 101.5,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 2.76,
     "ganancia": 0.9108,
     "banca": 100.37,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 0.9505,
     "ganancia": 0.3137,
     "banca": 95.36,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.9011,
     "ganancia": 0.9574,
     "banca": 97.66,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0468,
     "ganancia": 0.3454,
     "banca": 105.02,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": "local",
     "monto": 0.9942,
     "ganancia": 0.3281,
     "banca": 99.74,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "cierre de torneo: al elegido le quedan 0 partidos"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": "local",
     "monto": 0.9984,
     "ganancia": 0.3295,
     "banca": 100.17,
     "linea": 1,
     "motivo": ""
    },
    "ganarFijo": {
     "seleccion": "local",
     "monto": 4.8596,
     "ganancia": 1.6037,
     "banca": 98.8,
     "linea": null,
     "motivo": ""
    },
    "conclusion": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.33,
     "banca": 104.62,
     "linea": null,
     "motivo": ""
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.6,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": "local",
     "monto": 4.8596,
     "ganancia": 1.6037,
     "banca": 98.8,
     "linea": null,
     "motivo": ""
    }
   }
  },
  {
   "fixtureId": 900017,
   "pitazo": "2026-12-21 15:00:00",
   "partido": {
    "local": "Sevilla FC",
    "visita": "Girona",
    "liga": "LaLiga"
   },
   "depositadoEn": "2026-12-21 09:10:00",
   "versiones": {
    "sad-analysis": "v5.1",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 45.0,
    "empate": 28.0,
    "visita": 27.0
   },
   "cuotas": {
    "local": 2.15,
    "empate": 3.3,
    "visita": 3.6
   },
   "mercado": {
    "local": 44.4,
    "empate": 28.9,
    "visita": 26.7
   },
   "resultado": "local",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice cero: que no pierde"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "cero",
    "espinas": {
     "a": "positiva",
     "b": "cero"
    },
    "distancia": 0.9,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 55.0,
    "rival": 22.5,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": {
    "valor": "noIr",
    "frase": "No sé: no apostar.",
    "porque": "dos cambios de once sin confirmar en el Sevilla",
    "contraNumero": false
   },
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0108,
    "valor": -0.028
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 0.9777,
     "ganancia": 1.1244,
     "banca": 98.9,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.45,
     "linea": null,
     "motivo": "le damos 45 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.45,
     "linea": null,
     "motivo": "le damos 45 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 0.9762,
     "ganancia": 1.1226,
     "banca": 98.74,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.15,
     "banca": 98.95,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.15,
     "banca": 98.95,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.15,
     "banca": 98.8,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.23,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.63,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 4.0,
     "ganancia": 4.6,
     "banca": 105.36,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.18,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 2.2576,
     "ganancia": 2.5962,
     "banca": 99.46,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 0.9397,
     "ganancia": 1.0807,
     "banca": 95.05,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.4492,
     "ganancia": 2.8166,
     "banca": 96.7,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.84,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.29,
     "linea": null,
     "motivo": "la conclusión dice no ir"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.6,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900016,
   "pitazo": "2026-12-20 20:00:00",
   "partido": {
    "local": "Newcastle",
    "visita": "Aston Villa",
    "liga": "Premier League"
   },
   "depositadoEn": "2026-12-20 11:20:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 47.0,
    "empate": 26.0,
    "visita": 27.0
   },
   "cuotas": {
    "local": 2.05,
    "empate": 3.6,
    "visita": 3.5
   },
   "mercado": {
    "local": 46.2,
    "empate": 26.3,
    "visita": 27.5
   },
   "resultado": "visita",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-ELEGIDO-EMPATA",
      "detalle": "la espina del elegido (local) dice empate, no que gane"
     },
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "cero",
    "espinaRival": "positiva",
    "espinas": {
     "a": "cero",
     "b": "positiva"
    },
    "distancia": 0.8,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 52.5,
    "rival": 20.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {
    "1X": 1.32,
    "X2": 1.72
   },
   "conclusion": {
    "valor": "visita",
    "frase": "Gana el Villa.",
    "porque": "Newcastle sin Isak ni Guimarães; el Villa viene de cuatro victorias",
    "contraNumero": true
   },
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.022,
    "valor": -0.055
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 0.9876,
     "ganancia": -0.9876,
     "banca": 97.77,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.45,
     "linea": null,
     "motivo": "le damos 47 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.45,
     "linea": null,
     "motivo": "le damos 47 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.62,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 97.8,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 97.8,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 97.65,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.23,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.63,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.76,
     "linea": 3,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.18,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 96.86,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 93.97,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 93.89,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.84,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": "visita",
     "monto": 1.0,
     "ganancia": 2.5,
     "banca": 104.29,
     "linea": null,
     "motivo": ""
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.6,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900015,
   "pitazo": "2026-12-20 17:30:00",
   "partido": {
    "local": "Getafe",
    "visita": "Real Madrid",
    "liga": "LaLiga"
   },
   "depositadoEn": "2026-12-20 10:05:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 18.0,
    "empate": 25.0,
    "visita": 57.0
   },
   "cuotas": {
    "local": 5.2,
    "empate": 3.8,
    "visita": 1.65
   },
   "mercado": {
    "local": 18.4,
    "empate": 25.3,
    "visita": 56.3
   },
   "resultado": "empate",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice cero: que no pierde"
     }
    ],
    "elegido": "visita",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "cero",
    "espinas": {
     "a": "cero",
     "b": "positiva"
    },
    "distancia": 0.7,
    "marcadorSigno": "visita"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 47.5,
    "rival": 22.5,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {
    "1X": 1.95,
    "X2": 1.18
   },
   "conclusion": {
    "valor": "noVisita",
    "frase": "El Madrid no gana en Getafe.",
    "porque": "rota a seis titulares antes de la Champions",
    "contraNumero": true
   },
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 5,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "visita",
   "kelly": {
    "seleccion": "local",
    "fraccion": -0.0152,
    "valor": -0.064
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "visita",
     "monto": 0.9976,
     "ganancia": -0.9976,
     "banca": 98.76,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": "visita",
     "monto": 0.9843,
     "ganancia": -0.9843,
     "banca": 97.45,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "visita",
     "monto": 0.9843,
     "ganancia": -0.9843,
     "banca": 97.45,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.62,
     "linea": null,
     "motivo": "la casa le da 56 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "visita",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.8,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "visita",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.8,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.65,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 48 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.23,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.63,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "visita",
     "monto": 2.0,
     "ganancia": -2.0,
     "banca": 101.76,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.18,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.17,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 96.86,
     "linea": null,
     "motivo": "la casa le da 56 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 93.97,
     "linea": null,
     "motivo": "la casa le da 56 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 93.89,
     "linea": null,
     "motivo": "la casa le da 56 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.68,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.42,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.84,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "la casa le da 56 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": "1X",
     "monto": 1.0,
     "ganancia": 0.95,
     "banca": 101.79,
     "linea": null,
     "motivo": ""
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.6,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 97.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900014,
   "pitazo": "2026-12-20 15:00:00",
   "partido": {
    "local": "Arsenal",
    "visita": "Brentford",
    "liga": "Premier League"
   },
   "depositadoEn": "2026-12-20 09:40:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 68.0,
    "empate": 19.0,
    "visita": 13.0
   },
   "cuotas": {
    "local": 1.42,
    "empate": 4.8,
    "visita": 7.5
   },
   "mercado": {
    "local": 67.5,
    "empate": 19.9,
    "visita": 12.6
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 0.9,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 70.0,
    "rival": 22.5,
    "partidos": 40,
    "banda": "60-100"
   },
   "cuotasDc": {},
   "conclusion": {
    "valor": "localConTodo",
    "frase": "Gana el Arsenal, con todo.",
    "porque": "Brentford llega sin sus dos centrales titulares",
    "contraNumero": false
   },
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0038,
    "valor": -0.025
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 0.9934,
     "ganancia": 0.4172,
     "banca": 99.76,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0424,
     "ganancia": 0.4378,
     "banca": 104.68,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9802,
     "ganancia": 0.4117,
     "banca": 98.43,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9802,
     "ganancia": 0.4117,
     "banca": 98.43,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 0.9721,
     "ganancia": 0.4083,
     "banca": 97.62,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.42,
     "banca": 99.8,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.42,
     "banca": 98.17,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.42,
     "banca": 99.8,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.42,
     "banca": 98.65,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.23,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.63,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 4.0,
     "ganancia": 1.68,
     "banca": 103.76,
     "linea": 3,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 4.0,
     "ganancia": 1.68,
     "banca": 99.18,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 10.091,
     "ganancia": 4.2382,
     "banca": 101.17,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 6.665,
     "ganancia": 2.7993,
     "banca": 96.86,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 1.8823,
     "ganancia": 0.7906,
     "banca": 93.97,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.7815,
     "ganancia": 1.1682,
     "banca": 93.89,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0424,
     "ganancia": 0.4378,
     "banca": 104.68,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": "local",
     "monto": 0.99,
     "ganancia": 0.4158,
     "banca": 99.42,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": "local",
     "monto": 0.99,
     "ganancia": 0.4158,
     "banca": 99.42,
     "linea": null,
     "motivo": ""
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": 0.84,
     "banca": 99.84,
     "linea": 1,
     "motivo": ""
    },
    "ganarFijo": {
     "seleccion": "local",
     "monto": 4.7596,
     "ganancia": 1.999,
     "banca": 97.19,
     "linea": null,
     "motivo": ""
    },
    "conclusion": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": 0.84,
     "banca": 100.84,
     "linea": null,
     "motivo": ""
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.6,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": "local",
     "monto": 4.7596,
     "ganancia": 1.999,
     "banca": 97.19,
     "linea": null,
     "motivo": ""
    }
   }
  },
  {
   "fixtureId": 900021,
   "pitazo": "2026-12-18 19:30:00",
   "partido": {
    "local": "Leverkusen",
    "visita": "Mainz",
    "liga": "Bundesliga"
   },
   "depositadoEn": "2026-12-18 09:50:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 61.0,
    "empate": 22.0,
    "visita": 17.0
   },
   "cuotas": {
    "local": 1.55,
    "empate": 4.3,
    "visita": 5.9
   },
   "mercado": {
    "local": 61.4,
    "empate": 22.3,
    "visita": 16.3
   },
   "resultado": "visita",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice cero: que no pierde"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "cero",
    "espinas": {
     "a": "positiva",
     "b": "cero"
    },
    "distancia": 0.7,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 60.0,
    "rival": 22.5,
    "partidos": 40,
    "banda": "60-100"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": {
    "valor": "localConTodo",
    "frase": "Gana el Leverkusen, con todo.",
    "porque": "el Mainz suma cinco partidos sin ganar fuera",
    "jugado": true,
    "contraNumero": false
   },
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 3,
    "activo": true
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": 0.0006,
    "valor": 0.003
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0034,
     "ganancia": -1.0034,
     "banca": 99.34,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.24,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9901,
     "ganancia": -0.9901,
     "banca": 98.02,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9901,
     "ganancia": -0.9901,
     "banca": 98.02,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 0.9819,
     "ganancia": -0.9819,
     "banca": 97.21,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.38,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 97.75,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.38,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.23,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "visita",
     "monto": 0.063,
     "ganancia": 0.3087,
     "banca": 103.23,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "visita",
     "monto": 0.0311,
     "ganancia": 0.1524,
     "banca": 101.63,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "visita",
     "monto": 0.0154,
     "ganancia": 0.0755,
     "banca": 100.82,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 102.08,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": -2.0,
     "banca": 97.5,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 2.8182,
     "ganancia": -2.8182,
     "banca": 96.93,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 3.3162,
     "ganancia": -3.3162,
     "banca": 94.06,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 0.9412,
     "ganancia": -0.9412,
     "banca": 93.17,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.8676,
     "ganancia": -2.8676,
     "banca": 92.72,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.24,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": -2.0,
     "banca": 98.6,
     "linea": null,
     "motivo": ""
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900020,
   "pitazo": "2026-12-17 20:00:00",
   "partido": {
    "local": "Lyon",
    "visita": "Lille",
    "liga": "Ligue 1"
   },
   "depositadoEn": "2026-12-17 10:30:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 44.0,
    "empate": 28.0,
    "visita": 28.0
   },
   "cuotas": {
    "local": 2.2,
    "empate": 3.3,
    "visita": 3.4
   },
   "mercado": {
    "local": 43.8,
    "empate": 29.2,
    "visita": 27.0
   },
   "resultado": "empate",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-ELEGIDO-EMPATA",
      "detalle": "la espina del elegido (local) dice empate, no que gane"
     },
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "cero",
    "espinaRival": "positiva",
    "espinas": {
     "a": "cero",
     "b": "positiva"
    },
    "distancia": 1.2,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 40.0,
    "rival": 30.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": {
    "valor": "noIr",
    "frase": "No sé: no apostar.",
    "porque": "dos equipos parejos y el Lyon sin su nueve",
    "jugado": true,
    "contraNumero": false
   },
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.02,
    "valor": -0.048
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0136,
     "ganancia": -1.0136,
     "banca": 100.34,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.24,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.01,
     "linea": null,
     "motivo": "le damos 44 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.01,
     "linea": null,
     "motivo": "le damos 44 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 0.9919,
     "ganancia": -0.9919,
     "banca": 98.19,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.38,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.38,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.23,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 40 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.93,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.47,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.74,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": -2.0,
     "banca": 103.08,
     "linea": 3,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 1.6134,
     "ganancia": -1.6134,
     "banca": 97.38,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 4.048,
     "ganancia": -4.048,
     "banca": 94.12,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.4509,
     "ganancia": -2.4509,
     "banca": 95.59,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.24,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.6,
     "linea": null,
     "motivo": "la conclusión dice no ir"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900019,
   "pitazo": "2026-12-16 20:00:00",
   "partido": {
    "local": "Inter",
    "visita": "Bologna",
    "liga": "Serie A"
   },
   "depositadoEn": "2026-12-16 11:00:00",
   "versiones": {
    "sad-analysis": "v5.0",
    "efe-clasificador": "v2.0",
    "teorema-del-echado": "v0.2.0",
    "diagnostico-tactico": "v2.0"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 58.0,
    "empate": 24.0,
    "visita": 18.0
   },
   "cuotas": {
    "local": 1.6,
    "empate": 4.0,
    "visita": 5.8
   },
   "mercado": {
    "local": 58.5,
    "empate": 24.0,
    "visita": 17.5
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 0.5,
    "marcadorSigno": "local"
   },
   "marcador": null,
   "costumbre": {
    "elegido": 50.0,
    "rival": 17.5,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": {
    "valor": "local",
    "frase": "Gana el Inter.",
    "porque": "el Bologna llega con la defensa de suplentes",
    "jugado": true,
    "contraNumero": false
   },
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": 0.0092,
    "valor": 0.044
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0075,
     "ganancia": 0.6045,
     "banca": 101.36,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0362,
     "ganancia": 0.6217,
     "banca": 104.24,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9842,
     "ganancia": 0.5905,
     "banca": 99.01,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9842,
     "ganancia": 0.5905,
     "banca": 99.01,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.19,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.6,
     "banca": 101.38,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.6,
     "banca": 101.38,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.6,
     "banca": 99.23,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "visita",
     "monto": 0.9522,
     "ganancia": -0.9522,
     "banca": 102.93,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "visita",
     "monto": 0.4672,
     "ganancia": -0.4672,
     "banca": 101.47,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "visita",
     "monto": 0.2314,
     "ganancia": -0.2314,
     "banca": 100.74,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.6,
     "banca": 105.08,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.99,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.16,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.04,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0362,
     "ganancia": 0.6217,
     "banca": 104.24,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.6,
     "banca": 100.6,
     "linea": null,
     "motivo": ""
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "la casa le da 58 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900013,
   "pitazo": "2026-11-13 21:00:00",
   "partido": {
    "local": "Juventus",
    "visita": "Lazio",
    "liga": "Serie A"
   },
   "depositadoEn": "2026-11-13 12:30:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 50.0,
    "empate": 28.0,
    "visita": 22.0
   },
   "cuotas": {
    "local": 1.95,
    "empate": 3.4,
    "visita": 4.2
   },
   "mercado": {
    "local": 49.5,
    "empate": 28.4,
    "visita": 22.1
   },
   "resultado": "empate",
   "semaforo": {
    "estado": "noApostar",
    "motivos": [
     {
      "codigo": "ESPINA-CONTRA-EL-ELEGIDO",
      "detalle": "la espina del elegido (local) dice que pierde: se lo eligió contra su propia lectura"
     },
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "negativa",
    "espinaRival": "positiva",
    "espinas": {
     "a": "negativa",
     "b": "positiva"
    },
    "distancia": 0.5,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.126,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 50.0,
    "rival": 30.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "empate",
    "fraccion": -0.02,
    "valor": -0.048
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0065,
     "ganancia": -1.0065,
     "banca": 100.75,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.62,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 50 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 50 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.19,
     "linea": null,
     "motivo": "la casa le da 50 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.78,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.78,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.63,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.88,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.94,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.97,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 104.48,
     "linea": 3,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.99,
     "linea": null,
     "motivo": "la casa le da 50 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.16,
     "linea": null,
     "motivo": "la casa le da 50 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.04,
     "linea": null,
     "motivo": "la casa le da 50 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.62,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "la casa le da 50 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    }
   }
  },
  {
   "fixtureId": 900012,
   "pitazo": "2026-11-13 19:45:00",
   "partido": {
    "local": "Benfica",
    "visita": "Porto",
    "liga": "Liga Portugal"
   },
   "depositadoEn": "2026-11-13 12:10:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 46.0,
    "empate": 27.0,
    "visita": 27.0
   },
   "cuotas": {
    "local": 2.1,
    "empate": 3.4,
    "visita": 3.6
   },
   "mercado": {
    "local": 45.6,
    "empate": 28.2,
    "visita": 26.2
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 1.2,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-0",
    "prob": 0.117,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 42.5,
    "rival": 30.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 0,
    "activo": true
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0108,
    "valor": -0.028
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0065,
     "ganancia": 1.1072,
     "banca": 101.76,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0249,
     "ganancia": 1.1274,
     "banca": 103.62,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 46 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 46 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.19,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.1,
     "banca": 101.78,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.1,
     "banca": 101.78,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.63,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 42 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.88,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.94,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.97,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": 2.2,
     "banca": 105.48,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.99,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.16,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.04,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0249,
     "ganancia": 1.1274,
     "banca": 103.62,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "cierre de torneo: al elegido le quedan 0 partidos"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900011,
   "pitazo": "2026-11-12 20:00:00",
   "partido": {
    "local": "Napoli",
    "visita": "Roma",
    "liga": "Serie A"
   },
   "depositadoEn": "2026-11-12 10:30:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 47.0,
    "empate": 28.0,
    "visita": 25.0
   },
   "cuotas": {
    "local": 2.05,
    "empate": 3.35,
    "visita": 3.9
   },
   "mercado": {
    "local": 46.4,
    "empate": 28.4,
    "visita": 24.4
   },
   "resultado": null,
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 0.6,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.122,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 42.5,
    "rival": 27.5,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 65.0,
    "cuotaMas": 1.52,
    "total": null,
    "nivelLargo": 5.7
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0086,
    "valor": -0.025
   },
   "estado": "pendiente",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0065,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0249,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "le damos 47 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "le damos 47 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "partido parejo: en la casa ningún lado pasa del 50 %"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 42 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": null,
     "banca": null,
     "linea": 2,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0249,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": null,
     "banca": null,
     "linea": null,
     "motivo": "la casa le da 46 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900009,
   "pitazo": "2026-11-12 01:00:00",
   "partido": {
    "local": "Alianza Lima",
    "visita": "Universitario",
    "liga": "Liga 1"
   },
   "depositadoEn": "2026-11-11 15:40:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 38.0,
    "empate": 31.0,
    "visita": 31.0
   },
   "cuotas": {
    "local": 2.6,
    "empate": 3.0,
    "visita": 3.0
   },
   "mercado": {
    "local": 35.9,
    "empate": 32.0,
    "visita": 32.1
   },
   "resultado": "visita",
   "semaforo": {
    "estado": "noApostar",
    "motivos": [
     {
      "codigo": "ESPINA-CONTRA-EL-ELEGIDO",
      "detalle": "la espina del elegido (local) dice que pierde: se lo eligió contra su propia lectura"
     },
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "negativa",
    "espinaRival": "positiva",
    "espinas": {
     "a": "negativa",
     "b": "positiva"
    },
    "distancia": 2.1,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.13,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 25.0,
    "rival": 30.0,
    "partidos": 40,
    "banda": "20-40"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 3,
    "activo": true
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "local",
    "fraccion": -0.0075,
    "valor": -0.012
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0167,
     "ganancia": -1.0167,
     "banca": 100.65,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.49,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 38 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.42,
     "linea": null,
     "motivo": "le damos 38 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.46,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 1.0019,
     "ganancia": -1.0019,
     "banca": 99.19,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.68,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.68,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.63,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 25 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.88,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.94,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.97,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 103.28,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 1.2083,
     "ganancia": -1.2083,
     "banca": 98.99,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 2.024,
     "ganancia": -2.024,
     "banca": 98.16,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 1.8733,
     "ganancia": -1.8733,
     "banca": 98.04,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.49,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 95.19,
     "linea": null,
     "motivo": "semáforo en rojo: no apostar"
    }
   }
  },
  {
   "fixtureId": 900008,
   "pitazo": "2026-11-11 21:00:00",
   "partido": {
    "local": "PSG",
    "visita": "Marseille",
    "liga": "Ligue 1"
   },
   "depositadoEn": "2026-11-11 12:20:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 63.0,
    "empate": 20.0,
    "visita": 17.0
   },
   "cuotas": {
    "local": 1.52,
    "empate": 4.4,
    "visita": 6.0
   },
   "mercado": {
    "local": 63.4,
    "empate": 21.3,
    "visita": 15.3
   },
   "resultado": "empate",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 1.7,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "2-0",
    "prob": 0.112,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 72.5,
    "rival": 10.0,
    "partidos": 40,
    "banda": "60-100"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 66.0,
    "cuotaMas": 1.5,
    "total": 4,
    "nivelLargo": 5.6
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": 0.004,
    "valor": 0.02
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0269,
     "ganancia": -1.0269,
     "banca": 101.67,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0353,
     "ganancia": -1.0353,
     "banca": 102.49,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9942,
     "ganancia": -0.9942,
     "banca": 98.42,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9942,
     "ganancia": -0.9942,
     "banca": 98.42,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": "mas25",
     "monto": 0.9996,
     "ganancia": 0.4998,
     "banca": 100.46,
     "linea": null,
     "motivo": ""
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 1.012,
     "ganancia": -1.012,
     "banca": 100.19,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 101.68,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.75,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 101.68,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.63,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "visita",
     "monto": 0.4172,
     "ganancia": -0.4172,
     "banca": 103.88,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "visita",
     "monto": 0.2043,
     "ganancia": -0.2043,
     "banca": 101.94,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "visita",
     "monto": 0.1011,
     "ganancia": -0.1011,
     "banca": 100.97,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 104.28,
     "linea": 2,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.5,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.75,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.2,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 1.012,
     "ganancia": -1.012,
     "banca": 100.19,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 3.09,
     "ganancia": -3.09,
     "banca": 99.91,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0353,
     "ganancia": -1.0353,
     "banca": 102.49,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": 1,
     "motivo": ""
    },
    "ganarFijo": {
     "seleccion": "local",
     "monto": 4.8077,
     "ganancia": -4.8077,
     "banca": 95.19,
     "linea": null,
     "motivo": ""
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": "local",
     "monto": 4.8077,
     "ganancia": -4.8077,
     "banca": 95.19,
     "linea": null,
     "motivo": ""
    }
   }
  },
  {
   "fixtureId": 900007,
   "pitazo": "2026-11-11 19:00:00",
   "partido": {
    "local": "Bayern",
    "visita": "Dortmund",
    "liga": "Bundesliga"
   },
   "depositadoEn": "2026-11-11 12:05:00",
   "versiones": {
    "sad-analysis": "v4.5",
    "efe-clasificador": "v1.10",
    "teorema-del-echado": "v0.1.26",
    "diagnostico-tactico": "v1.8"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 58.0,
    "empate": 22.0,
    "visita": 20.0
   },
   "cuotas": {
    "local": 1.68,
    "empate": 4.2,
    "visita": 4.6
   },
   "mercado": {
    "local": 57.2,
    "empate": 22.9,
    "visita": 19.9
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 0.9,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "2-1",
    "prob": 0.104,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 65.0,
    "rival": 12.5,
    "partidos": 40,
    "banda": "60-100"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 70.0,
    "cuotaMas": 1.42,
    "total": 3,
    "nivelLargo": 6.4
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": -0.0222,
    "valor": -0.08
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.02,
     "ganancia": 0.6936,
     "banca": 102.69,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0283,
     "ganancia": 0.6992,
     "banca": 103.53,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9875,
     "ganancia": 0.6715,
     "banca": 99.42,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9875,
     "ganancia": 0.6715,
     "banca": 99.42,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": "mas25",
     "monto": 0.9954,
     "ganancia": 0.4181,
     "banca": 99.96,
     "linea": null,
     "motivo": ""
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.2,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.68,
     "banca": 102.68,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.68,
     "banca": 102.68,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.68,
     "banca": 100.63,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 104.29,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.15,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.07,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.68,
     "banca": 105.28,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.2,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.2,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0283,
     "ganancia": 0.6992,
     "banca": 103.53,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 57 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900006,
   "pitazo": "2026-10-29 20:00:00",
   "partido": {
    "local": "Real Madrid",
    "visita": "Barcelona",
    "liga": "LaLiga"
   },
   "depositadoEn": "2026-10-29 15:01:00",
   "versiones": {
    "sad-analysis": "v4.2",
    "efe-clasificador": "v1.8",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 40.0,
    "empate": 26.0,
    "visita": 34.0
   },
   "cuotas": {
    "local": 2.2,
    "empate": 3.7,
    "visita": 3.2
   },
   "mercado": {
    "local": 43.8,
    "empate": 26.1,
    "visita": 30.1
   },
   "resultado": "local",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-ELEGIDO-EMPATA",
      "detalle": "la espina del elegido (local) dice empate, no que gane"
     },
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "cero",
    "espinaRival": "positiva",
    "espinas": {
     "a": "cero",
     "b": "positiva"
    },
    "distancia": 3.9,
    "marcadorSigno": "empate"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.119,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 50.0,
    "rival": 20.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": null,
    "cuotaMas": null,
    "total": null,
    "nivelLargo": null
   },
   "cierreTorneo": {
    "restan": 0,
    "activo": true
   },
   "enElMedio": false,
   "elegido": "local",
   "kelly": {
    "seleccion": "visita",
    "fraccion": 0.04,
    "valor": 0.088
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0005,
     "ganancia": 1.2006,
     "banca": 102.0,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.83,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "le damos 40 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 98.75,
     "linea": null,
     "motivo": "le damos 40 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.54,
     "linea": null,
     "motivo": "sin la cuota de más/menos 2,5 capturada"
    },
    "metodoFueraMedio": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 101.2,
     "linea": null,
     "motivo": ""
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 102.0,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 102.0,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 99.95,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "visita",
     "monto": 4.1305,
     "ganancia": -4.1305,
     "banca": 104.29,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "visita",
     "monto": 2.0328,
     "ganancia": -2.0328,
     "banca": 102.15,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "visita",
     "monto": 1.0082,
     "ganancia": -1.0082,
     "banca": 101.07,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 4.0,
     "ganancia": 4.8,
     "banca": 104.6,
     "linea": 2,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.5,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.75,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 101.2,
     "linea": 1,
     "motivo": ""
    },
    "martingalaCuidada": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.2,
     "banca": 101.2,
     "linea": 1,
     "motivo": ""
    },
    "mixtaFueraMedio": {
     "seleccion": "local",
     "monto": 2.5,
     "ganancia": 3.0,
     "banca": 103.0,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.83,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900005,
   "pitazo": "2026-10-29 19:30:00",
   "partido": {
    "local": "Liverpool",
    "visita": "Chelsea",
    "liga": "Premier League"
   },
   "depositadoEn": "2026-10-29 09:55:00",
   "versiones": {
    "sad-analysis": "v4.2",
    "efe-clasificador": "v1.8",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 60.0,
    "empate": 22.0,
    "visita": 18.0
   },
   "cuotas": {
    "local": 1.75,
    "empate": 3.9,
    "visita": 4.6
   },
   "mercado": {
    "local": 54.7,
    "empate": 24.5,
    "visita": 20.8
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 5.3,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "2-1",
    "prob": 0.102,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 57.5,
    "rival": 30.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 62.0,
    "cuotaMas": 1.6,
    "total": 2,
    "nivelLargo": 5.9
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "local",
    "fraccion": 0.0667,
    "valor": 0.05
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0005,
     "ganancia": 0.7504,
     "banca": 100.8,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0206,
     "ganancia": 0.7654,
     "banca": 102.83,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.9801,
     "ganancia": 0.7351,
     "banca": 98.75,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.9801,
     "ganancia": 0.7351,
     "banca": 98.75,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": "mas25",
     "monto": 1.0055,
     "ganancia": -1.0055,
     "banca": 99.54,
     "linea": null,
     "motivo": ""
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.75,
     "banca": 100.8,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.75,
     "banca": 99.75,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.75,
     "banca": 100.8,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.75,
     "banca": 98.75,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "local",
     "monto": 6.8841,
     "ganancia": 5.1631,
     "banca": 108.42,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "local",
     "monto": 3.3879,
     "ganancia": 2.5409,
     "banca": 104.18,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "local",
     "monto": 1.6803,
     "ganancia": 1.2602,
     "banca": 102.08,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 0.75,
     "banca": 99.8,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": 1.5,
     "banca": 100.5,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 2.3333,
     "ganancia": 1.75,
     "banca": 100.75,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0206,
     "ganancia": 0.7654,
     "banca": 102.83,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900004,
   "pitazo": "2026-10-28 20:00:00",
   "partido": {
    "local": "Atlético",
    "visita": "Villarreal",
    "liga": "LaLiga"
   },
   "depositadoEn": "2026-10-28 15:02:00",
   "versiones": {
    "sad-analysis": "v4.2",
    "efe-clasificador": "v1.8",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 55.0,
    "empate": 27.0,
    "visita": 18.0
   },
   "cuotas": {
    "local": 1.75,
    "empate": 3.7,
    "visita": 5.0
   },
   "mercado": {
    "local": 54.9,
    "empate": 25.9,
    "visita": 19.2
   },
   "resultado": "visita",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice positiva: que gana"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "positiva",
    "espinas": {
     "a": "positiva",
     "b": "positiva"
    },
    "distancia": 1.2,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-0",
    "prob": 0.115,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 55.0,
    "rival": 27.5,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 61.0,
    "cuotaMas": 1.62,
    "total": 1,
    "nivelLargo": 4.9
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "empate",
    "fraccion": -0.0004,
    "valor": -0.001
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0005,
     "ganancia": -1.0005,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.06,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 0.99,
     "ganancia": -0.99,
     "banca": 98.01,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 0.99,
     "ganancia": -0.99,
     "banca": 98.01,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.55,
     "linea": null,
     "motivo": "equipos flojos: el nivel de 3 años de los dos suma 4,90, bajo 5,18"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 98.0,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 103.26,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.64,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.82,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 2.0,
     "ganancia": -2.0,
     "banca": 99.05,
     "linea": 2,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 102.06,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 55 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900003,
   "pitazo": "2026-10-28 19:45:00",
   "partido": {
    "local": "Inter",
    "visita": "Milan",
    "liga": "Serie A"
   },
   "depositadoEn": "2026-10-28 14:55:00",
   "versiones": {
    "sad-analysis": "v4.2",
    "efe-clasificador": "v1.8",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 52.0,
    "empate": 27.0,
    "visita": 21.0
   },
   "cuotas": {
    "local": 2.0,
    "empate": 3.5,
    "visita": 4.0
   },
   "mercado": {
    "local": 48.3,
    "empate": 27.6,
    "visita": 24.1
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 3.7,
    "marcadorSigno": "empate"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.124,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 45.0,
    "rival": 30.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 63.0,
    "cuotaMas": 1.58,
    "total": 2,
    "nivelLargo": 5.8
   },
   "cierreTorneo": {
    "restan": 3,
    "activo": true
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "local",
    "fraccion": 0.04,
    "valor": 0.04
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0005,
     "ganancia": 1.0005,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0105,
     "ganancia": 1.0105,
     "banca": 102.06,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "le damos 52 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "le damos 52 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.55,
     "linea": null,
     "motivo": "partido parejo: en la casa ningún lado pasa del 50 %"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.0,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.0,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 45 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": "local",
     "monto": 3.9716,
     "ganancia": 3.9716,
     "banca": 103.26,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "local",
     "monto": 1.9929,
     "ganancia": 1.9929,
     "banca": 101.64,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "local",
     "monto": 0.9982,
     "ganancia": 0.9982,
     "banca": 100.82,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.0,
     "banca": 101.05,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 99.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0105,
     "ganancia": 1.0105,
     "banca": 102.06,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "cierre de torneo: al elegido le quedan 3 partidos"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 48 % al elegido: en el medio (45-60 %)"
    }
   }
  },
  {
   "fixtureId": 900002,
   "pitazo": "2026-10-28 15:00:00",
   "partido": {
    "local": "Arsenal",
    "visita": "Tottenham",
    "liga": "Premier League"
   },
   "depositadoEn": "2026-10-28 10:10:00",
   "versiones": {
    "sad-analysis": "v4.1",
    "efe-clasificador": "v1.7",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 62.0,
    "empate": 22.0,
    "visita": 16.0
   },
   "cuotas": {
    "local": 1.62,
    "empate": 4.1,
    "visita": 5.4
   },
   "mercado": {
    "local": 59.0,
    "empate": 23.3,
    "visita": 17.7
   },
   "resultado": "empate",
   "semaforo": {
    "estado": "duda",
    "motivos": [
     {
      "codigo": "ESPINA-RIVAL-SIGUE",
      "detalle": "la espina del rival dice cero: que no pierde"
     }
    ],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "cero",
    "espinas": {
     "a": "positiva",
     "b": "cero"
    },
    "distancia": 3.0,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-0",
    "prob": 0.118,
    "signo": "local",
    "alineado": true
   },
   "costumbre": {
    "elegido": 55.0,
    "rival": 20.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 64.0,
    "cuotaMas": 1.55,
    "total": 3,
    "nivelLargo": 6.1
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "local",
    "fraccion": 0.0071,
    "valor": 0.0044
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.05,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodo55": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "metodo55SinAlertas": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "golesMas25": {
     "seleccion": "mas25",
     "monto": 1.0,
     "ganancia": 0.55,
     "banca": 100.55,
     "linea": null,
     "motivo": ""
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 59 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": null,
     "motivo": ""
    },
    "kelly": {
     "seleccion": "local",
     "monto": 0.7097,
     "ganancia": -0.7097,
     "banca": 99.29,
     "linea": null,
     "motivo": ""
    },
    "kellyMedio": {
     "seleccion": "local",
     "monto": 0.3548,
     "ganancia": -0.3548,
     "banca": 99.65,
     "linea": null,
     "motivo": ""
    },
    "kellyCuarto": {
     "seleccion": "local",
     "monto": 0.1774,
     "ganancia": -0.1774,
     "banca": 99.82,
     "linea": null,
     "motivo": ""
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 100.05,
     "linea": 2,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": 1,
     "motivo": ""
    },
    "martingala60Ajustada": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": -1.0,
     "banca": 99.0,
     "linea": 1,
     "motivo": ""
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 59 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 59 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 59 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 101.05,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 59 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "semáforo en amarillo"
    }
   }
  },
  {
   "fixtureId": 900001,
   "pitazo": "2026-10-28 15:00:00",
   "partido": {
    "local": "Real Betis",
    "visita": "Sevilla FC",
    "liga": "LaLiga"
   },
   "depositadoEn": "2026-10-28 09:58:00",
   "versiones": {
    "sad-analysis": "v4.1",
    "efe-clasificador": "v1.7",
    "teorema-del-echado": "v0.1.24",
    "diagnostico-tactico": "v1.6"
   },
   "versionPrompt": "v2.5",
   "probabilidades": {
    "local": 48.0,
    "empate": 28.0,
    "visita": 24.0
   },
   "cuotas": {
    "local": 2.05,
    "empate": 3.4,
    "visita": 3.9
   },
   "mercado": {
    "local": 47.0,
    "empate": 28.3,
    "visita": 24.7
   },
   "resultado": "local",
   "semaforo": {
    "estado": "confirma",
    "motivos": [],
    "elegido": "local",
    "regla": "espinas",
    "espinaElegido": "positiva",
    "espinaRival": "negativa",
    "espinas": {
     "a": "positiva",
     "b": "negativa"
    },
    "distancia": 1.0,
    "marcadorSigno": "local"
   },
   "marcador": {
    "masProbable": "1-1",
    "prob": 0.121,
    "signo": "empate",
    "alineado": false
   },
   "costumbre": {
    "elegido": 40.0,
    "rival": 25.0,
    "partidos": 40,
    "banda": "40-60"
   },
   "cuotasDc": {},
   "conclusion": null,
   "conclusionReconstruida": null,
   "goles": {
    "probMas": 52.0,
    "cuotaMas": 1.9,
    "total": 3,
    "nivelLargo": 5.4
   },
   "cierreTorneo": {
    "restan": null,
    "activo": false
   },
   "enElMedio": true,
   "elegido": "local",
   "kelly": {
    "seleccion": "local",
    "fraccion": -0.0152,
    "valor": -0.016
   },
   "estado": "cerrada",
   "porEstrategia": {
    "proporcional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "metodoVerde": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "metodo55": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "le damos 48 % al elegido: bajo 55 %"
    },
    "metodo55SinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "le damos 48 % al elegido: bajo 55 %"
    },
    "golesMas25": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 52 % a más de 2,5: bajo 60 %"
    },
    "metodoFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "plana": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "plana60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "planaSinOcasional": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "planaHabitual": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "no es favorito habitual: fue favorito en el 40 % de sus anteriores, bajo 50 %"
    },
    "kelly": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "kellyCuarto": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin ventaja"
    },
    "martingala": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": 1,
     "motivo": ""
    },
    "martingala60": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingala60Ajustada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "bajo 60 %"
    },
    "martingalaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidada": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "mixtaFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertas": {
     "seleccion": "local",
     "monto": 1.0,
     "ganancia": 1.05,
     "banca": 101.05,
     "linea": null,
     "motivo": ""
    },
    "metodoVerdeSinAlertasFueraMedio": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "metodoVerdeSinAlertasFueraMedioSinCierre": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "martingalaCuidadaSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "ganarFijo": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    },
    "conclusion": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "el parte no trae conclusión (o es de antes del 20/12)"
    },
    "conclusionReconstruida": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "sin conclusión reconstruida"
    },
    "ganarFijoSinAlertas": {
     "seleccion": null,
     "monto": 0.0,
     "ganancia": 0.0,
     "banca": 100.0,
     "linea": null,
     "motivo": "la casa le da 47 % al elegido: en el medio (45-60 %)"
    }
   }
  }
 ],
 "excluidos": [
  {
   "fixtureId": 900010,
   "pitazo": "2026-10-28 23:00:00",
   "partido": {
    "local": "Villarreal",
    "visita": "Real Betis",
    "liga": "LaLiga"
   },
   "motivo": "sin las tres cuotas del 1X2 capturadas"
  }
 ],
 "nota": "DEMO: apuestas inventadas para ver la pantalla; en producción salen de los partes depositados"
}
