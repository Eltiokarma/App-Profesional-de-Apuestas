import { useEffect, useRef, useState } from 'react'
import type { ApuestaSimulada, EstrategiaClave, EstrategiaSimulada, FrenoTramo, GrupoAlerta, GrupoSemaforo, Resultado1x2, ResumenAlerta, ResumenCiego, ResumenCierre, ResumenConclusion, ResumenCostumbre, ResumenMarcador, ResumenMedio, ResumenSemaforo, SimulacionResumen, TablaCierre, TablaCostumbre, TrasFallos } from '../api/types'
import { SemaforoChip } from '../components/SemaforoChip'
import { getDataSource } from '../services/datasource'
import { useAsync } from '../services/useAsync'

/** SIMULACIÓN DE APUESTA (28/10/2026, pedido del usuario): qué habría pasado
 *  con una banca apostando con nuestros 1X2 desde los partidos de ese día. La
 *  cuenta la hace el backend (`backend/analisis/simulacion.py`) y se rehace al
 *  leer; la pantalla solo elige qué fracción de Kelly mirar. Cada apuesta trae
 *  la versión de los skills con la que se escribió su parte.
 *  EL MÉTODO (03/11/2026, docs/METODO_APUESTA.md) va primero: 1 % de la banca
 *  al elegido con un freno por tramo de confianza; su tarjeta dice cómo está
 *  hoy cada tramo. */

type Kelly = 'kelly' | 'kellyMedio' | 'kellyCuarto'
const KELLY_OPC: [Kelly, string][] = [['kelly', 'entero'], ['kellyMedio', '½'], ['kellyCuarto', '¼']]
const COLOR: Record<Exclude<EstrategiaClave, 'kellyMedio' | 'kellyCuarto'>, string> = {
  proporcional: 'var(--sim-proporcional)', metodoVerde: 'var(--sim-metodo-verde)', plana: 'var(--sim-plana)', plana60: 'var(--sim-plana60)', kelly: 'var(--sim-kelly)', martingala: 'var(--sim-martingala)',
  martingala60: 'var(--sim-martingala60)',
  // el método fuera del medio (13/11/2026) y la martingala de 60 %+ ajustada a la cuota
  metodoFueraMedio: 'var(--sim-metodo-marcador)', martingala60Ajustada: 'var(--sim-martingala60-ajustada)',
  // fuera del medio (14/11/2026): la martingala que recupera ⅓ y la mixta al 3 %
  martingalaFueraMedio: 'var(--sim-martingala-fuera-medio)', mixtaFueraMedio: 'var(--sim-mixta-fuera-medio)',
  // la martingala cuidada (18/11/2026): sin medio, 1 % de la banca por ciclo y corta a 3 derrotas
  martingalaCuidada: 'var(--sim-martingala-cuidada)',
  // ganar fijo (18/11/2026): cada apuesta busca ganar el 2,5 % de la banca, con sus cuidados
  ganarFijo: 'var(--sim-ganar-fijo)',
  // verde sin alertas (24/11/2026): el método, el método fuera del medio, la cuidada y ganar fijo con los tres filtros
  metodoVerdeSinAlertas: 'var(--sim-verde-sin-alertas)',
  metodoVerdeSinAlertasFueraMedio: 'var(--sim-verde-sin-alertas-fuera-medio)',
  martingalaCuidadaSinAlertas: 'var(--sim-martingala-cuidada-sin-alertas)',
  ganarFijoSinAlertas: 'var(--sim-ganar-fijo-sin-alertas)',
  // el método por el número (25/11/2026): solo con el elegido a 55 %+, sin mirar el color
  metodo55: 'var(--sim-metodo-55)',
  // …y sin las dos alertas del verde sin alertas (DESCONFIAR y la burbuja en riesgo alto), sin el color
  metodo55SinAlertas: 'var(--sim-metodo-55-sin-alertas)',
  planaSinOcasional: 'var(--sim-plana-sin-ocasional)', planaHabitual: 'var(--sim-plana-habitual)',
  metodoVerdeSinAlertasFueraMedioSinCierre: 'var(--sim-verde-sin-cierre)',
  // la primera serie de goles (25/11/2026): más de 2,5 con la casa en 60 %+, sin parejo ni equipos flojos
  golesMas25: 'var(--sim-goles-mas25)',
  // la conclusión del parte (20/12/2026): lo que dice el parte en claro, sin mirar el número
  conclusion: 'var(--sim-conclusion)',
  conclusionReconstruida: 'var(--sim-conclusion-rec)',
}
const RES: Record<Resultado1x2 | 'mas25' | '1X' | 'X2', string> = { local: 'Local', empate: 'Empate', visita: 'Visita', mas25: 'más de 2,5', '1X': 'Local o empate', X2: 'Empate o visita' }
const SKILL_CORTO: [string, string][] = [
  ['sad-analysis', 'sad'], ['efe-clasificador', 'EFE'], ['teorema-del-echado', 'TDE'], ['diagnostico-tactico', 'DTP'],
]
const CORTO: Record<EstrategiaClave, string> = {
  proporcional: 'Método', metodoVerde: 'Método 🟢', metodoFueraMedio: 'Método sin medio', martingala60Ajustada: 'Martin. 60 %+ aj.', martingalaFueraMedio: 'Martin. sin medio ⅓', martingalaCuidada: 'Martin. cuidada', mixtaFueraMedio: 'Mixta sin medio', ganarFijo: 'Ganar fijo', metodoVerdeSinAlertas: 'Método 🟢 sin alertas', metodoVerdeSinAlertasFueraMedio: 'Método 🟢 sin alertas sin medio', martingalaCuidadaSinAlertas: 'Martin. cuidada 🟢 sin alertas', ganarFijoSinAlertas: 'Ganar fijo 🟢 sin alertas', metodo55: 'Método 55 %+', metodo55SinAlertas: 'Método 55 %+ sin alertas', golesMas25: 'Más de 2,5', plana: 'Plana', plana60: 'Plana 60 %+', planaSinOcasional: 'Plana sin ocasional', planaHabitual: 'Plana habitual', metodoVerdeSinAlertasFueraMedioSinCierre: '🟢 s/alertas 60 %+ s/cierre', kelly: 'Kelly', kellyMedio: 'Kelly ½', kellyCuarto: 'Kelly ¼', martingala: 'Martingala', martingala60: 'Martin. 60 %+', conclusion: 'Conclusión ➜', conclusionReconstruida: 'Conclusión reconstr.',
}
const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

const HORA_LIMA = new Intl.DateTimeFormat('es-PE', {
  timeZone: 'America/Lima', day: 'numeric', month: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})

/** Las fechas de la lista y su filtro usan el mismo día de Lima. */
function fecha(utc: string | null): string {
  if (!utc) return ''
  const iso = utc.replace(' ', 'T')
  const d = new Date(/(?:Z|[+-]\d\d:\d\d)$/i.test(iso) ? iso : iso + 'Z')
  if (isNaN(d.getTime())) return utc
  const { day, month, hour, minute } = Object.fromEntries(HORA_LIMA.formatToParts(d).map(({ type, value }) => [type, value]))
  return `${day} ${MES[Number(month) - 1]} ${hour}:${minute}`
}
const num = (x: number, d = 2) => x.toLocaleString('es-PE', { minimumFractionDigits: d, maximumFractionDigits: d })
// el signo sale del número YA redondeado: −0,004 no se escribe «−0.00»
const signo = (x: number, d = 2) => {
  const r = Number(x.toFixed(d))
  return (r > 0 ? '+' : r < 0 ? '−' : '') + num(Math.abs(r), d)
}
const pct = (x: number | null, d = 1) => (x == null ? '—' : signo(100 * x, d) + ' %')
const colorDe = (x: number | null) => (x == null || x === 0 ? 'var(--t2)' : x > 0 ? 'var(--up)' : 'var(--down)')

