// Análisis EFE y timeline de muestra para el modo demo (espejo de
// backend/analisis/demo.py): permiten desarrollar y probar la sección
// Análisis sin API ni créditos. Regla del proyecto: la simulación vive SOLO en demo.
import type { ClaseLeccion, GrupoReglaId, PorReglaId, InventarioLecciones, LeccionesParams, LeccionItem, BloqueParte, VeredictoParte, EfeBloque, EfeComparativo, EfeEquipo, EquipoParte, EslabonDtpDTO, JugadorParte, ParteCoworkDTO, RamaF, RolF, TimelineData, TlEvento, ZonaF } from '../api/types'

export function timelineDemo(equipoA: string, equipoB: string): TimelineData {
  const ev = (fecha: string, equipo: string, tipo: TlEvento['tipo'], titulo: string, detalle: string, marcador = '', jornada = 0, destacado = false): TlEvento => ({
    fecha, aproximada: false, equipo, tipo, titulo, detalle, jornada, marcador, destacado, alerta_relacionada: '', fuente: 'demo',
  })
  return {
    titulo: `${equipoA} vs ${equipoB} — Feb-Jul 2026`,
    periodo: { desde: '2026-02-01', hasta: '2026-07-14' },
    equipos: [
      { nombre: equipoA, lado: 'izquierda', color: '#5B8DEF', color_secundario: '#C7D0EC', stats: { posicion: 2, puntos: 38, ultima_victoria: '2026-07-06 2-0', otros: [] } },
      { nombre: equipoB, lado: 'derecha', color: '#E5484D', color_secundario: '#F2C1C3', stats: { posicion: 7, puntos: 27, ultima_victoria: '2026-06-21 1-0', otros: [] } },
    ],
    eventos: [
      ev('2026-02-09', equipoA, 'resultado', 'Victoria 2-0 en el debut', 'Arranque sólido con doblete del 9.', '2-0', 1),
      ev('2026-03-02', equipoB, 'tecnico', 'Cambio de DT', 'Sale el técnico tras 4 fechas sin ganar; asume el interino.', '', 0, true),
      ev('2026-04-12', 'ambos', 'resultado', 'Clásico 1-1', "Enfrentamiento directo parejo, con expulsión al 80'.", '1-1', 9),
      ev('2026-05-17', equipoB, 'derrota', 'Caída 0-3 como local', 'Peor derrota del semestre; crisis en la interna.', '0-3', 14),
      ev('2026-06-28', equipoA, 'hito', 'Clasificación a la final', 'Cierra la fase como líder e instala la final del Apertura.', '', 0, true),
    ],
    agrupacion: 'mes',
    narrativa: `${equipoA} llega en curva ascendente y con final asegurada; ${equipoB} cambió de DT a mitad del semestre y alterna resultados. El precedente directo del período terminó igualado.`,
    datos_faltantes: [],
    fuentes: ['demo'],
  }
}

function bloque(score: number, max: number, inds: [string, 'verde' | 'ambar' | 'rojo', string][], ponderado?: number, ppp = 0): EfeBloque {
  return {
    score, max, ponderado: ponderado ?? score, excluido: false, motivo_exclusion: '', d3_cap_aplicado: false, ppp,
    indicadores: inds.map(([id, estado, justificacion]) => ({ id, estado, justificacion, fuente: 'demo' })),
  }
}

function equipo(nombre: string, color: string, porcentaje: number, clasificacion: EfeEquipo['clasificacion']): EfeEquipo {
  return {
    color, color_light: color + '33', color_mid: color + '88',
    bloques: {
      A: bloque(3, 4, [
        ['A1', 'verde', `DT de ${nombre} cumple 14 meses en el cargo`],
        ['A2', 'verde', 'Cero cambios de DT en 12 meses'],
        ['A3', 'ambar', 'Contrato con 5 meses restantes'],
      ]),
      B: bloque(4.5, 6, [
        ['B1', 'verde', '78% de titulares con ≥9 meses en el club'],
        ['B5', 'verde', 'Dos suplentes con goles entrando desde el banco'],
        ['B6', 'ambar', 'GK nuevo con 22 partidos en la categoría'],
      ], 6.75),
      C: bloque(3, 4, [['C1', 'verde', 'Ciclos limpios en las K, sin picos anómalos']]),
      D: bloque(3, 4, [['D3', 'ambar', 'Respuesta parcial a rachas negativas']]),
      E: bloque(2, 3, [['E2', 'ambar', '1.55 puntos por partido en la temporada']], 4, 1.55),
    },
    total: 21.25, maximo_alcanzable: 27, porcentaje, clasificacion,
    disponibilidad: {
      jugadores: [
        { nombre: 'Portero Uno', posicion: 'GK', zona: 'GK', rol: 'TF', apps: '11/12', estado: 'disponible', motivo: '' },
        { nombre: 'Central Dos', posicion: 'DFC', zona: 'DEF', rol: 'TF', apps: '12/12', estado: 'disponible', motivo: '' },
        { nombre: 'Volante Cinco', posicion: 'MCD', zona: 'MID', rol: 'TH', apps: '8/12', estado: 'baja', motivo: 'Sanción (acumulación)' },
        { nombre: 'Delantero Diez', posicion: 'DC', zona: 'ATK', rol: 'TF', apps: '10/12', estado: 'duda', motivo: 'Sobrecarga muscular' },
      ],
      ip: 3.5, ip_nivel: 'ambar', multiplicador_gk_aplicado: false,
      reduccion_zonas: { GK: 0, DEF: 0, MID: 33, ATK: 25 },
      f4: { rotados: 1, diagnostico: 'Rotación puntual sin caída de nivel — refuerza B5' },
      f5_factor_x: [{ nombre: 'Juvenil Once', contexto: 'Fichaje reciente sin minutos, goleador en su club anterior' }],
    },
    dt: { nombre: `DT de ${nombre}`, asuncion: '2025-05-01', meses: 14 },
    calendario: [
      { rival: 'Rival Uno', fecha: '2026-07-20', condicion: 'L', etiquetas: ['🏠 LOCAL FUERTE'], posicion: 4, nota: '' },
      { rival: 'Rival Dos', fecha: '2026-07-27', condicion: 'V', etiquetas: ['⚔️ CLÁSICO'], posicion: 2, nota: 'Derby regional' },
      { rival: 'Rival Tres', fecha: '2026-08-03', condicion: 'L', etiquetas: [], posicion: 11, nota: '' },
      { rival: 'Rival Cuatro', fecha: '2026-08-10', condicion: 'V', etiquetas: ['🆕 RECIÉN ASCENDIDO'], posicion: 16, nota: '' },
    ],
  }
}

