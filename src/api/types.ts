// DTOs del contrato con el backend SAD (FastAPI + PostgreSQL).
// Fuente de verdad: docs/openapi.yaml. Estos tipos son el espejo TypeScript
// de las tablas del pipeline (levels.db → team_levels, constants.db →
// constants, discreto.db → processed_matches) ya en la nube.

export interface HealthDTO {
  status: 'ok' | 'degraded'
  version: string
  dbOk: boolean
  /** ISO-8601 del último ciclo completo del pipeline (null si nunca corrió). */
  lastPipelineRun: string | null
  /** El commit que corre en producción (RAILWAY_GIT_COMMIT_SHA); '' si no se sabe. */
  commit?: string
}

/** La última cerrada de la misma familia de causa: si la nueva no trae nada distinto, se cierra remitiendo a ella. */
export interface IncidenciaConocida {
  id: number
  estado: string
  titulo: string
  resolucion: string
  pr: string
  cerradoEn: string | null
}

export type EstadoIncidencia =
  | 'abierta' | 'en_curso' | 'resuelta' | 'dato_api' | 'por_diseno' | 'usuario' | 'descartada'
  | 'aprobada' | 'por_desplegar'

/** Lo que una corrida vio roto (GET /analisis/cowork/incidencias). */
export interface IncidenciaDTO {
  id: number
  origen: string
  corrida: string
  fixtureId: number | null
  area: string
  severidad: 'bloquea' | 'error' | 'aviso'
  titulo: string
  detalle: string
  estado: EstadoIncidencia
  /** Qué se hizo, o —en `usuario`— la propuesta que el usuario aprueba o rechaza. */
  resolucion: string
  pr: string
  veces: number
  fixtures: number[]
  creadoEn: string
  ultimaVez: string
  cerradoEn: string | null
  conocida?: IncidenciaConocida | null
  /** La cuarentena que propone (10/11/2026): la tarjeta la aplica en un paso. */
  propuestaCuarentena?: PropuestaCuarentena | null
}

/** `declarada` = la mandó el mantenimiento estructurada; `texto` = leída de una propuesta escrita antes. */
export interface PropuestaCuarentena {
  fixtures: number[]
  motivo: string
  ensena: boolean
  origen: 'declarada' | 'texto'
}

/** Una familia de causa: la misma causa escrita con otras palabras. */
export interface CausaIncidencia {
  raiz: number
  titulo: string
  area: string
  ids: number[]
  incidencias: number
  veces: number
  fixtures: number
  fixturesDatoApi: number
  porEstado: Record<string, number>
  abiertas: number[]
  ultimaVez: string
  conocida: IncidenciaConocida | null
  /** dato_api en 3+ partidos sin decisión: se lleva al usuario con una regla propuesta. */
  recurrente: boolean
  /** Reportada de nuevo después de un PR: el parche no alcanzó. */
  reaparece: boolean
}

export interface EquipoDTO {
  id: number
  nombre: string
  abreviatura: string
  pais?: string
  /** URL del escudo (teams.logo de sad.db); null/ausente → iniciales de color. */
  logo?: string | null
}

export type EstadoFixture = 'programado' | 'en_vivo' | 'finalizado'

export interface FixtureDTO {
  id: number
  fecha: string // ISO-8601 (timestamptz en Postgres)
  ligaId: number
  liga: string
  temporada: number
  estado: EstadoFixture
  minuto: number | null
  estadio?: string
  local: EquipoDTO
  visitante: EquipoDTO
  golesLocal: number | null
  golesVisitante: number | null
  /** URL del logo del torneo (leagues.logo). */
  ligaLogo?: string | null
  /** URL de la bandera del país (leagues.flag; null en copas internacionales). */
  ligaBandera?: string | null
  /** País del torneo: desambigua homónimos (Copa de la Liga de Perú vs Chile). */
  ligaPais?: string | null
}

/** Metadatos de una liga (GET /ligas/{ligaId}). */
export interface LigaDTO {
  id: number
  nombre: string
  pais: string | null
  logo: string | null
  bandera: string | null
  /** Última temporada conocida. */
  temporada: number | null
  /** Temporadas con fixtures capturados, descendente. */
  temporadas: number[]
  /** Fases del torneo de la temporada (Apertura, Clausura, …), ordenadas por
   *  fecha. `[]` si la liga no parte el año (la tabla general ya la cubre). */
  fases: string[]
  /** Torneo internacional de clubes: la fase de la que sale la tabla sin
   *  `fase` (la fase liga o «Fase de grupos»), no la mezcla con las
   *  clasificatorias (incidencia 1571). null/ausente = la tabla del año. */
  faseTabla?: string | null
}

/** Fila de team_levels + discretización (§2 y §4.1 del motor). */
export interface NivelDTO {
  equipoId: number
  fixtureId: number
  fecha: string
  nivel: number // continuo ~0.5–3.5
  bin: number // 0–9 (bins fijos v6)
  binEtiqueta: string // 'Sin datos' … 'Élite'
  /** P + G del nivel (§2.1): puntos/20 de la ventana y balance de goles de los
   *  últimos 5. null con <20 partidos o si la historia cambió desde el pipeline.
   *  El nivel vive en una retícula: dos equipos con el mismo número no tienen
   *  la misma historia, y esto muestra cuál es. */
  desglose?: { puntos: number; goles: number; puntosVentana: number; partidosVentana: number; golesFavor5: number; golesContra5: number } | null
}

/** Fila de constants + fusión (§3 y §4.2): la foto completa tras un partido.
 *  rivalNombre y goles vienen de processed_matches (rival_nombre, goals_*). */
export interface ConstantesDTO {
  equipoId: number
  fixtureId: number
  fecha: string
  condicion: 'Local' | 'Visita'
  rivalId: number
  rivalNombre: string
  nivelRival: number
  golesFavor: number
  golesContra: number
  ligaId: number
  /** Temporada del torneo (2026, o 2025 para una 2025/26 europea); null si no se conoce. */
  temporada?: number | null
  /** true si el partido fue de torneo internacional (UCL, UEL, Libertadores…). */
  esInternacional: boolean
  q: {
    local: number | null
    visita: number | null
    negativo: number
    golesAnotado: number
    golesRecibido: number
    /** Aporte Doble Oportunidad (§3.6): 0 si perdió, si no max(dif·nivelRival, 0.5·nivelRival). */
    dc: number
  }
  k: {
    positivo: number
    negativo: number
    positivoLocal: number
    negativoLocal: number
    positivoVisita: number
    negativoVisita: number
    golesAnotado: number
    golesRecibido: number
    golesLocalAnotado: number
    golesLocalRecibido: number
    golesVisitaAnotado: number
    golesVisitaRecibido: number
    /** Doble Oportunidad (§3.6): racha "sin perder" (1X), no-negativa, resetea solo al perder. */
    dc: number
    dcLocal: number
    dcVisita: number
    /** Márgenes (§3.7): rachas por margen exacto de goles (1/2/3+), aporte plano nivelRival. */
    vic1: number; vic1Local: number; vic1Visita: number
    vic2: number; vic2Local: number; vic2Visita: number
    vic3: number; vic3Local: number; vic3Visita: number
    der1: number; der1Local: number; der1Visita: number
    der2: number; der2Local: number; der2Visita: number
    der3: number; der3Local: number; der3Visita: number
  }
  fusion: {
    k: number
    kLocal: number
    kVisita: number
    golesAnotado: number
    golesRecibido: number
    golesLocalAnotado: number
    golesLocalRecibido: number
    golesVisitaAnotado: number
    golesVisitaRecibido: number
    kDc: number
    kDcLocal: number
    kDcVisita: number
    kVic1: number; kVic1Local: number; kVic1Visita: number
    kVic2: number; kVic2Local: number; kVic2Visita: number
    kVic3: number; kVic3Local: number; kVic3Visita: number
    kDer1: number; kDer1Local: number; kDer1Visita: number
    kDer2: number; kDer2Local: number; kDer2Visita: number
    kDer3: number; kDer3Local: number; kDer3Visita: number
  }
}

/** Fila de constants_cuota (k_cuota, §3.8): rachas de SUMA de cuota prepartido del
 *  1X2 y de la Doble Oportunidad, solo partidos de 2026. Las dc* van SIEMPRE en la
 *  perspectiva del equipo (1X = no pierde · 12 = no empata · X2 = no gana).
 *  cuota.* = null si ese mercado no se capturó (los dos tienen huecos aparte). */
export interface ConstanteCuotaDTO {
  equipoId: number
  fixtureId: number
  fecha: string
  /** 1 gana · 0 empata · -1 pierde. */
  resultado: 1 | 0 | -1
  /** true si el equipo jugó de local ese partido (para el toggle LOCAL/VISITA). */
  esLocal: boolean
  cuota: {
    victoria: number | null; empate: number | null; derrota: number | null
    dc1x: number | null; dc12: number | null; dcX2: number | null
  }
  k: {
    victoria: number; victoriaLocal: number; victoriaVisita: number
    empate: number; empateLocal: number; empateVisita: number
    derrota: number; derrotaLocal: number; derrotaVisita: number
    dc1x: number; dc1xLocal: number; dc1xVisita: number
    dc12: number; dc12Local: number; dc12Visita: number
    dcX2: number; dcX2Local: number; dcX2Visita: number
    /** ROADMAP_BURBUJAS §3, derivadas al leer: gana cerrando favorito ((1/cuota)·nivel rival)
     *  y gana cerrando NO favorito (cuota·nivel rival). Revientan cuando, con ese rol, no gana. */
    favorito: number; favoritoLocal: number; favoritoVisita: number
    tapado: number; tapadoLocal: number; tapadoVisita: number
  }
  /** true cerró favorito · false tapado · null sin cuota o parejo (la fila no mueve esas rachas). */
  favorito: boolean | null
  /** Nivel del rival (de /constantes) con el que se ponderó; null = sin nivel, se salta. */
  nivelRival: number | null
}

export type SenalGap = 'fuerte' | 'leve' | 'equilibrio'

/** Ley de la Regresión al Nivel (§5) para un equipo dentro de un fixture. */
export interface GapEquipoDTO {
  equipoId: number
  nivel: number
  /** Promedio de puntos en los últimos 5 (null si no hay 5 partidos). */
  ptsRecientes: number | null
  /** μ con rival promedio (2.0) y 50 % de localía, recortado a [0, 3]. */
  ptsEsperados: number
  /** gap = esperados − recientes. >0 subrinde (tiende a mejorar). */
  gap: number | null
  senal: SenalGap | null
  tendencia: 'mejora' | 'empeora' | null
  /** Media de μ(nivel, rival_i, localía_i) sobre los MISMOS últ. 5 (ajuste por calendario). */
  ptsEsperadosAjustados: number | null
  /** gapAjustado = esperadosAjustados − recientes; >0 subrinde DADO su calendario. */
  gapAjustado: number | null
  senalAjustada: SenalGap | null
  tendenciaAjustada: 'mejora' | 'empeora' | null
  /** μ del PROPIO fixture (rival real, localía real): si hoy puede expresarse la regresión. */
  muPartido: number | null
  /** Camino de recuperación: próximos fixtures del equipo tras el analizado (máx. 3). */
  proximos: ProximoPartidoDTO[]
  /** Media de muEsperado sobre `proximos`; null si no hay próximos. */
  recuperabilidad: number | null
  /** recuperabilidad vs μ genérica (umbral ±0.15, provisional hasta backtest). */
  senalCalendario: 'blando' | 'neutro' | 'duro' | null
  /** Rival de hoy claramente inferior + un grande a ≤4 días: rotación/cansancio. */
  partidoTrampa: boolean
  /** De qué partidos está hecho el nivel (los últimos 20, incidencia 860): dato, no corrige μ. */
  ventanaNivel?: VentanaNivelDTO | null
}

/** La composición de la ventana de 20 del nivel del motor. */
export interface VentanaNivelDTO {
  partidos: number
  amistosos: number
  internacionales: number
  otros: number
  /** De los «otros», los de liga que no son la que juega hoy (ascendido/descendido, 1251). */
  otraLiga?: number
  otraLigaNombre?: string | null
  desde: string
  hasta: string
  completa: boolean
}

/** Un partido futuro del camino de recuperación (§5 v2). */
export interface ProximoPartidoDTO {
  fixtureId: number
  fecha: string
  rival: EquipoDTO
  esLocal: boolean
  /** Nivel continuo del rival a la fecha (fallback 1.0 — §3.1). */
  nivelRival: number
  /** μ(nivel, nivelRival, localía) de ese partido futuro. */
  muEsperado: number
  esInternacional: boolean
  /** Días desde el partido anterior del camino (el analizado para el primero). */
  diasDescanso: number
  /** Otro partido del equipo a menos de 36 h (jugadores.HORAS_CHOQUE): uno de los dos está mal (843, 1574). */
  conflicto?: boolean
}

export interface PrediccionDTO {
  fixtureId: number
  local: GapEquipoDTO
  visitante: GapEquipoDTO
  /** gap_local − gap_visitante. */
  gapDiff: number | null
  /** gapAjustado_local − gapAjustado_visitante (ajuste por calendario). */
  gapDiffAjustado: number | null
  /** Confianza en μ v2 para la liga del fixture (calibración por liga 2026-07). */
  /** `escala` (y `notaLiga`) cuando los dos equipos vienen de bases distintas: entonces baja. */
  fiabilidadMu: {
    nivel: 'alta' | 'media' | 'baja'
    nota: string
    escala?: string
    notaLiga?: string
    /** «6 amistosos y 3 internacionales de 20», por lado (solo los que tienen alguno) */
    ventana?: { local?: string; visitante?: string }
    /** bajó (o sumó la nota) por amistosos en la ventana del nivel */
    porVentana?: boolean
    /** la sede no es la habitual del local: la localía de μ no aplica (991) */
    canchaNeutral?: boolean
    /** el estadio que los dos tienen de local en la temporada: la localía de μ no aplica (1333) */
    sedeCompartida?: string
  } | null
  /** El 1X2 del MOTOR desde los dos μ_partido (logística calibrada, §5.6): la fuente
   *  «motor» del pronóstico. null si falta un μ. μ son puntos, no goles: no va en un Poisson. */
  unXDos?: UnXDosMotorDTO | null
  generadoEn: string
}

/** Probabilidades 1X2 del motor (porcentajes que suman 100). */
export interface UnXDosMotorDTO {
  local: number
  empate: number
  visita: number
  /** μ_local − μ_visita */
  d: number
  modelo: string
  calibracion: {
    fecha: string
    partidos: number
    equipos: number
    desde: string
    hasta: string
    logLoss: number
    logLossFrecuencia: number
    logLossPoissonSobreMu: number
    acierto: number
  }
  nota: string
}

/** Reporte integral pre-partido (endpoint /analisis-prepartido). */
export interface AnalisisPrepartidoDTO {
  fixtureId: number
  niveles: { local: NivelDTO; visitante: NivelDTO }
  constantes: { local: ConstantesDTO | null; visitante: ConstantesDTO | null }
  prediccion: PrediccionDTO
  resumen: string
}

/** Stats de temporada calculadas de los fixtures terminados (endpoint /equipos/{id}/stats).
 *  Los promedios avanzados son null hasta que el backend los derive (v0). */
export interface EquipoStatsDTO {
  equipoId: number
  nombre: string
  partidosJugados: number
  puntos: number
  /** Últimos 5 resultados, más reciente primero. */
  forma: ('W' | 'D' | 'L')[]
  golesFavorProm: number
  golesContraProm: number
  xgProm: number | null
  /** xG del rival por partido. */
  xgContraProm?: number | null
  /** 0-100. */
  posesionProm: number | null
  tirosPuertaProm: number | null
  cornersProm: number | null
  /** Muestra de los promedios avanzados: partidos con ficha y dónde vino cada métrica. */
  avanzadas?: {
    partidos: number
    ventana: number
    n: { xg: number; xgContra: number; posesion: number; tirosPuerta: number; corners: number }
  }
  /** La temporada en curso en su liga doméstica; lo de arriba es toda la historia de la base. */
  temporada?: {
    ligaId: number; liga: string; temporada: number; partidosJugados: number; puntos: number
    puntosPorPartido: number | null; golesFavor: number; golesContra: number; posicion: number | null; nota: string
  } | null
}

// ── capa de jugadores (docs/JUGADORES.md, capa 1) ───────────────────────────

export type LecturaBaja = 'senal' | 'ruido' | 'desmentida'

/** Una baja que CUENTA: la de señal (o sin lectura, de un DTO viejo). Un flag
 *  de ruido no es una baja — misma regla en backend/jugadores.py. */
export const esBajaReal = (j: Pick<JugadorDTO, 'baja'>): boolean =>
  !!j.baja && j.baja.lectura !== 'ruido' && j.baja.lectura !== 'desmentida'

/** Indicadores de un jugador: por-90 con encogimiento bayesiano, confianza
 *  por minutos y flags (baja, recién llegado, en capilla). */
export interface JugadorDTO {
  id: number
  /** el mismo id, con el nombre de la tabla F1 */
  jugadorId?: number
  nombre: string
  edad: number | null
  foto: string | null
  /** Portero · Defensa · Centrocampista · Delantero · '' si se desconoce. */
  posicion: string
  partidos: number
  titularidades: number
  minutos: number
  /** minutos / máx. de la plantilla — proxy de titularidad. */
  pctMinutos: number
  /** La API trae más minutos de los que caben en sus partidos: `pctMinutos` cuenta solo lo que cabe. */
  minutosIncoherentes?: boolean
  /** Media ponderada por minutos entre competiciones (null sin rating). */
  rating: number | null
  /** A ≥1800 min · B ≥600 · C <600; recién llegado baja un grado (reseteo). */
  confianza: 'A' | 'B' | 'C'
  goles: number
  asistencias: number
  golesP90: number | null
  asistenciasP90: number | null
  /** (G+A)/90 encogido hacia la media de su posición (M=900 min). */
  gaP90Ajustado: number | null
  /** (G+A) del jugador / Σ goles de la plantilla. */
  participacionOfensiva: number
  amarillas: number
  rojas: number
  /** ≥4 amarillas sin roja: riesgo de sanción (bandera descriptiva). */
  enCapilla: boolean
  /** Solo porteros (null en jugadores de campo). */
  paradasP90: number | null
  golesEncajadosP90: number | null
  /** Baja reportada por la API. `lectura`: 'senal' (pocos marcados: baja real) o
   *  'ruido' (el flag Missing Fixture marcó más del umbral de la plantilla: no cuenta). */
  baja: { tipo: string | null; detalle: string | null; lectura?: LecturaBaja
          /** con lectura `desmentida`: lo que decía la API y cuándo jugó después de la baja */
          lecturaApi?: LecturaBaja; desmentidaPorOnce?: { fechaBaja: string; jugoEl?: string; convocadoEl?: string }; soloLista?: 'internacional'; soloCompeticion?: 'internacional' | 'nacional'; otraCompeticion?: boolean; ligaId?: number; lesion?: boolean
          /** motivo disciplinario (roja, amarillas, suspensión): señal siempre (415). */
          sancion?: boolean } | null
  /** Traspaso hacia el equipo en ≤90 días: sus stats vienen de otro contexto. */
  recienLlegado: { desde: string | null; fecha: string | null } | null
}

/** Plantilla con indicadores + agregados (GET /equipos/{id}/plantilla).
 *  Sin ingesta de jugadores para el equipo: jugadores=[] — nada se inventa. */