const tarjeta: React.CSSProperties = { background: 'var(--bg2)', border: '1px solid var(--line)', borderRadius: 12, padding: '13px 14px', minWidth: 0 }
const rotulo: React.CSSProperties = { font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.5px', textTransform: 'uppercase' }

const POR_PAGINA = 20
const SIN_FILTROS = { q: '', desde: '', hasta: '' }
const control: React.CSSProperties = {
  boxSizing: 'border-box', width: '100%', minWidth: 0, minHeight: 34, padding: '6px 8px', border: '1px solid var(--line)',
  borderRadius: 8, background: 'var(--bg2)', color: 'var(--t1)', font: '500 12px var(--sans)',
}
const botonVista: React.CSSProperties = {
  padding: '6px 11px', minHeight: 34, border: '1px solid var(--line)', borderRadius: 8, cursor: 'pointer',
  background: 'var(--bg3)', color: 'var(--t1)', font: '600 12px var(--sans)',
}

export function Simulacion({ isMobile }: { isMobile: boolean }) {
  const [vista, setVista] = useState<'partidos' | 'resumen'>('partidos')
  const [abrioResumen, setAbrioResumen] = useState(false)
  const [kelly, setKelly] = useState<Kelly>('kelly')
  const [borrador, setBorrador] = useState(SIN_FILTROS)
  const [busqueda, setBusqueda] = useState({ ...SIN_FILTROS, pagina: 1 })
  const { q, desde, hasta, pagina } = busqueda
  const tabla = useAsync((signal) => getDataSource().simulacionApuestas({ ...busqueda, porPagina: POR_PAGINA }, signal), busqueda)
  const sim = useAsync((signal) => abrioResumen ? getDataSource().simulacionResumen(signal) : Promise.resolve(null), abrioResumen)
  const lista = useRef<HTMLElement>(null)
  const fechasInvertidas = Boolean(borrador.desde && borrador.hasta && borrador.desde > borrador.hasta)
  const paginacion = tabla.data?.paginacion
  const paginaVisible = paginacion?.pagina ?? pagina
  const irA = (p: number) => {
    setBusqueda((f) => ({ ...f, pagina: p }))
    lista.current?.scrollIntoView({ block: 'start' })
  }
  const filtroActivo = Boolean(q || desde || hasta)
  const buscar = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (fechasInvertidas) return
    const consulta = borrador.q.trim()
    if (consulta === q && borrador.desde === desde && borrador.hasta === hasta && pagina === 1) {
      if (tabla.error) tabla.reload()
      return
    }
    setBusqueda({ ...borrador, q: consulta, pagina: 1 })
  }

  const pad = isMobile ? '16px 14px 40px' : '22px 26px 48px'
  return (
    <div style={{ padding: pad, maxWidth: 1080 }}>
      <h1 style={{ font: '800 26px var(--sans)', color: 'var(--t1)', margin: '0 0 10px' }}>Simulación de apuesta</h1>
      <div role="group" aria-label="Vista de simulación" style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
        {(['partidos', 'resumen'] as const).map((v) => (
          <button key={v} type="button" aria-pressed={vista === v} onClick={() => {
            setVista(v)
            if (v === 'resumen') setAbrioResumen(true)
          }}
            style={{ ...botonVista, background: vista === v ? 'var(--bg3)' : 'var(--bg2)', borderColor: vista === v ? 'var(--accent)' : 'var(--line)' }}>
            {v === 'partidos' ? 'Historial de partidos' : 'Resumen y gráfica'}
          </button>
        ))}
      </div>
      {vista === 'partidos' ? (
        <section ref={lista} aria-label="Historial de partidos" style={{ scrollMarginTop: 12 }}>
          <form onSubmit={buscar} style={{ ...tarjeta, marginBottom: 10 }}>
            <div style={{ display: 'grid', gridTemplateColumns: isMobile ? 'repeat(2, minmax(0,1fr))' : 'minmax(0,2fr) repeat(2, minmax(0,1fr)) auto', gap: 8, alignItems: 'end' }}>
              <label style={{ ...rotulo, display: 'grid', gap: 4, gridColumn: isMobile ? '1 / -1' : undefined }}>
                Equipo o liga
                <input style={control} type="search" maxLength={120} value={borrador.q} placeholder="Ej. Alianza Cristal"
                  onChange={(event) => setBorrador({ ...borrador, q: event.target.value })} />
              </label>
              <label style={{ ...rotulo, display: 'grid', gap: 4 }}>
                Desde
                <input style={control} type="date" value={borrador.desde} onChange={(event) => setBorrador({ ...borrador, desde: event.target.value })} />
              </label>
              <label style={{ ...rotulo, display: 'grid', gap: 4 }}>
                Hasta
                <input style={control} type="date" value={borrador.hasta} onChange={(event) => setBorrador({ ...borrador, hasta: event.target.value })} />
              </label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, gridColumn: isMobile ? '1 / -1' : undefined }}>
                <button type="submit" style={botonVista}>Buscar</button>
                {(filtroActivo || borrador.q || borrador.desde || borrador.hasta) && (
                  <button type="button" style={{ ...botonVista, background: 'var(--bg2)' }} onClick={() => {
                    setBorrador(SIN_FILTROS)
                    if (filtroActivo || pagina > 1) setBusqueda({ ...SIN_FILTROS, pagina: 1 })
                  }}>Limpiar</button>
                )}
              </div>
            </div>
            <div style={{ marginTop: 7, font: '500 11px var(--sans)', color: 'var(--t3)' }}>
              Partidos incluidos en la simulación desde el 28 oct 2026 · hora de Lima
            </div>
            {fechasInvertidas && <div role="alert" style={{ marginTop: 5, color: 'var(--down)', font: '500 12px var(--sans)' }}>
              La fecha «Desde» debe ser anterior o igual a «Hasta».
            </div>}
          </form>
          <div role="status" style={{ ...rotulo, marginBottom: 8 }}>
            {tabla.loading ? 'Cargando partidos…' : paginacion ? `${paginacion.total} ${paginacion.total === 1 ? 'partido' : 'partidos'} · más recientes primero` : ''}
          </div>
          {tabla.error && <ErrorSimulacion mensaje={tabla.error} recargar={tabla.reload} />}
          {paginacion && paginacion.paginas > 1 && <Paginador pagina={paginaVisible} paginas={paginacion.paginas} irA={irA} />}
          {tabla.data && (tabla.data.apuestas.length ? (
            <div style={{ display: 'grid', gap: 8, gridTemplateColumns: 'minmax(0,1fr)' }}>
              {tabla.data.apuestas.map((a) => <FilaApuesta key={a.fixtureId} a={a} kelly={kelly} />)}
            </div>
          ) : <div style={{ ...tarjeta, font: '500 12px var(--sans)', color: 'var(--t2)' }}>
            {filtroActivo ? 'No hay partidos que coincidan con la búsqueda.' : 'Todavía no hay partidos incluidos en la simulación.'}
          </div>)}
          {paginacion && paginacion.paginas > 1 && <div style={{ marginTop: 10 }}>
            <Paginador pagina={paginaVisible} paginas={paginacion.paginas} irA={irA} />
          </div>}
        </section>
      ) : sim.data ? <ResumenSimulacion d={sim.data} kelly={kelly} setKelly={setKelly} isMobile={isMobile} />
        : sim.error ? <ErrorSimulacion mensaje={sim.error} recargar={sim.reload} />
        : <div role="status" style={{ ...tarjeta, font: '500 12px var(--sans)', color: 'var(--t3)' }}>Calculando resumen y gráfica…</div>}
    </div>
  )
}

function ErrorSimulacion({ mensaje, recargar }: { mensaje: string; recargar: () => void }) {
  return <div style={{ ...tarjeta, display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
    <span role="alert" style={{ font: '500 12px var(--sans)', color: 'var(--down)' }}>{mensaje}</span>
    <button type="button" onClick={recargar} style={botonVista}>Reintentar</button>
  </div>
}

function estrategiasVisibles(kelly: Kelly, claves: string[]): { clave: EstrategiaClave; color: string }[] {
  const orden: EstrategiaClave[] = ['metodo55', 'metodo55SinAlertas', 'golesMas25', 'proporcional', 'metodoVerde', 'metodoVerdeSinAlertas', 'metodoVerdeSinAlertasFueraMedio', 'metodoVerdeSinAlertasFueraMedioSinCierre',
    'metodoFueraMedio', 'plana', 'plana60', 'planaSinOcasional', 'planaHabitual', kelly, 'martingala', 'martingalaCuidada', 'martingalaCuidadaSinAlertas',
    'martingala60', 'martingala60Ajustada', 'martingalaFueraMedio', 'mixtaFueraMedio', 'ganarFijo', 'ganarFijoSinAlertas']
  return orden.filter((clave) => claves.includes(clave)).map((clave) => ({
    clave, color: COLOR[clave === 'kellyMedio' || clave === 'kellyCuarto' ? 'kelly' : clave],
  }))
}

function ResumenSimulacion({ d, kelly, setKelly, isMobile }: { d: SimulacionResumen; kelly: Kelly; setKelly: (k: Kelly) => void; isMobile: boolean }) {
  const est = (c: EstrategiaClave) => d.estrategias.find((e) => e.clave === c)!
  const visibles = estrategiasVisibles(kelly, d.estrategias.map((e) => e.clave))
  const linea = d.linea

  return (
    <section aria-label="Resumen y gráfica">
      <div style={{ font: '500 12px var(--sans)', color: 'var(--t3)', marginBottom: 12, lineHeight: 1.45 }}>
        Banca de {num(d.bancaInicial, 0)} unidades sobre nuestros 1X2 desde los partidos del {fecha(d.desde).split(' ').slice(0, 2).join(' ')} ·{' '}
        {d.cerradas} cerradas ({d.aciertos} aciertos del elegido) · {d.pendientes} por jugarse
      </div>

      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center', marginBottom: 12 }}>
        <span style={{ ...rotulo, marginRight: 2 }}>Kelly</span>
        {KELLY_OPC.map(([k, et]) => {
          const on = kelly === k
          return (
            <button key={k} onClick={() => setKelly(k)}
              style={{ padding: '5px 11px', borderRadius: 8, border: `1px solid ${on ? 'var(--accent)' : 'var(--line)'}`, background: on ? 'var(--bg3)' : 'transparent', color: on ? 'var(--t1)' : 'var(--t2)', cursor: 'pointer', font: '600 10.5px var(--sans)' }}>
              {et}
            </button>
          )
        })}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: isMobile ? 'minmax(0,1fr)' : 'repeat(3, minmax(0,1fr))', gap: 10, marginBottom: 12 }}>
        {visibles.map((v) => <TarjetaEstrategia key={v.clave} e={est(v.clave)} color={v.color} />)}
      </div>

      <div style={{ ...tarjeta, marginBottom: 12 }}>
        <div style={{ ...rotulo, marginBottom: 8 }}>Evolución de la banca · partido a partido</div>
        {linea.length ? (
          <GraficaBanca linea={linea} series={visibles.map((v) => ({ ...v, nombre: est(v.clave).nombre, serie: est(v.clave).serie }))} inicial={d.bancaInicial} />
        ) : (
          <div style={{ padding: '26px 8px', textAlign: 'center', font: '500 12px var(--sans)', color: 'var(--t3)' }}>
            Todavía no hay partidos cerrados desde el inicio de la simulación: la curva aparece con el primer resultado.
          </div>
        )}
      </div>

      {d.conclusion && <TablaConclusion r={d.conclusion} isMobile={isMobile} />}

      {d.conclusionReconstruida && <TablaConclusion r={d.conclusionReconstruida} isMobile={isMobile} reconstruida />}

      {d.ciego && <TablaCiego r={d.ciego} isMobile={isMobile} />}

      {d.porVersion.length > 0 && <PorVersion d={d} visibles={visibles.map((v) => v.clave)} isMobile={isMobile} />}

      {d.trasFallos && d.trasFallos.base.n > 0 && <TablaTrasFallos t={d.trasFallos} isMobile={isMobile} />}

      {d.semaforo && <TablaSemaforo r={d.semaforo} isMobile={isMobile} />}

      {d.medio && <TablaMedio r={d.medio} isMobile={isMobile} />}
      {d.cierreTorneo && <TablaCierreTorneo r={d.cierreTorneo} isMobile={isMobile} />}
      {d.costumbre && <TablaCostumbreFavorito r={d.costumbre} isMobile={isMobile} />}

      {d.marcador && <TablaMarcador r={d.marcador} isMobile={isMobile} />}

      {d.alertaConfianza && <TablaAlerta r={d.alertaConfianza} isMobile={isMobile} />}

      {d.excluidos.length > 0 && (
        <details style={{ marginTop: 14 }}>
          <summary style={{ cursor: 'pointer', font: '600 11.5px var(--sans)', color: 'var(--t2)' }}>
            {d.excluidos.length} partido{d.excluidos.length === 1 ? '' : 's'} con parte que no entra{d.excluidos.length === 1 ? '' : 'n'} a la simulación
          </summary>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 4, marginTop: 8 }}>
            {d.excluidos.map((x) => (
              <div key={x.fixtureId} style={{ font: '500 11px var(--sans)', color: 'var(--t2)' }}>
                <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)' }}>{fecha(x.pitazo)}</span> · {x.partido.local} – {x.partido.visita}: <span style={{ color: 'var(--t3)' }}>{x.motivo}</span>
              </div>
            ))}
          </div>
        </details>
      )}

      <div style={{ marginTop: 16, font: '500 11px var(--sans)', color: 'var(--t3)', lineHeight: 1.5 }}>
        {d.estrategias.filter((e) => visibles.some((v) => v.clave === e.clave)).map((e) => (
          <div key={e.clave}><b style={{ color: 'var(--t2)' }}>{e.nombre}</b>: {e.descripcion}.</div>
        ))}
        <div style={{ marginTop: 6 }}>{d.nota}.</div>
      </div>
    </section>
  )
}