export function efeDemo(equipoA: string, equipoB: string, torneo: string | null, fecha: string | null): EfeComparativo {
  return {
    version_efe: '1.5',
    partido: {
      equipo_a: equipoA, equipo_b: equipoB, torneo: torneo ?? '', fase: '', estadio: '',
      fecha: fecha ?? '', hora: '', condicion: { a: 'L', b: 'V' },
    },
    equipos: {
      a: equipo(equipoA, '#5B8DEF', 79, 'FORMADO'),
      b: equipo(equipoB, '#E5484D', 58, 'EN_FORMACION'),
    },
    matchup_h: {
      perfil_a: { sistema: '4-3-3', estilo: 'posesión con presión alta', fortaleza: 'juego aéreo', vulnerabilidad: 'espaldas de los laterales' },
      perfil_b: { sistema: '5-3-2', estilo: 'bloque bajo y contraataque', fortaleza: 'solidez defensiva', vulnerabilidad: 'centrales lentos en centros' },
      h2a: 'verde', h2b: 'ambar', h2c: 'verde',
      diagnostico: 'FAVORABLE',
      razon: 'El juego aéreo del local explota la debilidad del bloque bajo visitante en centros',
    },
    alertas: [
      { codigo: 'G-BLOQUE', tipo: 'fecha', equipo: 'b', detalle: 'Bloque bajo con vida útil táctica de 55-65 minutos: si el local no convierte en el 1er tiempo, la probabilidad de gol sube en el tramo 60-80\'' },
      { codigo: 'FACTOR-X', tipo: 'fecha', equipo: 'a', detalle: 'Juvenil Once no está reflejado en las K históricas: ampliar rango de confianza ±10%, no mover el centro' },
    ],
    lectura_sad: {
      modulo_operativo: 'Módulos de goles por franja 60-80\' especialmente relevantes por G-BLOQUE',
      un_x_dos: { texto: 'Ligero favoritismo local; el empate al descanso no invalida la ventaja, la posterga', rango_ampliado: true },
      contexto_emocional: 'Sin carga emocional extra: partido de liga estándar',
      dato_estructural: 'El local absorbe rotaciones sin caída de nivel (F4 refuerza B5)',
      paradoja: '',
    },
    datos_faltantes: ['xi_confirmado_a', 'xi_confirmado_b'],
    fuentes: ['demo'],
  }
}


/** DTP de muestra (modo demo): misma forma que sirve el backend — el registro
 *  del DTP es el ESLABÓN de la cadena, no el JSON pelado del modelo. */
export function dtpDemo(foco: string, rival: string): EslabonDtpDTO {
  return {
    equipoFoco: foco,
    partidoN: 12,
    rival,
    fecha: '2026-07-02',
    fixtureId: null,
    apertura: {
      m1: {
        sistema: '4-2-3-1 (demo)',
        cambios_vs_anterior: ['Vuelve el lateral titular'],
        roles_reasignados: ['El interior derecho cae a construir'],
        senal_del_xi: 'XI de control con doble pivote',
        vulnerabilidad_propia: 'Espalda de los laterales en transición',
        forma_sin_balon: '4-4-2 en bloque medio',
      },
      m2: {
        choque_sistemas: `4-2-3-1 de ${foco} contra el 3-5-2 de ${rival} (demo)`,
        duelos_carril: [
          { carril: 'izquierda', duelo: 'Lateral vs extremo', mismatch: 'Ventaja en velocidad' },
          { carril: 'centro', duelo: 'Doble pivote vs enganche', mismatch: 'Superioridad numérica' },
        ],
        vida_util_rival: { tipo: 'estructural' as const, minutos: '75-85' },
        vias_gol: { foco: ['Segunda jugada tras córner'], rival: ['Contra por izquierda'] },
        veredicto: 'Equilibrado con leve ventaja del foco',
        razon: 'El doble pivote neutraliza al enganche rival (demo)',
      },
      m3_fases: [
        { tramo: '0-25', plan: 'Bloque medio y salida limpia', palancas: ['Cambiar de banda al tercer pase'] },
        { tramo: '25-65', plan: 'Fijar por dentro para abrir el carril', palancas: ['Interior entre líneas'] },
        { tramo: '65-80+', plan: 'Sostener con frescura por fuera', palancas: ['Extremo de refresco al carril débil'] },
      ],
      m6: { competitivo: true, rotacion: 'Sin rotación relevante (demo)', fatiga: '6 días de descanso',
            ausencias_clave: 'Ninguna', otros: 'modo demo' },
    },
    cierre: {
      m4_goles: [{
        gol: '0-1', minuto: 34, via: 'transicion',
        disparador: 'Pérdida en salida bajo presión (demo)',
        secuencia: 'Recuperación en campo rival y conducción por el carril izquierdo',
        definicion: 'Centro raso al segundo palo',
        responsables_merito: ['Extremo rival'],
        responsables_error: [{ jugador: 'Volante central', nivel: 'principal' as const, detalle: 'Pierde la marca (demo)' }],
        absolucion: 'El portero no tiene responsabilidad en el gol',
      }],
      m5: {
        plan_funciono_hasta_min: 30,
        peligro_real: 'Dos llegadas claras antes del gol (demo)',
        cronologia_giro: 'El gol adelanta al rival y obliga a arriesgar la línea',
        contraste_pronostico: { aciertos: ['El carril izquierdo era la vía'], fallos: ['Se esperaba más control inicial'] },
      },
    },
    registro: {
      pronostico_clave: 'Duelo por izquierda decisivo (demo)',
      que_paso: 'Por ahí llegó el gol',
      veredicto: 'parcial' as const,
      leccion: 'La cobertura del carril débil manda sobre la posesión',
    },
  }
}

/** Parte de Cowork de muestra (espejo de lo que deposita el batch nocturno).
 *  Llega con el bloque F congelado y las dos ramas, que es el estado normal
 *  la noche anterior: ninguna fuente publica el once a esa hora. */