export interface PlantillaDTO {
  equipoId: number
  nombre?: string
  temporada: number | null
  /** Última ingesta de jugadores del equipo (null si nunca corrió). */
  actualizadoEn: string | null
  /** El DT vigente con su procedencia: `coachs` (carrera de la API) o `alineacion` (el que
   *  se sentó en el banco en el último partido y la carrera no lista). `actualizadoEn` es
   *  cuándo se fijó: sin eso no hay forma de marcar un DT viejo. */
  entrenador: { nombre: string | null; desde: string | null; actualizadoEn?: string | null; fuente?: 'coachs' | 'alineacion' } | null
  /** HHI de shares de G+A: ~1/n coral · →1 él-dependiente. */
  dependencia: { hhi: number | null; top: { jugadorId: number; nombre: string; participacion: number; idsAlternos?: number[] }[] }
  /** Traspasos de la ventana reciente (estabilidad de plantel). */
  /** Llegadas y salidas CON MINUTOS en el primer equipo (23/10/2026, incidencia 43); `enPapeles`, todos los traspasos. */
  revolucion: { llegadas: number; salidas: number; ventanaDias: number; criterio?: string; enPapeles?: { llegadas: number; salidas: number } }
  /** Σ goles de la plantilla (denominador de participación). */
  golesPlantilla: number
  /** El flag «Missing Fixture» leído por densidad (docs/JUGADORES.md): null si no
   *  marcó a nadie; por encima de `umbral` es ruido y ninguna de esas bajas cuenta. */
  /** `marcados` = vigentes; `desmentidas` = las que el once ya desmintió (no cuentan, 24/10/2026). */
  missingFixture?: { marcados: number; desmentidas?: number; plantilla: number; densidad: number; umbral: number; lectura: LecturaBaja } | null
  jugadores: JugadorDTO[]
  /** Con jugadores=[]: true si el backend lanzó la ingesta on-demand del
   *  equipo — la UI sondea hasta que la plantilla llegue. */
  ingestaLanzada?: boolean
  /** De qué temporada salen las stats: la API publica la nueva con retraso en muchas
   *  ligas; `anterior` = stats de la anterior de los que siguen en el club,
   *  `plantel` = solo la lista actual sin stats. */
  origenTemporada?: 'vigente' | 'anterior' | 'plantel'
  /** Del plantel actual, los que no tienen stats en la temporada servida. */
  plantelSinStats?: { jugadorId: number; nombre: string; posicion: string; numero: number | null }[]
}

/** Lado de la ficha: plantilla + congestión de calendario (0 requests). */
export interface FichaEquipoDTO extends PlantillaDTO {
  /** Sin su liga en la base (solo copa o amistosos), días y partidos21d van null con el motivo (1357). */
  congestion: { diasDescanso: number | null; partidos21d: number | null; sinLigaEnLaBase?: string }
}

/** Ficha de partido (GET /fixtures/{id}/ficha): el puente con los skills. */
export interface JugadorAlineadoDTO {
  jugadorId: number
  nombre: string | null
  numero: number | null
  posicion: string | null
  /** "fila:columna" de API-Football. */
  grid: string | null
  /** Carril derivado del grid; null si la API no lo sirvió. */
  carril: 'izquierda' | 'centro' | 'derecha' | null
  /** sin id de la API: salió de la plantilla por nombre único */
  jugadorIdResuelto?: boolean
}

export interface AlineacionDTO {
  equipoId: number
  formacion: string | null
  entrenador: string | null
  /** false = sin grid: el DTP no puede hablar de carriles (M2). */
  conGrid: boolean
  titulares: JugadorAlineadoDTO[]
  suplentes: JugadorAlineadoDTO[]
}

export interface EventoPartidoDTO {
  minuto: number
  /** Añadidos, ya sumados en `minuto`. */
  extra: number
  tipo: string
  detalle: string | null
  equipoId: number | null
  jugador: string | null
  jugadorId: number | null
  asistente: string | null
  asistenteId: number | null
  /** sin id de la API: salió de la plantilla por nombre único */
  jugadorIdResuelto?: boolean
  /** tarjeta al DT: no es de un jugador (jugadorId null; el de la API en jugadorIdApi) */
  cuerpoTecnico?: boolean
  jugadorIdApi?: number | null
}

/** Materia prima del DTP (docs/efe-dtp/DTP_DISENO.md). Vacía si no se capturó. */
export interface FichaTacticaDTO {
  capturada: boolean
  alineaciones: { local: AlineacionDTO; visitante: AlineacionDTO } | null
  eventos: EventoPartidoDTO[]
  estadisticas: { local: Record<string, string>; visitante: Record<string, string> } | null
}

export interface FichaPartidoDTO {
  fixtureId: number
  generadoEn: string
  local: FichaEquipoDTO
  visitante: FichaEquipoDTO
  tactica?: FichaTacticaDTO
  /** Quién pasó la llave (`avanzaLado`); null si no es eliminatoria o no se sabe. */
  eliminatoria?: EliminatoriaDTO | null
  /** La vuelta de una llave antes de jugarse: la ida y el global con el que se
   *  arranca (incidencia 1166); no dice quién pasa. */
  llaveAntes?: LlaveAntesDTO | null
}

export interface LlaveAntesDTO {
  competicion?: string
  ronda?: string
  ida: number
  fechaIda?: string
  marcadorIda: string
  global: string
  nota?: string
}

/** Quién pasó una llave de eliminación directa, calculado de la base: la
 *  tanda, el global con la ida o la prórroga, nunca el marcador a 90'
 *  (incidencia 774). `avanza` null = no se sabe. */
export interface EliminatoriaDTO {
  fixtureId: number
  competicion?: string
  ronda?: string
  marcador: string
  prorroga: boolean
  penales?: string | null
  global?: string | null
  ida?: number | null
  avanza?: number | null
  eliminado?: number | null
  avanzaLado?: string | null
  nota?: string
}

/** APERTURA del DTP: M1/M2/M3/M6, escritos ANTES del partido. */
export interface AperturaDtp {
  m1: {
    sistema: string
    cambios_vs_anterior: string[]
    roles_reasignados: string[]
    senal_del_xi: string
    vulnerabilidad_propia: string
    forma_sin_balon: string
  }
  m2: {
    choque_sistemas: string
    duelos_carril: { carril: string; duelo: string; mismatch: string; vuelta?: string; condicional?: boolean }[]
    vida_util_rival: { tipo: 'improvisado' | 'estructural'; minutos: string }
    vias_gol: { foco: string[]; rival: string[] }
    veredicto: string
    razon: string
    /** DTP v1.6 (solo partes de Cowork): un veredicto por rama del estado de marcador. */
    veredicto_ramas?: Record<'igualadoOArriba' | 'persiguiendo', { veredicto: string; razon: string }>
  }
  m3_fases: { tramo: string; plan: string; palancas: string[] }[]
  m6: { competitivo: boolean; rotacion: string; fatiga: string; ausencias_clave: string; otros: string }
  /** Las marcas de faltan/rechazos del depósito que congeló la apertura (1120). */
  reciboAlCongelar?: { en: string; marcas: string[] }
  /** Antes del pitazo, un re-depósito corrigió lo que ese recibo marcó y la reemplazó (1120). */
  aperturaCorregidaEn?: string
  aperturaCorregidaMotivo?: string
}

/** CIERRE del DTP: M4 (autopsia de goles) y M5 (contraste), escritos después. */
export interface CierreDtp {
  m4_goles: {
    gol: string
    minuto: number
    via: 'pelota_parada' | 'transicion' | 'juego_abierto'
    disparador: string
    secuencia: string
    definicion: string
    responsables_merito: string[]
    responsables_error: { jugador: string; nivel: 'principal' | 'secundario' | 'estructural'; detalle: string }[]
    absolucion: string
  }[]
  m5: {
    plan_funciono_hasta_min: number
    peligro_real: string
    cronologia_giro: string
    contraste_pronostico: { aciertos: string[]; fallos: string[] }
  }
}

/** Código de las etiquetas contextuales del rival (bloque G2 del protocolo EFE). */
export type CodigoEtiquetaRival =
  | 'RECIEN_ASCENDIDO' | 'EN_CRISIS' | 'LOCAL_FUERTE' | 'VISITA_DEBIL'
  | 'EQUIPO_SORPRESA' | 'BLOQUE_BAJO' | 'CLASICO'
  /** Sin peso hasta medirla (1227 (c)): de local contra uno de arriba, cómo
   *  le fue la última vez en casa contra un rival de zona alta. */
  | 'ULTIMO_RIVAL_FUERTE_LOCAL'

/** Una etiqueta del rival CON el dato que la sostiene: sin el número sería una
 *  opinión, y una opinión no debería entrar en un análisis. */
export interface EtiquetaRivalDTO {
  codigo: CodigoEtiquetaRival
  label: string
  /** La cifra que dispara la etiqueta ("3 derrotas seguidas", "80% en casa"). */
  dato: string
  nota?: string
  /** true si el criterio solo se cubre en parte (CLÁSICO: derbis de ciudad,
   *  no rivalidades nacionales). Su ausencia no prueba nada. */
  parcial?: boolean
}

/** Un partido próximo con el mapa de rivales ya resuelto
 *  (GET /equipos/{id}/calendario). */
export interface PartidoCalendarioDTO {
  fixtureId: number
  fecha: string
  rivalId: number
  rival: string
  condicion: 'L' | 'V'
  torneo: string | null
  ronda: string | null
  posicionRival: number | null
  /** de qué tabla sale la posición: fase internacional, torneo corto en curso o «año» */
  tablaDe?: string
  equiposEnLaTabla: number | null
  zonaRival: 'alta' | 'media' | 'descenso' | null
  /** Días desde el partido anterior: la congestión se lee de un vistazo. */
  diasDescanso: number | null
  /** Por qué el descanso no es dato: su liga no está en la base (1357). */
  descansoSinDato?: string
  /** Otro partido del equipo a menos de 36 h (892, 1574): sin descanso que contar. */
  conflicto?: string
  etiquetas: EtiquetaRivalDTO[]
}

// ── Reventón de la burbuja (GET /equipos/{id}/burbujas) ─────────────────────
// Guía calculada de la historia del equipo: cuánta K, cuántos partidos y con
// qué nivel de rival reventó cada racha; comparado con la burbuja abierta hoy
// y el rival que viene. Dueño: backend/analisis/burbuja.py (espejo TS en
// src/lib/burbuja.ts para el mock). No es una probabilidad.

export type FamiliaBurbuja = 'total' | 'local' | 'visita'
export type SignoBurbuja = '+' | '-'

/** media · mediana · moda · min · max de una lista (moda null si nada se repite). */
export interface DistribucionDTO {
  media: number
  mediana: number
  moda: number | null
  min: number
  max: number
}

/** Una burbuja cerrada: la racha y el partido que la reventó. */
export interface ReventonDTO {
  signo: SignoBurbuja
  /** Partidos de la condición que duró la racha. */
  partidos: number
  /** |K| máxima que alcanzó antes de reventar. */
  kPico: number
  fixtureId: number
  fecha: string
  rivalId: number
  rival: string
  nivelRival: number
  condicion: 'L' | 'V'
  resultado: string
  esInternacional: boolean
  /** Cómo se cortó: la K se reinició a 0 (empate) o pasó al otro signo. */
  termina: 'cero' | 'cambio'
}

export interface HistorialSignoDTO {
  n: number
  kPico: DistribucionDTO
  partidos: DistribucionDTO
  nivelRival: DistribucionDTO
  /** Cuántas burbujas de este signo se cortaron a 0 y cuántas al otro signo. */
  termina: { cero: number; cambio: number }
}

export interface RiesgoReventonDTO {
  nivel: 'bajo' | 'medio' | 'alto' | 'muy alto' | 'sin base'
  puntos: number
  motivos: string[]
  confianza: 'baja' | 'media' | 'alta'
  confianzaMotivos: string[]
  /** Guía calibrada (familia total): con este signo y riesgo, cuánto sigue,
   *  va a cero (empate) o pasa al otro signo en el partido siguiente. */
  movimiento?: { sigue: number; cero: number; cambio: number } | null
}

export interface PeriodoBurbujaDTO {
  /** 'temporada:2025' · 'anio:2025' · 'dt' · 'ultimos20' ('temporada' a secas = sin dato). */
  clave: string
  etiqueta: string
  /** YYYY-MM-DD inclusivo; '' cuando el período no se pudo cortar (ver `sinDato`). */
  desde: string
  /** YYYY-MM-DD exclusivo; '' = abierto hasta hoy. */
  hasta: string
  /** El período en curso (temporada y año del último partido, DT, últimos N). */
  vigente: boolean
  sinDato: string
}

export interface HistorialPeriodoDTO extends PeriodoBurbujaDTO {
  partidos: number
  reventones: number
  positivo: HistorialSignoDTO | null
  negativo: HistorialSignoDTO | null
}

export interface FamiliaBurbujaDTO {
  familia: FamiliaBurbuja
  partidosEnCondicion: number
  /** Burbuja abierta hoy; null si la K está en 0. */
  actual: {
    signo: SignoBurbuja
    /** K con signo. */
    k: number
    partidos: number
    kPico: number
    desde: string
    /** Amistosos (liga 667) dentro de la racha abierta: cuentan, y marcan el extremo como inflado. */
    amistosos?: number
    /** Si el próximo partido mueve esta familia (null sin próximo). */
    aplicaAlProximo: boolean | null
    /** Dos tercios o más de la racha en la condición contraria a la del próximo partido. */
    contramano?: boolean
  } | null
  /** Cerradas, cronológicas (las 40 más recientes; la estadística usa todas). */
  reventones: ReventonDTO[]
  historial: { positivo: HistorialSignoDTO | null; negativo: HistorialSignoDTO | null }
  /** La misma referencia acotada en el tiempo (esta temporada · este año · con el DT
   *  actual · últimos 20): la global manda en el riesgo, estas son para leer.
   *  Filtra por la fecha en la que reventó; los episodios no se recortan. */
  historialPorPeriodo: HistorialPeriodoDTO[]
  /** La espina que da la tarjeta sola (el movimiento más probable de la guía
   *  calibrada); null sin burbuja abierta o sin guía. */
  espinaTarjeta?: EspinaTarjetaDTO | null
  /** Por qué no hay tarjeta (K en 0, otra condición, sin guía): 866. */
  sinTarjeta?: string | null
  /** Dónde está la burbuja abierta frente a los reventones de su signo. */
  posicion: { percentilK: number; percentilRacha: number; kSobreMediana: number | null } | null
  /** El próximo rival frente al nivel con el que suele reventar (solo si la
   *  familia aplica). `tramo` va en la dirección del riesgo: lejos (< −0.15
   *  de la mediana) · zona (±0.15) · fuerte (≥ 0.15) · muy fuerte (≥ 0.45). */
  rival: {
    nivelProximo: number; medianaReventon: number; distancia: number; enZona: boolean; tramo: 'lejos' | 'zona' | 'fuerte' | 'muy fuerte'
    /** Diferencia de nivel A FAVOR de que la racha siga (favorito con racha +, débil con racha −). REVENTON §12. */
    aFavor?: number
    favorito?: 'no' | 'favorito' | 'muy favorito'
    /** El nivel del equipo ANTES del partido y su tramo en la dirección de la racha (REVENTON §18, 13/11/2026):
     *  a favor = grande (≥ 3) con racha + o chico (< 2) con racha − (−1) · en contra = al revés (+1). */
    nivelPropio?: number
    propio?: 'no' | 'a favor' | 'en contra'
    /** false con escala distinta (22/10/2026): el tramo compara bases distintas; los puntos no cambian. */
    escalaComparable?: boolean
    notaEscala?: string
    /** Con `favorito` ≠ no y 3+ amistosos en la ventana del nivel de algún lado (1104): pesar la diferencia con reserva; los puntos no cambian. */
    nivelConAmistosos?: { equipo: number; rival: number; nota: string }
  } | null
  riesgo: RiesgoReventonDTO | null
  /** ALERTA DE EXTREMO (prudencia, no probabilidad): la burbuja abierta en su
   *  máximo histórico. No mueve el riesgo —la K no puntúa—, pero no se puede
   *  saltar: no cargar la apuesta a que la racha siga. null sin base. */
  extremo: ExtremoBurbujaDTO | null
}

export interface ExtremoBurbujaDTO {
  activo: boolean
  /** |K| ≥ la K pico más alta con la que reventó este signo. */
  kRecord: boolean
  /** racha ≥ la más larga que reventó este signo. */
  rachaRecord: boolean
  /** Sin récord, pero la K o la racha ya superan al 90 % de los reventones de
   *  este signo (franja alta). Aviso ámbar; `activo` sigue siendo solo el récord. */
  cerca: boolean
  /** N: partidos de esta condición en la base ("la más alta en N partidos"). */
  partidosHistoria: number
  maximoPrevio: { kPico: number; partidos: number }
  motivos: string[]
  /** '' si no está activo ni cerca. */
  texto: string
  /** La mitad o más de la racha son amistosos: la alerta sigue, pero el récord
   *  se armó en buena parte fuera de la competición (null si no). */
  inflada?: { amistosos: number; partidos: number; texto: string } | null
}

export interface EstabilidadEquipoDTO {
  grado: 'estable' | 'en transición' | 'inestable' | 'sin dato'
  motivos: string[]
  /** Lo que no está en la base y NO se rellena (dueños, organización…). */
  sinDato: string[]
  dt: { nombre: string; desde: string | null; dias: number | null } | null
  movimientos: { llegadas: number; salidas: number; ventanaDias: number } | null
  bajas: number | null
  actualizadoEn: string | null
}

export interface BurbujasEquipoDTO {
  equipoId: number
  nombre: string | null
  nivel: number
  bin: number
  /** Partidos procesados por el motor (filas de constantes). */
  partidos: number
  /** Qué familia pesa: la total, siempre (el backtest real la puso por
   *  delante en todos los niveles). `reglaNivel` conserva la hipótesis del
   *  nivel (alto/bajo → globales; medio → la condición) como dato, no decide. */
  mandan: {
    tipo: 'globales' | 'especificas'
    familias: FamiliaBurbuja[]
    motivo: string
    reglaNivel: { tipo: 'globales' | 'especificas'; familias: FamiliaBurbuja[]; motivo: string; confirmada: boolean }
  }
  proximo: { fixtureId: number; fecha: string; rivalId: number; rival: string; condicion: 'L' | 'V'; nivelRival: number } | null
  /** Los períodos con los que se acotó `historialPorPeriodo` de cada familia. */
  periodos: PeriodoBurbujaDTO[]
  estabilidad: EstabilidadEquipoDTO
  familias: Record<FamiliaBurbuja, FamiliaBurbujaDTO>
  aviso: string
  /** Solo con `antesDe`: la vista «al día del partido» (docs/REVENTON.md §9). */
  vistaAlDia?: { fixtureId: number; fecha: string | null }
  /** De qué base sale el nivel del próximo rival (copas, ascendidos): si no es
   *  la del equipo, su nivel no compara y el riesgo va con reserva. */
  escala?: EscalaRivalDTO
  /** Doble oportunidad, márgenes y goles contados para la narrativa (descripción,
   *  no riesgo, §15) con el perfil de doble oportunidad por condición (§15.1). */
  otrasFamilias?: OtrasFamiliasDTO
  /** Cuánto separa el riesgo del reventón en la liga del equipo (AUC medido liga
   *  por liga el 29/10/2026). No mueve los puntos: dice cuánto pesar la guía. */
  separacionLiga?: SeparacionLigaDTO
  /** Con próximo: cuánto mete y cuánto recibe, acotado (REVENTON §17). Lectura, no apuesta. */
  golesAcotados?: GolesAcotadosEquipoDTO
}

