import { TEAMS } from '../data'
import type { Match } from '../data/types'
import type { EquipoStatsDTO, GapEquipoDTO } from '../api/types'
import { MarcaCondicion } from '../components/MarcaCondicion'
import { TablaPosiciones } from '../components/TablaPosiciones'
import { TeamBadge } from '../components/TeamBadge'
import { loadEstadisticas, loadH2H, loadPrediccion } from '../services/appdata'
import { TEAM_NUM } from '../services/datasource'
import { useAsync } from '../services/useAsync'
import type { SadStore } from '../store'

interface Props {
  store: SadStore
  m: Match
  isMobile: boolean
}

/** De dónde salen xG/posesión/tiros/córners: un promedio sin su muestra se
 *  lee como la verdad del equipo aunque sean dos partidos. */
function muestraAvanzadas(nombre: string, st: EquipoStatsDTO): string {
  const av = st.avanzadas
  if (!av || av.partidos === 0) return `${nombre}: sin estadísticas por partido capturadas`
  const xg = av.n.xg === 0 ? ', sin xG' : av.n.xg < av.partidos ? `, xG en ${av.n.xg}` : ''
  return `${nombre}: últimos ${av.partidos} partidos con ficha${xg}`
}

function GapCard({ g, name, align }: { g: GapEquipoDTO; name: string; align: 'left' | 'right' }) {
  const color = g.gap == null ? 'var(--t3)' : g.tendencia === 'mejora' ? 'var(--up)' : 'var(--down)'
  const soft = g.gap == null ? 'var(--bg3)' : g.tendencia === 'mejora' ? 'var(--up-soft)' : 'var(--down-soft)'
  const colorAdj = g.gapAjustado == null ? 'var(--t3)' : g.tendenciaAjustada === 'mejora' ? 'var(--up)' : 'var(--down)'
  const softAdj = g.gapAjustado == null ? 'var(--bg3)' : g.tendenciaAjustada === 'mejora' ? 'var(--up-soft)' : 'var(--down-soft)'
  return (
    <div style={{ padding: '12px 14px', borderRadius: 12, background: 'var(--bg)', border: '1px solid var(--line)', textAlign: align }}>
      <div style={{ font: '600 11px var(--sans)', color: 'var(--t2)', marginBottom: 6 }}>{name}</div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, justifyContent: align === 'right' ? 'flex-end' : 'flex-start' }}>
        <span style={{ font: '700 24px var(--mono)', color, fontVariantNumeric: 'tabular-nums' }}>
          {g.gap == null ? '—' : (g.gap > 0 ? '+' : '') + g.gap.toFixed(2)}
        </span>
        {g.senal && (
          <span style={{ padding: '3px 9px', borderRadius: 6, background: soft, color, font: '700 9.5px var(--mono)', letterSpacing: '.3px' }}>
            {g.senal.toUpperCase()}{g.tendencia ? ` · ${g.tendencia === 'mejora' ? 'TIENDE A MEJORAR' : 'TIENDE A EMPEORAR'}` : ''}
          </span>
        )}
      </div>
      <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', marginTop: 6 }}>
        forma últ. 5: {g.ptsRecientes == null ? '—' : g.ptsRecientes.toFixed(2)} pts · esperado μ: {g.ptsEsperados.toFixed(2)} pts · nivel {g.nivel.toFixed(2)}
      </div>
      {g.gapAjustado != null && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginTop: 8, justifyContent: align === 'right' ? 'flex-end' : 'flex-start' }}>
          <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>ajustado por calendario:</span>
          <span style={{ font: '700 13px var(--mono)', color: colorAdj, fontVariantNumeric: 'tabular-nums' }}>
            {(g.gapAjustado > 0 ? '+' : '') + g.gapAjustado.toFixed(2)}
          </span>
          {g.senalAjustada && (
            <span style={{ padding: '2px 7px', borderRadius: 5, background: softAdj, color: colorAdj, font: '700 8.5px var(--mono)', letterSpacing: '.3px' }}>
              {g.senalAjustada.toUpperCase()}
            </span>
          )}
        </div>
      )}
      {g.muPartido != null && (
        <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', marginTop: 6 }}>
          μ del partido: {g.muPartido.toFixed(2)} pts
          {g.recuperabilidad != null && (
            <>
              {' · próximos: '}
              <span style={{ color: g.senalCalendario === 'blando' ? 'var(--up)' : g.senalCalendario === 'duro' ? 'var(--down)' : 'var(--t2)', fontWeight: 700 }}>
                {g.recuperabilidad.toFixed(2)} ({g.senalCalendario})
              </span>
            </>
          )}
        </div>
      )}
      {g.proximos.length > 0 && (
        <div style={{ display: 'flex', gap: 5, marginTop: 7, flexWrap: 'wrap', justifyContent: align === 'right' ? 'flex-end' : 'flex-start' }}>
          {g.proximos.map((p) => (
            <span key={p.fixtureId} title={`${p.rival.nombre} · nivel ${p.nivelRival.toFixed(2)} · ${p.esLocal ? 'local' : 'visita'} · ${p.diasDescanso} día(s) de descanso${p.esInternacional ? ' · internacional' : ''}`} style={{ padding: '3px 8px', borderRadius: 6, background: 'var(--bg2)', border: '1px solid var(--line)', font: '600 9.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
              {p.rival.abreviatura} {p.esLocal ? 'L' : 'V'} · μ {p.muEsperado.toFixed(2)} · {p.diasDescanso}d{p.esInternacional ? ' · INT' : ''}
            </span>
          ))}
        </div>
      )}
      {g.partidoTrampa && (
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginTop: 8, padding: '4px 9px', borderRadius: 6, background: 'var(--mark-soft)', border: '1px solid color-mix(in oklch,var(--mark),transparent 60%)' }}>
          <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--mark)' }}></span>
          <span style={{ font: '700 9.5px var(--mono)', color: 'var(--t1)', letterSpacing: '.3px' }}>PARTIDO TRAMPA · grande a ±4 días</span>
        </div>
      )}
    </div>
  )
}

