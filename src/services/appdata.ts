// Adaptadores DTO → formas internas de la UI. Las pantallas consumen SIEMPRE
// estas funciones (que hablan el contrato de docs/openapi.yaml vía
// getDataSource()); en modo mock los datos salen del motor local y son
// idénticos a los de antes, en modo http salen del backend real.
import type { BurbujasEquipoDTO, LecturaListaPartido, LigasAnalizadasDTO, MarcaCoworkDTO, SemaforoElegido } from '../api/types'
import type {
  AnalisisPrepartidoDTO,
  AnalisisRegistroDTO,
  ConstanteCuotaDTO,
  ConstantesDTO,
  EquipoDTO,
  EquipoStatsDTO,
  EslabonDtpDTO,
  FichaPartidoDTO,
  FixtureDTO,
  FixtureLiveDTO,
  CargaDespensaDTO,
  CargaDespensaResultadoDTO,
  GeneracionEfeDTO,
  LigaDTO,
  PartidoCalendarioDTO,
  PlantillaDTO,
  ParteCoworkDTO,
  PreflightEfeDTO,
  XiLadoDTO,
  PrediccionDTO,
  StandingRowDTO,
} from '../api/types'
import { TEAMS } from '../data'
import type { Match, Team } from '../data/types'
import type { KSnapshot } from '../motor/types'
import { getDataSource, NUM_TEAM, TEAM_NUM } from './datasource'
import { sequiaMargen } from '../lib/kview'

// ── registro dinámico de equipos ───────────────────────────────────────────
// La estética (color del escudo) y las stats de temporada no viajan en el
// contrato: para equipos desconocidos (modo http) se registra una entrada
// visual con color determinista y stats neutras hasta que exista un endpoint
// /equipos/{id}/stats en el backend.
const PALETTE = ['#5B8DEF', '#2FBE6E', '#E6B450', '#E5484D', '#8E6FE0', '#00954C', '#D9001B', '#132257', '#8E1F2F', '#034694']

function hashCode(s: string): number {
  let h = 0
  for (const c of s) h = (Math.imul(h, 31) + c.charCodeAt(0)) | 0
  return Math.abs(h)
}

/** Garantiza que el equipo del DTO existe en el registro visual; devuelve su clave interna. */
export function ensureTeam(dto: EquipoDTO): string {
  const known = NUM_TEAM[dto.id]
  if (known) {
    if (dto.logo && !TEAMS[known].logo) TEAMS[known].logo = dto.logo
    return known
  }
  const key = 't' + dto.id
  if (!TEAMS[key]) {
    const neutral: Team = {
      name: dto.nombre,
      short: dto.abreviatura || dto.nombre.slice(0, 3).toUpperCase(),
      color: PALETTE[hashCode(dto.nombre) % PALETTE.length],
      fg: '#fff',
      logo: dto.logo ?? null,
      pts: 50,
      pos: 10,
      form: ['D', 'D', 'D', 'D', 'D'],
      gf: 1.4,
      gc: 1.4,
      xg: 1.4,
      poss: 50,
      sot: 4.5,
      corn: 5,
    }
    TEAMS[key] = neutral
    TEAM_NUM[key] = dto.id
    NUM_TEAM[dto.id] = key
  }
  return key
}

const LK_BY_LIGA_ID: Record<number, string> = { 140: 'laliga', 39: 'premier', 135: 'seriea' }

// ── fixtures ────────────────────────────────────────────────────────────────
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
const pad2 = (n: number) => String(n).padStart(2, '0')

/** Etiqueta relativa del día en hora local: Hoy / Ayer / Mañana / "5 jul" / "5 jul 2025". */
export function etiquetaFecha(d: Date, hoy = new Date()): string {
  const dias = Math.round(
    (new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() -
      new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate()).getTime()) /
      86_400_000,
  )
  if (dias === 0) return 'Hoy'
  if (dias === -1) return 'Ayer'
  if (dias === 1) return 'Mañana'
  const base = `${d.getDate()} ${MESES[d.getMonth()]}`
  return d.getFullYear() === hoy.getFullYear() ? base : `${base} ${d.getFullYear()}`
}