export interface IntervaloGolesDTO { desde: number; hasta: number; prob: number }
export interface GolesLadoDTO {
  equipo: string
  esperados: number
  distribucion: Record<string, number>
  /** el intervalo de dos goles más probable («mete 1 o 2») */
  intervalo: IntervaloGolesDTO
  /** el de tres goles: más ancho, más seguro */
  intervaloAmplio: IntervaloGolesDTO
}
interface GolesComunDTO {
  sinDato?: string
  marcadorAcotado?: { marcadores: string[]; prob: number }
  masProbables?: { marcador: string; prob: number }[]
  masDe2_5?: number
  ambosMarcan?: number
  modelo?: { calibradoEn?: string; partidos?: number; intervaloAcierta?: number | null; marcadorAcotadoAcierta?: number | null }
  nota?: string
  /** Solo true: el mismo `porVentana` de `fiabilidadMu` (ventana del nivel con 3+ amistosos, corta o vieja; 1108). El acotado no cambia. */
  porVentana?: boolean
  /** De qué está hecha la ventana de cada lado (local · visitante). */
  ventana?: Record<string, string>
  notaVentana?: string
}
/** Los goles acotados de un partido (backend/analisis/goles.py). */
export interface GolesAcotadosDTO extends GolesComunDTO { local?: GolesLadoDTO; visita?: GolesLadoDTO }
/** La misma lectura desde un equipo. */
export interface GolesAcotadosEquipoDTO extends GolesComunDTO { mete?: GolesLadoDTO; recibe?: GolesLadoDTO }

export interface SeparacionLigaDTO {
  ligaId: number | null
  liga: string | null
  auc: number | null
  n: number | null
  /** alta ≥ 0.64 · media ≥ 0.60 · baja < 0.60 */
  nivel: 'alta' | 'media' | 'baja' | 'sin medir'
  /** copa = el próximo partido es de una copa nacional medida y manda su separación */
  competicion?: 'liga' | 'copa'
  medidoEn: string | null
  nota: string
}

// ── las OTRAS burbujas contadas (backend/analisis/familias.py, REVENTON §15-15.1) ──
/** Lo mínimo de una fila de /constantes que usan las otras familias. */
export interface FilaFamilia {
  fecha?: string | null
  condicion?: string | null
  golesFavor?: number | null
  golesContra?: number | null
}

export interface BurbujaFamiliaDTO {
  familia: string
  ambito: 'total' | 'local' | 'visita'
  valor: boolean
  partidos: number
  maximoPrevio: number | null
  burbujasPrevias: number
  record: 'supera' | 'iguala' | 'no' | null
  frecuencia: number
  n: number
  /** chance de encadenar esta racha con la frecuencia propia del estado de hoy (frecuencia ^ partidos) */
  probRacha: number
  /** probRacha < 5 %: la racha es rara para ESTE equipo */
  improbable: boolean
  destacada: boolean
  /** en su récord, de 5+ partidos e improbable: terreno sin precedente, cuidado con la carga (alerta FAMILIA-RECORD) */
  cuidado: boolean
  texto: string
}

export interface PerfilDcDTO {
  condicion: 'Local' | 'Visita'
  partidos: number
  noPierde: number
  noGana: number
  burbuja: number
  maximoPrevio: number
  record: number
  texto: string
  /** Solo con escala distinta (22/10/2026). */
  escala?: string
  notaEscala?: string
}

export interface OtrasFamiliasDTO {
  nota: string
  condicion: 'local' | 'visita' | null
  perfilDc?: PerfilDcDTO
  familias: BurbujaFamiliaDTO[]
  lineas: string[]
}

export interface BaseNivelDTO {
  id: number | null
  nombre: string | null
  pais: string | null
  partidos: number
  categoria: 'primera' | 'segunda' | 'fuera del padrón'
  /** Solo copas en la base: su liga no se sigue. */
  soloCopa?: string[]
}

export interface EscalaRivalDTO {
  equipo?: BaseNivelDTO | null
  rival?: BaseNivelDTO | null
  relacion: 'misma' | 'sin dato' | 'rival de categoría inferior' | 'rival fuera del padrón' | 'rival de categoría superior' | 'otra liga' | 'equipo ascendido' | 'equipo descendido' | 'rival ascendido' | 'rival descendido'
  /** El partido es de liga y de otra categoría que la base del equipo: sus medianas son de la vieja. */
  cambioDeCategoria?: 'ascendido' | 'descendido' | null
  /** En pretemporada (amistoso o copa), el rival ya cambió de categoría para la temporada que arranca. */
  cambioDeCategoriaRival?: 'ascendido' | 'descendido' | null
  comparable: boolean
  nota: string
  historial?: {
    porRelacion: Record<string, { partidos: number; G: number; E: number; P: number; reventones: number }>
    partidos: { fixtureId: number; fecha: string; rival: string | null; ligaId: number; relacion: string; resultado: string; reventoBurbuja: boolean }[]
    /** cuántos casos cuenta porRelacion (la lista trae los últimos 10, 826) */
    partidosTotal?: number
    nota: string
  }
  /** Las K se armaron en otra categoría (el ascendido, 974/975): solo marca. */
  historiaOtraCategoria?: { partidos: number; de: number; nota: string; enTodaLaHistoria?: boolean }
}

/** Un partido de la cadena DTP (GET /equipos/{id}/cadena). */
export interface EslabonDtpDTO {
  equipoFoco: string
  /** Posición cronológica del partido en la temporada del equipo. */
  partidoN: number
  rival: string | null
  fecha: string | null
  fixtureId: number | null
  /** M1/M2/M3/M6, escritos ANTES del partido. */
  apertura: AperturaDtp | null
  /** M4/M5, escritos después. */
  cierre: CierreDtp | null
  registro: {
    pronostico_clave: string
    que_paso: string
    /** "" si no hubo pronóstico previo: sin él no se emite veredicto. */
    veredicto: '' | 'acierto' | 'parcial' | 'fallo'
    leccion: string
  } | null
}

/** Fila de /ligas/{id}/standings (calculada de fixtures). */
export interface StandingRowDTO {
  posicion: number
  equipoId: number
  nombre: string
  puntos: number
  partidosJugados: number
  golesFavor: number
  golesContra: number
  /** con grupos que nunca se cruzan (Liga de las Naciones, eliminatorias, 1440): «Grupo N»; `posicion` es dentro del grupo */
  grupo?: string
}

export interface CuotaDTO {
  fixtureId: number
  mercado: string // '1x2' | 'dc' | 'ou' | 'ah' | 'btts'
  seleccion: string // '1' | 'X' | '2' | 'O' | 'U' | …
  cuota: number
  actualizadoEn: string
}

/** Cuota en juego (última captura live). suspendida=true: la casa no la acepta ahora. */
export interface CuotaLiveDTO {
  mercado: string
  seleccion: string
  cuota: number
  suspendida: boolean
}

/** Un punto del movimiento en vivo (sin suspendidas), asc por captura.
 *  minuto es el EFECTIVO monótono: el descuento y el descanso (elapsed=45
 *  repetido o null en el feed) se reparten en fracciones (45.0, 45.33 → 46)
 *  para que la curva nunca se apile ni retroceda. */
export interface PuntoLiveDTO {
  minuto: number | null
  mercado: string
  seleccion: string
  cuota: number
}

/** Evento del partido (gol, tarjeta) para anclar el movimiento de la gráfica. */
export interface EventoLiveDTO {
  minuto: number | null
  tipo: 'gol' | 'amarilla' | 'roja'
  equipoId: number | null
  jugador: string | null
  detalle: string | null
}

/** Estado en vivo real del fixture (ingesta SAD_LIVE_SEGUNDOS). */
export interface FixtureLiveDTO {
  fixtureId: number
  estado: EstadoFixture
  minuto: number | null
  golesLocal: number | null
  golesVisitante: number | null
  cuotas: CuotaLiveDTO[]
  serie: PuntoLiveDTO[]
  eventos: EventoLiveDTO[]
  /** null si la liga no tiene cobertura de odds live o la ingesta está apagada. */
  actualizadoEn: string | null
  /**
   * Por qué `cuotas` puede venir vacía (odds_live_consultas de esta liga).
   * `sin_consultar`: el ciclo NUNCA le pidió /odds/live a la liga — no le tocó
   * turno con el tope por ciclo, o la ingesta está apagada.
   * `sin_datos`: se le pidió y el feed vino vacío.
   * `feed_ajeno`: el feed trajo partidos pero ninguno nuestro (el filtro
   * ?league= no devolvió lo pedido).
   * `fallo`: la consulta se cayó (red, HTTP o errors de la API).
   * `presupuesto`: el plan diario de API-Football se agotó. El ciclo no hace
   * ni una request, así que lo que diga la liga es de hace horas.
   * `con_datos`: la última consulta de la liga sí trajo cuotas.
   * Solo `sin_datos` se acerca a "la API no cubre esta liga" — y ni ese lo
   * prueba. Afirmarlo en los cuatro casos era el bug.
   */
  coberturaLive: 'con_datos' | 'sin_datos' | 'feed_ajeno' | 'fallo' | 'presupuesto' | 'sin_consultar'
  /** Última consulta de /odds/live de esta liga; null si nunca. */
  coberturaConsultadaEn: string | null
  /** Marcado "sí o sí": rescate por fixture aunque su liga sea menor y, con el
   *  plan agotado, modo emergencia (clave que factura excedente). Caduca a las 8 h. */
  vip: boolean
}

/** Respuesta de POST /fixtures/{id}/vip. */
export interface VipEstadoDTO {
  fixtureId: number
  vip: boolean
}

/** Respuesta de POST /ligas/{id}/refrescar (el botón ⟳ de Partidos). */
export interface RefrescoLigaDTO {
  ligaId: number
  pedido: boolean
  /** Partidos sin resultado que el ciclo va a refrescar. 0 = nada que
   *  refrescar (el ✓ sería mentira); -1 = no se pudo calcular. */
  fixtures: number
}

/** Cuota de UNA casa para una selección (última foto). mejor=true: la más alta. */
export interface CuotaCasaDTO {
  fixtureId: number
  mercado: string
  seleccion: string
  casaId: number
  casa: string
  cuota: number
  mejor: boolean
}

/** Un punto del movimiento prepartido: media entre casas en esa captura de la ingesta. */
export interface CuotaSnapshotDTO {
  fixtureId: number
  mercado: string
  seleccion: string
  cuota: number
  /** Nº de bookmakers promediados en la captura. */
  casas?: number
  capturadoEn: string
}

// ── análisis EFE+DTP (backend/analisis/, docs/efe-dtp/PLAN_ADAPTADO.md) ─────

export type EfeEstadoIndicador = 'verde' | 'ambar' | 'rojo'
export type EfeClasificacion = 'FORMADO' | 'EN_FORMACION' | 'SIN_FORMACION'

export interface EfeIndicador {
  id: string
  estado: EfeEstadoIndicador
  justificacion: string
  /** "" si no hay fuente puntual. */
  fuente: string
}

export interface EfeBloque {
  score: number
  max: number
  /** score × peso (igual al score en A, C y D). */
  ponderado: number
  excluido: boolean
  motivo_exclusion: string
  d3_cap_aplicado: boolean
  /** 0 si no aplica (solo E). */
  ppp: number
  indicadores: EfeIndicador[]
}

export interface EfeJugador {
  nombre: string
  posicion: string
  zona: 'GK' | 'DEF' | 'MID' | 'ATK'
  rol: 'TF' | 'TH' | 'ROT' | 'SUP'
  apps: string
  estado: 'disponible' | 'baja' | 'duda' | 'descanso'
  motivo: string
}

export interface EfeEquipo {
  color: string
  color_light: string
  color_mid: string
  bloques: Record<'A' | 'B' | 'C' | 'D' | 'E', EfeBloque>
  total: number
  maximo_alcanzable: number
  porcentaje: number
  clasificacion: EfeClasificacion
  disponibilidad: {
    jugadores: EfeJugador[]
    ip: number
    ip_nivel: EfeEstadoIndicador
    multiplicador_gk_aplicado: boolean
    reduccion_zonas: Record<'GK' | 'DEF' | 'MID' | 'ATK', number>
    f4: { rotados: number; diagnostico: string }
    f5_factor_x: { nombre: string; contexto: string }[]
  }
  dt: { nombre: string; asuncion: string; meses: number }
  calendario: {
    rival: string
    fecha: string
    condicion: 'L' | 'V'
    etiquetas: string[]
    /** 0 si se desconoce. */
    posicion: number
    nota: string
  }[]
}

export interface EfeComparativo {
  version_efe: string
  partido: {
    equipo_a: string
    equipo_b: string
    torneo: string
    fase: string
    estadio: string
    fecha: string
    hora: string
    condicion: { a: 'L' | 'V'; b: 'L' | 'V' }
  }
  equipos: { a: EfeEquipo; b: EfeEquipo }
  matchup_h: {
    perfil_a: { sistema: string; estilo: string; fortaleza: string; vulnerabilidad: string }
    perfil_b: { sistema: string; estilo: string; fortaleza: string; vulnerabilidad: string }
    h2a: EfeEstadoIndicador | 'na'
    h2b: EfeEstadoIndicador | 'na'
    h2c: EfeEstadoIndicador | 'na' 
    diagnostico: 'FAVORABLE' | 'NEUTRO' | 'DESFAVORABLE'
    razon: string
  }
  alertas: { codigo: string; tipo: 'estructural' | 'fecha'; equipo: 'a' | 'b' | 'ambos' | 'global'; detalle: string }[]
  lectura_sad: {
    modulo_operativo: string
    un_x_dos: { texto: string; rango_ampliado: boolean }
    contexto_emocional: string
    dato_estructural: string
    /** "" si no hay paradoja. */
    paradoja: string
  }
  datos_faltantes: string[]
  fuentes: string[]
}

/** Carga manual de la despensa (docs/DESPENSA_DESKTOP.md): investigación
 *  hecha gratis en el Claude de escritorio → POST /analisis/despensa. */
export interface CargaDespensaDTO {
  equipos: {
    /** Nombre EXACTO del equipo como aparece en la app. */
    equipo: string
    /** tipo → resumen textual (dt, plantel, bajas…); timeline_eventos lleva la LISTA de eventos. */
    datos: Record<string, string | unknown[]>
  }[]
  fuentes?: string[]
}

export interface CargaDespensaResultadoDTO {
  depositados: number
  equipos: string[]
  /** Nombres ajustados al canon de la app (dado → teams.name). */
  canonizados?: Record<string, string>
  tiposValidos?: string[]
  tiposIgnorados?: string[]
}

/** De dónde saldrá cada dato al generar el EFE. `falta` es el único que cuesta
 *  dinero (dispara búsqueda web); `api` gasta cuota del plan, no dólares. */
export type OrigenDato = 'despensa' | 'anejo' | 'local' | 'api' | 'falta'

export interface DatoPreflightDTO {
  tipo: string
  origen: OrigenDato
  detalle: string
  /** Solo en origen='anejo': días desde la captura. */
  edadDias?: number | null
}

export interface EquipoPreflightDTO {
  equipo: string
  /** false = ningún dato guardado bajo ESE nombre (posible desajuste). */
  enDespensa: boolean
  datos: DatoPreflightDTO[]
}

/** Una llamada al modelo, con lo que costó DE VERDAD. `tokensPensamiento` se
 *  cobra a precio de salida igual que el JSON: separarlos es lo que dice si hay
 *  que acortar textos o bajar el esfuerzo de razonamiento. */
export interface CorridaDTO {
  tipo: 'efe' | 'timeline' | 'dtp'
  fixtureId?: number | null
  faltantes?: number
  busquedas?: number
  modelo?: string
  tokensIn?: number
  tokensOut?: number
  cacheWrite?: number
  cacheRead?: number
  tokensJson?: number
  tokensPensamiento?: number
  costo: number
  creadoEn: string
}

/** Lo YA gastado en el partido: todas las corridas, incluidas regeneraciones e
 *  intentos fallidos — el cargo existió aunque el análisis se descartara. */
export interface GastoFixtureDTO {
  total: number
  corridas: number
  porTipo: { tipo: string; corridas: number; costo: number }[]
  ultimas: CorridaDTO[]
}

/** Qué va a costar el EFE ANTES de generarlo (GET /analisis/efe/preflight). */
export interface PreflightEfeDTO {
  fixtureId: number
  /** caliente = 0 faltantes · frio = por encima del umbral del candado. */
  nivel: 'caliente' | 'tibio' | 'frio'
  faltantes: number
  /** Campos que dependen de que API-Football reporte algo (ensanchan el rango). */
  dudosos: number
  busquedasPrevistas: number
  bloqueado: boolean
  umbralFrio: number
  costo: { min: number; max: number; medido: boolean; muestra: number }
  /** Lo que YA se pagó en este partido (mirada hacia atrás, no estimación). */
  gasto?: GastoFixtureDTO
  yaExiste: boolean
  demo: boolean
  equipos: EquipoPreflightDTO[]
  recomendaciones: string[]
}

/** Estado del trabajo de análisis (POST /analisis/efe y su sondeo /estado). */
export interface GeneracionEfeDTO {
  estado: 'listo' | 'generando' | 'error' | 'nada'
  detalle?: string | null
  /** Presente solo con estado='listo'. */
  registro?: AnalisisRegistroDTO | null
}

/** Registro de un análisis emitido (GET /analisis/partido/{id}). */
export interface AnalisisRegistroDTO {
  tipo: 'efe' | 'timeline' | 'dtp' | 'matriz'
  fixtureId: number
  /** preliminar = XI provisional (T−24h) · confirmado = XI oficial (T−40min). */
  estado: 'preliminar' | 'confirmado'
  versionEfe: string
  creadoEn: string
  /** EfeComparativo si tipo='efe'; TimelineData si tipo='timeline';
   *  EslabonDtpDTO (el eslabón de la cadena) si tipo='dtp'. */
  resultado: EfeComparativo | TimelineData | EslabonDtpDTO
}

// ── TIMELINE (modo futbol-timeline; prompts/TIMELINE_prompt.md) ─────────────

export type TlTipoEvento = 'resultado' | 'derrota' | 'empate' | 'institucional' | 'tecnico' | 'sancion' | 'hito'

export interface TlEquipo {
  nombre: string
  lado: 'izquierda' | 'derecha'
  color: string
  color_secundario: string
  stats: { posicion: number; puntos: number; ultima_victoria: string; otros: string[] }
}

export interface TlEvento {
  /** YYYY-MM-DD, o "~YYYY-MM" si aproximada. */
  fecha: string
  aproximada: boolean
  /** Nombre del equipo, o "ambos" en enfrentamientos directos (centrado). */
  equipo: string
  tipo: TlTipoEvento
  titulo: string
  detalle: string
  jornada: number
  marcador: string
  destacado: boolean
  alerta_relacionada: string
  fuente: string
}

export interface TimelineData {
  titulo: string
  periodo: { desde: string; hasta: string }
  equipos: TlEquipo[]
  eventos: TlEvento[]
  agrupacion: 'mes' | 'trimestre'
  narrativa: string
  datos_faltantes: string[]
  fuentes: string[]
}

// ── parte de Cowork (docs/COWORK.md) ────────────────────────────────────────
// El análisis lo escribe Cowork con la suscripción y lo deposita; el backend
// guarda, calcula lo que es aritmética y lo sirve. Todo lo que aquí es número
// —total, porcentaje, IP, reducción por zona, ramas— viene ya calculado: la
// pantalla no recalcula nada, y Cowork no escribió nada de eso.

export type ZonaF = 'GK' | 'DEF' | 'MID' | 'ATK'
export type RolF = 'TF' | 'TH' | 'ROT' | 'SUP'
/** `duplicado`: la misma persona que otra fila con jugadorId (la hoja la nombra distinto); no pesa en el IP. */
export type EstadoJugadorF = '' | 'disponible' | 'baja' | 'duda' | 'descanso' | 'duplicado'

export interface JugadorParte {
  nombre: string
  posicion?: string
  zona: ZonaF
  rol: RolF
  apps?: string
  /** id del jugador en la plantilla de la base: el once de la ficha casa por id, no por nombre. */
  jugadorId?: number
  /** el otro id de la API para la misma persona (tabla F1, incidencia 381). */
  idsAlternos?: number[]
  estado?: EstadoJugadorF
  motivo?: string
  /** true = entró a la tabla F1 desde `fuera`, para que su baja pese en el IP. */
  soloBaja?: boolean
  /** solo lectura: titular del once oficial sin fila en la tabla (1068, 1400); eco en el POST. */
  delOnceOficial?: boolean
  /** solo lectura: la sumó la app al leer; si vuelve en el POST se descarta y se recalcula (1404). */
  agregadaPorLaApp?: boolean
  /** dónde apareció en la hoja del partido, una vez resuelto el once. */
  hoja?: 'titular' | 'banca' | 'fuera' | 'duplicado'
  /** casó por la inicial de una primera pila que la tabla no escribe («O. Arias» = «Nahuel Arias», 1077). */
  porPilaCompuesta?: string
}