export function Estadisticas({ store, m, isMobile }: Props) {
  const pred = useAsync(() => loadPrediccion(m.id), m.id)
  const est = useAsync(() => loadEstadisticas(m), m.id)
  const H = TEAMS[m.home]
  const A = TEAMS[m.away]
  const gridStats = isMobile ? 'minmax(0,1fr)' : 'minmax(0,1fr) 320px'

  const formChip = (arr: string[]) => arr.map((r) => ({ r, bg: r === 'W' ? 'var(--up)' : r === 'D' ? 'var(--t3)' : 'var(--down)' }))

  // filas de comparativa desde el contrato; las avanzadas solo si el backend las sirve
  const row = (label: string, hv: number, av: number) => {
    const tot = hv + av || 1
    // posesión, tiros y córners van con un decimal; goles y xG con dos
    const dec = /%|TIROS|CÓRNERS/.test(label) ? 1 : 2
    const fmt = (v: number) => (v % 1 ? v.toFixed(dec) : String(v)) + (label.includes('%') ? '%' : '')
    return {
      label,
      homeVal: fmt(hv),
      awayVal: fmt(av),
      homePct: Math.round((hv / tot) * 100),
      awayPct: Math.round((av / tot) * 100),
      homeStrong: hv >= av ? 'var(--t1)' : 'var(--t3)',
      awayStrong: av >= hv ? 'var(--t1)' : 'var(--t3)',
    }
  }
  const d = est.data
  const compareRows = d
    ? ([
        ['GOLES A FAVOR / P', d.home.golesFavorProm, d.away.golesFavorProm],
        ['GOLES EN CONTRA / P', d.home.golesContraProm, d.away.golesContraProm],
        ['xG POR PARTIDO', d.home.xgProm, d.away.xgProm],
        ['xG EN CONTRA / P', d.home.xgContraProm ?? null, d.away.xgContraProm ?? null],
        ['POSESIÓN %', d.home.posesionProm, d.away.posesionProm],
        ['TIROS A PUERTA', d.home.tirosPuertaProm, d.away.tirosPuertaProm],
        ['CÓRNERS / P', d.home.cornersProm, d.away.cornersProm],
        ['PUNTOS', d.home.puntos, d.away.puntos],
      ] as [string, number | null, number | null][])
        .filter(([, hv, av]) => hv != null && av != null)
        .map(([label, hv, av]) => row(label, hv!, av!))
    : []

  // posiciones desde la tabla del contrato (por id; nombre como fallback)
  const posOf = (teamKey: string): number | null => {
    if (!d) return null
    const id = TEAM_NUM[teamKey]
    const r = d.tabla.find((x) => (id != null && x.equipoId === id) || x.nombre === TEAMS[teamKey].name)
    return r ? r.posicion : null
  }
  const homePos = posOf(m.home)
  const awayPos = posOf(m.away)

  // los dos equipos del partido van resaltados en la clasificación
  const destacados = [TEAM_NUM[m.home], TEAM_NUM[m.away]].filter((x): x is number => x != null)

  // enfrentamientos directos reales vía /fixtures?equipoId&rivalId
  const h2hReq = useAsync(() => loadH2H(m), m.id)
  const h2h = h2hReq.data ?? null

  return (
    <div>
      <div style={{ marginBottom: 18 }}>
        <h1 style={{ margin: 0, font: '800 22px var(--sans)', letterSpacing: '-.3px' }}>Estadísticas del equipo</h1>
        <p style={{ margin: '5px 0 0', font: '500 12.5px var(--sans)', color: 'var(--t2)' }}>Comparativa temporada · {H.name} vs {A.name}</p>
      </div>

      {est.error && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', marginBottom: 14, borderRadius: 12, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch,var(--down),transparent 55%)' }}>
          <span style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--down)', flexShrink: 0 }}></span>
          <span style={{ font: '500 12.5px var(--sans)', color: 'var(--t1)', flex: 1 }}>No se pudieron cargar las estadísticas: {est.error}</span>
          <button onClick={est.reload} style={{ padding: '7px 13px', borderRadius: 8, border: 0, background: 'var(--down)', color: '#fff', cursor: 'pointer', font: '600 11.5px var(--sans)', flexShrink: 0 }}>Reintentar</button>
        </div>
      )}
      {est.loading && (
        <div>
          <div className="sad-sk" style={{ height: 132, marginBottom: 14 }}></div>
          <div className="sad-sk" style={{ height: 150, marginBottom: 14 }}></div>
          <div style={{ display: 'grid', gridTemplateColumns: gridStats, gap: 14 }}>
            <div className="sad-sk" style={{ height: 330 }}></div>
            <div className="sad-sk" style={{ height: 330 }}></div>
          </div>
        </div>
      )}
      {d && (
        <>
      <section style={{ padding: 18, borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)', marginBottom: 14 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', alignItems: 'center', gap: 14, marginBottom: 18 }}>
          <button className="sad-hover" onClick={() => store.openTeam(m.home)} title={'Ver página de ' + H.name} style={{ display: 'flex', alignItems: 'center', gap: 11, background: 'transparent', border: 0, cursor: 'pointer', padding: '4px 8px', margin: '-4px -8px', borderRadius: 10, textAlign: 'left', color: 'inherit', justifySelf: 'start' }}>
            <TeamBadge logo={H.logo} short={H.short} color={H.color} fg={H.fg} size={34} />
            <div>
              <div style={{ font: '700 14px var(--sans)' }}>{H.name}</div>
              <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>Local{homePos != null ? ` · ${homePos}º` : ''} · {d.home.partidosJugados} PJ</div>
            </div>
          </button>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
            <span style={{ font: '600 9px var(--mono)', color: 'var(--t3)', letterSpacing: '1px' }}>FORMA · ÚLT. 5</span>
          </div>
          <button className="sad-hover" onClick={() => store.openTeam(m.away)} title={'Ver página de ' + A.name} style={{ display: 'flex', alignItems: 'center', gap: 11, justifyContent: 'flex-end', background: 'transparent', border: 0, cursor: 'pointer', padding: '4px 8px', margin: '-4px -8px', borderRadius: 10, color: 'inherit', justifySelf: 'end' }}>
            <div style={{ textAlign: 'right' }}>
              <div style={{ font: '700 14px var(--sans)' }}>{A.name}</div>
              <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>Visitante{awayPos != null ? ` · ${awayPos}º` : ''} · {d.away.partidosJugados} PJ</div>
            </div>
            <TeamBadge logo={A.logo} short={A.short} color={A.color} fg={A.fg} size={34} />
          </button>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', alignItems: 'center', gap: 14 }}>
          <div style={{ display: 'flex', gap: 5 }}>
            {formChip(d.home.forma).map((f, i) => (
              <span key={i} style={{ width: 24, height: 24, borderRadius: 6, background: f.bg, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', font: '700 10px var(--mono)' }}>{f.r}</span>
            ))}
          </div>
          <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>W · D · L</span>
          <div style={{ display: 'flex', gap: 5, justifyContent: 'flex-end' }}>
            {formChip(d.away.forma).map((f, i) => (
              <span key={i} style={{ width: 24, height: 24, borderRadius: 6, background: f.bg, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', font: '700 10px var(--mono)' }}>{f.r}</span>
            ))}
          </div>
        </div>
      </section>

      {/* REGRESIÓN AL NIVEL (§5) */}
      <section style={{ padding: 18, borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)', marginBottom: 14 }}>
        <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: 10, marginBottom: 12, flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' }}>
            <div style={{ font: '700 12px var(--sans)' }}>Regresión al nivel · Ley §5</div>
            {pred.data?.fiabilidadMu && (
              <span
                title={pred.data.fiabilidadMu.nota}
                style={{
                  padding: '2px 8px', borderRadius: 5, font: '700 8.5px var(--mono)', letterSpacing: '.4px',
                  color: pred.data.fiabilidadMu.nivel === 'alta' ? 'var(--up)' : pred.data.fiabilidadMu.nivel === 'media' ? 'var(--mark)' : 'var(--down)',
                  background: pred.data.fiabilidadMu.nivel === 'alta' ? 'var(--up-soft)' : pred.data.fiabilidadMu.nivel === 'media' ? 'var(--mark-soft)' : 'var(--down-soft)',
                }}
              >
                μ CONFIANZA {pred.data.fiabilidadMu.nivel.toUpperCase()}
              </span>
            )}
            {pred.data?.fiabilidadMu?.sedeCompartida && (
              <span
                title={`La localía del motor no aplica: estadio compartido (${pred.data.fiabilidadMu.sedeCompartida})`}
                style={{ padding: '2px 8px', borderRadius: 5, font: '700 8.5px var(--mono)', letterSpacing: '.4px', color: 'var(--mark)', background: 'var(--mark-soft)' }}
              >
                ESTADIO COMPARTIDO
              </span>
            )}
          </div>
          <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>gap = μ esperado − forma últ. 5 · gap &gt; 0 subrinde · tendencia orientativa a ~5 partidos (backtest 2026-07: el sobrerinde fuerte suele persistir) · ajustado = μ con los rivales reales de esos 5</div>
        </div>
        {pred.data?.fiabilidadMu && pred.data.fiabilidadMu.nivel !== 'alta' && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 11px', marginBottom: 12, borderRadius: 9, background: pred.data.fiabilidadMu.nivel === 'baja' ? 'var(--down-soft)' : 'var(--mark-soft)', border: `1px solid color-mix(in oklch,${pred.data.fiabilidadMu.nivel === 'baja' ? 'var(--down)' : 'var(--mark)'},transparent 60%)` }}>
            <span style={{ width: 6, height: 6, borderRadius: '50%', background: pred.data.fiabilidadMu.nivel === 'baja' ? 'var(--down)' : 'var(--mark)', flexShrink: 0 }}></span>
            <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{pred.data.fiabilidadMu.nota}</span>
          </div>
        )}
        {pred.loading && <div className="sad-sk" style={{ height: 96 }}></div>}
        {pred.error && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 12px', borderRadius: 10, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch,var(--down),transparent 55%)' }}>
            <span style={{ font: '500 12px var(--sans)', color: 'var(--t1)', flex: 1 }}>No se pudo cargar la predicción: {pred.error}</span>
            <button onClick={pred.reload} style={{ padding: '6px 11px', borderRadius: 7, border: 0, background: 'var(--down)', color: '#fff', cursor: 'pointer', font: '600 11px var(--sans)' }}>Reintentar</button>
          </div>
        )}
        {pred.data && (
          <>
            <div style={{ display: 'grid', gridTemplateColumns: isMobile ? 'minmax(0,1fr)' : '1fr auto 1fr', alignItems: 'stretch', gap: 14 }}>
              <GapCard g={pred.data.local} name={H.name} align="left" />
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 4, padding: '0 6px' }}>
                <span style={{ font: '600 9px var(--mono)', color: 'var(--t3)', letterSpacing: '1px' }}>GAP DIFERENCIAL</span>
                <span style={{ font: '700 20px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>
                  {pred.data.gapDiff == null ? '—' : (pred.data.gapDiff > 0 ? '+' : '') + pred.data.gapDiff.toFixed(2)}
                </span>
                <span style={{ font: '500 9px var(--mono)', color: 'var(--t3)' }}>local − visitante</span>
                {pred.data.gapDiffAjustado != null && (
                  <span style={{ font: '600 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
                    ajustado {(pred.data.gapDiffAjustado > 0 ? '+' : '') + pred.data.gapDiffAjustado.toFixed(2)}
                  </span>
                )}
              </div>
              <GapCard g={pred.data.visitante} name={A.name} align="right" />
            </div>
            {pred.data.unXDos && (
              <div title={pred.data.unXDos.nota} style={{ marginTop: 12 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, flexWrap: 'wrap', marginBottom: 6 }}>
                  <span style={{ font: '600 9px var(--mono)', color: 'var(--t3)', letterSpacing: '1px' }}>1X2 DEL MOTOR · SOLO μ</span>
                  <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>
                    calibrado en {pred.data.unXDos.calibracion.partidos.toLocaleString('es')} partidos
                  </span>
                </div>
                <div style={{ display: 'flex', height: 22, borderRadius: 6, overflow: 'hidden', font: '600 11px var(--mono)', fontVariantNumeric: 'tabular-nums', color: '#fff' }}>
                  {([['local', 'var(--accent)'], ['empate', 'var(--t3)'], ['visita', 'var(--down)']] as const).map(([k, bg]) => (
                    <div key={k} style={{ flex: pred.data!.unXDos![k], background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', minWidth: 0 }}>
                      {pred.data!.unXDos![k].toFixed(0)}%
                    </div>
                  ))}
                </div>
              </div>
            )}
            {(pred.data.local.senal === 'fuerte' || pred.data.visitante.senal === 'fuerte') && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 12px', marginTop: 12, borderRadius: 10, background: 'var(--mark-soft)', border: '1px solid color-mix(in oklch,var(--mark),transparent 60%)' }}>
                <span style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--mark)', flexShrink: 0 }}></span>
                <span style={{ font: '500 12px var(--sans)', color: 'var(--t1)' }}>Señal fuerte de regresión: <strong>el value no cura el reset</strong> — con señal clara, la cuota no justifica ir en contra.</span>
              </div>
            )}
          </>
        )}
      </section>

      <div style={{ display: 'grid', gridTemplateColumns: gridStats, gap: 14 }}>
        <section style={{ padding: 18, borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
          <div style={{ font: '700 12px var(--sans)', marginBottom: 14 }}>Comparativa de rendimiento</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {compareRows.map((rw, i) => (
              <div key={i}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                  <span style={{ font: '600 13px var(--mono)', color: rw.homeStrong }}>{rw.homeVal}</span>
                  <span style={{ font: '600 10.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{rw.label}</span>
                  <span style={{ font: '600 13px var(--mono)', color: rw.awayStrong }}>{rw.awayVal}</span>
                </div>
                <div style={{ display: 'flex', gap: 4, height: 8 }}>
                  <div style={{ flex: rw.homePct, background: 'var(--accent)', borderRadius: 5, opacity: 0.85 }}></div>
                  <div style={{ flex: rw.awayPct, background: 'var(--t3)', borderRadius: 5, opacity: 0.5 }}></div>
                </div>
              </div>
            ))}
          </div>
          <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', marginTop: 12, lineHeight: 1.5 }}>
            {muestraAvanzadas(TEAMS[m.home].short, d.home)} · {muestraAvanzadas(TEAMS[m.away].short, d.away)}
          </div>
        </section>

        <aside style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <section style={{ padding: 16, borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
            <div style={{ font: '700 12px var(--sans)', marginBottom: 12 }}>
              Enfrentamientos directos
              {h2h && h2h.last.length > 0 && <span style={{ font: '500 9px var(--mono)', color: 'var(--t3)' }}> · últimos {h2h.last.length} · finalizados</span>}
            </div>
            {h2hReq.loading && <div className="sad-sk" style={{ height: 140 }}></div>}
            {!h2hReq.loading && (!h2h || h2h.last.length === 0) && (
              <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t3)', padding: '6px 0' }}>Sin enfrentamientos previos en los datos</div>
            )}
            {!h2hReq.loading && h2h && h2h.last.length > 0 && (
              <>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                  <div style={{ flex: 1, textAlign: 'center' }}>
                    <div style={{ font: '700 20px var(--mono)', color: 'var(--accent)', fontVariantNumeric: 'tabular-nums' }}>{h2h.home}</div>
                    <div style={{ font: '500 9px var(--mono)', color: 'var(--t3)' }}>{H.short}</div>
                  </div>
                  <div style={{ flex: 1, textAlign: 'center' }}>
                    <div style={{ font: '700 20px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>{h2h.draw}</div>
                    <div style={{ font: '500 9px var(--mono)', color: 'var(--t3)' }}>EMPATES</div>
                  </div>
                  <div style={{ flex: 1, textAlign: 'center' }}>
                    <div style={{ font: '700 20px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>{h2h.away}</div>
                    <div style={{ font: '500 9px var(--mono)', color: 'var(--t3)' }}>{A.short}</div>
                  </div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {/* P6: AMBOS símbolos por cruce — el primero del texto es el
                      local de ese día, así que [L] pega a la izquierda y [V] a
                      la derecha, cada uno con el color de SU equipo */}
                  {h2h.last.map((l, i) => (
                    <div key={i} title={`${H.short} jugó de ${l.localHoyEnCasa ? 'local' : 'visitante'} en ese cruce`} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '7px 9px', borderRadius: 8, background: 'var(--bg)' }}>
                      <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)', width: 54, flexShrink: 0, fontVariantNumeric: 'tabular-nums' }}>{l.when}</span>
                      <MarcaCondicion cond="L" color={l.localHoyEnCasa ? H.color : A.color} size={14} />
                      <span style={{ font: '600 11px var(--sans)', color: 'var(--t2)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', minWidth: 0 }}>{l.match}</span>
                      <MarcaCondicion cond="V" color={l.localHoyEnCasa ? A.color : H.color} size={14} />
                      <span style={{ flex: 1 }}></span>
                      <span style={{ font: '700 11px var(--mono)', color: l.color, fontVariantNumeric: 'tabular-nums', flexShrink: 0 }}>{l.score}</span>
                    </div>
                  ))}
                </div>
              </>
            )}
          </section>
          {/* misma tabla (columnas y botones de fase) que en la página de liga */}
          {m.ligaId != null && (
            <TablaPosiciones
              ligaId={m.ligaId}
              fases={d?.ligaFases ?? []}
              faseTabla={d?.ligaFaseTabla}
              destacar={destacados}
              destacarNombres={[H.name, A.name]}
            />
          )}
        </aside>
      </div>
        </>
      )}
    </div>
  )
}
