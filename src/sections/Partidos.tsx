import { useEffect, useRef, useState } from 'react'
import { CONFIG } from '../config'
import { TEAMS } from '../data'
import { fixtureNum, loadLigasAnalizadas, loadListaPartidos, loadMarcasCowork, loadSemaforos, refrescarLiga } from '../services/appdata'
import { COLOR_TRAMO, SEL_CORTA, SEL_LARGA } from '../lib/confianza'
import type { LecturaListaPartido, MarcaCoworkDTO, SemaforoElegido } from '../api/types'
import { SemaforoChip } from '../components/SemaforoChip'
import { AnalistaChip, ConclusionChip, DesconfiarChip, MarcadoresProbables } from '../components/LecturaListaChips'
import type { Match, MatchStatus } from '../data/types'
import { LatidoCowork } from '../components/LatidoCowork'
import { RevisorDiario } from '../components/RevisorDiario'
import { DecisionesPendientes } from '../components/DecisionesPendientes'
import { TeamBadge } from '../components/TeamBadge'
import { TeamSearch } from '../components/TeamSearch'
import type { SadStore } from '../store'

interface Props {
  store: SadStore
  matches: Match[]
  loading: boolean
  error: string | null
  reload: () => void
  isMobile: boolean
}

type Filtro = 'todos' | MatchStatus

const DIAS = ['DOM', 'LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB']
const dd = (n: number) => String(n).padStart(2, '0')
const isoDia = (d: Date) => `${d.getFullYear()}-${dd(d.getMonth() + 1)}-${dd(d.getDate())}`

/** Chips de día estilo BeSoccer: hoy ± 3 con AYER/HOY/MAÑANA. */
function diasBarra(fechaSel: string): { value: string; label: string }[] {
  const hoy = new Date()
  const chips = []
  for (let rel = -3; rel <= 3; rel++) {
    const d = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() + rel)
    const label = rel === 0 ? 'HOY' : rel === -1 ? 'AYER' : rel === 1 ? 'MAÑANA' : `${DIAS[d.getDay()]} ${dd(d.getDate())}`
    chips.push({ value: isoDia(d), label })
  }
  if (!chips.some((c) => c.value === fechaSel)) {
    const d = new Date(fechaSel + 'T12:00:00')
    const chip = { value: fechaSel, label: `${DIAS[d.getDay()]} ${dd(d.getDate())}/${dd(d.getMonth() + 1)}` }
    if (fechaSel < chips[0].value) chips.unshift(chip)
    else chips.push(chip)
  }
  return chips
}

// preferencias de ligas (favoritas ancladas arriba / minimizadas), en localStorage
function leerLS(clave: string): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(clave) ?? '[]')
    return Array.isArray(v) ? v.map(String) : []
  } catch {
    return []
  }
}
function guardarLS(clave: string, v: string[]) {
  try { localStorage.setItem(clave, JSON.stringify(v)) } catch { /* modo privado */ }
}

/** Pantalla inicial: los partidos del día elegido, agrupados por competición. */
/** La marca de Cowork al costado del partido. Tres estados y nada más: el
 *  parte está (esperando once), el once ya cerró, o el caso ya tiene
 *  veredicto. Sin parte no se pinta nada. En escritorio ocupa un hueco fijo
 *  que todas las filas reservan (con marca o sin ella) para que el marcador
 *  no se corra; en móvil es solo un punto flotando en la esquina de la
 *  tarjeta, sin quitarle ancho a los nombres. */
function MarcaCowork({ marca, isMobile }: { marca?: MarcaCoworkDTO; isMobile: boolean }) {
  if (!marca) return null
  const [color, txt, title] = marca.conVeredicto
    ? ['var(--up)', 'ANALIZADO · VEREDICTO', 'Parte de Cowork depositado y caso cerrado con veredicto']
    : marca.onceCerrado
      ? ['var(--accent)', 'ANALIZADO', 'Parte de Cowork depositado, once cerrado']
      : ['var(--mark)', 'ANALIZADO · SIN ONCE', 'Parte de Cowork depositado; el bloque F espera el once']
  if (isMobile) {
    return <span title={title} style={{ position: 'absolute', top: 7, right: 7, width: 7, height: 7, borderRadius: '50%', background: color }}></span>
  }
  return (
    <span title={title} style={{ display: 'flex', alignItems: 'center', gap: 5, flexShrink: 0, padding: '2px 7px', borderRadius: 6, background: `color-mix(in oklch, ${color}, transparent 86%)`, font: '700 8.5px var(--mono)', color, letterSpacing: '.3px', whiteSpace: 'nowrap' }}>
      <span style={{ width: 6, height: 6, borderRadius: '50%', background: color, flexShrink: 0 }}></span>
      {txt}
    </span>
  )
}