export interface BloqueParte {
  score: number
  max: number
  peso: number
  /** score × peso — lo calcula el backend, no el modelo. */
  ponderado: number
  topePonderado: number
  excluido: boolean
  motivoExclusion?: string
  /** indicadores del bloque sin dato (p. ej. ["B5"]): fuera del denominador, `max` ya descontado */
  sinDato?: string[]
  /** false = nadie puntuó este bloque. Un hueco no es un cero. */
  declarado?: boolean
  /** true = parte anterior al campo: la declaración se infirió del sub-score. */
  declaradoInferido?: boolean
  nota?: string
}

export interface RamaF {
  ip: number
  ipNivel: Semaforo
  reduccion: Record<ZonaF, number>
  reduccionNivel: Record<ZonaF, Semaforo>
  multiplicadorGk: boolean
  zonasCriticas: ZonaF[]
  fuera: { nombre: string; zona: ZonaF; rol: RolF; estado: string; motivo: string; impacto: number }[]
  supuesto: string
  ausenteHipotetico?: string
}

export type Semaforo = 'verde' | 'ambar' | 'rojo'

export interface DisponibilidadParte {
  /** false = bloque F congelado (sin once, o con un once que no casa). */
  resuelto: boolean
  sinTabla?: boolean
  fuente?: string
  capturadoEn?: string
  formacion?: string
  nota?: string
  /** el once recibido no casa con la tabla: se dice en vez de publicar un IP falso. */
  conflicto?: string
  ip?: number
  ipNivel?: Semaforo
  reduccion?: Record<ZonaF, number>
  reduccionNivel?: Record<ZonaF, Semaforo>
  multiplicadorGk?: boolean
  zonasCriticas?: ZonaF[]
  /** incidencia 1323: la GK es la única zona crítica y el arquero disponible ya ataja
   *  (titularidades en la temporada): la F3 no sale por zona; el IP no cambia. */
  gkCubierta?: { arquero: string; titularidades: number; detalle: string }
  fuera?: RamaF['fuera']
  f4?: { rotados: number; nombres: string[]; diagnostico: string }
  jugadores?: JugadorParte[]
  dudas?: string[]
  noReconocidos?: string[]
  casados?: number
  once?: number
  /** solo mientras no hay once: los dos bordes entre los que va a caer el IP. */
  ramas?: { a: RamaF; b: RamaF }
}

export interface EquipoParte {
  nombre: string
  bloques: Record<'A' | 'B' | 'C' | 'D' | 'E', BloqueParte>
  total: number
  /** 27 con bloque C, 23 sin él. */
  maximoAlcanzable: number
  /** null = el parte no trae ni un sub-score. NO es 0%: es que nadie puntuó. */
  porcentaje: number | null
  /** '' cuando no hay bloques declarados: no se clasifica lo que no se evaluó. */
  clasificacion: 'FORMADO' | 'EN_FORMACION' | 'SIN_FORMACION' | ''
  /** true = ni un sub-score declarado; la pantalla no debe pintar un 0%. */
  sinBloques?: boolean
  /** Letras que nadie puntuó: no entran al total ni al máximo (el % es sobre lo declarado, 799). */
  bloquesSinDeclarar?: string[]
  /** Menos de 3 bloques de A-E declarados: sin porcentaje ni clasificación (799). */
  pocosBloques?: boolean
  notaTotales?: string
  /** El DT del bloque A. `meses` null = no se pudo establecer (NUNCA 0, que es «recién
   *  llegado»); `nombre` «sin establecer» es el canónico de DT desconocido. */
  dt: { nombre: string; meses: number | null; desde?: string; origenMeses?: 'declarado' | 'desde' | 'base' | ''; sinAntiguedad?: string }
  perfil: { sistema: string; estilo: string; fortaleza: string; vulnerabilidad: string }
  plantel: JugadorParte[]
  /** Las bajas públicas. Con `zona` y `rol` pesan en el IP aunque no estén en la F1. */
  fuera: { nombre: string; estado: string; motivo: string; zona?: string; rol?: string }[]
  factorX: { nombre: string; contexto: string }[]
  /** D3 del EFE declarado (22/10/2026): con él se calcula COLAPSO-EN-CASCADA. */
  d3?: 'si' | 'parcial' | 'no' | 'sin dato'
  /** Caja de sensibilidad: qué cambiaría si el dato que falta fuera otro. */
  sensibilidad: { supuesto: string; efecto: string }[]
  disponibilidad: DisponibilidadParte
}

export interface AlertaParte {
  /** Las del skill (T.54, R-KT.2…) y las que agrega el backend al leer:
   *  K-EXTREMO, HUECO-DOBLE, ESCALA-LIGAS (ligas distintas: el nivel no compara entre bases), F1-DECISIVO-FUERA, DTP-REHACER y LOCAL-INVERTIDO (la API dio vuelta el fixture después del parte, 1522). */
  codigo: string
  /** `ambos` = toca a los dos equipos (vocabulario del protocolo EFE). */
  equipo: 'a' | 'b' | 'ambos' | 'global'
  /** `dato` = la pone el backend sobre los datos, no el skill. */
  tipo: 'estructural' | 'fecha' | 'dato'
  detalle: string
  /** Solo en ESCALA-LIGAS: la liga doméstica de cada lado. */
  ligas?: Record<'a' | 'b', { id: number; nombre: string | null; pais: string | null; partidos: number } | null> | null
  /** Solo en una alerta calculada cuya regla es posterior al parte (parte.REGLAS_CALCULADAS_DESDE): se muestra, no se cobra. */
  posteriorAlParte?: boolean
  /** Solo en COHERENCIA-*: la puso Jev al depositar y se lee sellada, no se recalcula. */
  origen?: 'jev'
  /** Solo en HERENCIA-DTP de una rama del que persigue (1056): la rama del TDE. */
  rama?: string
  modelo?: string
  evaluadoEn?: string
  jev?: { pregunta: string; valor: unknown; confianza: number } | null
  /** Solo en DTP-REHACER ya jugado el partido: cuándo llegó el once que la
   *  dispara (tardio = después del último rehacer posible · sinRehacer = a
   *  tiempo y nadie rehízo · conocido = ya estaba en el último depósito ·
   *  parteTardio = el parte se depositó por primera vez después del pitazo). */
  /** Solo en EFE-EMPATE-TECNICO: la brecha del EFE y qué la vuelve empate técnico. */
  brecha?: number
  motivos?: string[]
  momento?: 'tardio' | 'sinRehacer' | 'conocido' | 'parteTardio'
  onceFinalEn?: string | null
  /** solo con `momento` por una corrección de formación después del pitazo (1133) */
  formacionCorregidaEn?: string
  /** DTP-REHACER `conocido` con la corrección tardía: los motivos del sistema que llegaron tarde (1350) */
  motivosTardios?: string[]
  ultimoDepositoPrevio?: string
}

/** El guardrail semántico del parte (docs/JEV.md), sellado al depositar.
 *  Sin clave de Jev viaja `simulado: true` y no puede haber hallazgos. */
export interface CoherenciaParte {
  modo: 'off' | 'sombra' | 'alertas'
  evaluadoEn: string
  modelo: string
  /** Host que respondió ('simulado' sin clave). `oficial: false` = pasó por un intermediario no afiliado. */
  via?: string
  oficial?: boolean
  simulado: boolean
  umbral: number
  preguntas: number
  tokensEntrada?: number
  hallazgos: AlertaParte[]
  concuerdan: string[]
  sinConfianza: { pregunta: string; confianza: number; simulado: boolean }[]
  error: string | null
}

export interface DocumentoParte {
  id: string
  titulo: string
  formato: 'md' | 'html' | 'texto'
  cuerpo: string
}

/** Lectura SAD: el juicio que cierra el EFE (no hay forma de calcularlo). */
export interface LecturaSadParte {
  moduloOperativo: string
  unXDos: { texto: string; rangoAmpliado: boolean }
  contextoEmocional: string
  datoEstructural: string
  paradoja: string
  /** La lectura de Cowork del reventón de la burbuja: una línea por equipo. */
  reventon: string
  /** La espina de la burbuja, por equipo: adónde va su K total después de
   *  ESTE partido (positiva = crece o arranca · cero = se reinicia · negativa · neutra). */
  espina?: Partial<Record<'a' | 'b', EspinaLado>>
  /** Solo en el GET: el reventón de cada lado con este partido como próximo,
   *  familia total, calculado al leer (docs/REVENTON.md). */
  reventonCalculado?: Record<'a' | 'b', ReventonLadoDTO> | null
  /** Solo en el GET: el intervalo de goles de cada lado y el marcador acotado (REVENTON §17). */
  golesAcotados?: GolesAcotadosDTO | null
}

export interface ReventonLadoDTO {
  actual: FamiliaBurbujaDTO['actual']
  riesgo: RiesgoReventonDTO | null
  rival: FamiliaBurbujaDTO['rival']
  /** La alerta de extremo de la familia total: si está activa, el parte trae
   *  además la alerta K-EXTREMO y Cowork no puede saltársela. */
  extremo: ExtremoBurbujaDTO | null
  /** La K de la condición en que juega hoy (local para a, visita para b): la
   *  que lee una espina con `guia: condicion`. */
  condicion?: {
    familia: 'local' | 'visita'
    actual: FamiliaBurbujaDTO['actual']
    riesgo: RiesgoReventonDTO | null
    rival: FamiliaBurbujaDTO['rival']
    extremo: ExtremoBurbujaDTO | null
    espinaTarjeta?: EspinaTarjetaDTO | null
    sinTarjeta?: string | null
  }
  espinaTarjeta?: EspinaTarjetaDTO | null
  /** Por qué no hay tarjeta (866). */
  sinTarjeta?: string | null
  estabilidad: EstabilidadEquipoDTO['grado']
  partidos: number
  aviso: string
  error?: string
  /** Las otras burbujas contadas para la narrativa del parte (REVENTON §15-15.1). */
  otrasFamilias?: OtrasFamiliasDTO
}

/** El TDE de UN equipo. `ie`/`ise` son el NÚMERO; `ieNivel`/`iseNivel` la ETIQUETA
 *  que pone el skill (el backend no inventa umbrales para una escala que vive en otro
 *  lado). '' = píntalo en neutro. Un número en el nivel lo rechaza el backend. */
export interface RamaReasignacion {
  /** el valor que tomaría SOB1 en esa rama */
  sob1: 0 | 0.5 | 1 | null
  /** TDE v0.1.22: el seguro de atrás cuando se juega esta rama (no se hereda el del arranque) */
  sob2?: 0 | 0.5 | 1
  sob3?: 0 | 0.5 | 1
  /** CALCULADO: el ISE de la rama, (SOB1+SOB2+SOB3)/3×10 */
  iseRama?: number
  iseRamaHeredados?: string[]
  tipologia: string
  nota: string
  /** la ventana de 15' de esta rama, si cambia (minutos de reloj) */
  ventana?: string
  /** TDE v0.1.24 (65): cómo termina el régimen del que persigue (siRecibePrimero, siLeEmpatan, siIguala) */
  desenlace?: DesenlaceTde
  /** el hecho que sostiene «rescata» con ISE de rama ≥ 7 */
  porqueDesenlace?: string
  /** CALCULADO: la lectura por defecto del ISE de rama (≥ 7 → se_rompe) */
  desenlaceDefecto?: 'se_rompe' | 'abierto'
  /** TDE-D63: la pieza del seguro, sus amarillas y su relevo de `bancoProbable` (o «sin relevo de rol»). */
  relevoPieza?: { pieza: string; amarillas: number | null; relevo: string }[]
}

/** TDE-D32: la caja de sensibilidad del IE, CALCULADA por el backend con la misma fórmula. */
export interface CajaTde {
  min: number | null
  max: number | null
  bandaMin?: string
  bandaMax?: string
  cruzaBanda: boolean | null
  indicadores: string[]
  valores: number[]
  cuentas: number
  nota: string
}

export type DesenlaceTde = 'se_rompe' | 'rescata' | 'abierto'

/** TDE v0.1.24 (65): el desenlace leído contra el evento que cerró el tramo. */
export interface DesenlaceTramo {
  declarado: DesenlaceTde | null
  defecto: 'se_rompe' | 'abierto' | null
  lectura: DesenlaceTde
  deDefecto: boolean
  observado: 'se_rompe' | 'rescata' | 'sin_mas_goles' | null
  cumplido: boolean | null
  iseRama: number | null
  porque: string
  /** Parte anterior a la lectura por defecto (v0.1.24, 26/10/2026) sin desenlace declarado: no se cobra. */
  noEvaluable?: string
}

export interface BloqueTde {
  ie?: number | null
  ieNivel?: Semaforo | ''
  ise?: number | null
  iseNivel?: Semaforo | ''
  equipo?: 'a' | 'b' | ''
  tipologia?: string
  ventana?: string
  disciplina43?: boolean
  /** La prosa del bloque (863: antes se perdía callada). */
  notas?: string
  /** Indicadores excluidos por falta de dato, con su motivo (928). */
  sinDato?: Record<string, string>
  /** Disciplina 45: el régimen en configuración dual (967). */
  regimen?: string | { inicio?: number; duracion?: number; nota?: string }
  /** `falsador` por vía (TDE-PLA-A-falsador-por-via); sin él, TDE-VIA-SIN-FALSADOR en el recibo. */
  vias?: { nombre: string; indice: number; ventana: string; detalle: string; falsador?: string }[]
  falsador?: string
  /** Disciplina 44 como campo: qué le pasa a las vías de este equipo si marca
   *  primero y si recibe primero. Obligatoria en PRE. */
  reasignacion?: {
    siMarcaPrimero?: RamaReasignacion
    siRecibePrimero?: RamaReasignacion
    /** TDE v0.1.21 (44a): si al que marcó primero le empatan. */
    siLeEmpatan?: RamaReasignacion
    /** TDE v0.1.21 (44d): la línea de la expulsión. */
    siExpulsion?: RamaReasignacion
    /** TDE v0.1.23: el que iba abajo empata (por defecto sigue empujando). */
    siIguala?: RamaReasignacion
    /** TDE v0.1.23: la roja del RIVAL con su línea (se deposita como siExpulsion.rival). */
    siExpulsionRival?: RamaReasignacion
  }
  /** Los 0/0.5/1 que mandó quien analiza. Si llegan, el índice lo calcula el backend. */
  indicadores?: Record<string, number>
  /** El índice CALCULADO, con sus compuertas declaradas. Ver backend/analisis/tde.py. */
  calculado?: IndiceTde
  /** Lo que llegó escrito, para poder contrastarlo con la cuenta. */
  declarado?: { ie?: number | null; ise?: number | null }
  /** Diferencias entre lo declarado y lo calculado. Vacío es lo normal. */
  discrepancia?: string[]
  /** C1 y SOB2 heredados del DTP (el skill prohíbe re-estimarlos): valor que
   *  manda, lo que Cowork había declarado y de dónde sale. */
  /** `noHeredado`: el DTP no da valor (bloque ambiguo) y queda lo declarado. */
  heredadoDtp?: { indicador: string; valor: number | null; declarado: number | null; de: string; discrepa: boolean; noHeredado?: boolean; rama?: string }[]  // rama: SOB2 de una rama del que persigue (1056)
}

/** El TDE del PARTIDO: hasta un bloque por equipo. El índice es por equipo, y
 *  guardar uno solo mandaba el del otro a `notas`, que no se puede medir. */
export interface TdeParte {
  bloques?: BloqueTde[]
}

export interface IndiceTde {
  sinDato?: boolean
  porque?: string
  ie?: number | null
  ise?: number | null
  /** Promedio de cada bloque DESPUÉS de compuertas y reglas de piso (S null con `sinS`). */
  bloques?: Record<string, number | null>
  /** Sin ningún indicador S: IE parcial sobre F, C y P (divisor 7.0). */
  sinS?: boolean
  notaSinS?: string
  /** El mismo promedio ANTES: con los dos se ve qué hizo cada compuerta. */
  bloquesCrudos?: Record<string, number | null>
  /** Con indicadores sin dato: el mínimo y el máximo del IE (TDE-D32). */
  caja?: CajaTde
  /** Tramo ordinal. NO es probabilidad: esa tabla está suspendida. */
  bandaOrdinal?: { tramo: string; nota: string }
  bandaOrdinalIse?: { tramo: string; nota: string }
  compuertasOperadas?: string[]
  /** Con cuántos indicadores se calculó. Pocos no es más riesgo: es menos dato. */
  cobertura?: {
    usados: number
    nominales: number
    porBloque: Record<string, string>
    nota: string
  }
  /** Lo que el registro observó de verdad, para que nadie lea el índice como frecuencia. */
  calibracion?: {
    filtro: string
    casosComputables: number
    seEcharon: number
    tasaObservada: number
    pMediaDeclarada?: number
    nota: string
  }
  tablasSuspendidas?: { que: string; porque: string; seReactivanCon: string }
  riesgo?: { via?: string; maximo?: number; regla: string; dual?: string; dosVentanas?: string }
  iseNota?: string
  notaNivel?: string
  formula?: string
  esquemaP?: string
}

/** Las siete clases de lección del skill veredicto-sad (VER-clase). */
export type ClaseLeccion = 'regla_sostuvo' | 'mal_aplicada' | 'regla_fallo' | 'insumo' | 'imprevisto' | 'otro_skill' | 'no_dice'

/** Las lecciones juntas por la ficha que citan (DEUDA 51, `backend/analisis/leccion_id.py`). */
export interface GrupoReglaId {
  reglaId: string
  skill: string
  titulo: string
  lecciones: number
  porClase: Partial<Record<ClaseLeccion, number>>
  sinClase: number
  claves: string[]
  propuestas?: { clave: string; texto: string }[]
  /** VER-abre-revision: partes cerrados ciegos PRE donde disparó; null = sin `fichasDisparadas` guardadas. */
  disparo: { denominador: number | null; cerradosDondeDisparo: number | null; poblacion: string; porque: string | null }
  reglaFallo: { lecciones: number; medibles: number | null; sobre: number | null; abreRevision: 'medible' | 'no'; nota: string }
  /** Una mal aplicada nunca propone otro texto: pide un campo, un dato o un chequeo del recibo. */
  malAplicada: { lecciones: number; accion: 'campo|dato|recibo'; cambiaTexto: false; nota: string }
}

export interface PorReglaId {
  grupos: GrupoReglaId[]
  sinReglaId: number
  casos: number
  casosConDisparo: number
  clases: ClaseLeccion[]
  nota: string
}

/** El cierre del caso 12 h después (fase B de docs/APRENDIZAJE.md). */
export interface LadoVeredicto {
  veredicto: 'acierto' | 'parcial' | 'fallo'
  queP: string
  leccion: string
  skill: string
  /** Texto viejo, aceptado; la regla se cita en `reglaId`. */
  reglaTocada: string
  /** DEUDA 51: id de una ficha del skill de la lección, o «nueva» con `reglaPropuesta`. */
  reglaId?: string
  clase?: ClaseLeccion
  reglaPropuesta?: string
  /** Las lecciones después de la primera: cada una es un item del inventario
   *  (clave `fixture:lado:2`, `:3`…) y hereda el veredicto del lado. */
  otrasLecciones?: { skill: string; reglaTocada: string; reglaId?: string; clase?: ClaseLeccion; reglaPropuesta?: string; leccion: string; queP: string }[]
  /** ¿Apareció lo que la matriz escribió para el escenario jugado? Observación, sin tasa. */
  escenario?: { aparecio: 'si' | 'parcial' | 'no' | ''; que: string }
  /** por qué se cortó cada burbuja de `objetivo.otrasFamilias` marcada porExplicar */
  cortes?: CorteFamilia[]
}