export function fixtureToMatch(f: FixtureDTO): Match {
  const home = ensureTeam(f.local)
  const away = ensureTeam(f.visitante)
  // el contrato entrega fecha ISO-8601 UTC (Z); la UI muestra hora local
  const fecha = new Date(f.fecha)
  const hora = `${pad2(fecha.getHours())}:${pad2(fecha.getMinutes())}`
  const dia = etiquetaFecha(fecha)
  const live = f.estado === 'en_vivo'
  const fin = f.estado === 'finalizado'
  return {
    id: 'm' + f.id,
    home,
    away,
    comp: f.liga.split(' · ')[0],
    league: f.liga,
    date: live ? `${dia} · en juego` : fin ? dia : `${dia} · ${hora}`,
    venue: f.estadio ?? '',
    lk: LK_BY_LIGA_ID[f.ligaId] ?? String(f.ligaId),
    ligaId: f.ligaId,
    ligaLogo: f.ligaLogo ?? null,
    ligaBandera: f.ligaBandera ?? null,
    ligaPais: f.ligaPais ?? null,
    // finalizado sin goles = walkover/adjudicado (AWD/WO): no inventar un 0-0
    score: f.golesLocal == null || f.golesVisitante == null ? (fin ? '—' : '0 - 0') : `${f.golesLocal} - ${f.golesVisitante}`,
    status: live ? 'live' : fin ? 'fin' : 'sched',
    min: live ? `${f.minuto ?? ''}'` : fin ? '' : hora,
  }
}