export function parteCoworkDemo(fixtureId: number, equipoA: string, equipoB: string, marcador?: string): ParteCoworkDTO {
  const bloque = (score: number, max: number, peso: number, nota: string, excluido = false, motivo = ''): BloqueParte => ({
    score: excluido ? 0 : score, max, peso,
    ponderado: excluido ? 0 : +(score * peso).toFixed(2), topePonderado: +(max * peso).toFixed(2),
    excluido, motivoExclusion: motivo, nota,
  })
  const jug = (nombre: string, zona: ZonaF, rol: RolF, posicion: string, apps: string): JugadorParte =>
    ({ nombre, zona, rol, posicion, apps, estado: '', motivo: '' })
  const plantel = (p: string): JugadorParte[] => [
    jug(`${p} · Arquero`, 'GK', 'TF', 'Portero', '18/18'),
    jug(`${p} · Arquero suplente`, 'GK', 'SUP', 'Portero', '0/18'),
    jug(`${p} · Lateral derecho`, 'DEF', 'TF', 'Lateral', '16/18'),
    jug(`${p} · Central 1`, 'DEF', 'TF', 'Central', '17/18'),
    jug(`${p} · Central 2`, 'DEF', 'TH', 'Central', '11/18'),
    jug(`${p} · Lateral izquierdo`, 'DEF', 'TH', 'Lateral', '12/18'),
    jug(`${p} · Pivote`, 'MID', 'TF', 'Volante', '17/18'),
    jug(`${p} · Interior`, 'MID', 'TH', 'Volante', '13/18'),
    jug(`${p} · Enganche`, 'MID', 'ROT', 'Mediapunta', '7/18'),
    jug(`${p} · Extremo derecho`, 'ATK', 'TF', 'Extremo', '15/18'),
    jug(`${p} · Extremo izquierdo`, 'ATK', 'ROT', 'Extremo', '8/18'),
    jug(`${p} · Delantero`, 'ATK', 'TF', 'Delantero', '16/18'),
    jug(`${p} · Recambio ofensivo`, 'ATK', 'SUP', 'Delantero', '2/18'),
    jug(`${p} · Recambio de medio`, 'MID', 'SUP', 'Volante', '3/18'),
  ]
  // las ramas se calculan en el backend; en demo se dan ya hechas con los
  // mismos pesos del protocolo (TF ×3, TH ×2, ROT ×1, SUP ×0.5; GK ×1.5)
  const rama = (ip: number, red: Record<ZonaF, number>, supuesto: string, gk = false, ausente = ''): RamaF => ({
    ip, ipNivel: ip <= 3 ? 'verde' : ip <= 7 ? 'ambar' : 'rojo',
    reduccion: red,
    reduccionNivel: { GK: red.GK < 20 ? 'verde' : red.GK <= 40 ? 'ambar' : 'rojo', DEF: red.DEF < 20 ? 'verde' : red.DEF <= 40 ? 'ambar' : 'rojo', MID: red.MID < 20 ? 'verde' : red.MID <= 40 ? 'ambar' : 'rojo', ATK: red.ATK < 20 ? 'verde' : red.ATK <= 40 ? 'ambar' : 'rojo' },
    multiplicadorGk: gk, zonasCriticas: (Object.keys(red) as ZonaF[]).filter((z) => red[z] > 40),
    fuera: [], supuesto, ausenteHipotetico: ausente,
  })
  const equipo = (nombre: string, prefijo: string, scores: [number, number, number, number, number], clas: EquipoParte['clasificacion'], dt: string, meses: number, perfil: EquipoParte['perfil']): EquipoParte => {
    const bloques = {
      A: bloque(scores[0], 4, 1, 'continuidad del cuerpo técnico'),
      B: bloque(scores[1], 6, 1.5, 'núcleo del plantel y banco'),
      C: bloque(scores[2], 4, 1, 'ciclos de las K'),
      D: bloque(scores[3], 4, 1, 'coherencia del sistema'),
      E: bloque(scores[4], 3, 2, 'rendimiento en cancha'),
    }
    const total = +Object.values(bloques).reduce((s, b) => s + b.ponderado, 0).toFixed(2)
    return {
      nombre, bloques, total, maximoAlcanzable: 27,
      porcentaje: +((total / 27) * 100).toFixed(1), clasificacion: clas,
      dt: { nombre: dt, meses }, perfil,
      plantel: plantel(prefijo), fuera: [], factorX: [],
      sensibilidad: [{ supuesto: 'el central 2 no llega', efecto: 'la reducción en DEF pasa a zona debilitada y el matchup deja de ser claro' }],
      disponibilidad: {
        resuelto: false, sinTabla: false, fuente: '',
        nota: 'bloque F congelado: sin once confirmado no se puntúa (Disciplina 35)',
        jugadores: plantel(prefijo),
        ramas: {
          a: rama(0, { GK: 0, DEF: 0, MID: 0, ATK: 0 }, 'juegan todos los disponibles conocidos'),
          b: rama(4.5, { GK: 100, DEF: 0, MID: 0, ATK: 0 }, `además falta ${prefijo} · Arquero`, true, `${prefijo} · Arquero`),
        },
      },
    }
  }
  return {
    fixtureId, estado: 'pendiente_xi', version: 'cowork/1',
    partido: { equipoA, equipoB, fecha: '2026-07-20', equipoAId: 0, equipoBId: 0 },
    equipos: {
      a: equipo(equipoA, 'A', [4, 5, 3, 4, 3], 'FORMADO', 'A. Ruiz (muestra)', 19,
        { sistema: '4-3-3', estilo: 'presión alta y salida limpia', fortaleza: 'juego asociado por dentro', vulnerabilidad: 'espalda de los laterales' }),
      b: equipo(equipoB, 'B', [2, 3, 2, 2, 1], 'EN_FORMACION', 'J. Prieto (interino)', 2,
        { sistema: '5-3-2', estilo: 'bloque bajo y contragolpe', fortaleza: 'orden defensivo', vulnerabilidad: 'generación con la pelota' }),
    },
    alertas: [
      { codigo: 'T.54', equipo: 'b', tipo: 'estructural', detalle: 'DT interino con menos de 6 meses: las K del equipo pierden línea base.' },
      { codigo: 'DEMO', equipo: 'global', tipo: 'fecha', detalle: 'Parte de muestra: el modo demo no habla con Cowork ni con ninguna API.' },
      // un código largo como los que escribe Cowork en producción: la tira de
      // alertas tiene que aguantarlo en teléfono sin aplastar el detalle
      { codigo: 'EL-EFE-VUELVE-A-QUEDAR-CORTO-CONTRA-EL-MOTOR', equipo: 'global', tipo: 'fecha', detalle: 'Cuarta corrida consecutiva con la misma tensión: el bloque A en cero de los dos lados aplana la comparación y el EFE se está calculando sobre dos bloques que no separan mucho.' },
    ],
    matchup: {
      diagnostico: 'FAVORABLE', favorece: 'a',
      razon: 'bloque bajo del rival con vida útil corta contra un ataque que llega por fuera.',
      h2a: 'verde', h2b: 'verde', h2c: 'ambar',
    },
    lecturaSad: {
      // generado con backend.analisis.goles.acotar_lambdas(1.55, 1.05): la demo usa la MISMA cuenta
      golesAcotados: golesDemo(equipoA, equipoB),
      moduloOperativo: 'Regresión al Nivel con gap favorable al local; módulo de goles habilitado.',
      unXDos: { texto: 'Local con ventaja estructural; el empate es el escenario de cobertura.', rangoAmpliado: false },
      contextoEmocional: 'El visitante llega de dos derrotas y con el interino sin margen: la presión externa empuja a un planteo conservador.',
      datoEstructural: 'Núcleo del local intacto desde hace tres temporadas; el visitante renovó seis titulares en el último mercado.',
      paradoja: 'El equipo con mejor EFE es el que más depende de un solo hombre: si falta el arquero titular, la ventaja estructural se estrecha.',
      reventon: 'Local: riesgo alto, el visitante entra en la zona donde suele reventar su racha → no apoyar el 1X2 solo en la racha; Visitante: bajo, sin señal.',
    },
    // DTP estructurado (demo): un bloque, con la clase del bloque rival ya
    // calculada como la devuelve el backend al leer
    dtp: {
      bloques: [{
        equipo: 'a',
        apertura: {
          m1: { sistema: '4-3-3', xiReferencia: 'XI de la última fecha', senalXi: 'plan de presión alta', rolesReasignados: ['lateral derecho de central'], vulnerabilidad: 'espalda del lateral reconvertido', formaSinBalon: '4-5-1 medio', minutosCompartidos: 'la pareja de centrales nunca arrancó junta' },
          m2: {
            choqueSistemas: '4-3-3 contra 5-3-2: superioridad por fuera',
            duelosCarril: [{ carril: 'derecha', duelo: 'extremo vs carrilero', mismatch: 'velocidad a la espalda' }],
            checklistBloqueRival: { p1: 'der', p2: 'der', p3: 'der', p4: 'der', p5: 'der', p6: 'izq', casoP6: '', notas: 'vallas invictas sin presión real' },
            viasGol: {
              foco: ['desborde por derecha', 'córner cerrado al primer palo (el 4, el 5)'],
              rival: ['transición por el carril del lateral reconvertido'],
              // decisión 18: las vías que llegaron por renglón (la lista sigue trayendo su texto)
              renglones: { foco: [{ renglon: 2, texto: 'córner cerrado al primer palo', jugadores: ['el 4', 'el 5'] }], rival: [] },
            },
            restDefense: { foco: 'dos centrales y pivote', rival: 'sin seguro tras la pérdida', nivelFoco: 'fijo', nivelRival: 'sin' },
            posesion: { valor: '58%', contraQuien: 'rival que cede el balón', marcador: 'empatado la mayor parte', sede: 'local' },
            veredicto: 'FAVORABLE', razon: 'superioridad por fuera contra un bloque no probado',
            veredictoRamas: {
              igualadoOArriba: { veredicto: 'FAVORABLE', razon: 'carga el carril derecho a la espalda del lateral que sube' },
              persiguiendo: { veredicto: 'NEUTRO', razon: 'contra un bloque bajo solo queda el centro al segundo palo' },
              arriba: { veredicto: 'NEUTRO', razon: 'cede la pelota y vive de la contra por la derecha' },
            },
          },
          m3Fases: [
            { tramo: '0-25', plan: 'golpear si el rival arranca frío', palancas: ['presión tras pérdida'] },
            { tramo: '25-65', plan: 'cargar el carril derecho', palancas: ['lateral alto', 'pivote de seguro'] },
            { tramo: '65-80+', plan: 'piernas frescas por fuera', palancas: ['córner con dos centrales altos'],
              quienQuedaAtras: { persiguiendo: 'el central izquierdo solo, con el pivote fresco por delante' } },
          ],
          m6: { competitivo: true, rotacion: 'sin rotación', fatiga: 'tres días de descanso', ausencias: 'baja del central titular', otros: '' },
        },
        cierre: {
          sinAnterior: false,
          m4Goles: [{ gol: '0-1', minuto: 17, via: 'pelota_parada', disparador: 'córner', secuencia: 'rechace no atacado', definicion: 'remate de segunda jugada', responsablesMerito: ['el 9 rival'], responsablesError: [{ jugador: 'el 6', nivel: 'principal', detalle: 'no atacó el rechace' }], absolucion: '' }],
          m5: { planFuncionoHastaMin: 60, peligroReal: 'pelota parada', cronologiaGiro: 'el gol del 17 cambió el plan', contraste: { aciertos: ['la vía de pelota parada'], fallos: ['el bloque aguantó menos'] }, preguntaChecklistFallida: 'la 6: el bloque nunca había sido probado' },
          mecanismoAbierto: { activo: false, mecanismo: '', lineaRepite: null, correccionEnVivo: null },
        },
        calculado: { bloqueRival: { clase: 'estructural no probado', vidaUtilMin: '80-90', alertaDegradacion: true, c1Tde: 0.5, equipoDelBloque: 'b', motivo: '5 de 5 insumos del lado estructural, pero la pregunta 6 dice que nunca sostuvo un resultado contra un rival obligado', conteo: { izquierda: 0, derecha: 5, sinDato: 0 }, respuestas: { p1: 'der', p2: 'der', p3: 'der', p4: 'der', p5: 'der', p6: 'izq' } } },
      }],
    },
    // EL ÍNDICE ES POR EQUIPO: caben los dos, y la demo enseña los dos
    tde: {
      bloques: [
        {
          ie: 58, ieNivel: 'ambar', ise: 31, iseNivel: 'verde', equipo: 'b',
          tipologia: 'repliegue por agotamiento', ventana: "75-90'", disciplina43: false,
          vias: [{ nombre: 'echada', indice: 58, ventana: "75-90'", detalle: 'el bloque baja diez metros tras el primer gol en contra',
            falsador: "si la línea sigue por encima de su área tras el 75', la echada está mal leída." }],
          falsador: "si el visitante mantiene la línea por encima de su área tras el 75', el índice está mal calculado.",
        },
        {
          ie: 24, ieNivel: 'verde', ise: 47, iseNivel: 'ambar', equipo: 'a',
          tipologia: 'sobreexposición por urgencia de resultado', ventana: "60-75'", disciplina43: false,
          vias: [{ nombre: 'sobreexposicion', indice: 47, ventana: "60-75'", detalle: 'adelanta los laterales si el marcador sigue abierto' }],
          falsador: 'si el local conserva los dos laterales por detrás de la línea de balón con el partido empatado, el índice está mal calculado.',
        },
      ],
    },
    timeline: timelineDemo(equipoA, equipoB),
    pronostico: {
      motor: 'gap §5 a favor del local (+0.34)', matriz: '54 / 26 / 20', mercado: '1.80 / 3.50 / 4.40',
      probabilidades: { local: 54, empate: 26, visita: 20 }, marcador: '2-1',
      falsador: 'si el visitante abre el marcador antes del minuto 20, la lectura de bloque bajo queda fallada.',
      entrar: { decision: 'entraria', motivos: [], porque: '' },
      // la conclusión del parte (20/12/2026, v5.1): a dónde ir en claro, sin porcentaje
      conclusion: { valor: 'local', frase: `Gana ${equipoA}.`, porque: `${equipoB} no le gana a un bloque bajo fuera de casa desde septiembre, y llega sin su 9 titular` },
      // en qué regla se apoya y cómo se vería cumplida (02/01/2027)
      razon: {
        fichas: ['DTP-M2-viasGol-renglon3', 'EFE-F3-anuncia-zona'],
        porque: `${equipoB} adelanta los dos laterales y hoy no tiene a su contenedor`,
        seVeria: `el extremo de ${equipoA} recibe a la espalda del lateral antes del descanso y remata dentro del área`,
        historial: [
          { id: 'DTP-M2-viasGol-renglon3', titulo: 'Renglón 3: la transición de los dos, también la del favorito', sostuvo: 9, fallo: 1, malAplicada: 2, otras: 0, comoRazon: { si: 1, parcial: 3, no: 3 } },
          { id: 'EFE-F3-anuncia-zona', titulo: 'Qué anuncia la F3 según la zona', sostuvo: 0, fallo: 0, malAplicada: 0, otras: 0 },
        ],
      },
    },
    vsMercado: {
      estado: 'sin ventaja' as const, pick: 'local' as const, puntosPick: 2.0, mejorValor: null, casas: 1,
      texto: 'sin ventaja sobre el mercado: local 54 % contra 52 % (+2.0 pts); a cuota 1.80, con el margen de la casa, se espera -2.8 % por unidad',
      nota: 'medido contra la última captura prepartido (demo)',
      seleccion: {
        local: { nuestra: 54, mercado: 52, puntos: 2.0, cuota: 1.8, cuotaJusta: 1.85, valor: -0.028 },
        empate: { nuestra: 26, mercado: 26.7, puntos: -0.7, cuota: 3.5, cuotaJusta: 3.85, valor: -0.09 },
        visita: { nuestra: 20, mercado: 21.3, puntos: -1.3, cuota: 4.4, cuotaJusta: 5.0, valor: -0.12 },
      },
    },
    // en quién desconfiar (10/11/2026): la demo enseña la alerta encendida
    desconfianza: {
      elegido: 'local' as const,
      alerta: { activa: true, motivos: [
        { codigo: 'SOBRE-LA-CASA' as const, detalle: 'le damos 54,0 % al elegido y la casa 51,5 % (+2,5 pts)' },
        { codigo: 'BURBUJA-DE-UN-PARTIDO' as const, detalle: 'la racha del elegido es de un solo partido con riesgo alto' },
      ] },
      burbujaElegido: { signo: '+', partidos: 1, riesgo: 'alto' },
      descarte: { resultado: 'visita' as const, nuestra: 20, casa: 21.3 },
      dobleOportunidad: { texto: `${equipoB} no gana: ${equipoA} o empate`, seleccion: ['local' as const, 'empate' as const], nuestra: 80, casa: 78.2, resaltar: true },
      ventajaPorFuerza: {
        a: { prob: 51.5, tramo: '48-60 %', noGanaCon1: 0.244, noGanaCon2: 0.054 },
        b: { prob: 21.3, tramo: '< 35 %', noGanaCon1: 0.469, noGanaCon2: 0.174 },
      },
      fuenteVentaja: '53.108 partidos de football-data (demo)',
      paraElAnalista: 'la tipología ECHADA / SOB del TDE no separó quién pierde la ventaja (17,6 % contra 17,5 %): describe la vía; el número lo pone la fuerza previa',
      nota: 'no mueve el 1X2: dice en quién desconfiar',
    },
    matriz: {
      a: {
        ganar: { probabilidad: 54, tactica: 'acumular por fuera y cargar el segundo palo', pelotaParada: 'córner cerrado al primer palo con los dos centrales', reloj: 'doble pivote desde el 70′ si va arriba', base: 'Lago-Peñas 2014: el local gana más por ataque posicional' },
        empatar: { probabilidad: 26, tactica: 'bloque medio sin hundirse antes del 80′', dato: 'tres de sus últimos cinco empates fueron 1-1' },
        perder: { probabilidad: 20, gatillo: 'gol del visitante antes del 20′', errorSistemico: 'lateral derecho a la espalda en la transición', psicologico: 'ansiedad de la tribuna si no marca en la primera hora', goleada: 'banda base 8-15 %' },
      },
      b: {
        ganar: { tactica: 'bloque bajo y salida por el carril del lateral derecho rival', pelotaParada: 'segunda jugada de los tiros libres laterales' },
        perder: { gatillo: 'el bloque baja diez metros entre el 55′ y el 70′', errorSistemico: 'sin respuesta a la adversidad con el interino' },
      },
      confirma: 'el 2-0 de la fecha 5 con el mismo plan', contradice: 'el 1-1 en casa contra un bloque bajo',
    },
    documentos: [
      { id: 'ensayo', titulo: 'Cómo puede darse el partido', formato: 'md', cuerpo: '## La lectura\n\nEl local llega con el bloque intacto y el rival con un interino de dos meses. La pregunta no es quién es mejor, sino **cuánto aguanta** el planteo defensivo del visitante.\n\n- Primer tramo: el local acumula por fuera y el visitante se ordena.\n- Entre el 55′ y el 70′ aparece la grieta, cuando el bloque baja diez metros.\n\n> Modo demo: texto de muestra, sin fuentes reales.' },
      { id: 'tde', titulo: 'Teorema del Echado', formato: 'md', cuerpo: '**IE 58** · tipología: repliegue por agotamiento.\n\nVentana de riesgo: **75-90′**. Falsador: si el visitante mantiene la línea por encima de su propio área tras el 75′, el índice está mal calculado.' },
    ],
    // la voz del especialista (05/12/2026): de muestra, solo del local
    especialistas: [{
      lado: 'a', equipoId: 0, nombre: equipoA,
      texto: 'Los skills lo ven favorito y la memoria no lo discute: de local resolvió cuando marcó primero. '
        + 'Pero es la tercera vez en dos meses que enfrenta un bloque bajo con línea de cinco, y las dos anteriores '
        + 'se quedó sin respuesta en el segundo tiempo. Si no marca antes del descanso, este es de los partidos en que tropieza.',
      escritoEn: '2026-07-19T04:12:00Z', actualizadoEn: null,
    }],
    pendientes: ['XI de los dos equipos', 'confirmar si el central 2 llega'],
    fuentes: ['demo'],
    notas: 'Parte de muestra del modo demo.',
    xi: { a: {}, b: {} },
    // el caso se cierra 12 h después del partido: sin marcador, sigue abierto
    veredicto: marcador ? veredictoDemo(fixtureId, marcador) : null,
    creadoEn: '2026-07-19T04:10:00Z', actualizadoEn: '2026-07-19T04:10:00Z',
  }
}