/** Matriz de Escenarios v2.0: cómo puede darse el partido por equipo, con la
 *  probabilidad estimada de cada escenario (analítica del skill; el 1X2
 *  oficial es `pronostico.probabilidades` y el recibo avisa si no cuadran). */
export type EscenarioMatriz = 'ganar' | 'empatar' | 'perder'
export interface MatrizLado {
  ganar?: { tactica?: string; pelotaParada?: string; reloj?: string; base?: string; probabilidad?: number }
  empatar?: { tactica?: string; campo?: string; dato?: string; probabilidad?: number }
  perder?: { gatillo?: string; errorSistemico?: string; psicologico?: string; goleada?: string; probabilidad?: number }
}
export interface MatrizParte {
  a?: MatrizLado
  b?: MatrizLado
  /** un caso real que confirma la lectura y uno que la contradice */
  confirma?: string
  contradice?: string
}

/** Lo que la base responde sola. Se recalcula al leer: no se sella. */
export interface VeredictoObjetivo {
  jugado: boolean
  motivo?: string
  marcador?: { local: number; visitante: number; texto: string; ganador: 'a' | 'b' | 'empate'; terminado: boolean }
  unXDos?: {
    declarado: string
    real: 'local' | 'empate' | 'visita'
    acerto: boolean
    probabilidadDeclarada: number
    reparto: Record<string, number>
    nota: string
  }
  marcadorExacto?: { declarado: string; real: string; acerto: boolean }
  /** ¿Los goles reales cayeron en lo acotado? (REVENTON §17) */
  golesAcotados?: { intervaloLocal: boolean; intervaloVisita: boolean; marcadorAcotado: boolean; probPrometida: number; real: string }
  /** Solo en eliminación directa: quién pasó (`avanzaLado` a | b). */
  eliminatoria?: EliminatoriaDTO
  /** Brier de TRES resultados (0 perfecto, 2 máximo). No es el binario del TDE. */
  brier?: { valor: number | null; escala: string }
  /** Una comprobación POR BLOQUE: la echada de cada equipo se ve en los goles
   *  que RECIBE, así que con dos bloques hay dos ventanas y dos veredictos. */
  tde?: {
    bloques: {
      ventana: string
      desde?: number
      hasta?: number
      equipo?: string
      comprobable: boolean
      /** null = no se pudo comprobar (sin ficha de eventos o sin ventana legible). */
      golEnVentana: boolean | null
      goles?: { minuto: number; lado: 'a' | 'b'; jugador: string }[]
      /** false = una roja antes, o el partido roto/resuelto antes de la ventana: no se cobra. */
      cobrable?: boolean | null
      /** roto (recibió 3 antes, disciplina 3) · rama_abandonada (3 arriba antes, 24) */
      clase?: 'roto' | 'rama_abandonada' | null
      /** se midió la ventana de la rama que jugó el partido */
      ventanaDeRama?: boolean
      /** la ventana sin rama; `ventana` es la que se cobra */
      ventanaBase?: string
      /** con la ventana de la rama cobrada, la base del reloj medida aparte (sesgo tardío, 44c/45) */
      reloj?: { ventana: string; desde: number; hasta: number; golEnVentana: boolean | null;
                goles: { minuto: number; lado: 'a' | 'b' }[]; cobrable: boolean | null; clase: string | null } | null
      /** TDE v0.1.23: el añadido como casilla del cierre (no es ventana). */
      anadido?: { concedidos: number[]; marcados: number[]; rojas: { minuto: number; propia: boolean }[]; cambioElTramo: boolean } | null
      /** TDE v0.1.22 (64): tramos entre goles con la rama del marcador de cada uno. Observación. */
      tramos?: {
        desde: number; hasta: number; marcador: string
        estado: 'inicio' | 'ganando' | 'perdiendo' | 'empatado'
        rama: 'base' | 'siMarcaPrimero' | 'siRecibePrimero' | 'siLeEmpatan' | 'siIguala' | 'siExpulsion' | 'siExpulsionRival'
        declarada: boolean; ventana: string; rango: number[] | null
        concedio: number[]; golEnVentana: boolean | null
        /** TDE v0.1.24 (65): solo en los tramos del que persigue con desenlace o ISE de rama. */
        desenlace?: DesenlaceTramo
        /** Solo tras la roja propia (44d): su minuto y la rama que daba el marcador. */
        rojaPropia?: number; ramaMarcador?: string
        /** Con alguna roja: la del rival y el balance de jugadores del foco (siExpulsion solo en inferioridad). */
        rojaRival?: number; numerico?: 'inferioridad' | 'superioridad' | 'paridad'
        /** Con alguna roja: jugadores en cancha de cada lado (1078: la segunda roja deja 9). */
        enCancha?: { foco: number; rival: number }
        /** El minuto real que abre y cierra el tramo («90+5», «final»); desde/hasta son el reloj (1078). */
        desdeTexto?: string; hastaTexto?: string
        /** Roto o con 3 de diferencia al abrir el tramo: no se cobra (disciplinas 3 y 24, 1079). */
        clase?: 'roto' | 'rama_abandonada'; cobrable?: false
      }[]
      /** Qué rama de la reasignación jugó el partido (quién marcó primero) y si
       *  estaba declarada. Observación, no acierto. */
      reasignacion?: {
        rama: 'siMarcaPrimero' | 'siRecibePrimero' | 'sinGoles' | null
        minuto?: number | null
        declarada: boolean
        loDeclarado?: RamaReasignacion | null
        nota: string
        /** TDE v0.1.21 (44a): le empataron al que marcó primero. */
        segundoGiro?: { rama: 'siLeEmpatan'; minuto: number; declarada: boolean | null; loDeclarado?: RamaReasignacion | null; nota: string; noEvaluable?: string }
        /** TDE v0.1.21 (disciplina 61): cómo terminó la rama del que persigue. */
        salida?: 'concedio' | 'marco' | 'sinMasGoles' | 'otra_via' | 'otro_regimen'
        notaSalida?: string
        /** Minuto de la roja propia previa al gol concedido: no cuenta como concesión persiguiendo. */
        rojaPrevia?: number
        /** Minuto de la roja del rival previa al gol, con siExpulsionRival escrita (1140). */
        rojaRivalPrevia?: number
      }
      nota: string
    }[]
  }
  evidencia?: {
    goles: { minuto: number; lado: 'a' | 'b'; jugador: string; autogol: boolean; penal?: boolean
             /** Gol en el minuto del penal errado del mismo equipo: la vía del penal (1136). */
             rebotePenal?: boolean; enAnadido?: boolean; baseAnadido?: number | null }[]
    primerGol: { minuto: number; lado: 'a' | 'b'; jugador: string } | null
    conFicha: boolean
    /** los goles de la ficha dan el marcador de los 90 (1382) */
    golesCuadran?: boolean
    nota: string
  }
  /** El reventón de la burbuja, comprobado por lado (docs/REVENTON.md §11):
   *  lo declarado antes del partido y si ese partido la reventó. Observación,
   *  no veredicto: la tasa se compara con la del backtest en las lecciones. */
  reventon?: { nota: string } & Partial<Record<'a' | 'b', ReventonObservado>>
  /** La espina declarada contra lo que hizo la K total del equipo. */
  espina?: { nota: string } & Partial<Record<'a' | 'b', EspinaObservada>>
  /** Las dos tarjetas del partido como un 1X2: si concuerdan y si acertaron (Monza 4-0 Cagliari). */
  tarjetas?: {
    estado: 'concuerdan' | 'discrepan' | 'una sola' | 'sin tarjetas'
    a: 'local' | 'empate' | 'visita' | null
    b: 'local' | 'empate' | 'visita' | null
    dicen?: 'local' | 'empate' | 'visita' | null
    real: string
    ambasDebiles?: boolean
    cumplida?: boolean | null
    aciertaA?: boolean | null
    aciertaB?: boolean | null
  }
  /** DTP v1.6: la rama en que jugó cada foco y el veredicto del M2 de esa rama. */
  dtp?: { nota: string; porBloque: { equipo: 'a' | 'b'; ramaJugada: 'igualadoOArriba' | 'persiguiendo' | null
    minutos: Record<string, number> | null; veredictoDeLaRama: string; razonDeLaRama: string; veredictoUnico: string
    sinRamas?: string; sinEventos?: string
    /** solo en la vuelta de una llave: la rama con el marcador de hoy (`ramaJugada` es la del global, 1247) */
    ramaDelPartido?: 'igualadoOArriba' | 'persiguiendo'; llave?: string
    /** decisión 17: con `veredictoRamas.arriba` escrito, la sub-rama de más minutos (la que se juzga). */
    subRama?: 'igualado' | 'arriba' | 'persiguiendo'; minutosFinos?: Record<string, number> }[] } | null
  /** El escenario que dio el marcador para cada lado y lo que la matriz había escrito para él. */
  matriz?: { nota: string } & Partial<Record<'a' | 'b', { escenario: EscenarioMatriz; escrito: Record<string, string>; declarado: boolean }>>
  /** Las otras burbujas (DC, márgenes, goles) destacadas antes del partido que
   *  este marcador cortó; `porExplicar` (grande o en su récord, y rara para su
   *  frecuencia) pide la causa en
   *  `porLado.*.cortes`. Observación, sin tasa. */
  otrasFamilias?: { nota: string } & Partial<Record<'a' | 'b', FamiliasCortadas>>
}

export interface FamiliaCortada {
  familia: string
  ambito: 'local' | 'visita' | 'total'
  partidos: number
  record: 'supera' | 'iguala' | 'no' | null
  cuidado: boolean
  /** la racha era rara para la frecuencia propia del equipo (probRacha < 5 %) */
  improbable?: boolean
  /** la línea de la narrativa tal como se leía antes del partido */
  antes: string
  porExplicar: boolean
}

export interface FamiliasCortadas {
  cortadas: FamiliaCortada[]
  siguieron: number
  porExplicar?: number
  nota?: string
}

/** Por qué se cortó una burbuja de otra familia (juicio del veredicto). */
export interface CorteFamilia {
  familia: string
  ambito: 'local' | 'visita' | 'total'
  /** de la lista cerrada del estudio de reventones (`reventones.MECANISMOS`) */
  mecanismo: string
  porque: string
}

export type LecturaEspina = 'positiva' | 'cero' | 'negativa' | 'neutra'

/** Qué K guió la espina: la total, la de la condición en que juega hoy
 *  (la local si es local, la de visita si es visitante) o, sin lectura propia,
 *  el 1X2 declarado (`pronostico`, sad-analysis v4.4). */
export type GuiaEspina = 'total' | 'condicion' | 'pronostico'

export interface EspinaLado {
  lectura: LecturaEspina
  guia?: GuiaEspina
  porque: string
}

export interface EspinaObservada {
  lectura: LecturaEspina | null
  guia?: GuiaEspina
  porque?: string
  resultado: 'gana' | 'empata' | 'pierde' | null
  /** adónde fue la K total: positiva (ganó) · cero (empató) · negativa (perdió) */
  movimiento: 'positiva' | 'cero' | 'negativa' | null
  cumplida: boolean | null
  /** La espina de la tarjeta de ese lado y si se cumplió. */
  tarjeta?: (EspinaTarjetaDTO & { nivel: string | null; signo: string | null; cumplida: boolean | null; guia?: 'condicion' }) | null
  /** si el analista siguió a la tarjeta o fue contra ella */
  vsTarjeta?: 'sigue' | 'contra' | null
}

/** La espina que da la TARJETA (19/10/2026): el movimiento más probable de
 *  `riesgo.movimiento` como lectura. Fuerte con prob ≥ 0.50. Es el punto de
 *  partida del parte; ir contra ella se dice en `porque`. */
export interface EspinaTarjetaDTO {
  lectura: 'positiva' | 'cero' | 'negativa'
  movimiento: 'sigue' | 'cero' | 'cambio'
  prob: number
  fuerza: 'fuerte' | 'debil'
  /** Solo con escala distinta (22/10/2026): la tarjeta no cambia, se marca. */
  escala?: string
  notaEscala?: string
}

export interface EspinaCelda {
  lados: number
  aciertos: number
  tasa: number | null
  intervalo: number[] | null
  frecuenciaDelMovimiento: number | null
  sobreLaFrecuencia: boolean | null
}

export interface EspinaMetricas {
  positiva: EspinaCelda
  cero: EspinaCelda
  negativa: EspinaCelda
  neutra: EspinaCelda
  lados: number
  lectura: 'acierta más que la frecuencia' | 'no supera la frecuencia todavía' | 'sin n'
  nMinimo: number
  nota: string
  /** la misma cuenta por guía, cada una contra la frecuencia de SUS lados */
  porGuia?: Partial<Record<GuiaEspina, Omit<EspinaMetricas, 'porGuia'>>>
}

export interface ReventonObservado {
  comprobable: boolean
  sinBurbuja: boolean
  declarado: {
    signo: '+' | '-'
    k: number
    partidos: number
    riesgo: { nivel: 'bajo' | 'medio' | 'alto' | 'muy alto' | 'sin base'; puntos: number }
    rivalTramo: string | null
    extremo: boolean
  } | null
  observado: { revento: boolean; kDespues: number; signoDespues: '+' | '-' | '0'; kPico: number | null; partidos: number | null } | null
  /** Si el 1X2 declarado apostó a que la racha SIGUE (aFavor), se corta (enContra) o al empate (neutro); null sin burbuja o sin 1X2. */
  pronosticoVsRacha?: 'aFavor' | 'enContra' | 'neutro' | null
  /** Solo con riesgo alto/muy alto: true si el 1X2 no siguió la racha. null = no aplica, no es un fallo. */
  respetoRiesgo?: boolean | null
  nota: string
}

export interface ReventonMetricas {
  observadas: number
  reventadas: number
  tasa: number | null
  tasaBaseBacktest: number
  porNivel: Record<string, {
    observadas: number
    reventadas: number
    tasa: number | null
    /** Intervalo de Wilson al 95 % de la tasa observada; null sin observaciones. */
    intervalo?: [number, number] | null
    /** [mín, máx] de la tasa del backtest para ese nivel; null sin base. */
    esperadoBacktest: [number, number] | null
    /** null = n < nMinimo: no se compara. true = el rango del backtest toca el intervalo. */
    dentroDelBacktest: boolean | null
    /** 'compatible' | 'fuera' | 'sin n' | 'sin base en el backtest' */
    lectura?: string
    nMinimo: number
  }>
  extremo: { observadas: number; reventadas: number; nota: string }
  /** Solo lados con riesgo alto/muy alto: cómo le fue al 1X2 según siguió la racha o no. */
  respetoRiesgo?: Record<'aFavor' | 'enContra' | 'neutro', {
    lados: number; reventadas: number; tasaReventon: number | null
    aciertos1x2: number; tasa1x2: number | null; brierMedio: number | null
  }> & { nota: string }
  sinBurbuja: number
  noComprobables: number
  fueraDelBacktest: string[]
  /** Un nivel fuera del rango con n suficiente ABRE la revisión de los puntos; no los mueve. */
  revisionAbierta: boolean
  nota: string
}

export interface VeredictoParte {
  fixtureId: number
  /** La población del caso: solo `ciega` calcula métricas. */
  seleccion: 'ciega' | 'por_resultado' | 'post_resultado'
  modoEvaluacion: 'PRE' | 'COND'
  /** ciega + PRE, y solo eso. */
  acredita: boolean
  /**
   * Salvedad declarada sobre un caso que SÍ acredita: algo que contar aunque
   * no cambie la población. Vacía en la inmensa mayoría; cuando trae texto, el
   * caso se puede auditar sin leer la prosa de `notas`.
   */
  mancha: string
  falsador: { texto: string; cumplido: boolean | null }
  porLado: Partial<Record<'a' | 'b', LadoVeredicto>>
  /** null = el parte no declaró razón, o no se juzgó */
  razon?: RazonVeredicto | null
  notas: string
  /** Cuándo se cerró el caso POR PRIMERA VEZ. No se re-sella: es evidencia. */
  cerradoEn: string
  /** '' si solo se cerró una vez; con fecha si el juicio se corrigió después. */
  actualizadoEn?: string
  objetivo: VeredictoObjetivo
  sinPronosticoPrevio?: string[]
  /** Avisos que no rechazan (tipo dato): un `reglaId` que no disparó en el parte. */
  avisos?: Record<string, unknown>[]
  /** Las fichas que dispararon al cerrar (sellado); null = el parte no traía la lista. */
  fichasDisparadas?: string[] | null
}

/**
 * El sobre de `/veredictos/pendientes`. No es una lista pelada a propósito: un
 * array vacío no distingue «no hay nada que cerrar» de «los partidos siguen
 * jugándose», y quien corre la validación se queda sin saber si esperar.
 */
export interface SobrePendientesDTO {
  ventanaHoras: number
  ahora: string
  /** El filtro en castellano, incluido el sentido de `horas` (se cuenta desde el saque). */
  criterio: string
  /** Partes sin veredicto en total, entren o no a la lista. */
  sinCerrar: number
  /** Solo cuando `pendientes` viene vacío: por qué. */
  nota?: string
  pendientes: VeredictoPendienteDTO[]
  noListados: PendienteNoListadoDTO[]
}

export interface PendienteNoListadoDTO {
  fixtureId: number
  partido: string
  fecha: string
  /** «2do tiempo, minuto 67, 1-0», «PST», … */
  estado: string
  porque: string
}

/** El reporte del día del revisor de coherencia (Jev): qué encontró, qué hizo
 *  Cowork con eso y cuánto costó. */
export interface RevisorDiarioDTO {
  modo: 'off' | 'sombra' | 'alertas'
  /** Host al que salen las preguntas hoy; `oficial: false` = intermediario no afiliado. */
  via?: string
  oficial?: boolean
  ventana: { dia: string | null; horas: number | null }
  totales: {
    partesEvaluados: number; conHallazgos: number; limpios: number
    corrigio: number; corrigioParte: number; sostuvo: number; sinReaccion: number; noEvaluados: number
    evaluaciones: number; hallazgosPorCodigo: Record<string, number>
    sinConfianza: number; tokensEntrada: number; costoUsd: number; errores: number
    /** Evaluaciones reales por host: separa las del oficial de las de un intermediario. */
    porVia?: Record<string, number>
  }
  partes: {
    fixtureId: number; partido: string; fecha: string
    reaccion: 'limpio' | 'corrigio' | 'corrigioParte' | 'sostuvo' | 'sinReaccion' | 'noEvaluado'
    hallazgosEncontrados: string[]; hallazgosAhora: string[]
    evaluaciones: { evaluadoEn: string; modo: string; preguntas: number; hallazgos: string[]; sinConfianza: number; simulado: boolean; error: string | null; redeposito: boolean; via?: string | null }[]
  }[]
  paraMirar: number[]
  nota: string
}