function TarjetaEstrategia({ e, color }: { e: EstrategiaSimulada; color: string }) {
  const metodo = e.clave === 'proporcional'
  return (
    <div style={{ ...tarjeta, ...(metodo ? { borderColor: color, boxShadow: `inset 3px 0 0 ${color}` } : {}) }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginBottom: 6, flexWrap: 'wrap' }}>
        <span style={{ width: 10, height: 3, borderRadius: 2, background: color, flexShrink: 0 }} />
        <span style={{ font: '700 12px var(--sans)', color: 'var(--t1)' }}>{e.nombre}</span>
        {metodo && <span style={{ ...rotulo, color, marginLeft: 'auto' }}>el método</span>}
      </div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' }}>
        <span style={{ font: '800 24px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>{num(e.banca)}</span>
        <span style={{ font: '700 12px var(--mono)', color: colorDe(e.ganancia), fontVariantNumeric: 'tabular-nums' }}>{signo(e.ganancia)} u</span>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0,1fr))', gap: '4px 10px', marginTop: 8, font: '500 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
        <span>ROI <b style={{ color: colorDe(e.roi) }}>{pct(e.roi)}</b></span>
        <span>apuestas {e.apuestas} · ganó {e.ganadas}</span>
        <span>apostado {num(e.apostado)}</span>
        <span>caída máx. {num(100 * e.caidaMaxima, 1)} %</span>
        <span title="lo más que estuvo en juego a la vez">en juego máx. {num(e.exposicionMaxima)}</span>
        <span>apuesta máx. {num(e.montoMaximo)}</span>
      </div>
      {e.quebro != null && <div style={{ marginTop: 6, font: '700 10.5px var(--sans)', color: 'var(--down)' }}>La banca quebró (partido {e.quebro}).</div>}
      {e.lineas && e.lineas.abiertas > 0 && e.quebro == null && (
        <div style={{ marginTop: 6, font: '500 10.5px var(--sans)', color: 'var(--t2)' }}>
          {e.lineas.abiertas} línea{e.lineas.abiertas === 1 ? '' : 's'} abierta{e.lineas.abiertas === 1 ? '' : 's'}
          {e.lineas.perdiendo > 0 && e.lineas.perdidaMayor != null
            ? ` · ${e.lineas.perdiendo} viene${e.lineas.perdiendo === 1 ? '' : 'n'} de perder (la más cargada lleva ${num(e.lineas.perdidaMayor)} u perdidas; la próxima apuesta las recupera según la cuota)`
            : e.lineas.perdiendo > 0
            ? ` · ${e.lineas.perdiendo} viene${e.lineas.perdiendo === 1 ? '' : 'n'} de perder (la más cargada va por ${num(e.lineas.proximoMayor)} u)`
            : e.lineas.cortes != null ? ' · todas empiezan ciclo' : ' · todas en 1 u'}
          {e.lineas.cortes != null && ` · cortó ${e.lineas.cortes} ${e.lineas.cortes === 1 ? 'vez' : 'veces'} tras 3 derrotas seguidas`}
        </div>
      )}
      {e.tramos && <FrenoTramos tramos={e.tramos} />}
      {e.apuestas === 0 && e.clave.startsWith('kelly') && (
        <div style={{ marginTop: 6, font: '500 10.5px var(--sans)', color: 'var(--t3)' }}>Sin apuestas: en ningún partido nuestra probabilidad superó lo que paga la cuota.</div>
      )}
    </div>
  )
}

/** El freno del método por tramo: cuánto acertó en sus últimos 50 contra lo que pedía la cuota */
function FrenoTramos({ tramos }: { tramos: FrenoTramo[] }) {
  return (
    <div style={{ marginTop: 9, paddingTop: 8, borderTop: '1px solid var(--line)' }}>
      <div style={{ ...rotulo, marginBottom: 5 }}>Freno por tramo · acierta / pide la cuota</div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0,1fr))', gap: '3px 10px', font: '500 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
        {tramos.map((t) => (
          <span key={t.tramo} title={t.n ? `${t.aciertos} de ${t.n}${t.z != null ? ` · z ${signo(t.z, 1)}` : ''}` : 'sin partidos cerrados'}>
            <b style={{ color: 'var(--t1)' }}>{t.tramo}</b>{' '}
            {t.n && t.tasa != null && t.pide != null ? (
              <>
                <span style={{ color: t.tasa >= t.pide ? 'var(--up)' : 'var(--down)' }}>{num(100 * t.tasa, 0)}</span>/{num(100 * t.pide, 0)} %
                {t.pausado ? <b style={{ color: 'var(--down)' }}> · pausa</b> : <span style={{ color: 'var(--t3)' }}> · n {t.n}</span>}
              </>
            ) : <span style={{ color: 'var(--t3)' }}>sin datos</span>}
          </span>
        ))}
      </div>
    </div>
  )
}

type PuntoLinea = SimulacionResumen['linea'][number]

/** Los números de página: 1 … p−1 p p+1 … N, con anterior y siguiente. */
function Paginador({ pagina, paginas, irA }: { pagina: number; paginas: number; irA: (p: number) => void }) {
  const nums = [...new Set([1, pagina - 1, pagina, pagina + 1, paginas])].filter((p) => p >= 1 && p <= paginas).sort((a, b) => a - b)
  const boton = (activo: boolean): React.CSSProperties => ({
    minWidth: 30, height: 30, padding: '0 8px', borderRadius: 8, cursor: activo ? 'default' : 'pointer',
    border: `1px solid ${activo ? 'var(--accent)' : 'var(--line)'}`, background: activo ? 'var(--bg3)' : 'var(--bg2)',
    color: activo ? 'var(--t1)' : 'var(--t2)', font: '700 11px var(--mono)', fontVariantNumeric: 'tabular-nums',
  })
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5, alignItems: 'center', marginBottom: 8 }}>
      <button disabled={pagina === 1} onClick={() => irA(pagina - 1)} style={{ ...boton(false), opacity: pagina === 1 ? 0.4 : 1 }} aria-label="Página anterior">‹</button>
      {nums.map((p, i) => (
        <span key={p} style={{ display: 'inline-flex', gap: 5, alignItems: 'center' }}>
          {i > 0 && p - nums[i - 1] > 1 && <span style={{ color: 'var(--t3)', font: '600 11px var(--mono)' }}>…</span>}
          <button onClick={() => p !== pagina && irA(p)} style={boton(p === pagina)} aria-current={p === pagina ? 'page' : undefined}>{p}</button>
        </span>
      ))}
      <button disabled={pagina === paginas} onClick={() => irA(pagina + 1)} style={{ ...boton(false), opacity: pagina === paginas ? 0.4 : 1 }} aria-label="Página siguiente">›</button>
    </div>
  )
}

// LA GRÁFICA NAVEGABLE (13/11/2026, usuario: «hay que hacer que este gráfico sea
// más navegable, está muy apretado»): cada serie se prende o apaga desde la
// leyenda (se recuerda en este navegador), pasar por su nombre la resalta, el
// rango elige los últimos partidos y el eje Y se ajusta a lo que se ve
type Rango = 'todo' | 100 | 50
const RANGOS: [Rango, string][] = [['todo', 'todo'], [100, 'últimos 100'], [50, 'últimos 50']]
const LS_OCULTAS = 'sad-sim-ocultas'