/** LA CONFIANZA DEL 1X2 DEL PARTE (25/10/2026, pedido del usuario: ver de un
 *  vistazo los mejores). Color por tramo —verde 60+ · azul 50-59 · ámbar
 *  40-49 · gris <40—, el mismo de la tabla de Aprendizaje, donde se ve cuánto
 *  acierta cada tramo; con el partido terminado lleva ✓/✗. */
// el hueco de la izquierda (confianza · semáforo · desconfiar, y debajo los
// marcadores más probables) y su espejo a la derecha (la marca): con el mismo
// ancho el marcador queda en el centro exacto de la tarjeta
const HUECO = 236

function ConfianzaChip({ marca, corta }: { marca?: MarcaCoworkDTO; corta: boolean }) {
  const c = marca?.confianza
  if (!c) return null
  const color = COLOR_TRAMO[c.tramo] ?? 'var(--t3)'
  const res = c.acerto === null ? '' : c.acerto ? ' ✓' : ' ✗'
  return (
    <span title={`El parte dijo ${SEL_LARGA[c.declarado] ?? c.declarado} con ${Math.round(c.probabilidad)} % · tramo ${c.tramo}${c.acerto === null ? '' : c.acerto ? ' · acertó' : ' · falló'}`}
      style={{ display: 'inline-flex', alignItems: 'center', padding: corta ? '1px 5px' : '2px 7px', borderRadius: 6, background: `color-mix(in oklch, ${color}, transparent 84%)`, border: `1px solid color-mix(in oklch, ${color}, transparent 55%)`, font: `700 ${corta ? 8.5 : 9.5}px var(--mono)`, color, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' }}>
      {corta ? SEL_CORTA[c.declarado] : SEL_LARGA[c.declarado]} {Math.round(c.probabilidad)}%{res}
    </span>
  )
}

export function Partidos({ store, matches, loading, error, reload, isMobile }: Props) {
  const { s } = store
  const [filtro, setFiltro] = useState<Filtro>('todos')
  const [texto, setTexto] = useState('')
  const dateRef = useRef<HTMLInputElement>(null)
  // favoritas (ancladas arriba) y minimizadas, por id de liga (o nombre si no hay id)
  const [favoritas, setFavoritas] = useState<string[]>(() => leerLS('sad-ligas-fav'))
  const [minimizadas, setMinimizadas] = useState<string[]>(() => leerLS('sad-ligas-min'))
  // las ligas abiertas DENTRO del desplegable de las que no analizamos (ahí todas
  // arrancan minimizadas)
  const [expandidas, setExpandidas] = useState<string[]>(() => leerLS('sad-ligas-exp'))
  const [restoAbierto, setRestoAbierto] = useState(false)
  const alternar = (lista: string[], setLista: (v: string[]) => void, claveLS: string, k: string) => {
    const nueva = lista.includes(k) ? lista.filter((x) => x !== k) : [...lista, k]
    setLista(nueva)
    guardarLS(claveLS, nueva)
  }
  // refresco forzado por liga. El estado dice la VERDAD de lo que va a pasar:
  // 'nada' cuando el backend responde que no hay partidos sin resultado que
  // refrescar (antes se pintaba un ✓ igual y el usuario esperaba de balde).
  const esHttp = CONFIG.dataSource === 'http'
  type EstadoRefresco = 'pidiendo' | 'pedido' | 'nada' | 'error' | undefined
  const [refrescos, setRefrescos] = useState<Record<number, EstadoRefresco>>({})
  const pedirRefresco = async (ligaId: number) => {
    setRefrescos((r) => ({ ...r, [ligaId]: 'pidiendo' }))
    const limpiar = (ms: number) =>
      setTimeout(() => setRefrescos((r) => ({ ...r, [ligaId]: undefined })), ms)
    try {
      const res = await refrescarLiga(ligaId)
      setRefrescos((r) => ({ ...r, [ligaId]: res.fixtures === 0 ? 'nada' : 'pedido' }))
      limpiar(res.fixtures === 0 ? 4_000 : 90_000)
    } catch {
      setRefrescos((r) => ({ ...r, [ligaId]: 'error' }))
      limpiar(4_000)
    }
  }
  const MARCA_REFRESCO: Record<'pidiendo' | 'pedido' | 'nada' | 'error', { txt: string; color: string; title: string }> = {
    pidiendo: { txt: '…', color: 'var(--t3)', title: 'Pidiendo el refresco…' },
    pedido: { txt: '✓', color: 'var(--up)', title: 'Pedido anotado: el próximo ciclo (~1 min) actualiza los marcadores de esta liga' },
    nada: { txt: '–', color: 'var(--t3)', title: 'No hay partidos sin resultado que refrescar en esta liga (±12 h)' },
    error: { txt: '!', color: 'var(--down)', title: 'No se pudo pedir el refresco — reintenta' },
  }

  // la marca de Cowork al costado de cada partido: ¿ya pasó el análisis? Se
  // pide por los ids del día; sin parte no se pinta nada (una marca en todos
  // los partidos no dice nada), y si la llamada falla la lista sigue igual
  const [marcas, setMarcas] = useState<Record<number, MarcaCoworkDTO>>({})
  const idsDia = matches.map((m) => m.id).join(',')
  useEffect(() => {
    if (!idsDia) { setMarcas({}); return }
    let vivo = true
    loadMarcasCowork(idsDia.split(',')).then((r) => { if (vivo) setMarcas(r) }).catch(() => { /* la marca no rompe la lista */ })
    return () => { vivo = false }
  }, [idsDia])
  // EL SEMÁFORO DEL ELEGIDO (11/11/2026): al lado de la etiqueta del elegido;
  // como la marca, si la llamada falla la lista sigue igual
  const [semaforos, setSemaforos] = useState<Record<number, SemaforoElegido>>({})
  useEffect(() => {
    if (!idsDia) { setSemaforos({}); return }
    let vivo = true
    loadSemaforos(idsDia.split(',')).then((r) => { if (vivo) setSemaforos(r) }).catch(() => { /* el semáforo no rompe la lista */ })
    return () => { vivo = false }
  }, [idsDia])
  // LAS LIGAS QUE ANALIZAMOS (13/11/2026, usuario: «arriba solo las que
  // normalmente analizamos… para no scrollear»): las que tuvieron parte en los
  // últimos 30 días, más las del día que ya tienen uno. Sin la respuesta
  // (cargando o error) no se esconde nada: todo va arriba, como antes.
  const [analizadas, setAnalizadas] = useState<Set<number> | null>(null)
  useEffect(() => {
    let vivo = true
    loadLigasAnalizadas().then((r) => { if (vivo) setAnalizadas(new Set(r.ligas.map((l) => l.ligaId))) }).catch(() => { /* sin la lista, todas arriba */ })
    return () => { vivo = false }
  }, [])
  // DESCONFIAR y los marcadores más probables (13/11/2026): al costado del
  // semáforo; llega aparte porque tarda más (burbuja y goles por partido)
  const [lecturas, setLecturas] = useState<Record<number, LecturaListaPartido>>({})
  useEffect(() => {
    if (!idsDia) { setLecturas({}); return }
    let vivo = true
    loadListaPartidos(idsDia.split(',')).then((r) => { if (vivo) setLecturas(r) }).catch(() => { /* la lectura no rompe la lista */ })
    return () => { vivo = false }
  }, [idsDia])

  const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
  const t = norm(texto.trim())
  const visibles = matches.filter((m) => {
    if (filtro !== 'todos' && m.status !== filtro) return false
    if (!t) return true
    const H = TEAMS[m.home]
    const A = TEAMS[m.away]
    return norm(H?.name ?? '').includes(t) || norm(A?.name ?? '').includes(t)
  })

  // agrupado por ID de liga, no por nombre: la API llama "Copa de la Liga"
  // tanto a la de Perú como a la de Chile y por nombre se mezclaban
  const grupos: { comp: string; pais: string | null; ligaId?: number; img?: string | null; rows: Match[] }[] = []
  for (const m of visibles) {
    const g = grupos.find((x) => (x.ligaId != null && m.ligaId != null ? x.ligaId === m.ligaId : x.comp === m.comp))
    if (g) g.rows.push(m)
    // bandera del país; en copas internacionales (sin bandera) cae al logo del torneo
    else grupos.push({ comp: m.comp, pais: m.ligaPais ?? null, ligaId: m.ligaId, img: m.ligaBandera ?? m.ligaLogo, rows: [m] })
  }
  // torneos homónimos de países distintos: se distinguen con " · País"
  const repetidos = new Set(grupos.filter((g) => grupos.some((o) => o !== g && o.comp === g.comp)).map((g) => g.comp))
  for (const g of grupos) if (repetidos.has(g.comp) && g.pais) g.comp = `${g.comp} · ${g.pais}`

  // favoritas ancladas arriba (orden estable dentro de cada bloque)
  const claveDe = (g: (typeof grupos)[number]) => (g.ligaId != null ? 'id:' + g.ligaId : 'nm:' + g.comp)
  const ordenados = [...grupos].sort((a, b) => Number(favoritas.includes(claveDe(b))) - Number(favoritas.includes(claveDe(a))))
  // arriba: las favoritas, las ligas que analizamos y la que ya tenga parte hoy;
  // el resto, al desplegable. Sin la lista de analizadas, todo arriba.
  const esPrincipal = (g: (typeof grupos)[number]) =>
    !analizadas || favoritas.includes(claveDe(g)) || (g.ligaId != null && analizadas.has(g.ligaId))
    || g.rows.some((m) => marcas[fixtureNum(m.id)])
  const principales = ordenados.filter(esPrincipal)
  const resto = ordenados.filter((g) => !esPrincipal(g))
  const nResto = resto.reduce((n, g) => n + g.rows.length, 0)
  const nRestoVivo = resto.reduce((n, g) => n + g.rows.filter((m) => m.status === 'live').length, 0)
  // buscando un equipo, el desplegable se abre solo: el partido puede estar ahí
  const verResto = restoAbierto || t.length > 0

  const chips: { k: Filtro; label: string }[] = [
    { k: 'todos', label: 'Todos' },
    { k: 'live', label: 'En vivo' },
    { k: 'sched', label: 'Próximos' },
    { k: 'fin', label: 'Pasados' },
  ]
  const nLive = matches.filter((m) => m.status === 'live').length

  // una liga de la lista: la misma tarjeta arriba y en el desplegable. En el
  // desplegable (`resto`) arranca MINIMIZADA y lo que se recuerda es cuál se
  // abrió (sad-ligas-exp), al revés que arriba (sad-ligas-min)
  const pintarGrupo = (grp: (typeof grupos)[number], resto: boolean) => {
      const k = claveDe(grp)
      const fav = favoritas.includes(k)
      const min = resto ? !expandidas.includes(k) && !t : minimizadas.includes(k)
      return (
      <section key={grp.ligaId ?? grp.comp} style={{ marginBottom: min ? 8 : 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '4px 2px 8px' }}>
          <span style={{ width: 5, height: 15, borderRadius: 2, background: fav ? 'var(--mark)' : 'var(--accent)' }}></span>
          {/* el botón del nombre abarca SOLO el nombre (antes con flex:1 se
              tragaba todo el hueco de la fila y un click al aire te metía
              a la página de la liga); el hueco pasa a minimizar/expandir */}
          {grp.ligaId != null ? (
            <button className="sad-hover" onClick={() => store.openLiga(grp.ligaId!)} title={`Ver información de ${grp.comp}`} style={{ display: 'flex', alignItems: 'center', gap: 7, background: 'transparent', border: 0, cursor: 'pointer', padding: '3px 7px', margin: '-3px -7px', borderRadius: 7, textAlign: 'left', flex: '0 1 auto', minWidth: 0 }}>
              {grp.img && <img src={grp.img} alt="" width={16} height={12} style={{ objectFit: 'cover', borderRadius: 2, flexShrink: 0 }} />}
              <span style={{ font: '700 12.5px var(--sans)', color: 'var(--t1)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{grp.comp}</span>
            </button>
          ) : (
            <span style={{ font: '700 12.5px var(--sans)', color: 'var(--t1)', flex: '0 1 auto', minWidth: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{grp.comp}</span>
          )}
          <button
            onClick={() => (resto ? alternar(expandidas, setExpandidas, 'sad-ligas-exp', k) : alternar(minimizadas, setMinimizadas, 'sad-ligas-min', k))}
            title={min ? 'Expandir liga' : 'Minimizar liga'}
            style={{ flex: 1, minWidth: 0, height: 26, background: 'transparent', border: 0, cursor: 'pointer', padding: 0 }}
          ></button>
          <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)' }}>{grp.rows.length}</span>
          {/* refresco forzado del marcador de la liga (lo atiende el
              próximo ciclo en vivo; con el plan muerto, la clave de
              emergencia) — solo con backend real */}
          {esHttp && grp.ligaId != null && (
            <button
              onClick={() => pedirRefresco(grp.ligaId!)}
              title={MARCA_REFRESCO[refrescos[grp.ligaId!] as 'pedido']?.title
                ?? 'Forzar la actualización del marcador de esta liga (la atiende el próximo ciclo en vivo, ~1 minuto)'}
              disabled={!!refrescos[grp.ligaId!]}
              style={{ width: 30, height: 30, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'transparent', border: 0, cursor: refrescos[grp.ligaId!] ? 'default' : 'pointer', padding: 0, borderRadius: 7, flexShrink: 0 }}
            >
              {refrescos[grp.ligaId!]
                ? <span style={{ font: '700 12px var(--mono)', color: MARCA_REFRESCO[refrescos[grp.ligaId!] as 'pedido'].color }}>{MARCA_REFRESCO[refrescos[grp.ligaId!] as 'pedido'].txt}</span>
                : <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 12a9 9 0 1 1-2.6-6.4" /><path d="M21 3v6h-6" /></svg>}
            </button>
          )}
          {/* anclar arriba (favorita) — táctil: 30px de zona de toque */}
          <button
            onClick={() => alternar(favoritas, setFavoritas, 'sad-ligas-fav', k)}
            title={fav ? 'Quitar de favoritas' : 'Anclar arriba'}
            style={{ width: 30, height: 30, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'transparent', border: 0, cursor: 'pointer', padding: 0, borderRadius: 7, flexShrink: 0 }}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill={fav ? 'var(--mark)' : 'none'} stroke={fav ? 'var(--mark)' : 'var(--t3)'} strokeWidth="1.8"><path d="M12 3l2.7 5.6 6.1.8-4.5 4.3 1.1 6.1L12 17.2 6.5 19.9l1.1-6.1L3.1 9.4l6.1-.8z" /></svg>
          </button>
          {/* minimizar / expandir la liga */}
          <button
            onClick={() => (resto ? alternar(expandidas, setExpandidas, 'sad-ligas-exp', k) : alternar(minimizadas, setMinimizadas, 'sad-ligas-min', k))}
            title={min ? 'Expandir liga' : 'Minimizar liga'}
            style={{ width: 30, height: 30, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'transparent', border: 0, cursor: 'pointer', padding: 0, borderRadius: 7, flexShrink: 0 }}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ transform: min ? 'rotate(-90deg)' : 'none', transition: 'transform .15s' }}><path d="M6 9l6 6 6-6" /></svg>
          </button>
        </div>
        {!min && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {grp.rows.map((m) => {
            const H = TEAMS[m.home]
            const A = TEAMS[m.away]
            // en teléfono el nombre va a DOS líneas en vez de cortarse en
            // «Arse…»: a 360 px cada lado tiene ~65 px y ningún nombre entra
            const nombreEq: React.CSSProperties = isMobile
              // break-word y no anywhere: «anywhere» deja que flex encoja el nombre
              // por debajo de la palabra más larga y partía «Tottenha·m» con sitio de sobra
              ? { font: '600 11.5px var(--sans)', color: 'var(--t1)', lineHeight: 1.15, overflow: 'hidden', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflowWrap: 'break-word' }
              : { font: '600 13px var(--sans)', color: 'var(--t1)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }
            const live = m.status === 'live'
            const fin = m.status === 'fin'
            const activo = store.s.matchId === m.id
            return (
              <button
                key={m.id}
                onClick={store.selectMatch(m)}
                style={{ position: 'relative', display: 'flex', alignItems: 'center', gap: isMobile ? 8 : 12, width: '100%', padding: isMobile ? '12px 12px' : '13px 16px', borderRadius: 13, cursor: 'pointer', textAlign: 'left', background: activo ? 'var(--accent-soft)' : 'var(--bg2)', border: `1px solid ${activo ? 'color-mix(in oklch,var(--accent),transparent 55%)' : 'var(--line)'}` }}
              >
                {/* espejo del hueco de la marca (a la derecha): así el marcador
                    queda en el centro exacto de la tarjeta, como antes */}
                {!isMobile && (
                  <span style={{ width: HUECO, flexShrink: 0, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
                    <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                      <ConfianzaChip marca={marcas[fixtureNum(m.id)]} corta={false} />
                      {marcas[fixtureNum(m.id)]?.confianza && <SemaforoChip s={semaforos[fixtureNum(m.id)]} />}
                      {marcas[fixtureNum(m.id)]?.confianza && <DesconfiarChip l={lecturas[fixtureNum(m.id)]} />}
                    </span>
                    <ConclusionChip c={lecturas[fixtureNum(m.id)]?.conclusion} />
                    <AnalistaChip e={lecturas[fixtureNum(m.id)]?.entrar} />
                    <MarcadoresProbables l={lecturas[fixtureNum(m.id)]} n={3} />
                  </span>
                )}
                <span style={{ flex: 1, minWidth: 0, display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: isMobile ? 6 : 10 }}>
                  <span style={{ ...nombreEq, textAlign: 'right' }}>{H?.name ?? m.home}</span>
                  <TeamBadge logo={H?.logo} short={H?.short ?? '?'} color={H?.color ?? 'var(--bg3)'} fg={H?.fg ?? 'var(--t2)'} size={isMobile ? 24 : 28} />
                </span>
                <span style={{ width: isMobile ? 58 : 74, flexShrink: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3 }}>
                  <span style={{ font: `700 ${isMobile ? 15 : 16}px var(--mono)`, color: m.status === 'sched' ? 'var(--t2)' : 'var(--t1)', fontVariantNumeric: 'tabular-nums', lineHeight: 1 }}>
                    {m.status === 'sched' ? m.min : m.score}
                  </span>
                  <span style={{ display: 'flex', alignItems: 'center', gap: 4, font: '700 9px var(--mono)', color: live ? 'var(--down)' : fin ? 'var(--t3)' : 'var(--accent)', letterSpacing: '.3px' }}>
                    {live && <span style={{ width: 5, height: 5, borderRadius: '50%', background: 'var(--down)', animation: 'sadpulse 1.1s infinite' }}></span>}
                    {live ? m.min : fin ? 'FIN' : 'PROX'}
                  </span>
                  {isMobile && <ConfianzaChip marca={marcas[fixtureNum(m.id)]} corta />}
                  {isMobile && marcas[fixtureNum(m.id)]?.confianza && (
                    <span style={{ display: 'flex', alignItems: 'center', gap: 3 }}>
                      <SemaforoChip s={semaforos[fixtureNum(m.id)]} corta />
                      <DesconfiarChip l={lecturas[fixtureNum(m.id)]} corta />
                      <ConclusionChip c={lecturas[fixtureNum(m.id)]?.conclusion} corta />
                      <AnalistaChip e={lecturas[fixtureNum(m.id)]?.entrar} corta />
                    </span>
                  )}
                  {isMobile && <MarcadoresProbables l={lecturas[fixtureNum(m.id)]} n={2} corta />}
                </span>
                <span style={{ flex: 1, minWidth: 0, display: 'flex', alignItems: 'center', gap: isMobile ? 6 : 10 }}>
                  <TeamBadge logo={A?.logo} short={A?.short ?? '?'} color={A?.color ?? 'var(--bg3)'} fg={A?.fg ?? 'var(--t2)'} size={isMobile ? 24 : 28} />
                  <span style={nombreEq}>{A?.name ?? m.away}</span>
                </span>
                {/* hueco FIJO para la marca, tenga o no: si solo existiera en las
                    filas con parte, el marcador y los nombres se correrían entre
                    una fila y la siguiente */}
                {isMobile
                  ? <MarcaCowork marca={marcas[fixtureNum(m.id)]} isMobile />
                  : (
                    <span style={{ width: HUECO, flexShrink: 0, display: 'flex', justifyContent: 'flex-end' }}>
                      <MarcaCowork marca={marcas[fixtureNum(m.id)]} isMobile={false} />
                    </span>
                  )}
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0 }}><path d="M9 6l6 6-6 6" /></svg>
              </button>
            )
          })}
        </div>
        )}
      </section>
      )
  }


  return (
    <div>
      {/* El latido del pipeline. Va acá, en la pantalla donde uno aterriza, y no
          en una pestaña que hay que ir a buscar: un monitor que nadie mira no
          es un monitor. Y no se pinta cuando todo está bien — un aviso que sale
          siempre se deja de leer a la semana. */}
      <LatidoCowork isMobile={isMobile} />
      {/* El reporte del día del revisor de coherencia: qué marcó Jev y qué hizo
          Cowork con eso. Solo aparece cuando hubo evaluaciones reales. */}
      <RevisorDiario isMobile={isMobile} />
      {/* Lo que el mantenimiento no decide solo, agrupado por causa: se aprueba
          o rechaza acá (🔑) en vez de pegar el informe en una conversación. */}
      <DecisionesPendientes isMobile={isMobile} />
      <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', gap: 16, marginBottom: 16, flexWrap: 'wrap' }}>
        <div>
          <h1 style={{ margin: 0, font: '800 22px var(--sans)', letterSpacing: '-.3px' }}>Partidos</h1>
          <p style={{ margin: '5px 0 0', font: '500 12.5px var(--sans)', color: 'var(--t2)' }}>
            Elige un día y un partido para analizarlo
            {nLive > 0 && <span style={{ color: 'var(--down)', font: '600 12px var(--mono)' }}> · {nLive} en vivo</span>}
          </p>
        </div>
        <TeamSearch store={store} width={isMobile ? '100%' : 260} />
      </div>

      {/* barra de fechas estilo BeSoccer */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <div className="sad-scroll" style={{ display: 'flex', gap: 4, padding: 4, borderRadius: 11, background: 'var(--bg2)', border: '1px solid var(--line)', overflowX: 'auto', flex: isMobile ? 1 : 'initial' }}>
          {diasBarra(s.fecha).map((c) => {
            const activo = c.value === s.fecha
            return (
              <button
                key={c.value}
                onClick={() => store.setFecha(c.value)}
                style={{ padding: '8px 13px', border: 0, borderRadius: 8, cursor: 'pointer', background: activo ? 'var(--accent-soft)' : 'transparent', color: activo ? 'var(--accent)' : c.label === 'HOY' ? 'var(--t1)' : 'var(--t2)', font: `700 11px var(--mono)`, letterSpacing: '.4px', whiteSpace: 'nowrap', flexShrink: 0 }}
              >
                {c.label}
              </button>
            )
          })}
        </div>
        <button
          onClick={() => dateRef.current?.showPicker?.()}
          style={{ display: 'flex', alignItems: 'center', padding: '9px 11px', borderRadius: 10, background: 'var(--bg2)', border: '1px solid var(--line)', cursor: 'pointer', flexShrink: 0, position: 'relative' }}
          title="Ir a una fecha"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--t2)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="4" width="18" height="18" rx="2" /><path d="M16 2v4M8 2v4M3 10h18" />
          </svg>
          <input
            ref={dateRef}
            type="date"
            value={s.fecha}
            onChange={(e) => e.target.value && store.setFecha(e.target.value)}
            style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0, border: 0, padding: 0, pointerEvents: 'none' }}
            tabIndex={-1}
          />
        </button>
      </div>

      <div style={{ display: 'flex', gap: 8, marginBottom: 14, flexWrap: 'wrap', alignItems: 'center' }}>
        <div style={{ display: 'flex', padding: 4, borderRadius: 10, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
          {chips.map((c) => (
            <button key={c.k} onClick={() => setFiltro(c.k)} style={{ padding: '7px 13px', border: 0, borderRadius: 7, cursor: 'pointer', background: filtro === c.k ? 'var(--bg3)' : 'transparent', color: filtro === c.k ? 'var(--t1)' : 'var(--t2)', font: '600 11.5px var(--sans)' }}>
              {c.label}
            </button>
          ))}
        </div>
        <input
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder="Filtrar por equipo…"
          style={{ flex: 1, minWidth: 160, maxWidth: 280, padding: '9px 12px', borderRadius: 10, border: '1px solid var(--line)', background: 'var(--bg2)', color: 'var(--t1)', font: '600 12px var(--sans)', outline: 'none' }}
        />
      </div>

      {error && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', marginBottom: 14, borderRadius: 12, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch,var(--down),transparent 55%)' }}>
          <span style={{ font: '500 12.5px var(--sans)', color: 'var(--t1)', flex: 1 }}>No se pudieron cargar los partidos: {error}</span>
          <button onClick={reload} style={{ padding: '7px 13px', borderRadius: 8, border: 0, background: 'var(--down)', color: '#fff', cursor: 'pointer', font: '600 11.5px var(--sans)' }}>Reintentar</button>
        </div>
      )}
      {loading && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div className="sad-sk" style={{ height: 64 }}></div>
          <div className="sad-sk" style={{ height: 64 }}></div>
          <div className="sad-sk" style={{ height: 64 }}></div>
          <div className="sad-sk" style={{ height: 64 }}></div>
        </div>
      )}

      {!loading && principales.map((grp) => pintarGrupo(grp, false))}
      {!loading && resto.length > 0 && (
        <section style={{ marginBottom: 16 }}>
          <button
            onClick={() => setRestoAbierto(!verResto)}
            title={verResto ? 'Ocultar las ligas que no analizamos' : 'Ver las ligas que no analizamos'}
            style={{ display: 'flex', alignItems: 'center', gap: 8, width: '100%', padding: '10px 12px', borderRadius: 11, background: 'var(--bg2)', border: '1px dashed var(--line)', cursor: 'pointer', textAlign: 'left', marginBottom: verResto ? 12 : 0 }}
          >
            <span style={{ font: '700 12px var(--sans)', color: 'var(--t2)', flex: 1, minWidth: 0 }}>
              Ligas que no analizamos
              <span style={{ font: '600 10.5px var(--mono)', color: 'var(--t3)' }}> · {resto.length} {resto.length === 1 ? 'liga' : 'ligas'} · {nResto} {nResto === 1 ? 'partido' : 'partidos'}</span>
              {nRestoVivo > 0 && <span style={{ font: '600 10.5px var(--mono)', color: 'var(--down)' }}> · {nRestoVivo} en vivo</span>}
            </span>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0, transform: verResto ? 'none' : 'rotate(-90deg)', transition: 'transform .15s' }}><path d="M6 9l6 6 6-6" /></svg>
          </button>
          {verResto && resto.map((grp) => pintarGrupo(grp, true))}
        </section>
      )}
      {!loading && !error && visibles.length === 0 && (
        <div style={{ font: '500 12.5px var(--sans)', color: 'var(--t3)', padding: 24, textAlign: 'center' }}>
          {matches.length === 0 ? 'Sin partidos este día.' : 'Sin partidos para este filtro.'}
        </div>
      )}
    </div>
  )
}
