import type { ConclusionParte, EntrarAnalista, LecturaListaPartido, MotivoEntrar, ValorConclusion } from '../api/types'

/** LA LECTURA EN LA TARJETA DE PARTIDOS (13/11/2026, usuario: «tendría que estar
 *  al costado del semáforo… y los dos marcadores más probables, tres si nos da el
 *  tamaño»). Calculado en el backend (`backend/analisis/lista_partidos.py`):
 *  - ⚠ desconfiar: la alerta del elegido con la MISMA regla que la tira del parte
 *    y la Simulación (SOBRE-LA-CASA, BURBUJA-DE-UN-PARTIDO). No mueve el 1X2 y no es
 *    el semáforo: el semáforo mira las espinas; esta, la casa y la racha.
 *  - los marcadores más probables del modelo de goles (REVENTON §17): lectura del
 *    marcador, no una señal de apuesta. */

/** de quién se desconfía (21/11/2026, usuario: «salía "desconfiar", no sé de quién
 *  desconfiar»): siempre del ELEGIDO, y el chip lo dice sin pasar el mouse */
const DE_QUIEN: Record<string, string> = { local: 'del local', visita: 'de la visita', empate: 'del empate' }

export function titleDesconfiar(d: NonNullable<LecturaListaPartido['desconfiar']>): string {
  return `Desconfiar del elegido (${d.elegido}): ${d.motivos.map((m) => m.detalle).join(' · ')}`
    + (d.lectura ? `. La lectura que restringe: ${d.lectura}` : '')
    + '. No mueve el 1X2 (se mide en la Simulación).'
}