/** Veredicto de muestra: el cierre del caso con lo objetivo ya calculado.
 *  En la app real estos números los saca el backend de la ingesta; aquí se
 *  derivan del marcador de la demo para que la banda se pueda ver. */
function veredictoDemo(fixtureId: number, marcador: string): VeredictoParte {
  const [gl, gv] = marcador.split('-').map((x) => parseInt(x.trim(), 10))
  const real = gl > gv ? 'local' : gv > gl ? 'visita' : 'empate'
  const reparto = { local: 54, empate: 26, visita: 20 }
  const brier = +(['local', 'empate', 'visita'] as const)
    .reduce((s2, k) => s2 + ((reparto[k] / 100) - (k === real ? 1 : 0)) ** 2, 0).toFixed(4)
  return {
    fixtureId, seleccion: 'ciega', modoEvaluacion: 'PRE', acredita: true, mancha: '',
    falsador: { texto: 'si el visitante abre el marcador antes del minuto 20, la lectura de bloque bajo queda fallada.', cumplido: false },
    porLado: {
      a: { veredicto: real === 'local' ? 'acierto' : 'fallo',
           queP: real === 'local' ? 'ganó por fuera, como se anticipó' : 'no encontró el camino por fuera',
           leccion: real === 'local' ? '' : 'el bloque bajo entrenado sostiene los 90: no asumir vida útil corta sin dato',
           skill: real === 'local' ? '' : 'diagnostico-tactico', reglaTocada: '' },
      b: { veredicto: real === 'local' ? 'fallo' : 'acierto',
           queP: real === 'local' ? 'no aguantó el tramo final como se le suponía' : 'aguantó el tramo final, como se dijo',
           leccion: real === 'local' ? 'el interino no sostiene el bloque sin el 5 titular' : '',
           skill: real === 'local' ? 'teorema-del-echado' : '', reglaTocada: '' },
    },
    razon: { cumplida: 'parcial', prueba: 'tres remates a la espalda del lateral antes del descanso, ninguno fue gol',
             conclusionAcerto: real === 'local', lectura: real === 'local' ? 'acertó, y su razón se vio en parte' : 'falló, y su razón se vio en parte' },
    notas: 'Modo demo: veredicto de muestra.',
    cerradoEn: '2026-07-21 09:00:00',
    objetivo: {
      jugado: true,
      marcador: { local: gl, visitante: gv, texto: `${gl}-${gv}`,
                  ganador: real === 'local' ? 'a' : real === 'visita' ? 'b' : 'empate', terminado: true },
      unXDos: { declarado: 'local', real, acerto: real === 'local', probabilidadDeclarada: 54,
                reparto, nota: '' },
      marcadorExacto: { declarado: '2-1', real: `${gl}-${gv}`, acerto: `${gl}-${gv}` === '2-1' },
      brier: { valor: brier, escala: '0 perfecto · 2 máximo · tres resultados (NO comparable con un Brier binario)' },
      tde: { bloques: [
        { ventana: "75-90'", desde: 75, hasta: 90, equipo: 'b', comprobable: true,
          golEnVentana: false, goles: [], nota: '' },
        { ventana: "60-75'", desde: 60, hasta: 75, equipo: 'a', comprobable: true,
          golEnVentana: gl + gv >= 2, goles: [], nota: '' },
      ] },
      evidencia: {
        goles: [
          { minuto: 23, lado: 'a' as const, jugador: 'Jugador de muestra', autogol: false },
          { minuto: 58, lado: 'b' as const, jugador: 'Jugador de muestra', autogol: false },
          { minuto: 71, lado: 'a' as const, jugador: 'Jugador de muestra', autogol: false },
        ].slice(0, gl + gv),
        primerGol: { minuto: 23, lado: 'a' as const, jugador: 'Jugador de muestra' },
        conFicha: true, nota: '',
      },
      // el reventón, comprobado: la burbuja de cada lado antes del partido y si
      // este partido la cerró (observación, no veredicto)
      reventon: {
        nota: 'declarado = la burbuja total con la historia anterior al partido; observado = si la K de ESTE partido cerró la burbuja. Es observación, no veredicto',
        a: { comprobable: true, sinBurbuja: false,
             declarado: { signo: '+', k: 14.2, partidos: 4, riesgo: { nivel: 'alto', puntos: 5 }, rivalTramo: 'fuerte', extremo: false },
             observado: real === 'local' ? { revento: false, kDespues: 18.9, signoDespues: '+', kPico: null, partidos: 5 }
               : { revento: true, kDespues: real === 'empate' ? 0 : -2.4, signoDespues: real === 'empate' ? '0' : '-', kPico: 14.2, partidos: 4 },
             nota: real === 'local' ? 'siguió: la burbuja + llega a 5 partidos (K +18.90)' : 'reventó: la burbuja + de 4 partidos (K +14.20) cerró con este partido' },
        b: { comprobable: false, sinBurbuja: true, declarado: null, observado: null,
             nota: 'sin burbuja abierta antes del partido: no había nada que reventar' },
      },
    },
  }
}