/** El latido del pipeline: ¿corrió, o lleva días muerto en silencio? */
export interface LatidoCoworkDTO {
  estado: 'verde' | 'ambar' | 'rojo'
  /** Los motivos, en castellano. Con todo al día trae una sola línea. */
  porque: string[]
  ahora: string
  ventanaHoras: number
  depositadosEnLaVentana: number
  horasDesdeElUltimo: number | null
  ultimoParte: { fixtureId: number; partido: string; cuando: string } | null
  /** La señal que delata que el batch no corrió: lo que TOCABA contra lo que hay. */
  coberturaDeAyer: {
    /** TODOS los candidatos del padrón de ayer, no solo el cupo de una corrida */
    tocaban: number
    conParte: number
    /** conParte / tocaban; por debajo de `meta` (0.80) el latido va en ámbar */
    porcentaje?: number | null
    meta?: number
    faltaron: { fixtureId: number; partido: string; porque: string }[]
    faltaronTotal?: number
  }
  sinCerrar: number
  veredictosVencidos: { fixtureId: number; partido: string; marcador: string }[]
  sinOnceCerrado: { fixtureId: number; fecha: string; equipo_a: string; equipo_b: string }[]
  /** ¿Entran las cuotas prepartido? Con ≥ 10 NS próximos y ninguno con cuota, `alarma`. */
  cuotasPrepartido?: { ventanaHoras: number; proximos: number; conCuota: number; ultimaCaptura: string | null; alarma: string }
  /** El plan diario de API-Football: lo usado, en qué, por hora y cuándo se agotó (hoy y ayer). */
  presupuestoApi?: { hoy: PresupuestoDiaDTO | null; ayer: PresupuestoDiaDTO | null; alarma: string }
  /** ¿Corre el pipeline de derivadas? Con más de `maxHoras` sin correr y partidos sin pasar, `alarma` y ROJO (1430). */
  derivadas?: {
    ultimaCorrida: string | null; horasDesde: number | null; maxHoras: number
    /** terminados en sad.db después de la última corrida: el motor todavía no los ve */
    terminadosSinPasar: number | null; alarma: string
  }
  /** lo que las corridas vieron roto y sigue sin resolver (incidencias) */
  incidencias?: {
    abiertas: number; bloquean: number; masVieja: string | null; esperanAlUsuario: number
    /** Decididas por el usuario, esperando al mantenimiento. */
    aprobadas?: number
    /** Con PR mergeado que producción todavía no corre. */
    porDesplegar?: number
  } | null
  nota: string
}

export interface PresupuestoDiaDTO {
  dia: string | null
  usadas: number
  limite: number | null
  /** requests por endpoint, de mayor a menor */
  porEndpoint: Record<string, number>
  /** requests por hora UTC ("HH") */
  porHora: Record<string, number>
  agotadoEn: string | null
  agotadoEnLima: string | null
}

export interface VeredictoPendienteDTO {
  fixtureId: number
  fecha: string
  partido: string
  marcador: string
  jugadoEn: string
  ligaId?: number | null
  /** La ronda de la API («Regular Season - 19», «Round of 16», …). */
  ronda?: string
  /** El 1X2 declarado contra el marcador; `acerto` null sin 1X2 declarado. */
  unXDos?: { declarado: 'local' | 'empate' | 'visita' | null; acerto: boolean | null; probabilidad: number }
  /** Por qué el partido es importante; '' si no lo es. */
  importante?: string
  /** Si el veredicto lleva la crónica de prensa (backend/analisis/prensa.py). */
  prensa?: boolean
  prensaMotivo?: string
}

/** La marca al costado de cada partido: ¿ya pasó el análisis de Cowork?
 *  Solo vienen los fixtures que tienen parte (GET /analisis/cowork/marcas). */
export type TramoConfianza = '<40' | '40-49' | '50-59' | '60+'
export interface MarcaCoworkDTO {
  estado: 'pendiente_xi' | 'confirmado'
  onceCerrado: boolean
  conVeredicto: boolean
  actualizadoEn: string
  /** el 1X2 declarado del parte y su probabilidad; `acerto` null hasta que termina */
  confianza?: { declarado: 'local' | 'empate' | 'visita'; probabilidad: number; tramo: TramoConfianza; acerto: boolean | null } | null
}

/** Calibración del 1X2 por tramo de confianza (Aprendizaje, 25/10/2026). */
export interface TramoConfianzaDTO {
  tramo: TramoConfianza
  n: number
  aciertos: number
  tasa: number | null
  intervalo: [number, number] | null
  /** probabilidad media que el parte le dio al elegido */
  dijimos: number | null
  /** la que le daba el mercado al mismo elegido (sin margen) */
  mercado: number | null
  nMercado: number
}
export interface TablaConfianzaDTO {
  porVersion: { version: string; desde: string; hasta: string; n: number; aciertos: number; tramos: TramoConfianzaDTO[] }[]
  todas: TramoConfianzaDTO[]
  nota: string
}
export interface MarcasCoworkDTO {
  total: number
  /** fixtureId (como texto) → marca. */
  partes: Record<string, MarcaCoworkDTO>
}

export interface ParteCoworkDTO {
  fixtureId: number
  /** la conclusión reconstruida a ciegas (20/12/2026), aparte de la del analista; null si no hay */
  conclusionReconstruida?: ConclusionReconstruida | null
  estado: 'pendiente_xi' | 'confirmado'
  version: string
  partido: { equipoA: string; equipoB: string; fecha: string; equipoAId: number; equipoBId: number }
  equipos: { a: EquipoParte; b: EquipoParte }
  alertas: AlertaParte[]
  matchup: {
    diagnostico: 'FAVORABLE' | 'NEUTRO' | 'DESFAVORABLE'
    favorece: 'a' | 'b' | ''
    razon: string
    /** Los tres indicadores que sostienen el diagnóstico ('na' = no aplica). */
    h2a: Semaforo | 'na'
    h2b: Semaforo | 'na'
    h2c: Semaforo | 'na'
  }
  lecturaSad: LecturaSadParte
  tde: TdeParte
  /** DTP estructurado, un bloque por equipo foco; la clase del bloque rival
   *  viene CALCULADA al leer (`calculado.bloqueRival`). */
  dtp: DtpParte
  /** Institucional de Cowork + partidos calculados por el backend; null si no
   *  hay ni lo uno ni lo otro. Se pinta con el TimelineComparativo de siempre. */
  timeline: TimelineData | null
  pronostico: {
    motor: string
    matriz: string
    mercado: string
    probabilidades: { local: number; empate: number; visita: number }
    /** las dos lecturas (24/11/2026): el 1X2 de arriba lo calcula el backend; null con el 1X2 de antes */
    lecturas?: { ganaLocal: number; ganaVisita: number; cruzadas: boolean; empateMotor: number | null } | null
    marcador: string
    falsador: string
    /** la frase que sostiene el descarte (sad-analysis v4.6); el resultado lo calcula la app */
    descarte?: string
    /** ¿entraría? el juicio propio del analista (21/11/2026, sad-analysis v4.8); null si no lo dijo */
    entrar?: EntrarAnalista | null
    /** la conclusión del parte (20/12/2026, sad-analysis v5.1): a dónde ir, sin porcentaje; null si no la dijo */
    conclusion?: ConclusionParte | null
    /** en qué regla se apoya la conclusión y cómo se vería cumplida (02/01/2027); null si no vino */
    razon?: RazonParte | null
  }
  /** La matriz de escenarios por equipo (vacía en partes anteriores al 15/10/2026). */
  matriz?: MatrizParte
  documentos: DocumentoParte[]
  pendientes: string[]
  /** Evaluación de coherencia (Jev) sellada al depositar; null en partes anteriores. */
  coherencia?: CoherenciaParte | null
  /** La ventaja del 1X2 sobre el mercado, calculada al leer (26/10/2026). */
  vsMercado?: VentajaMercado | null
  /** En quién desconfiar, calculado al leer (10/11/2026): no mueve el 1X2. */
  desconfianza?: DesconfianzaParte | null
  /** el 1X2 CIEGO sellado antes de ver la cuota (22/11/2026); null si no hay */
  ciego?: Ciego1x2 | null
  /** la voz del especialista antes del partido (05/12/2026): se lee en el Ensayo */
  especialistas?: PreviaEspecialistaDTO[]
  /** DESCONFIAR del primer depósito, sellada (sad-analysis v4.6): la que mide la Simulación */
  desconfianzaSellada?: { alerta?: unknown; elegido?: string; descarte?: unknown; selladaEn?: string } | null
  fuentes: string[]
  notas: string
  xi: Record<'a' | 'b', { once?: string[]; formacion?: string; fuente?: string; capturadoEn?: string }>
  /** null mientras el caso no se haya cerrado. */
  veredicto: VeredictoParte | null
  /** Época del proceso en la que se depositó (docs/APRENDIZAJE.md, cohortes). */
  cohorte?: { clave: string; vigente: boolean; descripcion: string }
  /** Apartado del aprendizaje por criterio; null si cuenta. */
  cuarentena?: { motivo: string; puestaEn: string; veredictoAlPoner: Record<'a' | 'b', string> | null; ensena?: boolean } | null
  /** Lados donde el usuario probó que el DT del banco de la API está mal. */
  bancoDesmentido?: Partial<Record<'a' | 'b', BancoDesmentidoLado>>
  creadoEn: string
  actualizadoEn: string
  /** Las fichas de los skills que regían al depositar ({skill: [ids]}), selladas
   *  por el backend antes del pitazo (DEUDA 51, etapa 3); null en partes viejos. */
  fichasDisparadas?: Record<string, string[]> | null
  fichasDisparadasEn?: string | null
}

/** Una ficha de un skill que dispara en el partido, con el porqué (GET …/{id}/fichas). */
/** Cómo le fue a una ficha en partidos ya cerrados (02/01/2027): conteos de lecciones, no
 *  una tasa de acierto. Un conteo ausente es cero. */
export interface HistorialFicha {
  sostuvo?: number
  /** la regla se aplicó bien y el partido la desmintió */
  fallo?: number
  /** la regla era correcta y el parte se apartó de ella */
  malAplicada?: number
  otras?: number
  /** aparte de las lecciones: veces que fue la razón de un parte y si se vio en la cancha */
  comoRazon?: Partial<Record<CumplidaRazon, number>>
}

export type CumplidaRazon = 'si' | 'parcial' | 'no' | 'sinDatos'

/** ¿Se dio el partido por la razón del parte? (02/01/2027, VER-razon) */
export interface RazonVeredicto {
  cumplida: CumplidaRazon
  prueba: string
  /** los dos los calcula el backend con el marcador */
  conclusionAcerto?: boolean | null
  lectura?: string
}

/** EN QUÉ REGLA SE APOYA LA CONCLUSIÓN (02/01/2027, SAD-6G-razon). */
export interface RazonParte {
  fichas: string[]
  porque: string
  /** qué se vería en la cancha si se cumple */
  seVeria: string
  /** lo calcula el backend al depositar */
  historial?: ({ id: string; titulo: string } & HistorialFicha)[]
}

export interface FichaDisparadaDTO {
  /** cómo le fue en partidos anteriores a este; ausente si ninguna lección la citó */
  historial?: HistorialFicha
  id: string
  titulo?: string | null
  regla?: string | null
  aplica_cuando?: string | null
  disparo?: 'siempre' | 'dato' | 'parte' | null
  se_escribe_en?: string | null
  verifica?: string | null
  chequeo?: string | null
  ejemplo?: string | null
  contraejemplo?: string | null
  va_con?: string[] | null
  cede_ante?: string[] | null
  /** Qué la disparó: «siempre», «alerta X», «campo ruta», «condición nombre» o «… falla hacia abierto».
   *  En la forma breve solo viene si nombra una alerta o una condición (etapa 5). */
  porQue?: string[]
}

/** Una ficha del índice: la dispara solo un «sin dato»; se abre con `ids`. */
export interface FichaIndiceDTO {
  id: string
  titulo?: string | null
  aplica_cuando?: string | null
}

/** GET /analisis/cowork/{id}/fichas: por skill, principios y fichas que disparan. */
export interface FichasPartidoDTO {
  fixtureId: number
  /** false = disparado desde el expediente, antes del parte. */
  conParte: boolean
  /** breve: solo titulo, regla, aplica_cuando, se_escribe_en, va_con y cede_ante. */
  detalle?: 'breve' | 'completo'
  skills: {
    skill: string
    principios: { id: string; texto: string | null }[]
    fichas: FichaDisparadaDTO[]
    /** Solo en la forma breve: el índice de las fichas a medio saber. */
    aMedioSaber?: FichaIndiceDTO[]
    /** Cuántas fichas tiene el skill, disparen o no. */
    total: number
  }[]
  /** El catálogo de condiciones del partido: true, false o null (sin dato). */
  condiciones: Record<string, boolean | null>
  condicionesSinDato?: string[]
  condicionesNoImplementadas?: string[]
}

export interface XiLadoDTO {
  once: string[]
  banca?: string[]
  formacion?: string
  fuente?: string
}

export interface ParteAgendaItemDTO {
  fixtureId: number
  /** HH:MM del pitazo en UTC (la hora de la base) */
  hora: string
  /** día del partido en UTC */
  fecha?: string
  /** HH:MM y día del pitazo en Lima (UTC−5): con estos se fija la hora tope (incidencia 1230) */
  horaLima?: string
  fechaLima?: string
  partido: string
  equipoA: string
  equipoB: string
  /** El DT que tiene la base por lado, con edad y procedencia: es una ALARMA, no la
   *  verdad. Si la prensa de la semana dice otro, manda la prensa. */
  dt?: Record<'a' | 'b', { nombre: string | null; desde: string | null; actualizadoEn?: string | null; fuente?: string; edadDias: number | null; fiable: boolean; desdeConfirmar?: boolean; desdeNota?: string; nota: string; expulsado?: { nombre: string; fecha: string; detalle: string } } | null>
  liga: string
  pais: string | null
  /** 1-5 del protocolo; 0 = descartado (y `motivo` dice por qué). */
  prioridad: number
  motivo: string
  etiquetas: string[]
  /** las etiquetas son del visitante (calculadas como rival del local) */
  etiquetasDe?: 'b'
  /** el nombre del equipo al que pertenecen las etiquetas (el visitante) */
  etiquetasEquipo?: string
  parte: string
}

export interface AgendaCoworkDTO {
  fecha: string
  analizar: ParteAgendaItemDTO[]
  enEspera: ParteAgendaItemDTO[]
  descartados: ParteAgendaItemDTO[]
  nota: string
}

export interface PartePendienteDTO {
  fixtureId: number
  fecha: string
  partido: string
  faltaXi: ('a' | 'b')[]
  actualizadoEn: string
}

/** Fase C del bucle de aprendizaje (docs/APRENDIZAJE.md). El CONTENIDO de la
 *  lección se deriva del veredicto al leer; solo el estado se guarda aparte. */
export interface LeccionItem {
  /** `fixture:lado` la principal; `fixture:lado:N` las de `otrasLecciones`. */
  clave: string
  /** 1 = la lección principal del lado; 2+ = otrasLecciones. */
  orden?: number
  /** `reventon` = de un estudio de reventón hacia atrás (veredicto vacío, post_resultado). */
  origen?: 'veredicto' | 'reventon'
  /** Solo con origen `reventon`: el mecanismo del reventón. */
  mecanismo?: string
  fixtureId: number
  lado: 'a' | 'b'
  equipo: string
  rival: string
  partido: string
  fecha: string
  /** '' = la lección no declaró de qué skill es; no se reparte a ojo. */
  skill: string
  veredicto: 'acierto' | 'parcial' | 'fallo' | ''
  queP: string
  leccion: string
  reglaTocada: string
  /** DEUDA 51: la ficha citada ('' si no la trae) y su clase. */
  reglaId?: string
  clase?: ClaseLeccion | ''
  reglaPropuesta?: string
  seleccion: 'ciega' | 'por_resultado' | 'post_resultado'
  modoEvaluacion: 'PRE' | 'COND'
  acredita: boolean
  mancha: string
  /** Solo un caso ciego+PRE puede sostener un cambio de peso. El resto fija rúbrica. */
  puedeMoverNumeros: boolean
  queAutoriza: string
  /** Época del proceso en la que se depositó el parte (se sella al depositar). */
  cohorte?: string
  /** Motivo de la cuarentena; '' si el caso cuenta. */
  cuarentena?: string
  /** true = la puso la app por criterio (parte sin DT declarado); se levanta re-depositando con el DT. */
  cuarentenaAutomatica?: boolean
  /** Cuarentena que enseña: fuera de toda métrica, pero la lección sigue con las del skill y fija rúbrica. */
  cuarentenaEnsena?: boolean
  /** Copa nacional (nombre): se analiza y enseña, pero no cuenta en ninguna métrica ni mueve números. */
  copa?: string
  /** Si la automática es por DT equivocado: qué lado y qué nombres chocaron. */
  dtEquivocado?: { lado: 'a' | 'b'; parte: string; banco: string }[]
  /** El parte contradijo a la base con la prensa y el banco de la API no le da la razón: se ve, no aparta el caso. */
  dtDisputado?: { lado: 'a' | 'b'; parte: string; banco: string; disputado: true; baseAlDepositar: string }[]
  /** Etiqueta de Jev sobre la prosa del veredicto: de qué naturaleza fue el fallo. null sin etiqueta. */
  modoFallo?: ModoFalloEtiqueta | null
  modoFalloConfianza?: number | null
  /** La lección pide mover un número del skill (Jev). Con puedeMoverNumeros=false es la alarma del dossier. */
  proponeMoverNumero?: boolean | null
  estado: 'pendiente' | 'en_revision' | 'aplicada' | 'descartada'
  aplicadaEn: string
  nota: string
  actualizadoEn: string
}

/** `lectura_efe` es el nombre viejo de `lectura` (sellado antes del 17/11/2026; las lecciones ya lo traen como `lectura`) */
export type ModoFalloEtiqueta = 'insumo' | 'lectura' | 'lectura_efe' | 'tde' | 'reventon' | 'mercado' | 'imprevisto' | 'varianza' | 'no_lo_dice'

/** Los fallos agrupados por la etiqueta de Jev, para el dossier de la fase D. */
export interface PorModoFallo {
  fallos: number
  porModo: Partial<Record<ModoFalloEtiqueta, number>>
  sinEtiqueta: number
  pidenMoverNumero: number
  pidenMoverSinPoder: string[]
  nota: string
  /** solo en el EFE: los `lectura` de otros skills cuya regla nombra un insumo del EFE (A0) */
  lecturaDeOtrosConInsumoEfe?: { cuantas: number; porSkill: Record<string, number>; claves: string[]; nota: string }
}

export interface SkillAprendizaje {
  skill: string
  lecciones: Record<string, number>
  atribuidos: Record<string, number>
  sesgoDeAtribucion: string
  acreditables: number
  soloRubrica: number
  revisionAbierta: boolean
  fallosPendientes: number
  faltanParaDisparar: number
  disparador: string
  porModoFallo?: PorModoFallo
  /** la versión del skill en docs/skills (la que va en aplicadaEn) */
  versionVigente?: string
  /** cuántas pendientes cerraría «Cerrar las anteriores»; null = sin corte de versión */
  anterioresAlCorte?: number | null
  liston: {
    de: string
    condiciones: Record<string, string>
    observadoAca: string
    semaforo: string
    cumple: boolean
    nota: string
  } | null
  items: LeccionItem[]
}

export interface CohorteDTO {
  clave: string
  vigente: boolean
  descripcion: string
  casos: number
  enCuarentena: number
}

/** Pedido del inventario: `resumen` no manda lecciones; `cuantas` pagina `items`
 *  desde `desde`, sacadas de `de` ('' = normales · cuarentena · sinSkill). */
export interface LeccionesParams {
  skill?: string
  estado?: string
  cohorte?: string
  resumen?: boolean
  de?: '' | 'cuarentena' | 'sinSkill'
  desde?: number
  cuantas?: number
  /** fixtures o nombres separados por espacio: busca en toda la historia, cuarentenas incluidas */
  buscar?: string
}