function GraficaBanca({ linea, series, inicial }: {
  linea: PuntoLinea[]
  series: { clave: EstrategiaClave; color: string; nombre: string; serie: EstrategiaSimulada['serie'] }[]
  inicial: number
}) {
  const caja = useRef<HTMLDivElement>(null)
  const [ancho, setAncho] = useState(600)
  const [hover, setHover] = useState<number | null>(null)
  const [foco, setFoco] = useState<string | null>(null)
  const [rango, setRango] = useState<Rango>('todo')
  const [ocultas, setOcultas] = useState<string[]>(() => {
    try {
      const v = JSON.parse(localStorage.getItem(LS_OCULTAS) ?? '[]')
      return Array.isArray(v) ? v.map(String) : []
    } catch {
      return []
    }
  })
  const guardar = (v: string[]) => {
    setOcultas(v)
    try { localStorage.setItem(LS_OCULTAS, JSON.stringify(v)) } catch { /* modo privado: la elección dura la visita */ }
  }
  const alternar = (c: string) => guardar(ocultas.includes(c) ? ocultas.filter((x) => x !== c) : [...ocultas, c])
  useEffect(() => {
    const el = caja.current
    if (!el) return
    const ro = new ResizeObserver(() => setAncho(el.clientWidth || 600))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

  const H = ancho < 520 ? 260 : 320
  const m = { t: 10, r: 12, b: 22, l: 44 }
  const n = linea.length
  const desde = rango === 'todo' ? 0 : Math.max(0, n - rango)
  const tramo = Math.max(1, n - desde)
  // la banca de cada serie tras cada cerrada: `serie` empieza en la banca inicial
  const valores = series.map((s) => Array.from({ length: n + 1 }, (_, i) => s.serie[i]?.banca ?? s.serie[s.serie.length - 1]?.banca ?? inicial))
  const vis = series.map((s, si) => ({ s, si })).filter(({ s }) => !ocultas.includes(s.clave))
  // el eje Y con lo que se ve: las series prendidas en el rango elegido
  const enRango = vis.flatMap(({ si }) => valores[si].slice(desde))
  let lo = Math.min(...(enRango.length ? enRango : [inicial]), desde === 0 ? inicial : Infinity)
  let hi = Math.max(...(enRango.length ? enRango : [inicial]), desde === 0 ? inicial : -Infinity)
  if (hi - lo < 4) { lo -= 2; hi += 2 }
  const margen = (hi - lo) * 0.08
  lo -= margen; hi += margen
  const x = (i: number) => m.l + ((i - desde) / tramo) * (ancho - m.l - m.r)
  const y = (v: number) => m.t + (1 - (v - lo) / (hi - lo)) * (H - m.t - m.b)
  const ticks = [lo + margen, (lo + hi) / 2, hi - margen, ...(inicial > lo && inicial < hi ? [inicial] : [])]
    .filter((v, i, arr) => arr.findIndex((w) => Math.abs(w - v) < (hi - lo) * 0.08) === i)

  const mover = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect()
    const i = desde + Math.round(((e.clientX - r.left - m.l) / (ancho - m.l - m.r)) * tramo)
    setHover(Math.max(desde, Math.min(n, i)))
  }
  const h = hover != null && hover >= desde ? hover : null
  const a = h != null && h > 0 ? linea[h - 1] : null
  // en el tooltip, de la banca más alta a la más baja
  const orden = h != null ? [...vis].sort((p, q) => valores[q.si][h] - valores[p.si][h]) : []
  const chip: React.CSSProperties = { padding: '3px 8px', borderRadius: 7, border: '1px solid var(--line)', background: 'transparent', cursor: 'pointer', font: '600 10px var(--sans)', color: 'var(--t2)' }

  return (
    <div ref={caja} style={{ position: 'relative' }}>
      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center', marginBottom: 8 }}>
        {RANGOS.map(([r, et]) => (
          <button key={String(r)} onClick={() => { setRango(r); setHover(null) }}
            style={{ ...chip, ...(rango === r ? { borderColor: 'var(--accent)', background: 'var(--bg3)', color: 'var(--t1)' } : {}) }}>
            {et}
          </button>
        ))}
        <span style={{ flex: 1 }} />
        <button onClick={() => guardar([])} style={chip}>mostrar todas</button>
        <button onClick={() => guardar(series.map((s) => s.clave))} style={chip}>ocultar todas</button>
      </div>
      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
        {series.map((s) => {
          const off = ocultas.includes(s.clave)
          return (
            <button key={s.clave} onClick={() => alternar(s.clave)}
              onPointerEnter={() => !off && setFoco(s.clave)} onPointerLeave={() => setFoco(null)}
              title={off ? 'Mostrar esta serie' : 'Ocultar esta serie'} aria-pressed={!off}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '3px 8px', borderRadius: 7, cursor: 'pointer',
                border: `1px solid ${off ? 'var(--line)' : 'color-mix(in oklch, ' + s.color + ', transparent 55%)'}`,
                background: off ? 'transparent' : 'var(--bg2)', opacity: off ? 0.45 : 1,
                font: '600 10.5px var(--sans)', color: off ? 'var(--t3)' : 'var(--t2)', textDecoration: off ? 'line-through' : 'none' }}>
              <span style={{ width: 14, height: 3, borderRadius: 1, background: s.color }} />{s.nombre}
            </button>
          )
        })}
      </div>
      <svg width={ancho} height={H} style={{ display: 'block', touchAction: 'pan-y' }}
        onPointerMove={mover} onPointerDown={mover} onPointerLeave={() => setHover(null)}>
        {ticks.map((v) => (
          <g key={v}>
            <line x1={m.l} x2={ancho - m.r} y1={y(v)} y2={y(v)} stroke="var(--grid)" strokeWidth={1}
              strokeDasharray={Math.abs(v - inicial) < 1e-9 ? '4 4' : undefined} />
            <text x={m.l - 6} y={y(v) + 3.5} textAnchor="end" style={{ fill: 'var(--t3)', font: '500 10px var(--mono)' }}>{num(v, 0)}</text>
          </g>
        ))}
        <text x={m.l} y={H - 6} style={{ fill: 'var(--t3)', font: '500 10px var(--mono)' }}>{desde === 0 ? 'inicio' : `partido ${desde}`}</text>
        <text x={ancho - m.r} y={H - 6} textAnchor="end" style={{ fill: 'var(--t3)', font: '500 10px var(--mono)' }}>{n} partido{n === 1 ? '' : 's'}</text>
        {vis.map(({ s, si }) => (
          <polyline key={s.clave} fill="none" stroke={s.color} strokeLinejoin="round" strokeLinecap="round"
            strokeWidth={foco === s.clave ? 3 : 2} opacity={foco && foco !== s.clave ? 0.18 : 1}
            points={valores[si].slice(desde).map((v, i) => `${x(desde + i)},${y(v)}`).join(' ')} />
        ))}
        {h != null && (
          <g>
            <line x1={x(h)} x2={x(h)} y1={m.t} y2={H - m.b} stroke="var(--t3)" strokeWidth={1} />
            {vis.map(({ s, si }) => (
              <circle key={s.clave} cx={x(h)} cy={y(valores[si][h])} r={4.5} fill={s.color} stroke="var(--bg2)" strokeWidth={2} />
            ))}
          </g>
        )}
      </svg>
      {!vis.length && (
        <div style={{ position: 'absolute', left: 0, right: 0, top: '55%', textAlign: 'center', font: '500 12px var(--sans)', color: 'var(--t3)' }}>
          Todas las series están ocultas: tocá una en la leyenda para verla.
        </div>
      )}
      {h != null && vis.length > 0 && (
        <div style={{
          position: 'absolute', top: 70, [x(h) > ancho / 2 ? 'right' : 'left']: x(h) > ancho / 2 ? ancho - x(h) + 10 : x(h) + 10,
          background: 'var(--bg1)', border: '1px solid var(--line2)', borderRadius: 9, padding: '8px 10px', boxShadow: 'var(--shadow)',
          pointerEvents: 'none', maxWidth: 250, font: '500 10.5px var(--sans)', color: 'var(--t2)',
        }}>
          <div style={{ font: '700 11px var(--sans)', color: 'var(--t1)', marginBottom: 4 }}>
            {a ? `${a.local} – ${a.visita}` : 'Banca inicial'}
          </div>
          {a && <div style={{ marginBottom: 4 }}>{fecha(a.pitazo)} · salió {a.resultado ? RES[a.resultado] : '—'} · sad {a.sad || '—'}</div>}
          {orden.map(({ s, si }) => (
            <div key={s.clave} style={{ display: 'flex', alignItems: 'center', gap: 6, fontVariantNumeric: 'tabular-nums' }}>
              <span style={{ width: 8, height: 2, background: s.color }} />
              <span style={{ flex: 1 }}>{s.nombre}</span>
              <b style={{ color: 'var(--t1)', font: '700 10.5px var(--mono)' }}>{num(valores[si][h])}</b>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

/** CRITERIO DE CONTACTO (04/11/2026): ¿después de varios fallos seguidos acertamos más? Es lo que
 *  la martingala cobra. La regla para tomarlo en serio está fijada de antemano y no se mueve. */
function TablaTrasFallos({ t, isMobile }: { t: TrasFallos; isMobile: boolean }) {
  const c = t.contacto
  const ic = (i: [number, number] | null) => (i ? `${num(100 * i[0], 0)}-${num(100 * i[1], 0)} %` : '—')
  const tasa = (x: number | null) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const color = c.estado === 'contacto' ? 'var(--up)' : c.estado === 'sin_contacto' ? 'var(--t2)' : 'var(--mark)'
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Criterio de contacto · acierto tras fallos seguidos</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        Es lo que la martingala cobra: si después de varios fallos acertamos más que el promedio. Se toma en serio con{' '}
        {c.nMinimo}+ casos tras {c.k} fallos, {num(100 * c.tasaMinima, 0)} %+ de acierto y el intervalo entero sobre el promedio.
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}>después de</th>
              <th style={{ ...celda, fontWeight: 600 }}>casos</th>
              <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
              <th style={{ ...celda, fontWeight: 600 }}>IC 95 %</th>
            </tr>
          </thead>
          <tbody>
            <tr style={{ borderTop: '1px solid var(--line)' }}>
              <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700 }}>promedio</td>
              <td style={celda}>{t.base.n}</td>
              <td style={{ ...celda, color: 'var(--t1)', fontWeight: 700 }}>{tasa(t.base.tasa)}</td>
              <td style={celda}>{ic(t.base.intervalo)}</td>
            </tr>
            {t.porK.map((f) => {
              const arriba = f.tasa != null && t.base.tasa != null && f.tasa > t.base.tasa
              return (
                <tr key={f.k} style={{ borderTop: '1px solid var(--line)', background: f.k === c.k ? 'var(--bg3)' : undefined }}>
                  <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: f.k === c.k ? 700 : 500 }}>
                    {f.k} fallo{f.k === 1 ? '' : 's'}
                  </td>
                  <td style={celda}>{f.n}</td>
                  <td style={{ ...celda, fontWeight: 700, color: f.tasa == null ? 'var(--t3)' : arriba ? 'var(--up)' : 'var(--down)' }}>{tasa(f.tasa)}</td>
                  <td style={celda}>{ic(f.intervalo)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <div style={{ marginTop: 8, font: '600 11px var(--sans)', color, lineHeight: 1.45 }}>
        {c.estado === 'en_observacion' ? `En observación: ${c.n} de ${c.nMinimo} casos tras ${c.k} fallos (faltan ${c.faltan}).`
          : c.estado === 'contacto' ? 'Contacto: el criterio se cumple. Tomarlo en serio.' : 'Sin contacto: con los casos suficientes, el criterio no se cumple.'}
      </div>
    </div>
  )
}

// el estado del criterio por escalones (11/11/2026), cada uno con su color
const ESTADO_SEMAFORO: Record<ResumenSemaforo['criterio']['estado'], { etiqueta: string; color: string; fondo: string }> = {
  en_observacion: { etiqueta: 'EN OBSERVACIÓN', color: 'var(--t2)', fondo: 'var(--bg3)' },
  prometedor: { etiqueta: 'PROMETEDOR', color: 'color-mix(in oklch, var(--up) 55%, var(--mark))', fondo: 'color-mix(in oklch, color-mix(in oklch, var(--up) 55%, var(--mark)), transparent 84%)' },
  confirmado: { etiqueta: 'CONFIRMADO', color: 'var(--up)', fondo: 'color-mix(in oklch, var(--up), transparent 84%)' },
  no_se_sostiene: { etiqueta: 'NO SE SOSTIENE', color: 'var(--down)', fondo: 'color-mix(in oklch, var(--down), transparent 84%)' },
  sin_contacto: { etiqueta: 'SIN CONTACTO', color: 'var(--t2)', fondo: 'var(--bg3)' },
}

/** EL SEMÁFORO DEL ELEGIDO, POR LAS ESPINAS (13/11/2026): verdes contra amarillos y rojos. Lo que se
 *  juzga es la desconfianza: el amarillo y el rojo tienen que acertar MENOS que el verde. La cuota va
 *  como información. Cuenta para el criterio SOLO lo nuevo (desde el 13/11); la regla está fijada. */
function TablaSemaforo({ r, isMobile }: { r: ResumenSemaforo; isMobile: boolean }) {
  const tasa = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const ic = (i: [number, number] | null) => (i ? `${num(100 * i[0], 0)}-${num(100 * i[1], 0)} %` : '—')
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const c = r.criterio
  const est = ESTADO_SEMAFORO[c.estado] ?? ESTADO_SEMAFORO.en_observacion
  const bloques: [string, ResumenSemaforo['nuevo']][] = [[`desde el ${fecha(r.desde).split(' ').slice(0, 2).join(' ')} (cuenta)`, r.nuevo], ['todo lo simulado', r.todo]]
  const filas: [string, keyof ResumenSemaforo['nuevo']][] = [['🟢 verde', 'verde'], ['🟡 amarillo', 'amarillo'], ['🔴 rojo', 'rojo'], ['⚪ sin dato', 'sinDato']]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Semáforo del elegido · por las espinas</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        Sale de las espinas del parte, no de la cuota. Verde: la espina del elegido lo acompaña. Amarillo: dice empate, o la del
        rival dice que sigue. Rojo: la espina del elegido dice que pierde, no apostar. Por escalones de amarillos y rojos nuevos
        ({c.escalones.join(' · ')}): en {c.escalones.slice(0, -1).join(' y ')}, prometedor si el verde acierta {num(100 * c.separacionMinima, 0)}+ pts más;
        en {c.nMinimo}, confirmado con esos puntos y el intervalo de los amarillos y rojos entero por debajo del verde. En cualquier
        escalón, no se sostiene si el amarillo y el rojo no aciertan menos que el verde.
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          {c.escalon ? `escalón ${c.escalon}` : `antes del escalón ${c.escalones[0]}`}
        </span>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: est.fondo, font: '700 10.5px var(--mono)', color: est.color, letterSpacing: '.3px' }}>
          {est.etiqueta}
        </span>
        <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>
          {c.n} amarillos o rojos{c.proximoEscalon ? ` · faltan ${c.faltan} para el ${c.proximoEscalon}` : ''}
        </span>
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}></th>
              <th style={{ ...celda, fontWeight: 600 }}>casos</th>
              <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
              <th style={{ ...celda, fontWeight: 600 }}>pedía</th>
              <th style={{ ...celda, fontWeight: 600 }}>±</th>
              <th style={{ ...celda, fontWeight: 600 }}>IC 95 %</th>
              <th style={{ ...celda, fontWeight: 600 }}>1 u plano</th>
            </tr>
          </thead>
          {bloques.map(([titulo, g]) => (
            <tbody key={titulo}>
              <tr><td colSpan={7} style={{ ...celda, textAlign: 'left', paddingTop: 9, font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{titulo.toUpperCase()}</td></tr>
              {filas.map(([nombre, k]) => {
                const x: GrupoSemaforo = g[k]
                return (
                  <tr key={k} style={{ borderTop: '1px solid var(--line)' }}>
                    <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700, fontFamily: 'var(--sans)', whiteSpace: 'nowrap' }}>{nombre}</td>
                    <td style={celda}>{x.n}</td>
                    <td style={{ ...celda, color: 'var(--t1)', fontWeight: 700 }}>{tasa(x.tasa)}</td>
                    <td style={celda}>{tasa(x.pide)}</td>
                    <td style={{ ...celda, color: colorDe(x.ventaja), fontWeight: 700 }}>{x.ventaja == null ? '—' : `${signo(100 * x.ventaja, 1)} pts`}</td>
                    <td style={celda}>{ic(x.intervalo)}</td>
                    <td style={{ ...celda, color: colorDe(x.roiPlano) }}>{pct(x.roiPlano)}</td>
                  </tr>
                )
              })}
            </tbody>
          ))}
        </table>
      </div>
      <div style={{ marginTop: 8, font: '600 11px var(--sans)', color: est.color, lineHeight: 1.45, overflowWrap: 'anywhere' }}>
        {c.texto}
      </div>
    </div>
  )
}

// EL 1X2 CIEGO (22/11/2026, usuario: «no tenemos porcentaje propio anotado y
// calibrándose… la prioridad es mejorar el acierto, no sacarle margen a los
// números de la casa»): la lectura sellada ANTES de ver la cuota, contra el
// publicado y el favorito de la casa en los mismos partidos, por acierto
function TablaCiego({ r, isMobile }: { r: ResumenCiego; isMobile: boolean }) {
  const tasa = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const ic = (i: [number, number] | null) => (i ? `${num(100 * i[0], 0)}-${num(100 * i[1], 0)} %` : '—')
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const filas: [string, keyof Pick<ResumenCiego, 'ciego' | 'publicado' | 'casa'>][] = [['nuestro ciego', 'ciego'], ['nuestro publicado', 'publicado'], ['favorito de la casa', 'casa']]
  const mejor = Math.max(...filas.map(([, k]) => r[k].tasa ?? -1))
  const d = r.desacuerdo
  return (
    <div style={{ ...tarjeta, marginBottom: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Nuestro 1X2 ciego · contra la casa, por acierto</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        El ciego es el 1X2 que el analista sella antes de ver la cuota: lo que dicen las K, las burbujas, el EFE, el TDE, el DTP y la prensa.
        Hasta el 22/11 nuestro elegido fue el favorito de la casa en el 97,5 % de los partidos y no se sabía si leíamos bien o mal.
        Acá se ve: quién acierta más en los mismos partidos, y sobre todo cuando el ciego no elige al favorito de la casa.
        Cuenta desde los partidos del {fecha(r.desde).split(' ').slice(0, 2).join(' ')}.
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}></th>
              <th style={{ ...celda, fontWeight: 600 }}>partidos</th>
              <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
              <th style={{ ...celda, fontWeight: 600 }}>IC 95 %</th>
            </tr>
          </thead>
          <tbody>
            {filas.map(([nombre, k]) => {
              const g = r[k]
              const lider = r.n > 0 && g.tasa != null && g.tasa === mejor
              return (
                <tr key={k} style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700, fontFamily: 'var(--sans)', whiteSpace: 'nowrap' }}>{nombre}</td>
                  <td style={celda}>{g.n}</td>
                  <td style={{ ...celda, fontWeight: 700, color: lider ? 'var(--up)' : 'var(--t2)' }}>{g.aciertos} · {tasa(g.tasa)}</td>
                  <td style={celda}>{ic(g.intervalo)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 9 }}>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          ciego ≠ favorito de la casa: {d.n} · ciego {d.ciego} · casa {d.casa} · ninguno {d.ninguno}
        </span>
        {r.distanciaCasa != null && (
          <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>
            distancia media a la casa: {num(r.distanciaCasa, 1)} pts
          </span>
        )}
        {r.sinCiego > 0 && (
          <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--down)', fontVariantNumeric: 'tabular-nums' }}>
            {r.sinCiego} cerrados sin ciego
          </span>
        )}
      </div>
      {r.calibracion.some((t) => t.n > 0) && (
        <div style={{ overflowX: 'auto', marginTop: 9 }}>
          <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
            <thead>
              <tr style={{ color: 'var(--t3)' }}>
                <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}>el ciego le dio</th>
                <th style={{ ...celda, fontWeight: 600 }}>partidos</th>
                <th style={{ ...celda, fontWeight: 600 }}>dijo</th>
                <th style={{ ...celda, fontWeight: 600 }}>ganó</th>
              </tr>
            </thead>
            <tbody>
              {r.calibracion.filter((t) => t.n > 0).map((t) => (
                <tr key={t.tramo} style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700 }}>{t.tramo} %</td>
                  <td style={celda}>{t.n}</td>
                  <td style={celda}>{t.dijo == null ? '—' : `${num(t.dijo, 1)} %`}</td>
                  <td style={celda}>{t.paso == null ? '—' : `${num(t.paso, 1)} %`}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div style={{ marginTop: 8, font: '600 11px var(--sans)', color: 'var(--t2)', lineHeight: 1.45, overflowWrap: 'anywhere' }}>
        {r.texto}
      </div>
    </div>
  )
}

// LAS PUNTAS CONTRA EL MEDIO (13/11/2026, usuario: «siento que hay una forma
// correcta de apostar»): según lo que la casa le da al elegido, dónde le sacamos
// algo a la cuota. Acá sí se mira la ventaja contra la cuota
function TablaMedio({ r, isMobile }: { r: ResumenMedio; isMobile: boolean }) {
  const tasa = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const c = r.criterio
  const est = ESTADO_SEMAFORO[c.estado] ?? ESTADO_SEMAFORO.en_observacion
  const [lo, hi] = r.medio
  const bloques: [string, ResumenMedio['nuevo']][] = [[`desde el ${fecha(r.desde).split(' ').slice(0, 2).join(' ')} (cuenta)`, r.nuevo], ['todo lo simulado', r.todo]]
  const filas: [string, keyof ResumenMedio['nuevo']][] = [[`punta baja · casa < ${num(lo, 0)} %`, 'puntaBaja'], [`medio · casa ${num(lo, 0)}-${num(hi, 0)} %`, 'medio'], [`punta alta · casa ${num(hi, 0)} %+`, 'puntaAlta'], ['las dos puntas', 'puntas']]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Las puntas contra el medio · lo que la casa le da al elegido</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        La plata no sale del win rate solo: sale de la ventaja, lo que acertamos por encima de lo que pide la cuota. Medido el 13/11,
        la ventaja está en las dos puntas (el favorito claro y el partido donde la casa no cree en nuestro elegido) y en el medio no hay.
        Por escalones de partidos nuevos del medio ({c.escalones.join(' · ')}): en {c.escalones.slice(0, -1).join(' y ')}, prometedor si
        las puntas le sacan {num(100 * c.separacionMinima, 0)}+ pts de ventaja al medio; en {c.nMinimo}, confirmado con esos puntos y la plana
        de las puntas en positivo y sobre la del medio.
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          {c.escalon ? `escalón ${c.escalon}` : `antes del escalón ${c.escalones[0]}`}
        </span>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: est.fondo, font: '700 10.5px var(--mono)', color: est.color, letterSpacing: '.3px' }}>
          {est.etiqueta}
        </span>
        <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>
          {c.n} del medio{c.proximoEscalon ? ` · faltan ${c.faltan} para el ${c.proximoEscalon}` : ''}
        </span>
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}></th>
              <th style={{ ...celda, fontWeight: 600 }}>casos</th>
              <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
              <th style={{ ...celda, fontWeight: 600 }}>pedía</th>
              <th style={{ ...celda, fontWeight: 600 }}>ventaja</th>
              <th style={{ ...celda, fontWeight: 600 }}>1 u plano</th>
            </tr>
          </thead>
          {bloques.map(([titulo, g]) => (
            <tbody key={titulo}>
              <tr><td colSpan={6} style={{ ...celda, textAlign: 'left', paddingTop: 9, font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{titulo.toUpperCase()}</td></tr>
              {filas.map(([nombre, k]) => {
                const x: GrupoSemaforo = g[k]
                return (
                  <tr key={k} style={{ borderTop: '1px solid var(--line)' }}>
                    <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700, fontFamily: 'var(--sans)', whiteSpace: 'nowrap' }}>{nombre}</td>
                    <td style={celda}>{x.n}</td>
                    <td style={celda}>{tasa(x.tasa)}</td>
                    <td style={celda}>{tasa(x.pide)}</td>
                    <td style={{ ...celda, color: colorDe(x.ventaja), fontWeight: 700 }}>{x.ventaja == null ? '—' : `${signo(100 * x.ventaja, 1)} pts`}</td>
                    <td style={{ ...celda, color: colorDe(x.roiPlano), fontWeight: 700 }}>{pct(x.roiPlano)}</td>
                  </tr>
                )
              })}
            </tbody>
          ))}
        </table>
      </div>
      <div style={{ marginTop: 8, font: '600 11px var(--sans)', color: est.color, lineHeight: 1.45, overflowWrap: 'anywhere' }}>
        {c.texto}
      </div>
    </div>
  )
}