/** Inventario de lecciones de muestra (fase C de docs/APRENDIZAJE.md).
 *
 *  Espejo de `backend/analisis/lecciones.py`: la demo trae a propósito un caso
 *  ciego y uno contaminado, para que se vea en pantalla la distinción que el
 *  dossier no puede dejar al criterio del día — solo lo acreditable puede mover
 *  un número; lo demás fija rúbrica. */
/** La misma paginación que el backend (`lecciones.inventario`): `resumen` vacía
 *  las listas, `cuantas` pagina `items` sacadas de `de`, `total` las cuenta. */
export function paginarLecciones(inv: InventarioLecciones, p?: LeccionesParams): InventarioLecciones {
  if (!p || (!p.resumen && !p.cuantas)) return inv
  const normales = inv.porSkill.flatMap((s) => s.items).concat(inv.sinSkill.items)
  const plano = (x: string) => x.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  const palabras = (p.buscar ?? '').split(/[\s,]+/).filter(Boolean)
  // el mismo criterio que lecciones.coincide_busqueda del backend
  const coincide = (i: LeccionItem) => palabras.some((w) => /^\d+$/.test(w)
    ? Number(w) === i.fixtureId
    : w.length >= 3 && plano([i.partido, i.equipo, i.rival].join(' ')).includes(plano(w)))
  const fuente = palabras.length ? normales.concat(inv.enCuarentena?.items ?? []).filter(coincide)
    : p.de === 'cuarentena' ? (inv.enCuarentena?.items ?? []) : p.de === 'sinSkill' ? inv.sinSkill.items : normales
  const pool = fuente.filter((i) => (!p.skill || i.skill === p.skill) && (!p.estado || i.estado === p.estado))
  const desde = Math.max(0, p.desde ?? 0)
  return {
    ...inv,
    porSkill: inv.porSkill.map((s) => ({ ...s, items: [] })),
    sinSkill: { ...inv.sinSkill, items: [] },
    ...(inv.enCuarentena ? { enCuarentena: { ...inv.enCuarentena, items: [] } } : {}),
    items: p.resumen ? [] : pool.slice(desde, desde + (p.cuantas ?? 0)),
    total: pool.length,
    desde,
  }
}