const localDateStr = (d: Date) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`

/** Partidos de un día LOCAL (yyyy-mm-dd) en orden cronológico.
 *  El backend filtra por día UTC, así que un día local abarca dos días UTC
 *  (p. ej. en UTC-5 un partido a las 21:00 cae en el día UTC siguiente):
 *  se pide también el día vecino y se recorta por fecha local. */
export async function loadMatches(fecha: string): Promise<Match[]> {
  const ds = getDataSource()
  const base = new Date(fecha + 'T12:00:00')
  const offMin = base.getTimezoneOffset() // >0 al oeste de UTC, <0 al este
  // tope 500 del contrato: con amistosos globales un día pasa de 200 partidos
  const pedidos = [ds.fixtures({ fecha, limit: 500 })]
  if (offMin !== 0) {
    const vecino = new Date(base)
    vecino.setDate(base.getDate() + (offMin > 0 ? 1 : -1))
    pedidos.push(ds.fixtures({ fecha: localDateStr(vecino), limit: 500 }))
  }
  const lotes = await Promise.all(pedidos)
  const vistos = new Set<number>()
  return lotes
    .flat()
    .filter((f) => !vistos.has(f.id) && vistos.add(f.id) && localDateStr(new Date(f.fecha)) === fecha)
    .sort((a, b) => a.fecha.localeCompare(b.fecha))
    .map(fixtureToMatch)
}

export const fixtureNum = (matchId: string) => parseInt(matchId.slice(1), 10)

/** El semáforo del elegido de estos partidos (11/11/2026): fixtureId → semáforo. */
export async function loadSemaforos(matchIds: string[]): Promise<Record<number, SemaforoElegido>> {
  return getDataSource().semaforo(matchIds.map(fixtureNum))
}

/** La lectura de la tarjeta en Partidos (13/11/2026): fixtureId → DESCONFIAR + marcadores más probables. */
export async function loadListaPartidos(matchIds: string[]): Promise<Record<number, LecturaListaPartido>> {
  return getDataSource().listaPartidos(matchIds.map(fixtureNum))
}

/** Las ligas que analizamos normalmente (13/11/2026): ids con parte en los últimos `dias`. */
export async function loadLigasAnalizadas(dias?: number): Promise<LigasAnalizadasDTO> {
  return getDataSource().ligasAnalizadas(dias)
}

/** ¿Cuáles de estos partidos ya tienen parte de Cowork? fixtureId → marca. */
export async function loadMarcasCowork(matchIds: string[]): Promise<Record<number, MarcaCoworkDTO>> {
  const r = await getDataSource().marcasCowork(matchIds.map(fixtureNum))
  const out: Record<number, MarcaCoworkDTO> = {}
  for (const [k, v] of Object.entries(r.partes)) out[Number(k)] = v
  return out
}

// ── burbujas: constantes + niveles → snapshots del motor ───────────────────
export interface BurbujasData {
  snaps: KSnapshot[]
  level: number
  bin: number
  binLabel: string
}

function constantesToSnap(c: ConstantesDTO, idx: number): KSnapshot {
  const rivalKey =
    NUM_TEAM[c.rivalId] ??
    ensureTeam({ id: c.rivalId, nombre: c.rivalNombre, abreviatura: c.rivalNombre.slice(0, 3).toUpperCase() })
  return {
    fixtureId: c.fixtureId,
    t: idx,
    fecha: c.fecha, // solo para tooltips: cuándo ocurrió el punto
    rival: rivalKey,
    isLocal: c.condicion === 'Local',
    gf: c.golesFavor,
    ga: c.golesContra,
    rivalLevel: c.nivelRival,
    q: { ...c.q },
    k: {
      pos: c.k.positivo,
      neg: c.k.negativo,
      posLocal: c.k.positivoLocal,
      negLocal: c.k.negativoLocal,
      posVisita: c.k.positivoVisita,
      negVisita: c.k.negativoVisita,
      gA: c.k.golesAnotado,
      gR: c.k.golesRecibido,
      gLA: c.k.golesLocalAnotado,
      gLR: c.k.golesLocalRecibido,
      gVA: c.k.golesVisitaAnotado,
      gVR: c.k.golesVisitaRecibido,
      dc: c.k.dc,
      dcLocal: c.k.dcLocal,
      dcVisita: c.k.dcVisita,
      vic1: c.k.vic1, vic1Local: c.k.vic1Local, vic1Visita: c.k.vic1Visita,
      vic2: c.k.vic2, vic2Local: c.k.vic2Local, vic2Visita: c.k.vic2Visita,
      vic3: c.k.vic3, vic3Local: c.k.vic3Local, vic3Visita: c.k.vic3Visita,
      der1: c.k.der1, der1Local: c.k.der1Local, der1Visita: c.k.der1Visita,
      der2: c.k.der2, der2Local: c.k.der2Local, der2Visita: c.k.der2Visita,
      der3: c.k.der3, der3Local: c.k.der3Local, der3Visita: c.k.der3Visita,
    },
    esInternacional: c.esInternacional,
    fused: { ...c.fusion },
  }
}

export async function loadBurbujas(teamKey: string, antesDeMatch?: string): Promise<BurbujasData | null> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return null
  const ds = getDataSource()
  // vista «al día del partido»: para un partido ya jugado, la historia se
  // corta antes de él — releer el análisis de ese día sin el resultado a la vista
  const antesDe = antesDeMatch ? fixtureNum(antesDeMatch) : undefined
  // 500 = tope del contrato; cubre la historia completa de prácticamente todos
  // los equipos. La ventana visible (20/50/Todo) se recorta luego en la gráfica.
  const [constantes, niveles] = await Promise.all([ds.constantes(equipoId, 500, antesDe), ds.niveles(equipoId, 1, antesDe)])
  const snapsMotor = constantes
    .slice()
    .reverse() // el contrato entrega desc por fecha; la UI trabaja cronológico
    .map((c, i) => constantesToSnap(c, i))
  // las familias de margen se ven como burbujas de sequía (kview.sequiaMargen)
  const snaps = sequiaMargen(snapsMotor)
  const nv = niveles[0]
  return {
    snaps,
    level: nv ? nv.nivel : 0.5,
    bin: nv ? nv.bin : 0,
    binLabel: nv ? nv.binEtiqueta : 'Sin datos',
  }
}

/** k_cuota (§3.8): rachas de suma de cuota 1X2 (solo 2026, datos reales). */
export async function loadConstantesCuota(teamKey: string): Promise<ConstanteCuotaDTO[]> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return []
  return getDataSource().constantesCuota(equipoId)
}

/** Apuesta que SALIÓ en un partido pasado del equipo: lo que ocurrió en cada
 *  mercado (1X2, Más/Menos 2.5, Ambos marcan) y la cuota prepartido que
 *  pagaba. cuota = null cuando la ingesta no capturó ese mercado: se muestra
 *  "sin cuota registrada", jamás un número inventado. */
export interface MercadoSalida {
  /** Qué ocurrió ('Más de 2.5', 'Sí'…); null si no hay marcador para saberlo. */
  salida: string | null
  cuota: number | null
}

export interface ApuestaSalida {
  fixtureId: number
  fecha: string
  condicion: 'Local' | 'Visita'
  /** Rival y marcador vienen del cruce con /constantes; null si no casan. */
  rival: string | null
  marcador: string | null // goles del equipo - goles del rival
  resultado: 1 | 0 | -1
  cuotaSalida: number | null
  /** Más/Menos 2.5 y Ambos marcan: salida real + cuota capturada. */
  ou: MercadoSalida
  btts: MercadoSalida
  /** Doble oportunidad: las DOS combinaciones que salieron (p. ej. gana el
   *  local → 1X y 12), cada una con su cuota capturada (null = sin cuota). */
  dc: { sel: string; cuota: number | null }[]
}

/** Últimos `n` partidos TERMINADOS del equipo con la cuota de lo que salió
 *  (más reciente primero). Cruza /constantes-cuota (cuotas 1X2 + resultado,
 *  solo datos reales) con /constantes (rival y marcador) por fixtureId, y
 *  pide /cuotas de cada fixture para los mercados O/U 2.5 y BTTS. */
export async function loadApuestasSalidas(teamKey: string, n = 3): Promise<ApuestaSalida[]> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return []
  const ds = getDataSource()
  const [cuotas, constantes] = await Promise.all([
    ds.constantesCuota(equipoId),
    ds.constantes(equipoId, 500),
  ])
  if (!cuotas.length) return []
  const meta = new Map(constantes.map((c) => [c.fixtureId, c]))
  const ultimos = cuotas.slice(-n).reverse() // el contrato entrega asc por fecha
  // cuotas por fixture (O/U 2.5 y BTTS): un fixture sin cuotas guardadas no
  // rompe la lista — ese mercado sale como "sin cuota registrada"
  const tablas = await Promise.all(
    ultimos.map((r) => ds.cuotas(r.fixtureId).catch(() => [])),
  )
  return ultimos.map((r, i) => {
    const c = meta.get(r.fixtureId)
    const odd = (mercado: string, sel: string) =>
      tablas[i].find((q) => q.mercado === mercado && q.seleccion === sel)?.cuota ?? null
    const total = c ? c.golesFavor + c.golesContra : null
    const ambos = c ? c.golesFavor > 0 && c.golesContra > 0 : null
    // resultado del PARTIDO (no del equipo): 1 ganó local · 0 empate · -1 ganó visita
    const resMatch = r.esLocal ? r.resultado : -r.resultado
    const dcKeys = resMatch === 1 ? ['1X', '12'] : resMatch === 0 ? ['1X', 'X2'] : ['12', 'X2']
    return {
      fixtureId: r.fixtureId,
      fecha: r.fecha,
      condicion: r.esLocal ? 'Local' : 'Visita',
      rival: c?.rivalNombre ?? null,
      marcador: c ? `${c.golesFavor}-${c.golesContra}` : null,
      resultado: r.resultado,
      cuotaSalida: r.resultado === 1 ? r.cuota.victoria : r.resultado === 0 ? r.cuota.empate : r.cuota.derrota,
      ou: total == null
        ? { salida: null, cuota: null }
        : { salida: total > 2.5 ? 'Más de 2.5' : 'Menos de 2.5', cuota: odd('ou', total > 2.5 ? 'O' : 'U') },
      btts: ambos == null
        ? { salida: null, cuota: null }
        : { salida: ambos ? 'Sí' : 'No', cuota: odd('btts', ambos ? 'Y' : 'N') },
      dc: dcKeys.map((sel) => ({ sel, cuota: odd('dc', sel) })),
    }
  })
}

// ── cuotas: tabla base { mercado → { selección → cuota } } ──────────────────
export type OddsTable = Record<string, Record<string, number>>

export async function loadCuotasBase(matchId: string): Promise<OddsTable> {
  const rows = await getDataSource().cuotas(fixtureNum(matchId))
  const out: OddsTable = {}
  for (const r of rows) {
    ;(out[r.mercado] = out[r.mercado] ?? {})[r.seleccion] = r.cuota
  }
  return out
}

/** Comparador { mercado → { selección → [{casa, cuota, mejor}] cuota desc } }.
 *  La diferencia de decimales entre casas dice dónde paga más ese acierto.
 *  Falla suave: sin datos devuelve {} y la sección no se pinta. */
export interface CuotaCasaUI {
  casa: string
  cuota: number
  mejor: boolean
}
export type OddsCasasTable = Record<string, Record<string, CuotaCasaUI[]>>

export async function loadCuotasCasas(matchId: string): Promise<OddsCasasTable> {
  const out: OddsCasasTable = {}
  try {
    const rows = await getDataSource().cuotasCasas(fixtureNum(matchId))
    for (const r of rows) {
      const mk = (out[r.mercado] = out[r.mercado] ?? {})
      ;(mk[r.seleccion] = mk[r.seleccion] ?? []).push({ casa: r.casa, cuota: r.cuota, mejor: r.mejor })
    }
  } catch {
    /* opcional para pintar: los errores reales ya los reporta /cuotas */
  }
  return out
}

/** Historial prepartido { mercado → { selección → [cuotas asc por captura] } }
 *  más las fechas de captura alineadas índice a índice (para el tooltip de la
 *  gráfica). Falla suave: sin historial (DB vieja o error) devuelve tablas
 *  vacías y la gráfica cae a la deriva sintética de siempre. */
export type OddsHistTable = Record<string, Record<string, number[]>>
export type OddsHistFechas = Record<string, Record<string, string[]>>
export interface HistorialCuotas {
  cuotas: OddsHistTable
  fechas: OddsHistFechas
}

export async function loadCuotasHistorial(matchId: string, casa?: string | null): Promise<HistorialCuotas> {
  const cuotas: OddsHistTable = {}
  const fechas: OddsHistFechas = {}
  try {
    const rows = await getDataSource().cuotasHistorial(fixtureNum(matchId), casa)
    for (const r of rows) {
      const mk = (cuotas[r.mercado] = cuotas[r.mercado] ?? {})
      ;(mk[r.seleccion] = mk[r.seleccion] ?? []).push(r.cuota)
      const mf = (fechas[r.mercado] = fechas[r.mercado] ?? {})
      ;(mf[r.seleccion] = mf[r.seleccion] ?? []).push(r.capturadoEn)
    }
  } catch {
    /* opcional para pintar: los errores reales ya los reporta /cuotas */
  }
  return { cuotas, fechas }
}

/** Casas de referencia con historial propio para el fixture ([] si no hay). */
export async function loadFuentesHistorial(matchId: string): Promise<string[]> {
  try {
    return await getDataSource().cuotasHistorialFuentes(fixtureNum(matchId))
  } catch {
    return [] // DB vieja o error: solo queda la media, sin chips extra
  }
}

/** En vivo real (fase 3): marcador, minuto y cuotas en juego del backend. */
export function loadFixtureLive(matchId: string): Promise<FixtureLiveDTO> {
  return getDataSource().fixtureLive(fixtureNum(matchId))
}

/** Marca/desmarca el partido como VIP ("sí o sí, aunque cueste"). */
export function marcarPartidoVip(matchId: string, activo: boolean) {
  return getDataSource().marcarVip(fixtureNum(matchId), activo)
}

/** Refresco forzado del marcador de una liga (el ⟳ de Partidos). */
export function refrescarLiga(ligaId: number) {
  return getDataSource().refrescarLiga(ligaId)
}

/** Ficha del partido (plantillas + táctica). La ingesta en vivo captura el XI
 *  confirmado ~1 h antes del saque; en cuanto existe, `tactica.alineaciones`
 *  llega aquí y el análisis (EFE/DTP/skills) puede completarse. */
export function loadFichaPartido(matchId: string): Promise<FichaPartidoDTO> {
  return getDataSource().fichaPartido(fixtureNum(matchId))
}

// ── análisis EFE+DTP (backend/analisis/) ────────────────────────────────────

/** Análisis emitidos para el partido (lectura pura; [] si no hay). */
export function loadAnalisisPartido(matchId: string): Promise<AnalisisRegistroDTO[]> {
  return getDataSource().analisisPartido(fixtureNum(matchId))
}

/** Lanza el análisis EFE (respuesta inmediata; el trabajo corre en el servidor).
 *  `forzar` = regenerar: descarta el guardado y emite uno nuevo. */
export function generarAnalisisEfe(matchId: string, forzar = false, permitirFrio = false): Promise<GeneracionEfeDTO> {
  return getDataSource().generarEfe(fixtureNum(matchId), forzar, permitirFrio)
}

/** Carga manual de la despensa: investigación hecha gratis en el Claude de
 *  escritorio (docs/DESPENSA_DESKTOP.md) — el próximo EFE no busca en la web. */
export function cargarDespensa(payload: CargaDespensaDTO): Promise<CargaDespensaResultadoDTO> {
  return getDataSource().cargarDespensa(payload)
}

/** Qué va a costar el EFE ANTES de generarlo: de dónde sale cada dato, cuántas
 *  búsquedas web va a disparar y el rango de costo. No gasta nada. */
export function preflightEfe(matchId: string): Promise<PreflightEfeDTO> {
  return getDataSource().preflightEfe(fixtureNum(matchId))
}

/** Sondeo del trabajo de análisis EFE (listo / generando / error / nada). */
export function estadoAnalisisEfe(matchId: string): Promise<GeneracionEfeDTO> {
  return getDataSource().estadoEfe(fixtureNum(matchId))
}

/** Lanza el timeline comparativo (mismo patrón asíncrono que el EFE). */
export function generarTimeline(matchId: string, forzar = false): Promise<GeneracionEfeDTO> {
  return getDataSource().generarTimeline(fixtureNum(matchId), forzar)
}

/** Sondeo del trabajo de timeline. */
export function estadoTimeline(matchId: string): Promise<GeneracionEfeDTO> {
  return getDataSource().estadoTimeline(fixtureNum(matchId))
}

// ── predicción (§5) y análisis pre-partido ──────────────────────────────────
export function loadPrediccion(matchId: string): Promise<PrediccionDTO> {
  return getDataSource().prediccion(fixtureNum(matchId))
}

export function loadAnalisis(matchId: string): Promise<AnalisisPrepartidoDTO> {
  return getDataSource().analisisPrepartido(fixtureNum(matchId))
}

// ── buscador de equipos y página de equipo ──────────────────────────────────
export async function searchTeams(q: string): Promise<EquipoDTO[]> {
  return getDataSource().buscarEquipos(q)
}

/** Historia de fixtures de un equipo mapeada a Match internos. */
export async function loadTeamFixtures(teamKey: string): Promise<Match[]> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return []
  const fx = await getDataSource().fixtures({ equipoId, limit: 60 })
  return fx.map(fixtureToMatch)
}

// ── calendario SAD: próximos partidos con el mapa de rivales ────────────────
// El mismo calendario que lee el EFE (bloque G), calculado por el backend sin
// gastar un token. La UI le añade el bin del rival, que ya sale del motor.
export interface PartidoCalendarioUI extends PartidoCalendarioDTO {
  /** dd/mm para la columna de fecha */
  fechaCorta: string
  bin: number
  binEtiqueta: string
}

/** La historia escrita del equipo por su especialista; null si el equipo no tiene. */
export async function loadHistoriaEquipo(teamKey: string) {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return null
  const h = await getDataSource().historiaEquipo(equipoId)
  return h.especialista ? h : null
}

export async function loadCalendarioSad(teamKey: string, n = 4): Promise<PartidoCalendarioUI[]> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return []
  const ds = getDataSource()
  const cal = await ds.calendario(equipoId, n)
  return Promise.all(
    cal.map(async (c) => {
      const nv = (await ds.niveles(c.rivalId, 1))[0]
      const [y, mm, dd] = c.fecha.split('-')
      return {
        ...c,
        fechaCorta: dd && mm ? `${dd}/${mm}` : y,
        bin: nv ? nv.bin : 0,
        binEtiqueta: nv ? nv.binEtiqueta : 'Sin datos',
      }
    }),
  )
}

// ── enfrentamientos directos (card H2H de Estadísticas) ─────────────────────
export interface H2HData {
  home: number
  draw: number
  away: number
  /** localHoyEnCasa: en ese cruce, ¿el local de HOY jugó en casa? (P6) */
  last: { when: string; match: string; score: string; color: string; localHoyEnCasa: boolean }[]
}

/** H2H real vía /fixtures?equipoId&rivalId; contadores desde la perspectiva
 *  del local del partido actual. null si algún equipo no está en el contrato. */
export async function loadH2H(m: Match): Promise<H2HData | null> {
  const homeId = TEAM_NUM[m.home]
  const awayId = TEAM_NUM[m.away]
  if (homeId == null || awayId == null) return null
  const fx = await getDataSource().fixtures({ equipoId: homeId, rivalId: awayId, estado: 'finalizado', limit: 12 })
  // finalizado sin goles = walkover/adjudicado: fuera del H2H (mismo criterio que fixtureToMatch)
  const jugados = fx.filter((f) => f.golesLocal != null && f.golesVisitante != null).slice(0, 6)
  const out: H2HData = { home: 0, draw: 0, away: 0, last: [] }
  for (const f of jugados) {
    const gHome = f.local.id === homeId ? f.golesLocal! : f.golesVisitante!
    const gAway = f.local.id === homeId ? f.golesVisitante! : f.golesLocal!
    if (gHome > gAway) out.home++
    else if (gHome < gAway) out.away++
    else out.draw++
    const d = new Date(f.fecha)
    out.last.push({
      when: `${d.getDate()} ${MESES[d.getMonth()]} ${String(d.getFullYear()).slice(2)}`,
      match: `${f.local.abreviatura} vs ${f.visitante.abreviatura}`,
      score: `${f.golesLocal} - ${f.golesVisitante}`,
      color: gHome > gAway ? 'var(--up)' : gHome < gAway ? 'var(--down)' : 'var(--t2)',
      localHoyEnCasa: f.local.id === homeId,
    })
  }
  return out
}

export async function loadTeamStats(teamKey: string): Promise<EquipoStatsDTO | null> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return null
  return getDataSource().equipoStats(equipoId)
}

/** Plantilla con indicadores de jugadores (docs/JUGADORES.md); null si el
 *  equipo no está registrado. Con jugadores=[] la UI dice "sin capturar". */
export async function loadPlantilla(teamKey: string): Promise<PlantillaDTO | null> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return null
  return getDataSource().plantilla(equipoId)
}

/** Reventón de la burbuja (docs/REVENTON.md): cuándo la K de resultado del
 *  equipo suele volver a cero, calculado de su propia historia. Guía con sus
 *  motivos, no probabilidad; 0 tokens. */
export async function loadReventon(teamKey: string, antesDeMatch?: string): Promise<BurbujasEquipoDTO | null> {
  const equipoId = TEAM_NUM[teamKey]
  if (equipoId == null) return null
  return getDataSource().burbujas(equipoId, antesDeMatch ? fixtureNum(antesDeMatch) : undefined)
}

/** DTP del partido visto desde un equipo (docs/efe-dtp/DTP_DISENO.md). */
export function generarDtp(matchId: string, teamKey: string, forzar = false): Promise<GeneracionEfeDTO> {
  return getDataSource().generarDtp(fixtureNum(matchId), TEAM_NUM[teamKey], forzar)
}

export function estadoDtp(matchId: string, teamKey: string): Promise<GeneracionEfeDTO> {
  return getDataSource().estadoDtp(fixtureNum(matchId), TEAM_NUM[teamKey])
}

/** La película del equipo: cadena de pronóstico → veredicto → lección. */
export function loadCadena(teamKey: string, limit?: number): Promise<EslabonDtpDTO[]> {
  const id = TEAM_NUM[teamKey]
  return id == null ? Promise.resolve([]) : getDataSource().cadena(id, limit)
}

// ── estadísticas de temporada + tabla de posiciones ─────────────────────────
export interface EstadisticasData {
  home: EquipoStatsDTO
  away: EquipoStatsDTO
  /** Tabla del AÑO: de aquí salen las posiciones (#N) que se pintan junto a
   *  cada equipo. La clasificación con sus fases la pide TablaPosiciones. */
  tabla: StandingRowDTO[]
  /** Fases de la liga (Apertura/Clausura/…) para los botones de la tabla. */
  ligaFases: string[]
  /** `Liga.faseTabla`: de qué fase sale la tabla sin fase (torneo internacional). */
  ligaFaseTabla: string | null
}

export async function loadEstadisticas(m: Match): Promise<EstadisticasData> {
  const ds = getDataSource()
  const homeId = TEAM_NUM[m.home]
  const awayId = TEAM_NUM[m.away]
  const [home, away, tabla, meta] = await Promise.all([
    ds.equipoStats(homeId),
    ds.equipoStats(awayId),
    m.ligaId != null ? ds.standings(m.ligaId) : Promise.resolve([]),
    m.ligaId != null ? ds.liga(m.ligaId).catch(() => null) : Promise.resolve(null),
  ])
  return { home, away, tabla, ligaFases: meta?.fases ?? [], ligaFaseTabla: meta?.faseTabla ?? null }
}

// ── página de liga: metadatos + clasificación + partidos ────────────────────
export interface LigaData {
  meta: LigaDTO | null
  proximos: Match[]
  recientes: Match[]
}

/** `temporada` opcional: sin ella, la más reciente (una pasada no tendrá próximos).
 *  La clasificación NO viaja aquí: la pide TablaPosiciones, que es quien maneja
 *  el selector de fase (Apertura/Clausura/…) y la usa igual en Estadísticas. */
export async function loadLiga(ligaId: number, temporada?: number): Promise<LigaData> {
  const ds = getDataSource()
  const hoy = localDateStr(new Date())
  const [meta, prog, fin] = await Promise.all([
    ds.liga(ligaId, temporada).catch(() => null), // liga sin metadatos (404) no bloquea la página
    ds.fixtures({ ligaId, temporada, estado: 'programado', desde: hoy, orden: 'asc', limit: 10 }),
    ds.fixtures({ ligaId, temporada, estado: 'finalizado', limit: 10 }),
  ])
  return {
    meta,
    proximos: prog.map(fixtureToMatch),
    recientes: fin.map(fixtureToMatch), // el contrato entrega desc: más reciente primero
  }
}

// ── parte de Cowork (docs/COWORK.md) ────────────────────────────────────────
// El camino barato: el análisis ya está escrito y depositado; la pantalla solo
// lo lee. Y cuando aparece el once, el bloque F se cierra en el backend con
// aritmética — ni un token.

/** El parte de este partido, o null si Cowork todavía no lo depositó. */
export function loadParteCowork(matchId: string): Promise<ParteCoworkDTO | null> {
  return getDataSource().parteCowork(fixtureNum(matchId))
}

/** Manda el once (a mano o desde la ficha ya ingestada) y devuelve el parte
 *  recalculado: IP, reducción por zona, F3 y F4 al instante y gratis. */
export function resolverXiParte(
  matchId: string,
  body: { a?: XiLadoDTO; b?: XiLadoDTO; desdeFicha?: boolean },
): Promise<ParteCoworkDTO> {
  return getDataSource().resolverXi(fixtureNum(matchId), body)
}