// EL MARCADOR MÁS PROBABLE CON EL ELEGIDO (13/11/2026, usuario: «no era medir
// contra la cuota, era medir si nuestro win rate mejoraba»): alineados contra el
// resto, con el criterio por escalones fijado antes de los partidos nuevos
function TablaMarcador({ r, isMobile }: { r: ResumenMarcador; isMobile: boolean }) {
  const tasa = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const ic = (i: [number, number] | null) => (i ? `${num(100 * i[0], 0)}-${num(100 * i[1], 0)} %` : '—')
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const c = r.criterio
  const est = ESTADO_SEMAFORO[c.estado] ?? ESTADO_SEMAFORO.en_observacion
  const bloques: [string, ResumenMarcador['nuevo']][] = [[`desde el ${fecha(r.desde).split(' ').slice(0, 2).join(' ')} (cuenta)`, r.nuevo], ['todo lo simulado', r.todo]]
  const filas: [string, keyof ResumenMarcador['nuevo']][] = [['⚽ con el elegido', 'alineado'], ['1-1, 0-0 o contrario', 'resto'], ['🟢⚽ verde y con el elegido', 'verdeAlineado'], ['sin marcador', 'sinMarcador']]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Marcador más probable · con el elegido</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        El más probable del modelo de goles (el de la lista de Partidos), con la historia anterior al partido: el mismo al minuto 0.
        Se juzga el win rate del elegido, no la cuota. Por escalones de partidos con el marcador alineado ({c.escalones.join(' · ')}):
        en {c.escalones.slice(0, -1).join(' y ')}, prometedor si ganan {num(100 * c.separacionMinima, 0)}+ pts más que el resto; en {c.nMinimo},
        confirmado con esos puntos y el intervalo de los alineados entero por encima. En cualquier escalón, no se sostiene si no ganan más.
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg3)', font: '700 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          {c.escalon ? `escalón ${c.escalon}` : `antes del escalón ${c.escalones[0]}`}
        </span>
        <span style={{ padding: '3px 9px', borderRadius: 6, background: est.fondo, font: '700 10.5px var(--mono)', color: est.color, letterSpacing: '.3px' }}>
          {est.etiqueta}
        </span>
        <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>
          {c.n} alineados{c.proximoEscalon ? ` · faltan ${c.faltan} para el ${c.proximoEscalon}` : ''}
        </span>
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}></th>
              <th style={{ ...celda, fontWeight: 600 }}>casos</th>
              <th style={{ ...celda, fontWeight: 600 }}>win rate</th>
              <th style={{ ...celda, fontWeight: 600 }}>IC 95 %</th>
              <th style={{ ...celda, fontWeight: 600 }}>pedía</th>
              <th style={{ ...celda, fontWeight: 600 }}>1 u plano</th>
            </tr>
          </thead>
          {bloques.map(([titulo, g]) => (
            <tbody key={titulo}>
              <tr><td colSpan={6} style={{ ...celda, textAlign: 'left', paddingTop: 9, font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{titulo.toUpperCase()}</td></tr>
              {filas.map(([nombre, k]) => {
                const x: GrupoSemaforo = g[k]
                return (
                  <tr key={k} style={{ borderTop: '1px solid var(--line)' }}>
                    <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700, fontFamily: 'var(--sans)', whiteSpace: 'nowrap' }}>{nombre}</td>
                    <td style={celda}>{x.n}</td>
                    <td style={{ ...celda, color: 'var(--t1)', fontWeight: 700 }}>{tasa(x.tasa)}</td>
                    <td style={celda}>{ic(x.intervalo)}</td>
                    <td style={celda}>{tasa(x.pide)}</td>
                    <td style={{ ...celda, color: colorDe(x.roiPlano) }}>{pct(x.roiPlano)}</td>
                  </tr>
                )
              })}
            </tbody>
          ))}
        </table>
      </div>
      <div style={{ marginTop: 8, font: '600 11px var(--sans)', color: est.color, lineHeight: 1.45, overflowWrap: 'anywhere' }}>
        {c.texto}
      </div>
    </div>
  )
}