/** Espejo de `leccion_id.por_regla_id` del backend: las lecciones juntas por la
 *  ficha que citan, por clase. La demo no guarda `fichasDisparadas`, así que el
 *  denominador de VER-abre-revision es null y se dice por qué. */
export function porReglaIdDemo(items: LeccionItem[], skill = ''): PorReglaId {
  const CLASES: ClaseLeccion[] = ['regla_sostuvo', 'mal_aplicada', 'regla_fallo', 'insumo', 'imprevisto', 'otro_skill', 'no_dice']
  const propios = items.filter((i) => !skill || i.skill === skill)
  const grupos = new Map<string, LeccionItem[]>()
  for (const i of propios) if (i.reglaId) grupos.set(i.reglaId, [...(grupos.get(i.reglaId) ?? []), i])
  return {
    grupos: [...grupos.entries()].map(([reglaId, its]): GrupoReglaId => {
      const porClase = Object.fromEntries(CLASES.map((c) => [c, its.filter((i) => i.clase === c).length])) as Record<ClaseLeccion, number>
      return {
        reglaId, skill: its[0].skill, titulo: '', lecciones: its.length, porClase,
        sinClase: its.filter((i) => !i.clase).length, claves: its.map((i) => i.clave),
        ...(reglaId === 'nueva' ? { propuestas: its.map((i) => ({ clave: i.clave, texto: i.reglaPropuesta ?? '' })) } : {}),
        disparo: { denominador: null, cerradosDondeDisparo: null, poblacion: 'ciega + PRE, sin cuarentena ni copa nacional',
          porque: 'ningún parte cerrado guardó `fichasDisparadas` (modo demo)' },
        reglaFallo: { lecciones: porClase.regla_fallo, medibles: null, sobre: null, abreRevision: 'no',
          nota: 'solo regla_fallo, contada sobre todos los partidos ciegos PRE donde la ficha disparó, puede abrir la revisión del texto' },
        malAplicada: { lecciones: porClase.mal_aplicada, accion: 'campo|dato|recibo', cambiaTexto: false,
          nota: 'la regla era correcta y el parte se apartó: pide un campo, un dato o un chequeo del recibo, nunca otro texto' },
      }
    }).sort((a, b) => b.lecciones - a.lecciones || a.reglaId.localeCompare(b.reglaId)),
    sinReglaId: propios.filter((i) => !i.reglaId).length,
    casos: new Set(items.map((i) => i.fixtureId)).size, casosConDisparo: 0, clases: CLASES,
    nota: 'las lecciones juntas por la ficha que citan (VER-id-exacto), contadas por clase (VER-clase)',
  }
}