export function DesconfiarChip({ l, corta = false }: { l?: LecturaListaPartido | null; corta?: boolean }) {
  const d = l?.desconfiar
  if (!d?.activa) return null
  const t = titleDesconfiar(d)
  return (
    <span title={t} aria-label={t}
      style={{ display: 'inline-flex', alignItems: 'center', gap: 3, padding: corta ? '1px 4px' : '1px 6px', borderRadius: 6, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch, var(--down), transparent 55%)', font: `700 ${corta ? 8.5 : 9.5}px var(--sans)`, color: 'var(--down)', whiteSpace: 'nowrap', lineHeight: 1.3 }}>
      ⚠{!corta && ` desconfiar ${DE_QUIEN[d.elegido] ?? ''}`.trimEnd()}
    </span>
  )
}

export function MarcadoresProbables({ l, n = 3, corta = false }: { l?: LecturaListaPartido | null; n?: number; corta?: boolean }) {
  const m = l?.marcadores
  if (!m || !m.masProbables.length) return null
  const lista = m.masProbables.slice(0, n)
  const t = 'Marcadores más probables (modelo de goles, REVENTON §17): '
    + m.masProbables.map((x) => `${x.marcador} ${Math.round(100 * x.prob)} %`).join(' · ')
    + '. Lectura del marcador, no señal de apuesta.'
    + (m.porVentana ? ' ⚠ el nivel que entra a los goles sale de una ventana poco fiable.' : '')
  return (
    <span title={t} aria-label={t}
      style={{ display: 'inline-flex', alignItems: 'baseline', gap: corta ? 3 : 5, font: `600 ${corta ? 8.5 : 9.5}px var(--mono)`, color: 'var(--t2)', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', lineHeight: 1.3 }}>
      {lista.map((x, i) => (
        <span key={x.marcador}>
          {i > 0 && <span style={{ color: 'var(--t3)', marginRight: corta ? 3 : 5 }}>·</span>}
          <b style={{ color: i === 0 ? 'var(--t1)' : 'var(--t2)' }}>{x.marcador}</b>
          {!corta && <span style={{ color: 'var(--t3)' }}> {Math.round(100 * x.prob)}%</span>}
        </span>
      ))}
      {m.porVentana && <span style={{ color: 'var(--mark)' }}>*</span>}
    </span>
  )
}

/** ¿ENTRARÍA? EL JUICIO DEL ANALISTA (21/11/2026, sad-analysis v4.8; usuario: «sería
 *  bueno que también el analista diga: en este partido creo que no entro… debería
 *  verse en los partidos»). Es SU juicio, escrito en `pronostico.entrar`: no es el
 *  semáforo (que sale de sus espinas y él no ve) ni mueve el 1X2. Solo se pinta
 *  cuando duda o no entraría: «entraría» es lo normal y no agrega ruido. */
export const MOTIVO_ENTRAR: Record<MotivoEntrar, string> = {
  'ONCE-INCIERTO': 'el once es incierto',
  'NADA-EN-JUEGO': 'no hay nada en juego',
  'LECTURA-CONTRA-EL-NUMERO': 'su lectura va contra el número',
  'FALTAN-DATOS': 'faltan datos',
  'CONTEXTO-RARO': 'contexto fuera de lo normal',
  OTRO: 'otro motivo',
}

export function titleEntrar(e: EntrarAnalista): string {
  const que = e.decision === 'noEntraria' ? 'El analista no entraría' : e.decision === 'dudo' ? 'El analista duda' : 'El analista entraría'
  const mot = e.motivos.map((m) => MOTIVO_ENTRAR[m] ?? m).join(' · ')
  return `${que}${mot ? `: ${mot}` : ''}${e.porque ? `. ${e.porque}` : ''}. Es su juicio, no el semáforo; no mueve el 1X2.`
}

export function AnalistaChip({ e, corta = false }: { e?: EntrarAnalista | null; corta?: boolean }) {
  if (!e || e.decision === 'entraria') return null
  const no = e.decision === 'noEntraria'
  const color = no ? 'var(--down)' : 'var(--mark)'
  const t = titleEntrar(e)
  return (
    <span title={t} aria-label={t}
      style={{ display: 'inline-flex', alignItems: 'center', gap: 3, padding: corta ? '1px 4px' : '1px 6px', borderRadius: 6, background: `color-mix(in oklch, ${color}, transparent 88%)`, border: `1px solid color-mix(in oklch, ${color}, transparent 55%)`, font: `700 ${corta ? 8.5 : 9.5}px var(--sans)`, color, whiteSpace: 'nowrap', lineHeight: 1.3 }}>
      ✋{!corta && (no ? ' analista: no entra' : ' analista: duda')}
    </span>
  )
}

/** LA CONCLUSIÓN DEL PARTE (20/12/2026, sad-analysis v5.1): a dónde ir en claro, sin
 *  porcentaje. `local`/`visita` son los nombres de los equipos cuando se conocen. */
export function textoConclusion(v: ValorConclusion, local = 'el local', visita = 'el visitante'): string {
  switch (v) {
    case 'localConTodo': return `Gana ${local}, con todo`
    case 'local': return `Gana ${local}`
    case 'noLocal': return `${local} no gana: por ahí no ir`
    case 'noIr': return 'No sé: no apostar'
    case 'noVisita': return `${visita} no gana: por ahí no ir`
    case 'visita': return `Gana ${visita}`
    case 'visitaConTodo': return `Gana ${visita}, con todo`
  }
}

/** el color de la conclusión: ir (verde, más fuerte con todo), no ir por un lado (ámbar), no ir (gris) */
export function colorConclusion(v: ValorConclusion): string {
  return v.endsWith('ConTodo') ? 'var(--up)' : v === 'local' || v === 'visita' ? 'var(--up)' : v === 'noIr' ? 'var(--t3)' : 'var(--mark)'
}

const CORTA: Record<ValorConclusion, string> = {
  localConTodo: 'L con todo', local: 'gana L', noLocal: 'L no gana', noIr: 'no ir', noVisita: 'V no gana', visita: 'gana V', visitaConTodo: 'V con todo',
}

export function ConclusionChip({ c, corta = false }: { c?: ConclusionParte | null; corta?: boolean }) {
  if (!c) return null
  const color = colorConclusion(c.valor)
  const t = `Conclusión del parte: ${c.frase || textoConclusion(c.valor)}${c.porque ? `. ${c.porque}` : ''}. Sin porcentaje; no mueve el 1X2.`
  const fuerte = c.valor.endsWith('ConTodo')
  return (
    <span title={t} aria-label={t}
      style={{ display: 'inline-flex', alignItems: 'center', gap: 3, padding: corta ? '1px 4px' : '1px 6px', borderRadius: 6, background: `color-mix(in oklch, ${color}, transparent ${fuerte ? 75 : 88}%)`, border: `1px solid color-mix(in oklch, ${color}, transparent 55%)`, font: `700 ${corta ? 8.5 : 9.5}px var(--sans)`, color, whiteSpace: 'nowrap', lineHeight: 1.3 }}>
      ➜ {CORTA[c.valor]}
    </span>
  )
}