// EN QUIÉN DESCONFIAR (10/11/2026, usuario): la alerta no cambia el elegido;
// esto mide, hacia adelante, si con alerta acertamos menos que sin ella
function TablaAlerta({ r, isMobile }: { r: ResumenAlerta; isMobile: boolean }) {
  const tasa = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const filas: [string, GrupoAlerta][] = [['con alerta', r.conAlerta], ['sin alerta', r.sinAlerta]]
  const total = r.conAlerta.n + r.sinAlerta.n
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>En quién desconfiar · alerta de confianza</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        Alerta si le damos al elegido {num(r.sobreCasa, 0)}+ puntos más que la casa, o si su racha es de un solo partido con
        riesgo alto. No cambia el elegido: se registra desde el {fecha(r.desde).split(' ')[0]} y se mide hacia adelante.
      </div>
      {total === 0 ? (
        <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t3)' }}>Todavía no hay partidos cerrados con la alerta registrada.</div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
            <thead>
              <tr style={{ color: 'var(--t3)' }}>
                <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}></th>
                <th style={{ ...celda, fontWeight: 600 }}>casos</th>
                <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
                <th style={{ ...celda, fontWeight: 600 }}>pedía</th>
                <th style={{ ...celda, fontWeight: 600 }}>1 u plano</th>
                <th style={{ ...celda, fontWeight: 600 }}>elegido o empate</th>
              </tr>
            </thead>
            <tbody>
              {filas.map(([nombre, g]) => (
                <tr key={nombre} style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left', color: 'var(--t1)', fontWeight: 700 }}>{nombre}</td>
                  <td style={celda}>{g.n}</td>
                  <td style={{ ...celda, color: 'var(--t1)', fontWeight: 700 }}>{tasa(g.tasa)}</td>
                  <td style={celda}>{tasa(g.pide)}</td>
                  <td style={{ ...celda, color: colorDe(g.roiPlano) }}>{pct(g.roiPlano)}</td>
                  <td style={celda}>{g.dobleOportunidad ? `${tasa(g.dobleOportunidad.tasa)} (pedía ${tasa(g.dobleOportunidad.pide)})` : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {r.descarte && (
        <div style={{ marginTop: 8, font: '500 11px var(--sans)', color: 'var(--t2)', lineHeight: 1.45 }}>
          <b style={{ color: 'var(--t1)' }}>El descarte</b> (lo que menos probable le dimos): salió {tasa(r.descarte.tasa)} de {r.descarte.n} partidos;
          la casa le daba {tasa(r.descarte.casaLeDaba)}.
        </div>
      )}
    </div>
  )
}

function PorVersion({ d, visibles, isMobile }: { d: SimulacionResumen; visibles: EstrategiaClave[]; isMobile: boolean }) {
  return (
    <div style={{ ...tarjeta }}>
      <div style={{ ...rotulo, marginBottom: 8 }}>Por versión de sad-analysis (la del 1X2)</div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)', textAlign: 'right' }}>
              <th style={{ textAlign: 'left', padding: '4px 6px', fontWeight: 600 }}>versión</th>
              <th style={{ padding: '4px 6px', fontWeight: 600 }}>partidos</th>
              <th style={{ padding: '4px 6px', fontWeight: 600 }}>aciertos</th>
              {visibles.map((c) => <th key={c} style={{ padding: '4px 6px', fontWeight: 600 }}>{CORTO[c]}</th>)}
            </tr>
          </thead>
          <tbody>
            {d.porVersion.map((v) => (
              <tr key={v.version} style={{ borderTop: '1px solid var(--line)', textAlign: 'right' }}>
                <td style={{ textAlign: 'left', padding: '5px 6px', color: 'var(--t1)', fontWeight: 700 }}>{v.version}</td>
                <td style={{ padding: '5px 6px' }}>{v.partidos}</td>
                <td style={{ padding: '5px 6px' }}>{v.aciertos}</td>
                {visibles.map((c) => {
                  const e = v.estrategias[c]
                  return (
                    <td key={c} style={{ padding: '5px 6px' }}>
                      {e && e.apuestas ? (
                        <><b style={{ color: colorDe(e.ganancia) }}>{signo(e.ganancia)}</b> <span style={{ color: 'var(--t3)' }}>({pct(e.roi, 0)})</span></>
                      ) : <span style={{ color: 'var(--t3)' }}>sin apuestas</span>}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function FilaApuesta({ a, kelly }: { a: ApuestaSimulada; kelly: Kelly }) {
  const [abierta, setAbierta] = useState(false)
  const cerrada = a.estado === 'cerrada'
  const acierto = cerrada && a.resultado === a.elegido
  return (
    <details style={{ ...tarjeta, padding: '11px 13px' }} onToggle={(event) => setAbierta(event.currentTarget.open)}>
      <summary style={{ cursor: 'pointer', color: 'var(--t2)' }}>
        <span style={{ display: 'inline-flex', maxWidth: 'calc(100% - 20px)', gap: '4px 8px', alignItems: 'baseline', flexWrap: 'wrap', verticalAlign: 'top' }}>
          <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)' }}>{fecha(a.pitazo)}</span>
          <span style={{ font: '700 12.5px var(--sans)', color: 'var(--t1)' }}>{a.partido.local} – {a.partido.visita}</span>
          {a.partido.liga && <span style={{ font: '500 10.5px var(--sans)', color: 'var(--t3)' }}>{a.partido.liga}</span>}
          {a.alerta?.activa && (
            <span title={a.alerta.motivos.map((m) => m.detalle).join(' · ')}
              style={{ padding: '1px 6px', borderRadius: 5, font: '700 9.5px var(--sans)', background: 'var(--down-soft)', color: 'var(--down)' }}>
              ⚠ desconfiar
            </span>
          )}
          {a.marcador && (
            <span title={`Marcador más probable del modelo de goles: ${a.marcador.masProbable} (${num(100 * a.marcador.prob, 0)} %) · ${a.marcador.alineado ? 'va con el elegido' : 'no va con el elegido'}`}
              style={{ padding: '1px 6px', borderRadius: 5, font: '700 9.5px var(--mono)', fontVariantNumeric: 'tabular-nums', border: `1px solid ${a.marcador.alineado ? 'var(--sim-metodo-marcador)' : 'var(--line)'}`, color: a.marcador.alineado ? 'var(--sim-metodo-marcador)' : 'var(--t3)' }}>
              ⚽ {a.marcador.masProbable}
            </span>
          )}
          <span style={{
            marginLeft: 'auto', padding: '2px 8px', borderRadius: 6, font: '700 10px var(--sans)',
            background: !cerrada ? 'var(--bg3)' : acierto ? 'var(--up-soft)' : 'var(--down-soft)',
            color: !cerrada ? 'var(--t2)' : acierto ? 'var(--up)' : 'var(--down)',
          }}>
            {!cerrada ? 'por jugarse' : `${acierto ? '✓' : '✗'} salió ${RES[a.resultado!]}`}
          </span>
        </span>
      </summary>

      {abierta && <>
        {/* LA VERSIÓN DE CADA SKILL con la que se escribió el parte */}
        <div style={{ display: 'flex', gap: 5, flexWrap: 'wrap', marginTop: 6 }} title={`parte depositado ${fecha(a.depositadoEn)} · prompt ${a.versionPrompt}`}>
          {SKILL_CORTO.map(([s, c]) => a.versiones[s] ? (
            <span key={s} style={{ padding: '1px 6px', borderRadius: 5, border: '1px solid var(--line)', font: '600 9.5px var(--mono)', color: s === 'sad-analysis' ? 'var(--t1)' : 'var(--t2)' }}>
              {c} {a.versiones[s]}
            </span>
          ) : null)}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0,1fr))', gap: 6, marginTop: 8 }}>
          {(['local', 'empate', 'visita'] as Resultado1x2[]).map((k) => {
            const elegido = a.elegido === k
            const salio = a.resultado === k
            return (
              <div key={k} style={{ padding: '5px 7px', borderRadius: 8, background: salio ? 'var(--bg3)' : 'transparent', border: `1px solid ${elegido ? 'var(--accent)' : 'var(--line)'}`, minWidth: 0 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 4, flexWrap: 'wrap', font: '600 9.5px var(--sans)', color: 'var(--t3)' }}>
                  {RES[k]}{elegido ? ' · elegido' : ''}{elegido && <SemaforoChip s={a.semaforo} corta />}
                </div>
                <div style={{ font: '700 12px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>
                  {num(a.probabilidades[k], 0)} % <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>@ {num(a.cuotas[k])}</span>
                </div>
                <div style={{ font: '500 9.5px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>mercado {num(a.mercado[k], 0)} %</div>
              </div>
            )
          })}
        </div>

        <EstrategiasDePartido a={a} kelly={kelly} />
      </>}
    </details>
  )
}

function EstrategiasDePartido({ a, kelly }: { a: ApuestaSimulada; kelly: Kelly }) {
  const tieneDetalle = Object.keys(a.porEstrategia).length > 0
  const detalle = useAsync(async (signal) => {
    if (tieneDetalle) return a
    const resultado = await getDataSource().simulacionApuestas({ pagina: 1, porPagina: 1, fixtureId: a.fixtureId }, signal)
    return resultado.apuestas.find((fila) => fila.fixtureId === a.fixtureId) ?? null
  }, a)
  const fila = tieneDetalle ? a : detalle.data
  if (!fila) {
    if (detalle.error) return <ErrorSimulacion mensaje={detalle.error} recargar={detalle.reload} />
    return <div role="status" style={{ marginTop: 8, font: '500 11px var(--sans)', color: 'var(--t3)' }}>
      {detalle.loading ? 'Cargando estrategias…' : 'Este partido ya no figura en la simulación.'}
    </div>
  }
  const visibles = estrategiasVisibles(kelly, Object.keys(fila.porEstrategia))
  return (
    <div style={{ marginTop: 8 }}>
      {!tieneDetalle && (fila.alerta?.activa || fila.marcador) && (
        <div style={{ font: '600 11px var(--sans)', color: 'var(--t2)', marginBottom: 5 }}>
          {fila.alerta?.activa && <div title={fila.alerta.motivos.map((m) => m.detalle).join(' · ')}>⚠ Desconfiar del elegido</div>}
          {fila.marcador && <div>Marcador más probable {fila.marcador.masProbable} · {num(100 * fila.marcador.prob, 0)} %</div>}
        </div>
      )}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          {visibles.map((v) => {
            const r = fila.porEstrategia[v.clave]
            if (!r) return null
            return (
              <div key={v.clave} style={{ display: 'grid', gridTemplateColumns: '10px 76px minmax(0,1fr)', alignItems: 'baseline', columnGap: 7, font: '500 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
                <span style={{ width: 10, height: 2, background: v.color, alignSelf: 'center' }} />
                <span style={{ color: 'var(--t2)', fontFamily: 'var(--sans)', fontWeight: 600 }}>{CORTO[v.clave]}</span>
                {r.seleccion ? (
                  <span style={{ minWidth: 0 }}>
                    {num(r.monto)} u a {RES[r.seleccion]}{r.linea ? <span style={{ color: 'var(--t3)' }}> (línea {r.linea})</span> : null}
                    {r.ganancia != null && <> · <b style={{ color: colorDe(r.ganancia) }}>{signo(r.ganancia)}</b></>}
                    {r.banca != null && <span style={{ color: 'var(--t3)' }}> · banca {num(r.banca)}</span>}
                  </span>
                ) : (
                  <span style={{ color: 'var(--t3)', minWidth: 0 }}>
                    {r.motivo === 'sin plata libre'
                      ? 'no apuesta: toda la banca está en juego en otros partidos'
                      : ['proporcional', 'metodoVerde', 'metodoFueraMedio', 'martingalaFueraMedio', 'martingalaCuidada', 'mixtaFueraMedio', 'ganarFijo',
                          'metodoVerdeSinAlertas', 'metodoVerdeSinAlertasFueraMedio', 'martingalaCuidadaSinAlertas', 'ganarFijoSinAlertas',
                          'metodo55', 'metodo55SinAlertas', 'golesMas25', 'planaSinOcasional', 'planaHabitual',
                          'metodoVerdeSinAlertasFueraMedioSinCierre'].includes(v.clave) ? `no apuesta: ${r.motivo}`
                      : v.clave === 'plana60' || v.clave === 'martingala60' || v.clave === 'martingala60Ajustada' ? `no apuesta: el elegido tiene ${num(a.probabilidades[a.elegido], 0)} %, bajo el 60 %`
                      : v.clave.startsWith('kelly') ? `no apuesta: sin ventaja (mejor f* ${signo(100 * a.kelly.fraccion, 1)} % en ${RES[a.kelly.seleccion]})` : 'no apuesta: banca en cero'}
                  </span>
                )}
              </div>
            )
          })}
      </div>
    </div>
  )
}

/** La costumbre de ser favorito del elegido (01/12/2026): un número, no un color. */
function TablaCostumbreFavorito({ r, isMobile }: { r: ResumenCostumbre; isMobile: boolean }) {
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const pct = (x: number | null | undefined) => (x == null ? '—' : `${num(100 * x, 1)} %`)
  const bloques: [string, TablaCostumbre][] = [[`desde el ${fecha(r.desde).split(' ').slice(0, 2).join(' ')} (cuenta)`, r.nuevo], ['todo lo simulado', r.todo]]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Costumbre de ser favorito · cuánto confiar en el elegido</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        De los {r.ventana} partidos de liga anteriores del elegido, en qué parte fue favorito por nivel. En 5 años y 25 ligas, el favorito
        gana 38 de cada 100 con costumbre bajo 10 % y 70 de cada 100 desde 75 %. Es una guía, no una probabilidad: acá se mira si el
        elegido acierta más cuanto más alta es su costumbre. Dos series planas la siguen contra el control: sin el favorito ocasional
        (bajo {num(r.ocasional, 0)} %) y solo con el habitual ({num(r.habitual, 0)} % o más).
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}>costumbre del elegido</th>
              <th style={{ ...celda, fontWeight: 600 }}>casos</th>
              <th style={{ ...celda, fontWeight: 600 }}>acierta</th>
              <th style={{ ...celda, fontWeight: 600 }}>la casa le daba</th>
            </tr>
          </thead>
          {bloques.map(([titulo, t]) => (
            <tbody key={titulo}>
              <tr><td colSpan={4} style={{ ...celda, textAlign: 'left', paddingTop: 9, font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{titulo.toUpperCase()}</td></tr>
              {t.bandas.map((b) => (
                <tr key={b.banda} style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left' }}>{b.banda.replace('-', ' a ')} %</td>
                  <td style={celda}>{b.n}</td>
                  <td style={celda}>{b.n ? `${b.aciertos} · ${pct(b.tasa)}` : '—'}</td>
                  <td style={celda}>{b.casa == null ? '—' : `${num(b.casa, 1)} %`}</td>
                </tr>
              ))}
              <tr style={{ borderTop: '1px solid var(--line)', color: 'var(--t3)' }}>
                <td style={{ ...celda, textAlign: 'left' }}>sin número</td>
                <td style={celda}>{t.sinNumero}</td><td style={celda}></td><td style={celda}></td>
              </tr>
            </tbody>
          ))}
        </table>
      </div>
    </div>
  )
}

/** El cierre de torneo en Sudamérica y México (02/12/2026): señal de NO apostar, con ella contra sin ella. */
function TablaCierreTorneo({ r, isMobile }: { r: ResumenCierre; isMobile: boolean }) {
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right' }
  const noGana = (g: TablaCierre['enCierre']) => (g.n ? `${g.n - g.aciertos} de ${g.n} · ${num(100 * (1 - (g.tasa ?? 0)), 1)} %` : '—')
  const bloques: [string, TablaCierre][] = [[`desde el ${fecha(r.desde).split(' ').slice(0, 2).join(' ')} (cuenta)`, r.nuevo], ['todo lo simulado', r.todo]]
  const filas: [string, keyof TablaCierre][] = [[`en cierre · le quedan ${r.fechas} partidos o menos`, 'enCierre'], ['esas ligas, fuera del cierre', 'fueraDelCierre'], ['el resto de ligas', 'otrasLigas']]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>Cuándo no apostar · cierre de torneo en Sudamérica y México</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        Cuántas veces NO gana nuestro elegido cuando a su equipo le quedan {r.fechas} partidos o menos de su torneo, contra las mismas ligas
        fuera del cierre. Del 13/11 al 30/11, dentro de la mejor serie, no ganó 1 de cada 2 en esas ligas y 1 de cada 4 en el resto. La
        regla salió de esos partidos: vale lo que pase desde la fecha de arriba. Una serie la sigue: la mejor, sin el cierre.
      </div>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
          <thead>
            <tr style={{ color: 'var(--t3)' }}>
              <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}>el elegido</th>
              <th style={{ ...celda, fontWeight: 600 }}>no gana</th>
            </tr>
          </thead>
          {bloques.map(([titulo, t]) => (
            <tbody key={titulo}>
              <tr><td colSpan={2} style={{ ...celda, textAlign: 'left', paddingTop: 9, font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{titulo.toUpperCase()}</td></tr>
              {filas.map(([nombre, k]) => (
                <tr key={k} style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left' }}>{nombre}</td>
                  <td style={celda}>{noGana(t[k])}</td>
                </tr>
              ))}
            </tbody>
          ))}
        </table>
      </div>
    </div>
  )
}

/** LA CONCLUSIÓN DEL PARTE (20/12/2026, sad-analysis v5.1): a dónde ir en claro, por acierto y solo desde hoy. */
function TablaConclusion({ r, isMobile, reconstruida = false }: { r: ResumenConclusion; isMobile: boolean; reconstruida?: boolean }) {
  const celda: React.CSSProperties = { padding: '5px 6px', textAlign: 'right', whiteSpace: 'nowrap' }
  const pct = (g: { n: number; aciertos: number; tasa: number | null }) => (g.n ? `${g.aciertos} de ${g.n} · ${num(100 * (g.tasa ?? 0), 0)} %` : '—')
  const ETIQUETA: Record<string, string> = {
    localConTodo: 'gana el local, con todo', local: 'gana el local', noLocal: 'el local no gana', noIr: 'no ir',
    noVisita: 'el visitante no gana', visita: 'gana el visitante', visitaConTodo: 'gana el visitante, con todo',
  }
  const grupos: [string, string, { n: number; aciertos: number; tasa: number | null }][] = [
    ['«con todo»', 'acertó', r.conTodo],
    ['«gana» a secas', 'acertó', r.gana],
    ['«no gana»', 'acertó (ese no ganó)', r.noGana],
    ['«no ir»', 'el elegido del número tropezó', r.noIr],
    ['donde sí se fue', 'el elegido del número tropezó', r.tropiezoFuera],
  ]
  return (
    <div style={{ ...tarjeta, marginTop: 12 }}>
      <div style={{ ...rotulo, marginBottom: 4 }}>
        {reconstruida ? 'La conclusión reconstruida a ciegas' : 'La conclusión del parte'} · desde el {fecha(r.desde).split(' ').slice(0, 2).join(' ')}
      </div>
      {reconstruida ? (
        <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
          Los partes del skill nuevo que no traían conclusión: se escribió después, el 20/12, leyendo solo el parte de antes del
          pitazo, sin el resultado. No es la del analista y no se mezcla con ella.
          {r.jugadasAlSellar ? ` ${r.jugadasAlSellar} de ${r.partidos} se sellaron con el partido ya jugado: tomalas con esa cautela.` : ''}
          {' '}La serie «Plana por la conclusión reconstruida» la sigue con plata.
        </div>
      ) : (
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8, lineHeight: 1.45 }}>
        Lo que el parte dice en claro, sin porcentaje: gana X (con todo o no), X no gana, o no ir. Se mide por acierto y solo desde
        el día en que empezó, sin partes de antes. «Con todo» tiene que acertar más que «gana» a secas, y en «no ir» el elegido del
        número tiene que tropezar más que donde sí se fue. La serie «Plana por la conclusión» la sigue con plata.
      </div>
      )}
      {r.partidos === 0 ? (
        <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)' }}>Todavía no hay partidos cerrados con conclusión{reconstruida ? ' reconstruida' : ''}.</div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: isMobile ? 'minmax(0,1fr)' : 'minmax(0,1fr) minmax(0,1fr)', gap: 12 }}>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
              <thead>
                <tr style={{ color: 'var(--t3)' }}>
                  <th style={{ ...celda, textAlign: 'left', fontWeight: 600 }}>dijo</th>
                  <th style={{ ...celda, fontWeight: 600 }}>acertó</th>
                </tr>
              </thead>
              <tbody>
                {r.porValor.filter((v) => v.n > 0).map((v) => (
                  <tr key={v.valor} style={{ borderTop: '1px solid var(--line)' }}>
                    <td style={{ ...celda, textAlign: 'left', whiteSpace: 'normal' }}>{ETIQUETA[v.valor] ?? v.valor}</td>
                    <td style={celda}>{v.valor === 'noIr' ? `tropezó ${pct(v)}` : pct(v)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ borderCollapse: 'collapse', width: '100%', font: isMobile ? '500 10px var(--mono)' : '500 11px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
              <tbody>
                {grupos.map(([nombre, que, g]) => (
                  <tr key={nombre} style={{ borderTop: '1px solid var(--line)' }}>
                    <td style={{ ...celda, textAlign: 'left', whiteSpace: 'normal' }}>{nombre} <span style={{ color: 'var(--t3)' }}>· {que}</span></td>
                    <td style={celda}>{pct(g)}</td>
                  </tr>
                ))}
                <tr style={{ borderTop: '1px solid var(--line)' }}>
                  <td style={{ ...celda, textAlign: 'left', whiteSpace: 'normal' }}>contra el número <span style={{ color: 'var(--t3)' }}>· acertó la conclusión / el número</span></td>
                  <td style={celda}>{r.contraNumero.n ? `${r.contraNumero.conclusion} / ${r.contraNumero.numero} de ${r.contraNumero.n}` : '—'}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