export function leccionesDemo(skill: string, estado: string, cohorte = ''): InventarioLecciones {
  const base = (x: Partial<LeccionItem> & { clave: string }): LeccionItem => ({
    fixtureId: 9001, lado: 'b', equipo: 'Villarreal', rival: 'Atlético',
    partido: 'Atlético vs Villarreal', fecha: '2026-07-20',
    skill: 'teorema-del-echado', veredicto: 'fallo', queP: '', leccion: '',
    reglaTocada: '', seleccion: 'ciega', modoEvaluacion: 'PRE', acredita: true,
    mancha: '', puedeMoverNumeros: true,
    queAutoriza: 'puede sostener un cambio de peso',
    estado: 'pendiente', aplicadaEn: '', nota: '', actualizadoEn: '2026-07-21 09:00:00',
    ...x,
  })
  const items: LeccionItem[] = [
    base({
      clave: '9001:b', queP: 'no aguantó el tramo final como se le suponía',
      leccion: 'el interino no sostiene el bloque sin el 5 titular: F2 no puede ir en 0.5 con el mediocentro fuera',
      reglaTocada: 'bloque F · indicador F2',
    }),
    base({
      clave: '9002:a', fixtureId: 9002, lado: 'a', equipo: 'Real Madrid', rival: 'Barcelona',
      partido: 'Real Madrid vs Barcelona', fecha: '2026-07-19', veredicto: 'parcial',
      queP: 'ganó por fuera pero sufrió el tramo final',
      leccion: 'la ventana declarada empezó diez minutos tarde: con dos cambios ofensivos antes del 65 el tramo se adelanta',
      reglaTocada: 'ventana de 15 minutos',
      reglaId: 'TDE-D44c-ventana-relativa', clase: 'mal_aplicada',
      seleccion: 'post_resultado', acredita: false, puedeMoverNumeros: false,
      queAutoriza: 'solo fija rúbrica: aclara cómo se aplica una regla, no mueve ningún número',
    }),
    base({
      clave: '9003:a', fixtureId: 9003, lado: 'a', equipo: 'Liverpool', rival: 'Chelsea',
      partido: 'Liverpool vs Chelsea', fecha: '2026-07-12', skill: 'efe-clasificador',
      veredicto: 'fallo', queP: 'el EFE lo daba formado y se desarmó en 20 minutos',
      leccion: 'tres titulares con menos de seis meses juntos no es "núcleo intacto" aunque el DT lleve dos años',
      reglaTocada: 'bloque B · minutos compartidos', estado: 'aplicada', aplicadaEn: 'efe/v1.5',
    }),
  ]
  const filtrados = items.filter((i) => (!skill || i.skill === skill) && (!estado || i.estado === estado))
  const porSkill = [...new Set(items.map((i) => i.skill))].sort().map((nombre) => {
    const suyas = items.filter((i) => i.skill === nombre)
    const pend = suyas.filter((i) => i.veredicto === 'fallo' && i.estado === 'pendiente').length
    return {
      skill: nombre,
      lecciones: Object.fromEntries(['pendiente', 'en_revision', 'aplicada', 'descartada']
        .map((e) => [e, suyas.filter((i) => i.estado === e).length])),
      atribuidos: Object.fromEntries(['acierto', 'parcial', 'fallo']
        .map((v) => [v, suyas.filter((i) => i.veredicto === v).length])),
      sesgoDeAtribucion: 'quien cierra el caso nombra el skill sobre todo cuando algo falla: estos conteos NO son una tasa de acierto del skill',
      acreditables: suyas.filter((i) => i.puedeMoverNumeros).length,
      soloRubrica: suyas.filter((i) => !i.puedeMoverNumeros).length,
      revisionAbierta: pend >= 4,
      fallosPendientes: pend,
      faltanParaDisparar: Math.max(0, 4 - pend),
      disparador: '4 fallos con lección pendiente del mismo skill ABREN la revisión; no autorizan ningún cambio',
      liston: nombre === 'teorema-del-echado'
        ? {
          de: 'el skill teorema-del-echado (ALTA_DEL_SEMAFORO)',
          condiciones: { a: 'N ≥ 5 echadas observadas con selección ciega en el esquema vigente' },
          observadoAca: '1 ventana con gol de 2 comprobadas en población ciega',
          semaforo: '1 echada(s) observada(s) en ciego · el skill pide 5',
          cumple: false,
          nota: 'modo demo: números de muestra',
        }
        : null,
      versionVigente: nombre === 'teorema-del-echado' ? 'v0.1.23' : nombre === 'efe-clasificador' ? 'v1.6' : undefined,
      anterioresAlCorte: suyas.filter((i) => i.estado === 'pendiente').length,
      items: filtrados.filter((i) => i.skill === nombre),
    }
  })
  return {
    generadoEn: '2026-07-21 09:05:00',
    filtro: { skill, estado, cohorte },
    cohortes: [
      { clave: 'rodaje', vigente: false, descripcion: 'partes anteriores al 19/09/2026: DT viejo, TDE sin nivel. Enseñan, no calibran', casos: 1, enCuarentena: 1 },
      { clave: 'c3-2026-09-23', vigente: true, descripcion: 'desde el 23/09/2026: DT de la alineación solo si es reciente, cuarentena automática si el DT del parte no es el del banco', casos: 3, enCuarentena: 0 },
    ],
    cohorteVigente: 'c3-2026-09-23',
    notaCohortes: 'la cohorte se sella al depositar y no cambia con un re-depósito; las métricas de arriba son SOLO de la cohorte elegida (vacío = todas)',
    enCuarentena: {
      cuantas: 1,
      automaticas: 0,
      porque: 'casos apartados por criterio (qué le faltaba al parte antes del pitazo), nunca por resultado: no cuentan ni fijan rúbrica',
      items: [base({ clave: '8990:a', fixtureId: 8990, lado: 'a', equipo: 'Girona', rival: 'Sevilla', partido: 'Girona vs Sevilla', fecha: '2026-07-12', veredicto: 'fallo', leccion: 'rodaje: DT viejo en la ficha', cohorte: 'rodaje', cuarentena: 'rodaje: DT viejo en 17 de 22 equipos', puedeMoverNumeros: false, queAutoriza: 'en cuarentena: no cuenta ni fija rúbrica' })],
    },
    poblacion: {
      ciega: { casos: 2, lados: 3 },
      por_resultado: { casos: 0, lados: 0 },
      post_resultado: { casos: 1, lados: 1 },
      cuarentena: { casos: 1, lados: 1 },
      nota: 'las poblaciones no se suman entre sí: solo `ciega` + `PRE` acredita, las demás fijan rúbrica; `cuarentena` no cuenta en nada',
    },
    acreditables: {
      criterio: 'ciega + PRE: la única combinación que acredita validación predictiva',
      casos: 2, lados: 3,
      veredictos: { acierto: 1, parcial: 0, fallo: 2 },
      tasaAcierto: 0.333, tasaNota: '',
      unXDos: { aciertos: 1, de: 2, tasa: 0.5 },
      confianza: {
        nota: 'modo demo: números de muestra (forma de la tabla real)',
        porVersion: [
          { version: 'v4.0', desde: '2026-10-21', hasta: '2026-10-24', n: 49, aciertos: 19, tramos: [
            { tramo: '<40', n: 8, aciertos: 3, tasa: 0.375, intervalo: [0.137, 0.694], dijimos: 37, mercado: 35, nMercado: 8 },
            { tramo: '40-49', n: 23, aciertos: 4, tasa: 0.174, intervalo: [0.07, 0.371], dijimos: 44, mercado: 47, nMercado: 23 },
            { tramo: '50-59', n: 14, aciertos: 9, tasa: 0.643, intervalo: [0.388, 0.837], dijimos: 54, mercado: 60, nMercado: 14 },
            { tramo: '60+', n: 4, aciertos: 3, tasa: 0.75, intervalo: [0.301, 0.954], dijimos: 64, mercado: 73, nMercado: 4 },
          ] },
          { version: 'anterior a v4.0', desde: '2026-09-16', hasta: '2026-10-20', n: 244, aciertos: 133, tramos: [
            { tramo: '<40', n: 55, aciertos: 21, tasa: 0.382, intervalo: [0.264, 0.515], dijimos: 30, mercado: 40, nMercado: 50 },
            { tramo: '40-49', n: 112, aciertos: 57, tasa: 0.509, intervalo: [0.418, 0.599], dijimos: 44, mercado: 44, nMercado: 104 },
            { tramo: '50-59', n: 49, aciertos: 29, tasa: 0.592, intervalo: [0.452, 0.718], dijimos: 54, mercado: 57, nMercado: 46 },
            { tramo: '60+', n: 28, aciertos: 26, tasa: 0.929, intervalo: [0.774, 0.98], dijimos: 67, mercado: 69, nMercado: 28 },
          ] },
        ],
        todas: [],
      },
      valorMercado: {
        n: 12, ganadas: 2, roi: -0.214, intervalo: [-0.71, 0.282] as [number, number], confirmado: false, minimo: 50,
        naceDeRecorte: { n: 7, ganadas: 1, roi: -0.31, intervalo: [-0.98, 0.36] as [number, number] },
        sinRecorte: { n: 5, ganadas: 1, roi: -0.08, intervalo: [-0.9, 0.74] as [number, number] },
        nuestroFavorito: { n: 40, ganadas: 22, roi: -0.04, intervalo: [-0.22, 0.14] as [number, number] },
        nota: 'modo demo: números de muestra (forma de la tabla real)',
      },
      brier: {
        media: 0.4712, n: 2, lineaBase: 0.4444, mejorQueLaBase: false,
        nota: 'la línea de base es el reparto constante con la frecuencia observada de esta misma muestra: lo que sacaría quien no mira el partido',
        escala: '0 perfecto · 2 máximo · TRES resultados (no comparable con un Brier binario)',
      },
      ventanaTde: {
        observadas: 2, conGol: 1, sinFicha: 0,
        nota: 'ventanas del TDE comprobadas contra los goles recibidos, en población ciega. `sinFicha` no cuenta como no ocurrido: no se pudo comprobar',
      },
      reventon: {
        observadas: 3, reventadas: 2, tasa: 0.667, tasaBaseBacktest: 0.6,
        porNivel: {
          'bajo': { observadas: 0, reventadas: 0, tasa: null, intervalo: null, esperadoBacktest: [0.421, 0.473], dentroDelBacktest: null, lectura: 'sin n', nMinimo: 10 },
          'medio': { observadas: 1, reventadas: 0, tasa: 0, intervalo: [0, 0.793], esperadoBacktest: [0.608, 0.608], dentroDelBacktest: null, lectura: 'sin n', nMinimo: 10 },
          'alto': { observadas: 2, reventadas: 2, tasa: 1, intervalo: [0.342, 1], esperadoBacktest: [0.672, 0.692], dentroDelBacktest: null, lectura: 'sin n', nMinimo: 10 },
          'muy alto': { observadas: 0, reventadas: 0, tasa: null, intervalo: null, esperadoBacktest: [0.747, 0.854], dentroDelBacktest: null, lectura: 'sin n', nMinimo: 10 },
          'sin base': { observadas: 0, reventadas: 0, tasa: null, intervalo: null, esperadoBacktest: null, dentroDelBacktest: null, lectura: 'sin n', nMinimo: 10 },
        },
        extremo: { observadas: 1, reventadas: 1, nota: 'burbujas con alerta K-EXTREMO declarada antes del partido: el backtest dice que la K no adelanta el reventón; esto lo mira en producción' },
        sinBurbuja: 1, noComprobables: 0, fueraDelBacktest: [], revisionAbierta: false,
        nota: 'por lado, en población ciega: la burbuja total tal como estaba antes del partido y si ese partido la reventó. La tasa por nivel se compara con la del backtest (docs/REVENTON.md §8) solo con n ≥ 10; un nivel fuera del rango ABRE la revisión de los puntos, no los mueve',
      },
    },
    porReglaId: porReglaIdDemo(items, skill),
    porSkill,
    sinSkill: { cuantas: 0, porque: 'la lección no declaró de qué skill es: no se reparte a ojo', items: [] },
    estados: ['pendiente', 'en_revision', 'aplicada', 'descartada'],
    items: filtrados,
  }
}