export interface InventarioLecciones {
  generadoEn: string
  /** con `resumen` o `cuantas`: cuántas lecciones hay en el filtro (la página viaja en `items`) */
  total?: number
  desde?: number
  filtro: { skill: string; estado: string; cohorte?: string }
  /** Todas las épocas, siempre enteras: las métricas de abajo son solo de la elegida. */
  cohortes?: CohorteDTO[]
  cohorteVigente?: string
  notaCohortes?: string
  /** Casos apartados por criterio (nunca por resultado): no cuentan ni fijan rúbrica. */
  enCuarentena?: { cuantas: number; automaticas?: number; porque: string; items: LeccionItem[] }
  poblacion: Record<string, { casos: number; lados: number } | string>
  acreditables: {
    criterio: string
    casos: number
    lados: number
    veredictos: Record<string, number>
    tasaAcierto: number | null
    tasaNota: string
    unXDos: { aciertos: number; de: number; tasa: number | null }
    confianza?: TablaConfianzaDTO
    /** ¿Las selecciones con valor ganaron a su cuota? (26/10/2026) */
    valorMercado?: HistorialValorDTO | null
    brier: {
      media: number | null
      n: number
      lineaBase: number | null
      mejorQueLaBase?: boolean
      nota: string
      escala: string
    }
    ventanaTde: { observadas: number; conGol: number; sinFicha: number; nota: string
      /** la base del reloj sola (sesgo tardío, TDE 44c/45), también con la rama cobrada */
      reloj?: { observadas: number; conGol: number; nota: string } }
    /** TDE v0.1.24 (65): el desenlace leído del que persigue, por lectura. */
    desenlaceTde?: Record<DesenlaceTde, { tramos: number; cumplidos: number | null; deDefecto: number;
      observado: Record<string, number>; tasa: number | null; intervalo: [number, number] | null }> & { nota: string }
    /** Los goles acotados contra lo que salió (REVENTON §17). */
    golesAcotados?: { partidos: number; intervalo: { aciertos: number; de: number; tasa: number | null };
      marcadorAcotado: { aciertos: number; de: number; tasa: number | null; prometido: number | null }; nota: string }
    /** El reventón en producción contra el backtest (docs/REVENTON.md §11). */
    reventon?: ReventonMetricas
    /** ¿La espina de la burbuja acierta más que la frecuencia de cada movimiento? */
    espina?: EspinaMetricas
  }
  /** DEUDA 51: las lecciones juntas por la ficha citada, por clase, con el denominador de VER-abre-revision. */
  porReglaId?: PorReglaId
  porSkill: SkillAprendizaje[]
  porModoFallo?: PorModoFallo
  sinSkill: { cuantas: number; porque: string; items: LeccionItem[] }
  estados: string[]
  items: LeccionItem[]
}

/** Clase del bloque rival que calcula el backend desde el checklist de 6
 *  preguntas del DTP (skill diagnostico-tactico v1.2). */
export interface ClaseBloqueDTO {
  clase: '' | 'improvisado' | 'estructural' | 'estructural no probado' | 'ambiguo'
  vidaUtilMin: string
  alertaDegradacion: boolean | null
  /** C1 del TDE del equipo del bloque: 0 probado · 0.5 no probado · 1 improvisado. */
  c1Tde: number | null
  equipoDelBloque?: 'a' | 'b'
  motivo: string
  conteo: { izquierda: number; derecha: number; sinDato: number }
  respuestas: Record<string, string>
}

/** Decisión 18: una vía de gol del DTP con su renglón de la lista de salida (1..11). */
export interface ViaGolRenglon { renglon: number; texto: string; jugadores?: string[] }

export interface PosesionRama { valor: string; contraQuien: string; marcador: string; sede: string }

export interface DtpBloque {
  equipo: 'a' | 'b'
  apertura: {
    m1: { sistema: string; xiReferencia: string; senalXi: string; rolesReasignados: string[]; vulnerabilidad: string; formaSinBalon: string; minutosCompartidos: string }
    m2: {
      choqueSistemas: string
      /** v1.4: `vuelta` = lo que expone el carril si pierde la pelota; `condicional` = duelo con nombre propio que depende del once. */
      duelosCarril: { carril: string; duelo: string; mismatch: string; vuelta?: string; condicional?: boolean }[]
      checklistBloqueRival: Record<'p1' | 'p2' | 'p3' | 'p4' | 'p5' | 'p6', string> & { casoP6: string; notas: string }
      /** Decisión 18 (DEUDA 51, etapa 3): `foco`/`rival` traen el texto de todas las vías;
       *  las que llegaron por renglón vuelven además en `renglones`. */
      viasGol: { foco: string[]; rival: string[]; renglones?: { foco: ViaGolRenglon[]; rival: ViaGolRenglon[] } }
      /** nivelFoco/nivelRival: fijo · depende · sin → SOB2 0 · 0.5 · 1 del TDE. */
      /** v1.5: `nivelFocoPersiguiendo`/`nivelRivalPersiguiendo` = el seguro cuando persigue (el SOB2 sigue heredando nivelFoco/nivelRival). */
      restDefense: { foco: string; rival: string; nivelFoco: '' | 'fijo' | 'depende' | 'sin'; nivelRival: '' | 'fijo' | 'depende' | 'sin'
        nivelFocoPersiguiendo?: '' | 'fijo' | 'depende' | 'sin'; nivelRivalPersiguiendo?: '' | 'fijo' | 'depende' | 'sin' }
      /** v1.5: dos ramas por marcador; la forma plana queda para partes viejos. */
      posesion: PosesionRama & { igualadoOArriba?: PosesionRama; persiguiendo?: PosesionRama }
      /** v1.5: de quién depende la capa de nombres del M2 (si arranca en el banco, el bloque se rehace). */
      piezas?: { nombre: string; lado: 'foco' | 'rival'; rol: string }[]
      veredicto: string
      razon: string
      /** v1.6: un veredicto por rama del estado de marcador. */
      veredictoRamas?: Record<'igualadoOArriba' | 'persiguiendo', { veredicto: string; razon: string }>
        /** Decisión 17 (DEUDA 51, etapa 3): la rama «arriba», solo si se escribió. */
        & { arriba?: { veredicto: string; razon: string } }
    }
    /** DTP-M3-rearme: `quienQuedaAtras` por rama, solo lo escrito. */
    m3Fases: { tramo: '0-25' | '25-65' | '65-80+'; plan: string; palancas: string[]
      quienQuedaAtras?: Partial<Record<'igualadoOArriba' | 'arriba' | 'persiguiendo', string>> }[]
    m6: { competitivo: boolean | null; rotacion: string; fatiga: string; ausencias: string; otros: string }
  }
  cierre: {
    sinAnterior: boolean
    m4Goles: {
      gol: string; minuto: number | null; via: '' | 'pelota_parada' | 'transicion' | 'juego_abierto'
      disparador: string; secuencia: string; definicion: string
      responsablesMerito: string[]
      responsablesError: { jugador: string; nivel: '' | 'principal' | 'secundario' | 'estructural'; detalle: string }[]
      absolucion: string
    }[]
    m5: { planFuncionoHastaMin: number | null; peligroReal: string; cronologiaGiro: string; contraste: { aciertos: string[]; fallos: string[] }; preguntaChecklistFallida: string }
    /** v1.4: `sinMecanica` = la frecuencia se cumplió sin fuente de la jugada (vía a verificar). */
    mecanismoAbierto: { activo: boolean; mecanismo: string; lineaRepite: boolean | null; correccionEnVivo: boolean | null; sinMecanica?: boolean
      /** v1.5: el de transición vale si el equipo vuelve a perseguir. */
      regimen?: '' | 'cualquiera' | 'persiguiendo' }
    /** v1.4: el caso de la pregunta 6 del bloque propio del foco en el partido que se cierra. */
    casoBloque?: { sostuvo: boolean | null; caso: string; conUnoMenos: boolean
      /** v1.5: el caso completo. */
      conUnoMas?: boolean; tipo?: '' | 'ventaja' | 'empate_que_sirve' | 'cero_cero'; sostuvoArquero?: boolean | null; linea?: string
      /** v1.6: la sede y la competición del caso (si faltan, las pone la app al leer). */
      sede?: '' | 'local' | 'visita' | 'neutral'; competicion?: string } | null
  }
  calculado?: {
    bloqueRival: ClaseBloqueDTO
    /** Solo con el once oficial en la ficha: si contradice la apertura. */
    contraElOnce?: {
      rehacer: boolean
      motivos: string[]
      sinReferencia?: boolean
      /** el xiReferencia cita varias proyecciones: no es un XI (DTP-SIN-REFERENCIA) */
      referenciaMezclada?: boolean
      sistemaDeclarado: string
      sistemaOficial: string
      defensoresOficiales?: number | null
      ausentesDeLaReferencia: string[]
      /** 646: el rol declarado contra la casilla del grid; pide rehacer desde el 10/11/2026 (1232). */
      rolesVsGrid?: { jugador: string; rol: string; grid: string; motivo: string; jugadores?: string[] }[]
    }
  }
}

export interface DtpParte {
  bloques?: DtpBloque[]
}

/** Una regla del skill con las lecciones abiertas que la tocan (fase D). */
export interface ReglaRevision {
  regla: string
  lecciones: number
  claves: string[]
  fallos: number
  parciales: number
  /** Cuántas vienen de ciega + PRE (las únicas que pueden sostener un cambio de peso). */
  acreditables: number
  pidenMoverNumero: number
  pidenMoverYPueden: number
  porModoFallo: Record<string, number>
}

/** El dossier de revisión de un skill (fase D de docs/APRENDIZAJE.md): ABRE la
 *  revisión, no autoriza nada. `lectura` dice, calculado, qué puede concluir. */
/** Respuesta de cerrar en bloque las lecciones anteriores a la versión vigente. */
/** GET /analisis/jev/ping (token maestro): ¿la clave de Jev sirve? */
export interface JevPingDTO {
  disponible: boolean
  ok: boolean
  modelo: string | null
  via: string
  oficial: boolean
  ms?: number
  tokensEntrada?: number
  respuesta?: Record<string, unknown>
  error: string | null
}

/** POST /analisis/jev/reetiquetar (token maestro): los veredictos cuyo modo de
 *  fallo quedó sellado con un error de Jev, contados o vueltos a preguntar. */
export interface JevReetiquetarDTO {
  pendientes: number
  erroresSellados: Record<string, number>
  aplicar: boolean
  disponible: boolean
  reetiquetados: number[]
  sinCambio: number[]
  cortadoPor: string | null
  quedan?: number
}

export interface CierreAnterioresDTO {
  skill: string
  version: string
  corte: string
  cerradas: number
  /** cuántas quedaron en cada versión (la primera cuyo dossier las leyó) */
  porVersion?: Record<string, number>
  quedanPendientes: number
  nota: string
}

export interface RevisionSkillDTO {
  skill: string
  /** Versión del snapshot en docs/skills: la que va en `aplicadaEn`. */
  versionVigente: string
  cohorte: string
  generadoEn: string
  flujo: string[]
  existe: boolean
  abierta: boolean
  fallosPendientes: number
  faltanParaDisparar: number
  disparador?: string
  sesgoDeAtribucion?: string
  enRevision?: number
  lecciones: LeccionItem[]
  porRegla: ReglaRevision[]
  poblacion: Record<string, unknown> | null
  metricas: Record<string, unknown> | null
  liston: SkillAprendizaje['liston']
  porModoFallo: PorModoFallo | null | undefined
  pidenMoverSinPoder?: LeccionItem[]
  enCuarentena: LeccionItem[]
  lectura: string
}

export interface BancoDesmentidoLado {
  bancoDeLaApi: string
  dtDelParte: string
  fuente: string
  nota: string
  puestoEn: string
}

/** Las derrotas del favorito declarado con lo que el TDE y el DTP habían
 *  escrito ANTES del pitazo (GET /analisis/cowork/derrotas-favorito). Solo
 *  cuenta lo declarado: `rama_escrita` dice que el escenario estaba descrito,
 *  no que se haya acertado (disciplina 9 del TDE). */
export type ExplicacionDerrota = 'rama_escrita' | 'rama_sin_escribir' | 'sin_ficha' | 'sin_goles'
export interface DerrotaFavorito {
  fixtureId: number
  fecha: string
  partido: string
  favorito: { lado: 'a' | 'b'; equipo: string; probabilidad: number | null }
  marcador: string
  goles: { minuto: number; lado: 'a' | 'b'; jugador?: string; autogol?: boolean }[]
  seleccion: string
  cuarentena: boolean
  explicacion: ExplicacionDerrota
  tde: {
    ramaJugada: string | null
    minuto?: number | null
    loDeclarado?: RamaReasignacion | null
    segundoGiro?: { rama: 'siLeEmpatan'; minuto: number; declarada: boolean | null; loDeclarado?: RamaReasignacion | null; nota: string; noEvaluable?: string } | null
    salida?: 'concedio' | 'marco' | 'sinMasGoles' | 'otra_via' | 'otro_regimen' | null
    tipologia: string
    ventana: string
    golEnVentana?: boolean | null
  }
  tdeRival: { ramaJugada: string | null; loDeclarado?: RamaReasignacion | null }
  dtpViasRival: string[]
  leccion: string
}
export interface DerrotasFavoritoDTO {
  generadoEn: string
  cohorte: string
  resumen: Record<ExplicacionDerrota, number>
  nota: string
  derrotas: DerrotaFavorito[]
}

/** El 1X2 declarado contra el mercado: puntos sobre la probabilidad sin margen
 *  y valor esperado a la cuota media de las casas (con su margen). */
export interface VentajaMercado {
  /** `con valor` solo con el historial confirmado; si no, `valor en el papel`. */
  estado: 'con valor' | 'valor en el papel' | 'sin ventaja' | 'sobre el mercado' | 'bajo el mercado'
  pick: 'local' | 'empate' | 'visita'
  puntosPick: number
  mejorValor: 'local' | 'empate' | 'visita' | null
  /** El valor sale de recortar al favorito sin un dato escrito (regla 6-B). */
  naceDeRecorte?: boolean
  historial?: Pick<HistorialValorDTO, 'n' | 'ganadas' | 'roi' | 'intervalo' | 'confirmado'> | null
  texto: string
  casas: number | null
  nota: string
  seleccion: Record<'local' | 'empate' | 'visita', {
    nuestra: number; mercado: number; puntos: number; cuota: number; cuotaJusta: number | null; valor: number }>
}

/** Apostar 1 unidad a cada selección con valor, a la cuota media prepartido,
 *  en los partes cerrados que acreditan: lo que habría dado. */
export interface GananciaValor { n: number; ganadas: number; roi: number | null; intervalo: [number, number] | null }
export interface HistorialValorDTO extends GananciaValor {
  confirmado: boolean
  minimo: number
  naceDeRecorte: GananciaValor
  sinRecorte: GananciaValor
  nuestroFavorito: GananciaValor
  nota: string
}

// ── Simulación de apuesta (GET /analisis/simulacion, 28/10/2026) ─────────────
export type EstrategiaClave = 'proporcional' | 'metodoVerde' | 'metodoFueraMedio' | 'plana' | 'plana60' | 'kelly' | 'kellyMedio' | 'kellyCuarto' | 'martingala' | 'martingala60' | 'martingala60Ajustada' | 'martingalaFueraMedio' | 'martingalaCuidada' | 'mixtaFueraMedio' | 'ganarFijo'
  /** verde sin alertas (24/11/2026): sin amarillo/rojo, sin DESCONFIAR y sin la burbuja del elegido en riesgo alto */
  | 'metodoVerdeSinAlertas' | 'metodoVerdeSinAlertasFueraMedio' | 'martingalaCuidadaSinAlertas' | 'ganarFijoSinAlertas'
  | 'metodo55' | 'metodo55SinAlertas'
  /** más de 2,5 goles (25/11/2026): casa 60 %+, salvo parejo y equipos flojos (nivel de 3 años) */
  | 'golesMas25'
  /** la costumbre de ser favorito (01/12/2026): la plana sin el favorito ocasional y la plana del habitual */
  | 'planaSinOcasional' | 'planaHabitual'
  /** la mejor serie sin el cierre de torneo de Sudamérica y México (02/12/2026) */
  | 'metodoVerdeSinAlertasFueraMedioSinCierre'
  /** lo que dice la conclusión del parte (20/12/2026): gana X 1 u, con todo 2 u, X no gana a la doble, no ir nada */
  | 'conclusion'
  /** lo mismo con la conclusión reconstruida a ciegas (20/12/2026), aparte */
  | 'conclusionReconstruida'
export type Resultado1x2 = 'local' | 'empate' | 'visita'

/** El freno de un tramo de confianza del método, sobre sus últimos 50 partidos cerrados */
export interface FrenoTramo {
  /** en `ganarFijo`, sus dos franjas fuera del medio: sorpresa (casa < 45 %) y favorito (60 %+) */
  tramo: '<40' | '40-49' | '50-59' | '60+' | 'sorpresa' | 'favorito'
  n: number
  aciertos: number
  /** 0-1 */
  tasa: number | null
  /** lo que pedía la cuota (media de 1/cuota), 0-1 */
  pide: number | null
  /** (tasa − pide) en errores estándar */
  z: number | null
  /** n ≥ 15 y z < −0.5 */
  pausado: boolean
}

export interface EstrategiaSimulada {
  clave: EstrategiaClave
  nombre: string
  descripcion: string
  banca: number
  ganancia: number
  apostado: number
  apuestas: number
  ganadas: number
  /** ganancia / apostado */
  roi: number | null
  /** la peor caída desde un pico, 0-1 */
  caidaMaxima: number
  /** fixture en que la banca llegó a cero */
  quebro: number | null
  /** lo más que estuvo en juego a la vez */
  exposicionMaxima: number
  /** la apuesta más grande */
  montoMaximo: number
  /** solo martingala: líneas abiertas, cuántas vienen de perder y el próximo monto más alto */
  /** solo martingalas; `perdidaMayor` solo en las ajustadas a la cuota (lo que lleva perdido la línea más cargada) */
  /** `cortes` solo en la cuidada: veces que una línea llegó a 3 derrotas seguidas y aceptó la pérdida */
  lineas: { abiertas: number; perdiendo: number; proximoMayor: number; perdidaMayor?: number; cortes?: number } | null
  /** solo el método (proporcional y metodoVerde): el freno de cada tramo de confianza ahora */
  tramos: FrenoTramo[] | null
  serie: { fixtureId: number | null; pitazo: string | null; banca: number }[]
}

export interface ApuestaSimulada {
  fixtureId: number
  pitazo: string
  partido: { local: string; visita: string; liga: string }
  depositadoEn: string
  /** por skill, la versión vigente al depositar el parte (la del 1X2 es sad-analysis) */
  versiones: Record<string, string>
  versionPrompt: string
  probabilidades: Record<Resultado1x2, number>
  cuotas: Record<Resultado1x2, number>
  mercado: Record<Resultado1x2, number>
  resultado: Resultado1x2 | null
  elegido: Resultado1x2
  estado: 'cerrada' | 'pendiente'
  kelly: { seleccion: Resultado1x2; fraccion: number; valor: number }
  /** en quién desconfiar (desde el 10/11/2026; null antes) */
  alerta?: AlertaConfianza | null
  /** el semáforo del elegido (11/11/2026) */
  semaforo?: SemaforoElegido
  /** la casa (sin margen) le da al elegido entre 45 % y 60 % (13/11/2026) */
  enElMedio?: boolean
  /** lo que le queda al elegido de su torneo, en ligas de Sudamérica y México (02/12/2026); activo = 3 o menos */
  cierreTorneo?: { restan: number | null; activo: boolean }
  /** en qué % de sus 40 partidos de liga anteriores fue favorito por nivel (01/12/2026); null sin número */
  costumbre?: { elegido: number | null; rival: number | null; partidos: number | null; banda: string | null }
  /** el 1X2 ciego del partido (22/11/2026); null si no hay */
  ciego?: Ciego1x2 | null
  /** el marcador más probable del modelo de goles contra el elegido (13/11/2026); null sin modelo */
  marcador?: { masProbable: string; prob: number; signo: Resultado1x2 | null; alineado: boolean } | null
  /** lo que lee la serie de más de 2,5 (25/11/2026); cada campo null si no hay */
  goles?: { probMas: number | null; cuotaMas: number | null; total: number | null; nivelLargo: number | null }
  /** la conclusión del parte (20/12/2026); null antes del 20/12 o sin conclusión */
  conclusion?: (ConclusionParte & { contraNumero: boolean }) | null
  /** la reconstruida a ciegas, donde el analista no dejó conclusión */
  conclusionReconstruida?: (ConclusionParte & { contraNumero: boolean; jugado: boolean }) | null
  /** la doble oportunidad que se cobra, cuando se capturó */
  cuotasDc?: Partial<Record<'1X' | 'X2', number>>
  porEstrategia: Record<EstrategiaClave, { seleccion: Resultado1x2 | 'mas25' | '1X' | 'X2' | null; monto: number; ganancia: number | null; banca: number | null; linea: number | null; motivo: string }>
}

/** Acierto del elegido justo después de k fallos seguidos (criterio de contacto, 04/11/2026) */
export interface TrasFallosFila {
  k: number
  n: number
  aciertos: number
  tasa: number | null
  /** Wilson 95 %, 0-1 */
  intervalo: [number, number] | null
}

export interface TrasFallos {
  base: Omit<TrasFallosFila, 'k'>
  porK: TrasFallosFila[]
  contacto: {
    k: number
    nMinimo: number
    tasaMinima: number
    n: number
    tasa: number | null
    intervalo: [number, number] | null
    faltan: number
    cumple: boolean
    estado: 'en_observacion' | 'sin_contacto' | 'contacto'
    texto: string
  }
}

/** LA LECTURA DE LA TARJETA EN PARTIDOS (13/11/2026, GET /analisis/lista-partidos): la alerta
 *  DESCONFIAR con la regla del parte y los tres marcadores más probables del modelo de goles. */
/** ¿ENTRARÍA? El juicio propio del analista sobre el partido (21/11/2026,
 *  sad-analysis v4.8, `pronostico.entrar`). Es SU juicio, no el semáforo: no mueve
 *  el 1X2 y se mide hacia adelante como candidato (docs/METODO_APUESTA.md). */
export type MotivoEntrar = 'ONCE-INCIERTO' | 'NADA-EN-JUEGO' | 'LECTURA-CONTRA-EL-NUMERO' | 'FALTAN-DATOS' | 'CONTEXTO-RARO' | 'OTRO'
export interface EntrarAnalista {
  decision: 'entraria' | 'dudo' | 'noEntraria'
  motivos: MotivoEntrar[]
  porque: string
}

/** LA CONCLUSIÓN DEL PARTE (20/12/2026, sad-analysis v5.1, `pronostico.conclusion`): a dónde
 *  ir en claro, de una lista cerrada y sin porcentaje. No sale del número ni lo mueve; se
 *  mide por acierto desde el 20/12/2026. */
export type ValorConclusion = 'localConTodo' | 'local' | 'noLocal' | 'noIr' | 'noVisita' | 'visita' | 'visitaConTodo'
export interface ConclusionParte {
  valor: ValorConclusion
  /** la conclusión en claro, una línea; vacía si no la escribió */
  frase: string
  porque: string
}

/** LA CONCLUSIÓN RECONSTRUIDA A CIEGAS (20/12/2026): la de un parte del skill nuevo que no
 *  la traía, escrita después leyendo solo el parte de antes del pitazo. No es la del analista:
 *  se muestra rotulada y se mide aparte. */
export interface ConclusionReconstruida extends ConclusionParte {
  fixtureId: number
  /** el partido ya se había jugado al sellarla (el lector no vio el resultado) */
  jugado: boolean
  selladoEn: string
  reconstruida: true
}

/** Un grupo de la tabla de la conclusión: cuántos, cuántos acertó, tasa 0-1 e intervalo de Wilson */
export interface GrupoConclusion { n: number; aciertos: number; tasa: number | null; intervalo: [number, number] | null }

/** La conclusión por acierto (20/12/2026), solo desde `desde`. En noIr, `aciertos` son
 *  los tropiezos del elegido del número que evitó. */
export interface ResumenConclusion {
  desde: string
  partidos: number
  porValor: (GrupoConclusion & { valor: ValorConclusion; dice: string })[]
  conTodo: GrupoConclusion
  gana: GrupoConclusion
  noGana: GrupoConclusion
  noIr: GrupoConclusion
  tropiezoFuera: GrupoConclusion
  contraNumero: { n: number; conclusion: number; numero: number }
  /** solo en la reconstruida: cuántas se sellaron con el partido ya jugado */
  jugadasAlSellar?: number
}

export interface LecturaListaPartido {
  /** null sin 1X2 completo en el parte */
  desconfiar: (AlertaConfianza & { elegido: Resultado1x2; lectura: string | null }) | null
  /** null sin modelo de goles o sin historia suficiente */
  marcadores: { masProbables: { marcador: string; prob: number }[]; porVentana: boolean } | null
  /** el juicio propio del analista (v4.8), tal cual lo escribió; null si no lo dijo */
  entrar: EntrarAnalista | null
  /** la conclusión del parte (v5.1), tal cual la escribió; null si no la dijo */
  conclusion?: ConclusionParte | null
}

/** Las ligas que analizamos normalmente (13/11/2026, GET /analisis/ligas-analizadas):
 *  las que tuvieron parte en los últimos `dias`. */
export interface LigasAnalizadasDTO {
  dias: number
  ligas: { ligaId: number; partes: number; ultima: string }[]
}

/** EL SEMÁFORO DEL ELEGIDO (11/11/2026, backend/analisis/semaforo.py). Calculado,
 *  nunca declarado, y fuera de la vista del analista (el token de Cowork no lo lee).
 *  `confirma` 🟢 = nuestro 1X2 a ≤ `umbral` pts de la casa en los tres y el marcador
 *  con el elegido · `duda` 🟡 = falla una · `sinDato` ⚪. */
export interface SemaforoElegido {
  /** POR LAS ESPINAS (13/11/2026): confirma = la espina del elegido lo acompaña · duda = dice empate o la
   *  del rival dice que sigue · noApostar = la del elegido dice que pierde · sinDato = sin 1X2 o sin espina */
  estado: 'confirma' | 'duda' | 'noApostar' | 'sinDato'
  motivos: { codigo: 'ESPINA-CONTRA-EL-ELEGIDO' | 'ESPINA-ELEGIDO-EMPATA' | 'ESPINA-RIVAL-SIGUE' | 'ESPINA-NO-EMPATA' | 'SIN-ESPINA' | 'SIN-1X2'; detalle: string }[]
  elegido: Resultado1x2 | null
  regla: 'espinas'
  espinaElegido: EspinaLectura | null
  espinaRival: EspinaLectura | null
  espinas: { a: EspinaLectura | null; b: EspinaLectura | null }
  /** solo información (no decide): la mayor |nuestro − casa| de los tres, en pts */
  distancia: number | null
  /** solo información (no decide) */
  marcadorSigno: Resultado1x2 | null
  /** el color por las espinas solas (25/11/2026); `estado` es el calibrado por las razones cuando hay parte enriquecido */
  estadoBase?: SemaforoElegido['estado']
  /** EL SEMÁFORO CALIBRADO POR RAZONES: null desde el 25/11/2026 (se retiró del chip; el número separa mejor) */
  calibrado?: SemaforoCalibrado | null
}

/** Una razón previa del parte con su peso: > 0 pesa contra el elegido; < 0, a favor */
export interface RazonSemaforo {
  codigo: string
  texto: string
  peso: number
}

export interface SemaforoCalibrado {
  puntaje: number
  /** desde acá un verde baja a amarillo y un amarillo sube a rojo */
  corte: number
  /** desde acá un verde baja directo a rojo */
  corteRojo: number
  /** el color calibrado es distinto del de las espinas */
  cambio: boolean
  /** las razones sostienen el color de las espinas */
  confirmado: boolean | null
  contra: RazonSemaforo[]
  aFavor: RazonSemaforo[]
  fuente: { fecha: string; partes: number; verdes: number; desde: string; hasta: string }
}

/** la lectura de una espina que el semáforo juzga (la neutra no se juzga) */
export type EspinaLectura = Exclude<LecturaEspina, 'neutra'>

export interface GrupoSemaforo {
  n: number
  aciertos: number
  tasa: number | null
  /** Wilson 95 %, 0-1 */
  intervalo: [number, number] | null
  /** media de 1/cuota del elegido, 0-1 */
  pide: number | null
  /** tasa − pide */
  ventaja: number | null
  roiPlano: number | null
}

export interface GruposSemaforo { verde: GrupoSemaforo; amarillo: GrupoSemaforo; rojo: GrupoSemaforo; sinDato: GrupoSemaforo }

export interface ResumenSemaforo {
  desde: string
  regla: 'espinas'
  todo: GruposSemaforo
  /** desde `desde`: lo único que cuenta para el criterio */
  nuevo: GruposSemaforo
  /** POR ESCALONES DE NO-VERDES (13/11/2026, fijado antes de que haya partidos nuevos): el amarillo y el
   *  rojo tienen que acertar MENOS que el verde. 30 → `prometedor` con 10+ pts de separación; 60 →
   *  `confirmado` con 10+ pts y el IC de los no-verdes entero debajo del verde, o `sin_contacto`;
   *  `no_se_sostiene` si no separan en cualquier escalón; antes de 30, en observación. */
  criterio: {
    /** 0 = antes de 30 */
    escalon: 0 | 30 | 60
    proximoEscalon: number | null
    escalones: number[]
    /** no-verdes que faltan hasta el próximo escalón (0 desde 60) */
    faltan: number
    /** no-verdes (amarillos + rojos) nuevos cerrados */
    n: number
    verdes: { n: number; tasa: number | null }
    /** tasa 0-1 e IC Wilson 95 % */
    noVerdes: { n: number; tasa: number | null; intervalo: [number, number] | null }
    /** verdes − no-verdes, 0-1 */
    separacion: number | null
    nMinimo: number
    separacionMinima: number
    noVerdesDebajo: boolean
    cumple: boolean
    estado: 'en_observacion' | 'prometedor' | 'no_se_sostiene' | 'confirmado' | 'sin_contacto'
    texto: string
  }
  nota: string
}

/** El 1X2 del analista ANTES de ver la cuota, sellado (22/11/2026). */
export interface Ciego1x2 {
  local: number
  empate: number
  visita: number
  elegido: Resultado1x2
  porque: string
  /** las dos lecturas, una por equipo: el % de que ESE equipo gane (24/11/2026); en el formato 1X2 del 22/11 son local y visita */
  ganaLocal?: number
  ganaVisita?: number
  formato?: 'lecturas' | '1x2'
  /** las dos lecturas sumaron más de 100 y el empate del motor las calzó */
  cruzadas?: boolean
  empateMotor?: number | null
  pitazo: string | null
  selladoEn: string
}
export interface GrupoCiego { n: number; aciertos: number; tasa: number | null; intervalo: [number, number] | null }
/** El 1X2 ciego contra la casa, en los mismos partidos y por acierto (22/11/2026). */
export interface ResumenCiego {
  desde: string
  n: number
  /** cerradas del período sin ciego (no entran) */
  sinCiego: number
  ciego: GrupoCiego
  publicado: GrupoCiego
  casa: GrupoCiego
  brier: { ciego: number; publicado: number; casa: number } | null
  /** pts entre el ciego y la casa en el elegido del ciego */
  distanciaCasa: number | null
  /** donde el ciego no eligió al favorito de la casa: quién acertó */
  desacuerdo: { n: number; ciego: number; casa: number; ninguno: number }
  /** donde el publicado eligió otro resultado que el ciego */
  publicadoCambio: { n: number; ciego: number; publicado: number }
  calibracion: { tramo: string; n: number; dijo: number | null; paso: number | null; intervalo: [number, number] | null }[]
  texto: string
}

/** Las puntas contra el medio de lo que la casa le da al elegido (13/11/2026). */
export interface GruposMedio { puntaBaja: GrupoSemaforo; medio: GrupoSemaforo; puntaAlta: GrupoSemaforo; puntas: GrupoSemaforo }
export interface GrupoAcierto { n: number; aciertos: number; tasa: number | null; intervalo: number[] | null }
export interface TablaCierre { enCierre: GrupoAcierto; fueraDelCierre: GrupoAcierto; otrasLigas: GrupoAcierto }
/** el cierre de torneo en Sudamérica y México (02/12/2026): señal de NO apostar, con ella contra sin ella */
export interface ResumenCierre { desde: string; fechas: number; todo: TablaCierre; nuevo: TablaCierre }
/** la historia escrita de un equipo por su especialista (02/12/2026): una entrada por partido jugado */
export interface EntradaHistoriaDTO { fixtureId: number; fecha: string; partido: string; marcador: string | null; texto: string; escritoEn: string; actualizadoEn: string | null }
/** la ficha del equipo (05/12/2026): la memoria larga del especialista */
export interface FichaEspecialistaDTO { texto: string; escritoEn: string; actualizadoEn: string | null }
export interface HistoriaEquipoDTO { equipoId: number; especialista: boolean; nombre: string | null; ficha: FichaEspecialistaDTO | null; entradas: EntradaHistoriaDTO[] }
/** la voz del especialista antes del partido (05/12/2026): un párrafo por equipo para el Ensayo */
export interface PreviaEspecialistaDTO { lado: 'a' | 'b'; equipoId: number; nombre: string | null; texto: string; escritoEn: string; actualizadoEn: string | null }
export interface TablaCostumbre {
  sinNumero: number
  bandas: { banda: string; n: number; aciertos: number; tasa: number | null; intervalo: number[] | null; casa: number | null }[]
}
/** la costumbre de ser favorito del elegido, por bandas (01/12/2026): guía, no probabilidad */
export interface ResumenCostumbre {
  desde: string
  ventana: number
  minimo: number
  ocasional: number
  habitual: number
  todo: TablaCostumbre
  nuevo: TablaCostumbre
}
export interface ResumenMedio {
  desde: string
  /** [desde, hasta) en % */
  medio: [number, number]
  todo: GruposMedio
  nuevo: GruposMedio
  /** por escalones de partidos nuevos del medio; acá SÍ se mira la cuota (ventaja = acierto − lo que pedía) */
  criterio: {
    escalon: 0 | 30 | 60
    proximoEscalon: number | null
    escalones: number[]
    faltan: number
    n: number
    puntas: { n: number; ventaja: number | null; roiPlano: number | null }
    medio: { n: number; ventaja: number | null; roiPlano: number | null }
    separacion: number | null
    nMinimo: number
    separacionMinima: number
    cumple: boolean
    estado: 'en_observacion' | 'prometedor' | 'no_se_sostiene' | 'confirmado' | 'sin_contacto'
    texto: string
  }
  nota: string
}

/** El marcador más probable con el elegido (13/11/2026): alineados contra el resto, por win rate. */
export interface GruposMarcador { alineado: GrupoSemaforo; resto: GrupoSemaforo; sinMarcador: GrupoSemaforo; verdeAlineado: GrupoSemaforo }
export interface ResumenMarcador {
  desde: string
  todo: GruposMarcador
  /** desde `desde`: lo único que cuenta para el criterio */
  nuevo: GruposMarcador
  /** POR ESCALONES DE ALINEADOS (fijado el 13/11/2026): 30 → `prometedor` con 10+ pts de win rate sobre el
   *  resto; 60 → `confirmado` con 10+ pts y el IC de los alineados entero encima, o `sin_contacto`;
   *  `no_se_sostiene` si no ganan más; antes de 30, en observación. */
  criterio: {
    escalon: 0 | 30 | 60
    proximoEscalon: number | null
    escalones: number[]
    faltan: number
    n: number
    alineados: { n: number; tasa: number | null; intervalo: [number, number] | null }
    resto: { n: number; tasa: number | null }
    separacion: number | null
    nMinimo: number
    separacionMinima: number
    alineadosEncima: boolean
    cumple: boolean
    estado: 'en_observacion' | 'prometedor' | 'no_se_sostiene' | 'confirmado' | 'sin_contacto'
    texto: string
  }
  nota: string
}

/** En quién desconfiar (10/11/2026): marca por apuesta, no cambia el elegido */
export interface AlertaConfianza {
  activa: boolean
  motivos: { codigo: 'SOBRE-LA-CASA' | 'BURBUJA-DE-UN-PARTIDO'; detalle: string }[]
}

export interface GrupoAlerta {
  n: number
  aciertos: number
  tasa: number | null
  intervalo: [number, number] | null
  /** media de 1/cuota del elegido, 0-1 */
  pide: number | null
  roiPlano: number | null
  /** elegido o empate */
  dobleOportunidad: { n: number; aciertos: number; tasa: number; pide: number } | null
}

export interface ResumenAlerta {
  desde: string
  sobreCasa: number
  conAlerta: GrupoAlerta
  sinAlerta: GrupoAlerta
  porMotivo: Record<string, number>
  descarte: { n: number; salio: number; tasa: number; casaLeDaba: number } | null
  nota: string
}

export interface SimulacionApuesta {
  /** solo con `porPagina` (13/11/2026): la página de `apuestas` */
  paginacion?: { pagina: number; porPagina: number; total: number; paginas: number }
  /** solo con `porPagina`: lo mínimo de cada cerrada para la gráfica, en el orden de `estrategias[].serie` */
  linea?: { fixtureId: number; pitazo: string; local: string; visita: string; resultado: Resultado1x2; sad: string }[]
  desde: string
  bancaInicial: number
  unidad: number
  cerradas: number
  pendientes: number
  aciertos: number
  nota: string
  estrategias: EstrategiaSimulada[]
  trasFallos: TrasFallos
  /** en quién desconfiar: con alerta contra sin alerta, y el descarte */
  alertaConfianza?: ResumenAlerta
  /** el semáforo del elegido: verdes contra amarillos y su criterio fijo (11/11/2026) */
  semaforo?: ResumenSemaforo
  /** el marcador más probable con el elegido (13/11/2026) */
  marcador?: ResumenMarcador
  /** las puntas contra el medio (13/11/2026) */
  medio?: ResumenMedio
  costumbre?: ResumenCostumbre
  cierreTorneo?: ResumenCierre
  /** la conclusión del parte por acierto (20/12/2026), solo desde el 20/12 */
  conclusion?: ResumenConclusion
  /** la conclusión reconstruida a ciegas (20/12/2026), medida APARTE, desde el 15/12 */
  conclusionReconstruida?: ResumenConclusion
  /** el 1X2 ciego contra la casa, por acierto (22/11/2026) */
  ciego?: ResumenCiego
  porVersion: { version: string; partidos: number; aciertos: number; estrategias: Partial<Record<EstrategiaClave, { apostado: number; ganancia: number; apuestas: number; roi: number | null }>> }[]
  apuestas: ApuestaSimulada[]
  excluidos: { fixtureId: number; pitazo: string; partido: { local: string; visita: string; liga: string }; motivo: string }[]
}

export type SimulacionResumen = Omit<SimulacionApuesta, 'apuestas' | 'paginacion' | 'linea'> & {
  linea: NonNullable<SimulacionApuesta['linea']>
}

export type SimulacionApuestasPagina = {
  apuestas: ApuestaSimulada[]
  paginacion: NonNullable<SimulacionApuesta['paginacion']>
}

export type SimulacionApuestasParams = {
  pagina: number
  porPagina: number
  q?: string
  desde?: string
  hasta?: string
  fixtureId?: number
}

/** Una fila de la ventaja por fuerza: cuánto NO gana con 1 o 2+ de ventaja al descanso (0-1). */
export interface VentajaPorFuerza {
  prob: number
  tramo: string
  noGanaCon1: number
  noGanaCon2: number
}

/** En quién desconfiar (10/11/2026, docs/revisiones/ESTUDIO_ECHADOS_2026-11.md). */
export interface DesconfianzaParte {
  elegido: Resultado1x2
  alerta: AlertaConfianza
  burbujaElegido: { signo: string | null; partidos: number | null; riesgo: string | null } | null
  descarte: { resultado: Resultado1x2; nuestra: number; casa: number | null }
  dobleOportunidad: { texto: string; seleccion: Resultado1x2[]; nuestra: number; casa: number | null; resaltar: boolean } | null
  ventajaPorFuerza: Partial<Record<'a' | 'b', VentajaPorFuerza | null>>
  fuenteVentaja: string
  paraElAnalista: string
  nota: string
}