// Goles acotados de la demo: generados con backend.analisis.goles.acotar_lambdas
// (1,55 contra 1,05 goles esperados), no calculados en TS.
const GOLES_DEMO = {"local": {"equipo": "@A", "esperados": 1.55, "distribucion": {"0": 0.212, "1": 0.329, "2": 0.255, "3+": 0.204}, "intervalo": {"desde": 1, "hasta": 2, "prob": 0.584}, "intervaloAmplio": {"desde": 0, "hasta": 2, "prob": 0.796}}, "visita": {"equipo": "@B", "esperados": 1.05, "distribucion": {"0": 0.35, "1": 0.367, "2": 0.193, "3+": 0.09}, "intervalo": {"desde": 0, "hasta": 1, "prob": 0.717}, "intervaloAmplio": {"desde": 0, "hasta": 2, "prob": 0.91}}, "marcadorAcotado": {"marcadores": ["1-0", "1-1", "2-0", "2-1"], "prob": 0.419}, "masProbables": [{"marcador": "1-1", "prob": 0.121}, {"marcador": "1-0", "prob": 0.115}, {"marcador": "2-1", "prob": 0.094}, {"marcador": "2-0", "prob": 0.089}, {"marcador": "0-1", "prob": 0.078}], "masDe2_5": 0.482, "ambosMarcan": 0.512, "modelo": {"calibradoEn": "demo", "partidos": 0, "intervaloAcierta": 0.64, "marcadorAcotadoAcierta": 0.41}, "nota": "lectura del marcador, calculada (0 tokens): el intervalo de dos goles de cada equipo y los cuatro marcadores que salen de cruzarlos, con su probabilidad. Medido sobre el padrón: el intervalo acierta lo que promete y el cruce local × visita es lo que más pesa; contra el mercado de goles no hay ventaja (REVENTON §17): no es una señal de apuesta"} as const

function golesDemo(a: string, b: string): ParteCoworkDTO['lecturaSad']['golesAcotados'] {
  const g = JSON.parse(JSON.stringify(GOLES_DEMO).split('@A').join(a).split('@B').join(b))
  return g
}
