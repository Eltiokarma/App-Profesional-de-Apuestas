// El parte de Cowork en pantalla (docs/COWORK.md).
//
// Lo que se pinta aquí no costó créditos: lo escribió Cowork con la
// suscripción y lo depositó, y todo lo que es número —total, porcentaje, IP,
// reducción por zona, ramas— lo calculó el backend con las fórmulas del
// protocolo. Esta pantalla NO recalcula nada: si un número está mal, está mal
// en el backend, y hay un test que lo dice.
//
// La pieza central es el bloque F. De noche llega CONGELADO (ninguna fuente
// publica el once a esa hora) y se muestra como dos ramas: el piso y el techo
// razonable del impacto. Cuando el once aparece —de la ficha ya ingestada o
// del pantallazo que el usuario pega aquí— el bloque se cierra al instante.
import { GolesAcotadosPartido } from './GolesAcotados'
import { SemaforoChip } from './SemaforoChip'
import { MOTIVO_ENTRAR, colorConclusion, textoConclusion, titleEntrar } from './LecturaListaChips'
import { getDataSource } from '../services/datasource'
import { useEffect, useMemo, useState } from 'react'
import type { HistorialFicha, MatrizParte,
  BloqueTde, DisponibilidadParte, DocumentoParte, EquipoParte, JugadorParte, ParteCoworkDTO, RamaF, Semaforo, SemaforoElegido, TdeParte,
  VentajaMercado, VeredictoParte, ZonaF, DesconfianzaParte, PreviaEspecialistaDTO,
} from '../api/types'
import { COLOR_TRAMO, tramoConfianza } from '../lib/confianza'
import { parsearMd, type MdBloque, type MdInline } from '../lib/md'
import { parsearOnce } from '../lib/once'
import { loadCalendarioSad, resolverXiParte, type PartidoCalendarioUI } from '../services/appdata'
import { CalendarioSad } from './CalendarioSad'
import { PanelDtpCowork } from './DtpPizarra'
import { TimelineComparativo } from './TimelineComparativo'

const COLOR: Record<Semaforo, string> = { verde: 'var(--up)', ambar: 'var(--mark)', rojo: 'var(--down)' }
const SUAVE: Record<Semaforo, string> = { verde: 'var(--up-soft)', ambar: 'var(--mark-soft)', rojo: 'var(--down-soft)' }
const CLASIF = {
  FORMADO: { label: 'FORMADO', sem: 'verde' as Semaforo },
  EN_FORMACION: { label: 'EN FORMACIÓN', sem: 'ambar' as Semaforo },
  SIN_FORMACION: { label: 'SIN FORMACIÓN', sem: 'rojo' as Semaforo },
}
const BLOQUE_NOMBRE = { A: 'Cuerpo técnico', B: 'Plantel', C: 'Constantes K', D: 'Coherencia táctica', E: 'Rendimiento' } as const
const ROL_LABEL: Record<string, string> = { TF: '🔴 Titular fijo', TH: '🟠 Titular habitual', ROT: '🟡 Rotación', SUP: '⚪ Suplente' }
/** La espina de la burbuja: adónde va la K total del equipo después del partido. */
const ESPINA_TXT = { positiva: '↗ K crece (gana)', cero: '↺ K se reinicia (empata)', negativa: '↘ K negativa (pierde)', neutra: '· la K no dice nada' } as const
const ZONAS: ZonaF[] = ['GK', 'DEF', 'MID', 'ATK']

// ── markdown ────────────────────────────────────────────────────────────────

function Inline({ hijos }: { hijos: MdInline[] }) {
  return (
    <>
      {hijos.map((h, i) =>
        h.t === 'b' ? <b key={i} style={{ color: 'var(--t1)' }}>{h.v}</b>
          : h.t === 'i' ? <i key={i}>{h.v}</i>
            : h.t === 'code' ? <code key={i} style={{ padding: '1px 5px', borderRadius: 5, background: 'var(--bg3)', font: '600 11px var(--mono)' }}>{h.v}</code>
              : <span key={i}>{h.v}</span>)}
    </>
  )
}

function Markdown({ texto }: { texto: string }) {
  const bloques = useMemo(() => parsearMd(texto), [texto])
  const tam = { 1: 16, 2: 14, 3: 12.5 } as const
  return (
    <div style={{ font: '500 12.5px var(--sans)', color: 'var(--t1)', lineHeight: 1.6 }}>
      {bloques.map((b: MdBloque, i) => {
        if (b.tipo === 'h') {
          return <div key={i} style={{ margin: i ? '14px 0 6px' : '0 0 6px', font: `800 ${tam[b.nivel]}px var(--sans)`, color: 'var(--t1)', letterSpacing: '-.2px' }}><Inline hijos={b.hijos} /></div>
        }
        if (b.tipo === 'p') return <p key={i} style={{ margin: '0 0 9px' }}><Inline hijos={b.hijos} /></p>
        if (b.tipo === 'lista') {
          const Tag = b.ordenada ? 'ol' : 'ul'
          return <Tag key={i} style={{ margin: '0 0 9px', paddingLeft: 20 }}>{b.items.map((it, j) => <li key={j} style={{ marginBottom: 3 }}><Inline hijos={it} /></li>)}</Tag>
        }
        if (b.tipo === 'cita') {
          return <blockquote key={i} style={{ margin: '0 0 9px', padding: '7px 12px', borderLeft: '3px solid var(--accent)', background: 'var(--bg3)', borderRadius: '0 8px 8px 0', color: 'var(--t2)' }}><Inline hijos={b.hijos} /></blockquote>
        }
        if (b.tipo === 'codigo') {
          return <pre key={i} className="sad-scroll" style={{ margin: '0 0 9px', padding: 10, borderRadius: 9, background: 'var(--bg3)', overflowX: 'auto', font: '500 11px var(--mono)' }}>{b.texto}</pre>
        }
        if (b.tipo === 'tabla') {
          return (
            <div key={i} className="sad-scroll" style={{ overflowX: 'auto', margin: '0 0 10px' }}>
              <table style={{ borderCollapse: 'collapse', width: '100%', font: '500 11.5px var(--sans)' }}>
                <thead><tr>{b.cabecera.map((c, j) => <th key={j} style={{ padding: '6px 9px', textAlign: 'left', borderBottom: '1px solid var(--line)', font: '700 10px var(--mono)', color: 'var(--t3)', whiteSpace: 'nowrap' }}>{c}</th>)}</tr></thead>
                <tbody>{b.filas.map((f, j) => <tr key={j}>{f.map((c, k) => <td key={k} style={{ padding: '6px 9px', borderBottom: '1px solid var(--line)', color: 'var(--t1)' }}><Inline hijos={[{ t: 'txt', v: c }]} /></td>)}</tr>)}</tbody>
              </table>
            </div>
          )
        }
        return <hr key={i} style={{ margin: '12px 0', border: 0, borderTop: '1px solid var(--line)' }} />
      })}
    </div>
  )
}

/** Un documento del parte. El HTML va en iframe aislado: el timeline que manda
 *  Cowork es una página entera y no tiene por qué compartir DOM con la app. */
/** El título que se lee: un documento viejo sin título (los «nota» del
 *  16/09) toma el primer encabezado de su texto. */
/** Los antecedentes de la regla en que se apoya la conclusión: conteos, nunca un porcentaje. */
function historialEnPalabras(h: HistorialFicha): string {
  const t = [
    h.sostuvo ? `se sostuvo ${h.sostuvo}` : '',
    h.fallo ? `falló ${h.fallo}` : '',
    h.malAplicada ? `mal aplicada ${h.malAplicada}` : '',
    h.otras ? `sin decidir ${h.otras}` : '',
  ].filter(Boolean)
  const r = h.comoRazon ?? {}
  const veces = (r.si ?? 0) + (r.parcial ?? 0) + (r.no ?? 0) + (r.sinDatos ?? 0)
  const razon = veces ? `como razón de un parte, ${veces} ${veces === 1 ? 'vez' : 'veces'}: se vio ${r.si ?? 0}, en parte ${r.parcial ?? 0}, no ${r.no ?? 0}${r.sinDatos ? `, sin datos ${r.sinDatos}` : ''}` : ''
  return [razon, t.length ? `lecciones: ${t.join(', ')}` : ''].filter(Boolean).join(' · ') || 'todavía sin historial'
}

function tituloDoc(d: DocumentoParte): string {
  if (d.titulo && d.titulo !== d.id) return d.titulo
  const h = d.cuerpo.match(/^#{1,4}\s+(.+)$/m)
  return h ? h[1].trim() : d.titulo || d.id
}

/** LA VOZ DEL ESPECIALISTA (05/12/2026, pedido del usuario): el párrafo de cada
 *  equipo con especialista, escrito antes del pitazo con su ficha y su historia.
 *  Va dentro del Ensayo, debajo del texto del analista. */
function VozEspecialista({ previas }: { previas: PreviaEspecialistaDTO[] }) {
  return (
    <section style={{ padding: '12px 14px', borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)', marginBottom: 10, minWidth: 0 }}>
      <div style={{ font: '700 12px var(--sans)', marginBottom: 2 }}>La voz del especialista</div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 6, lineHeight: 1.45 }}>
        Lo que la memoria de cada equipo agrega a la lectura de los skills. Escrito antes del partido.
      </div>
      {previas.map((x) => (
        <article key={x.equipoId} style={{ padding: '10px 0 2px', borderTop: '1px solid var(--line)' }}>
          <div style={{ font: '700 12px var(--sans)', marginBottom: 4 }}>Especialista de {x.nombre ?? `equipo ${x.equipoId}`}</div>
          {x.texto.split(/\n\s*\n/).map((p, i) => (
            <p key={i} style={{ margin: '0 0 8px', font: '400 13px/1.55 var(--sans)', color: 'var(--t2)', overflowWrap: 'anywhere' }}>{p}</p>
          ))}
        </article>
      ))}
    </section>
  )
}

function Documento({ d }: { d: DocumentoParte }) {
  const [abierto, setAbierto] = useState(d.id === 'ensayo')
  return (
    <section style={{ borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)', marginBottom: 10 }}>
      <button onClick={() => setAbierto(!abierto)} style={{ display: 'flex', alignItems: 'center', gap: 9, width: '100%', padding: '10px 14px', background: 'transparent', border: 0, cursor: 'pointer', textAlign: 'left' }}>
        <span style={{ font: '700 9.5px var(--mono)', color: 'var(--accent)', letterSpacing: '.5px', textTransform: 'uppercase' }}>{d.id}</span>
        <span style={{ font: '600 12.5px var(--sans)', color: 'var(--t1)', flex: 1, minWidth: 0 }}>{tituloDoc(d)}</span>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2.4" strokeLinecap="round" style={{ transform: abierto ? 'rotate(90deg)' : 'none', transition: 'transform .12s' }}><path d="M9 6l6 6-6 6" /></svg>
      </button>
      {abierto && (
        <div style={{ padding: '0 14px 14px' }}>
          {d.formato === 'html'
            ? <iframe title={tituloDoc(d)} srcDoc={d.cuerpo} sandbox="" style={{ width: '100%', height: 520, border: '1px solid var(--line)', borderRadius: 10, background: '#fff' }} />
            : d.formato === 'texto'
              ? <pre className="sad-scroll" style={{ margin: 0, whiteSpace: 'pre-wrap', font: '500 12px var(--mono)', color: 'var(--t1)' }}>{d.cuerpo}</pre>
              : <Markdown texto={d.cuerpo} />}
        </div>
      )}
    </section>
  )
}

// ── piezas del EFE ──────────────────────────────────────────────────────────

function Anillo({ eq }: { eq: EquipoParte }) {
  // UN PARTE SIN SUB-SCORES NO ES UN EQUIPO REPROBADO. Antes esto pintaba
  // «0% · SIN FORMACIÓN», que es el peor juicio de la rúbrica, sobre un parte
  // en el que nadie puntuó nada. La ausencia se dice, no se convierte en nota.
  const sinDatos = eq.sinBloques || eq.porcentaje === null
  const cl = eq.clasificacion ? CLASIF[eq.clasificacion] : null
  const R = 52
  const C = 2 * Math.PI * R
  const frac = sinDatos ? 0 : Math.max(0, Math.min(1, (eq.porcentaje ?? 0) / 100))
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, flex: 1, minWidth: 0 }}>
      <svg width="132" height="132" viewBox="0 0 132 132">
        <circle cx="66" cy="66" r={R} fill="none" stroke="var(--bg3)" strokeWidth="11" />
        {cl && (
          <circle cx="66" cy="66" r={R} fill="none" stroke={COLOR[cl.sem]} strokeWidth="11" strokeLinecap="round"
            strokeDasharray={`${(frac * C).toFixed(1)} ${C.toFixed(1)}`} transform="rotate(-90 66 66)" />
        )}
        <text x="66" y="62" textAnchor="middle" style={{ font: `800 ${sinDatos ? 22 : 26}px var(--mono)`, fill: sinDatos ? 'var(--t3)' : 'var(--t1)' }}>
          {sinDatos ? '—' : `${Math.round(eq.porcentaje ?? 0)}%`}
        </text>
        <text x="66" y="80" textAnchor="middle" style={{ font: '600 9px var(--mono)', fill: 'var(--t3)' }}>
          {sinDatos ? 'sin puntuar' : `${eq.total.toFixed(1)} / ${eq.maximoAlcanzable}`}
        </text>
      </svg>
      <div style={{ font: '700 13px var(--sans)', color: 'var(--t1)', textAlign: 'center', maxWidth: '100%', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{eq.nombre}</div>
      {cl ? (
        <span style={{ padding: '3px 10px', borderRadius: 7, background: SUAVE[cl.sem], color: COLOR[cl.sem], font: '700 10px var(--mono)', letterSpacing: '.4px' }}>{cl.label}</span>
      ) : (
        <span style={{ padding: '3px 10px', borderRadius: 7, background: 'var(--bg3)', color: 'var(--t2)', font: '700 10px var(--mono)', letterSpacing: '.4px' }}
          title={eq.pocosBloques ? 'Menos de 3 bloques de A-E puntuados: el EFE no tiene porcentaje' : 'El parte no trae ni un sub-score: no hay EFE que calcular'}>
          {eq.pocosBloques ? 'POCOS BLOQUES DECLARADOS' : 'SIN BLOQUES DECLARADOS'}</span>
      )}
      {eq.dt.nombre && (
        <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', textAlign: 'center' }}
          title={eq.dt.meses == null ? 'antigüedad sin establecer: el parte no trajo `desde` ni `meses`' : (eq.dt.origenMeses === 'base' ? 'antigüedad tomada del DT de nuestra base' : undefined)}>
          DT {eq.dt.nombre}
          {eq.dt.meses != null ? ` · ${Math.round(eq.dt.meses)} meses` : (eq.dt.nombre !== 'sin establecer' ? ' · antigüedad sin dato' : '')}
        </div>
      )}
    </div>
  )
}

function Bloques({ eq }: { eq: EquipoParte }) {
  return (
    <div>
      {(['A', 'B', 'C', 'D', 'E'] as const).map((letra) => {
        const b = eq.bloques[letra]
        // un bloque que nadie puntuó no es una barra roja al 0%: es un hueco
        const sinPuntuar = b.declarado === false && !b.excluido
        const frac = b.excluido ? 0 : b.topePonderado ? b.ponderado / b.topePonderado : 0
        const sem: Semaforo = frac >= 0.7 ? 'verde' : frac >= 0.4 ? 'ambar' : 'rojo'
        return (
          <div key={letra} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '9px 2px', borderBottom: '1px solid var(--line)' }}>
            <span style={{ width: 20, height: 20, borderRadius: 6, background: 'var(--bg3)', color: 'var(--t2)', font: '700 11px var(--mono)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>{letra}</span>
            <span style={{ font: '600 11.5px var(--sans)', color: 'var(--t1)', width: 118, flexShrink: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={b.nota || BLOQUE_NOMBRE[letra]}>{BLOQUE_NOMBRE[letra]}</span>
            {b.excluido ? (
              <span style={{ flex: 1, font: '600 10px var(--mono)', color: 'var(--t3)', minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={b.motivoExclusion}>N/A · {b.motivoExclusion || 'excluido'}</span>
            ) : sinPuntuar ? (
              <span style={{ flex: 1, font: '600 10px var(--mono)', color: 'var(--t3)', minWidth: 0 }}>
                sin puntuar · cuenta como 0 en el total
              </span>
            ) : (
              <span style={{ flex: 1, height: 7, borderRadius: 4, background: 'var(--bg3)', overflow: 'hidden' }}>
                <span style={{ display: 'block', width: `${frac * 100}%`, height: '100%', borderRadius: 4, background: COLOR[sem] }}></span>
              </span>
            )}
            <span style={{ font: '700 11.5px var(--mono)', color: 'var(--t1)', width: 62, textAlign: 'right', fontVariantNumeric: 'tabular-nums', flexShrink: 0 }}>
              {b.excluido || sinPuntuar ? '—' : `${b.ponderado.toFixed(1)}/${b.topePonderado}`}
            </span>
          </div>
        )
      })}
      <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 2px 2px', font: '700 12px var(--mono)', color: 'var(--t1)' }}>
        <span style={{ color: 'var(--t3)' }}>TOTAL</span>
        <span>
          {eq.porcentaje === null
            ? 'sin sub-scores declarados'
            : `${eq.total.toFixed(2)} / ${eq.maximoAlcanzable} · ${Math.round(eq.porcentaje)}%`}
        </span>
      </div>
      {eq.notaTotales && (
        <div style={{ font: '500 10.5px var(--sans)', color: 'var(--mark)', paddingTop: 6 }}>{eq.notaTotales}</div>
      )}
    </div>
  )
}

function BarrasZona({ reduccion, nivel }: { reduccion: Record<ZonaF, number>; nivel: Record<ZonaF, Semaforo> }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 5 }}>
      {ZONAS.map((z) => (
        <div key={z} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ width: 30, font: '700 10px var(--mono)', color: 'var(--t3)', flexShrink: 0 }}>{z}</span>
          <span style={{ flex: 1, height: 6, borderRadius: 3, background: 'var(--bg3)', overflow: 'hidden' }}>
            <span style={{ display: 'block', width: `${Math.min(100, reduccion[z])}%`, height: '100%', borderRadius: 3, background: COLOR[nivel[z]] }}></span>
          </span>
          <span style={{ width: 46, textAlign: 'right', font: '600 10px var(--mono)', color: COLOR[nivel[z]], fontVariantNumeric: 'tabular-nums', flexShrink: 0 }}>{reduccion[z].toFixed(0)}%</span>
        </div>
      ))}
    </div>
  )
}

function Rama({ letra, r, titulo }: { letra: string; r: RamaF; titulo: string }) {
  return (
    <div style={{ flex: 1, minWidth: 0, padding: '11px 13px', borderRadius: 11, background: 'var(--bg3)', border: '1px solid var(--line)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8, flexWrap: 'wrap' }}>
        <span style={{ padding: '2px 8px', borderRadius: 6, background: 'var(--bg)', font: '700 9.5px var(--mono)', color: 'var(--t2)' }}>RAMA {letra}</span>
        <span style={{ font: '700 13px var(--mono)', color: COLOR[r.ipNivel] }}>IP {r.ip.toFixed(1)}</span>
        {r.multiplicadorGk && <span style={{ padding: '2px 7px', borderRadius: 6, background: SUAVE.rojo, color: COLOR.rojo, font: '700 9px var(--mono)' }}>🧤 ×1.5</span>}
      </div>
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t2)', marginBottom: 8 }}>{titulo}</div>
      <BarrasZona reduccion={r.reduccion} nivel={r.reduccionNivel} />
    </div>
  )
}

function TablaPlantel({ jugadores }: { jugadores: JugadorParte[] }) {
  const [abierto, setAbierto] = useState(false)
  if (!jugadores.length) return null
  return (
    <div style={{ marginTop: 10 }}>
      <button onClick={() => setAbierto(!abierto)} style={{ display: 'flex', alignItems: 'center', gap: 7, padding: 0, background: 'transparent', border: 0, cursor: 'pointer', font: '600 11px var(--sans)', color: 'var(--t2)' }}>
        <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" style={{ transform: abierto ? 'rotate(90deg)' : 'none', transition: 'transform .12s' }}><path d="M9 6l6 6-6 6" /></svg>
        Tabla F1 · {jugadores.length} jugadores
      </button>
      {abierto && (
        <div className="sad-scroll" style={{ overflowX: 'auto', marginTop: 8 }}>
          <table style={{ borderCollapse: 'collapse', width: '100%', font: '500 11px var(--sans)' }}>
            <thead>
              <tr>{['Jugador', 'Zona', 'Rol', 'Apps', 'Estado'].map((h) => (
                <th key={h} style={{ padding: '5px 8px', textAlign: 'left', borderBottom: '1px solid var(--line)', font: '700 9.5px var(--mono)', color: 'var(--t3)', whiteSpace: 'nowrap' }}>{h}</th>
              ))}</tr>
            </thead>
            <tbody>
              {jugadores.map((j, i) => {
                const sem: Semaforo | null = j.estado === 'baja' ? 'rojo' : j.estado === 'duda' ? 'ambar' : j.estado === 'disponible' ? 'verde' : null
                return (
                  <tr key={i}>
                    <td style={{ padding: '5px 8px', borderBottom: '1px solid var(--line)', color: 'var(--t1)', whiteSpace: 'nowrap' }}>
                      {j.nombre}
                      {j.soloBaja && (
                        <span title="no venía en la tabla F1: entró por ser baja, para que pese en el IP"
                          style={{ marginLeft: 6, font: '600 9px var(--mono)', color: 'var(--t3)' }}>solo baja</span>
                      )}
                    </td>
                    <td style={{ padding: '5px 8px', borderBottom: '1px solid var(--line)', font: '700 10px var(--mono)', color: 'var(--t3)' }}>{j.zona}</td>
                    <td style={{ padding: '5px 8px', borderBottom: '1px solid var(--line)', color: 'var(--t2)', whiteSpace: 'nowrap' }}>{ROL_LABEL[j.rol] ?? j.rol}</td>
                    <td style={{ padding: '5px 8px', borderBottom: '1px solid var(--line)', font: '500 10px var(--mono)', color: 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>{j.apps || '—'}</td>
                    <td style={{ padding: '5px 8px', borderBottom: '1px solid var(--line)', whiteSpace: 'nowrap' }}>
                      {j.estado === 'duplicado'
                        ? <span style={{ padding: '1px 7px', borderRadius: 5, border: '1px solid var(--line)', color: 'var(--t3)', font: '700 9.5px var(--mono)' }}>duplicado</span>
                        : sem
                        ? <span style={{ padding: '1px 7px', borderRadius: 5, background: SUAVE[sem], color: COLOR[sem], font: '700 9.5px var(--mono)' }}>{j.hoja === 'banca' ? 'banca' : j.estado}</span>
                        : <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>— pendiente del once</span>}
                      {j.motivo ? <span style={{ font: '500 10px var(--sans)', color: 'var(--t3)', marginLeft: 6 }}>{j.motivo}</span> : null}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function PanelF({ eq }: { eq: EquipoParte }) {
  const d: DisponibilidadParte = eq.disponibilidad
  if (d.sinTabla) {
    return <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t3)' }}>{d.nota}</div>
  }
  return (
    <div>
      {d.conflicto && (
        <div style={{ padding: '9px 12px', marginBottom: 10, borderRadius: 10, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch,var(--down),transparent 55%)' }}>
          <div style={{ font: '600 11.5px var(--sans)', color: 'var(--t1)' }}>{d.conflicto}</div>
          {!!d.noReconocidos?.length && (
            <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', marginTop: 5, wordBreak: 'break-word' }}>sin casar: {d.noReconocidos.join(' · ')}</div>
          )}
        </div>
      )}
      {d.resuelto ? (
        <>
          <div style={{ display: 'flex', alignItems: 'center', gap: 9, flexWrap: 'wrap', marginBottom: 10 }}>
            <span style={{ padding: '5px 11px', borderRadius: 8, background: SUAVE[d.ipNivel ?? 'verde'], color: COLOR[d.ipNivel ?? 'verde'], font: '700 12px var(--mono)' }}>IP {(d.ip ?? 0).toFixed(1)}</span>
            {d.multiplicadorGk && <span style={{ padding: '4px 9px', borderRadius: 7, background: SUAVE.rojo, color: COLOR.rojo, font: '700 10px var(--mono)' }}>🧤 GK ×1.5</span>}
            {d.formacion && <span style={{ font: '700 11px var(--mono)', color: 'var(--t2)' }}>{d.formacion}</span>}
            <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)', flex: 1, minWidth: 120 }}>once: {d.fuente}</span>
          </div>
          {d.reduccion && d.reduccionNivel && <BarrasZona reduccion={d.reduccion} nivel={d.reduccionNivel} />}
          {d.f4 && (
            <div style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', marginTop: 9 }}>
              F4 · {d.f4.rotados} rotados — {d.f4.diagnostico}
            </div>
          )}
          {!!d.fuera?.length && (
            <div style={{ marginTop: 9, display: 'flex', flexDirection: 'column', gap: 4 }}>
              {d.fuera.map((f, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>
                  <span style={{ width: 30, font: '700 9.5px var(--mono)', color: 'var(--t3)', flexShrink: 0 }}>{f.zona}</span>
                  <span style={{ flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{f.nombre}</span>
                  <span style={{ font: '500 10px var(--sans)', color: 'var(--t3)' }}>{f.motivo}</span>
                  <span style={{ font: '700 10.5px var(--mono)', color: 'var(--down)', flexShrink: 0 }}>+{f.impacto.toFixed(1)}</span>
                </div>
              ))}
            </div>
          )}
          {!!d.dudas?.length && (
            <div style={{ marginTop: 9, font: '500 10.5px var(--sans)', color: 'var(--mark)' }}>
              {d.dudas.map((x, i) => <div key={i}>⚠️ {x}</div>)}
            </div>
          )}
        </>
      ) : d.ramas ? (
        <>
          <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 9 }}>{d.nota}</div>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <Rama letra="A" r={d.ramas.a} titulo={d.ramas.a.supuesto} />
            <Rama letra="B" r={d.ramas.b} titulo={d.ramas.b.supuesto} />
          </div>
        </>
      ) : null}
      <TablaPlantel jugadores={d.jugadores ?? eq.plantel} />
    </div>
  )
}

// ── caja del once ───────────────────────────────────────────────────────────

function CajaOnce({ parte, matchId, onParte }: { parte: ParteCoworkDTO; matchId: string; onParte: (p: ParteCoworkDTO) => void }) {
  const [lado, setLado] = useState<'a' | 'b'>(parte.equipos.a.disponibilidad.resuelto ? 'b' : 'a')
  const [texto, setTexto] = useState('')
  const [fuente, setFuente] = useState('pantallazo')
  const [cargando, setCargando] = useState<'' | 'ficha' | 'manual'>('')
  const [error, setError] = useState<string | null>(null)
  const previo = useMemo(() => parsearOnce(texto), [texto])

  const mandar = async (desdeFicha: boolean) => {
    setCargando(desdeFicha ? 'ficha' : 'manual')
    setError(null)
    try {
      const cuerpo = desdeFicha
        ? { desdeFicha: true }
        : { [lado]: { once: previo.once, banca: previo.banca, fuente } }
      onParte(await resolverXiParte(matchId, cuerpo))
      if (!desdeFicha) setTexto('')
    } catch (e) {
      setError(e instanceof Error ? e.message : 'no se pudo cargar el once')
    } finally {
      setCargando('')
    }
  }

  return (
    <section style={{ marginBottom: 14, padding: '12px 14px', borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 9, flexWrap: 'wrap', marginBottom: 9 }}>
        <span style={{ font: '600 12px var(--sans)', color: 'var(--t1)' }}>Cargar el once</span>
        <span style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', flex: 1, minWidth: 180 }}>
          cierra el bloque F en el servidor con las fórmulas del protocolo · cero créditos
        </span>
        <button onClick={() => mandar(true)} disabled={!!cargando}
          title="Usa las alineaciones que ya capturó la ingesta de API-Football"
          style={{ padding: '6px 12px', borderRadius: 8, border: '1px solid var(--line)', cursor: cargando ? 'wait' : 'pointer', background: 'var(--bg3)', color: 'var(--t1)', font: '600 11px var(--sans)' }}>
          {cargando === 'ficha' ? 'Buscando…' : 'Traer de la ficha'}
        </button>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8, flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', padding: 3, borderRadius: 9, background: 'var(--bg)', border: '1px solid var(--line)' }}>
          {(['a', 'b'] as const).map((l) => (
            <button key={l} onClick={() => setLado(l)}
              style={{ padding: '5px 11px', border: 0, borderRadius: 7, cursor: 'pointer', background: lado === l ? 'var(--bg3)' : 'transparent', color: lado === l ? 'var(--t1)' : 'var(--t2)', font: '600 11px var(--sans)' }}>
              {l === 'a' ? parte.partido.equipoA : parte.partido.equipoB}
              {parte.equipos[l].disponibilidad.resuelto ? ' ✓' : ''}
            </button>
          ))}
        </div>
        <input value={fuente} onChange={(e) => setFuente(e.target.value)} placeholder="fuente (BeSoccer, cuenta oficial…)"
          style={{ flex: 1, minWidth: 160, padding: '7px 10px', borderRadius: 8, border: '1px solid var(--line)', background: 'var(--bg)', color: 'var(--t1)', font: '500 11px var(--sans)' }} />
      </div>
      <textarea value={texto} onChange={(e) => setTexto(e.target.value)} spellCheck={false}
        placeholder={'Pega el once tal cual (uno por línea o separados por coma).\nUna línea "Suplentes:" abre la banca.'}
        style={{ width: '100%', minHeight: 96, padding: 10, borderRadius: 9, border: '1px solid var(--line)', background: 'var(--bg)', color: 'var(--t1)', font: '500 11px var(--mono)', resize: 'vertical', boxSizing: 'border-box' }} />
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 8, flexWrap: 'wrap' }}>
        <button onClick={() => mandar(false)} disabled={!!cargando || previo.once.length === 0}
          style={{ padding: '8px 16px', borderRadius: 9, border: 0, cursor: cargando || !previo.once.length ? 'default' : 'pointer', background: cargando || !previo.once.length ? 'var(--bg3)' : 'var(--accent)', color: cargando || !previo.once.length ? 'var(--t3)' : '#fff', font: '700 12px var(--sans)' }}>
          {cargando === 'manual' ? 'Cerrando bloque F…' : 'Cerrar el bloque F'}
        </button>
        {texto.trim() && (
          <span style={{ font: '500 10.5px var(--mono)', color: previo.once.length === 11 ? 'var(--up)' : 'var(--mark)' }}>
            {previo.once.length} titulares{previo.banca.length ? ` · ${previo.banca.length} en banca` : ''}
            {previo.once.length !== 11 ? ' (se esperan 11)' : ''}
          </span>
        )}
        {error && <span style={{ font: '600 11px var(--sans)', color: 'var(--down)', flex: 1, minWidth: 200 }}>{error}</span>}
      </div>
    </section>
  )
}

function Indice({ etiqueta, valor, nivel, nota }: { etiqueta: string; valor: number | null; nivel?: Semaforo | ''; nota: string }) {
  // sin nivel del skill se pinta en neutro: el backend no inventa umbrales
  const col = nivel ? COLOR[nivel] : 'var(--t1)'
  const fondo = nivel ? SUAVE[nivel] : 'var(--bg3)'
  return (
    <div style={{ flex: 1, minWidth: 120, padding: '11px 13px', borderRadius: 11, background: fondo, textAlign: 'center' }}>
      <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.5px' }}>{etiqueta}</div>
      <div style={{ font: '800 22px var(--mono)', color: valor == null ? 'var(--t3)' : col, fontVariantNumeric: 'tabular-nums' }}>{valor ?? '—'}</div>
      <div style={{ font: '500 10px var(--sans)', color: 'var(--t3)' }}>{nota}</div>
    </div>
  )
}

/** El TDE de UN equipo: los dos índices opuestos con su ventana y su causa. */
function BloqueTdeVista({ tde, nombreDe }: { tde: BloqueTde; nombreDe: (l: 'a' | 'b') => string }) {
  const c = tde.calculado
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
      <section style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 9, flexWrap: 'wrap', marginBottom: 11 }}>
          <span style={{ font: '700 10px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px', textTransform: 'uppercase' }}>Teorema del Echado</span>
          {tde.equipo && <span style={{ font: '600 11.5px var(--sans)', color: 'var(--t1)' }}>{nombreDe(tde.equipo as 'a' | 'b')}</span>}
          {tde.disciplina43 && (
            <span style={{ padding: '3px 9px', borderRadius: 7, background: 'var(--mark-soft)', color: 'var(--mark)', font: '700 9.5px var(--mono)' }}>
              DISCIPLINA 43 · dos vías declaradas
            </span>
          )}
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 11 }}>
          <Indice etiqueta="IE · ECHADA" valor={tde.ie ?? null} nivel={tde.ieNivel}
            nota={tde.ie == null ? (c?.porque ? `sin calcular: ${c.porque}` : 'sin dato') : c?.bandaOrdinal ? `tramo ${c.bandaOrdinal.tramo} · sin probabilidad` : 'repliegue sin control'} />
          <Indice etiqueta="ISE · SOBREEXPOSICIÓN" valor={tde.ise ?? null} nivel={tde.iseNivel}
            nota={tde.ise == null ? (c?.porque ? `sin calcular: ${c.porque}` : 'sin dato') : c?.bandaOrdinalIse ? `tramo ${c.bandaOrdinalIse.tramo} · sin probabilidad` : 'no replegar a tiempo'} />
          {tde.ventana && (
            <div style={{ flex: 1, minWidth: 120, padding: '11px 13px', borderRadius: 11, background: 'var(--accent-soft)', textAlign: 'center' }}>
              <div style={{ font: '700 9.5px var(--mono)', color: 'var(--accent)', letterSpacing: '.5px' }}>VENTANA</div>
              <div style={{ font: '800 22px var(--mono)', color: 'var(--accent)' }}>{tde.ventana}</div>
              <div style={{ font: '500 10px var(--sans)', color: 'var(--t3)' }}>tramo de riesgo</div>
            </div>
          )}
        </div>
        {tde.tipologia && (
          <div style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--line)' }}>
            <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)', width: 96, flexShrink: 0, textTransform: 'uppercase', letterSpacing: '.3px' }}>Causa modal</span>
            <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{tde.tipologia}</span>
          </div>
        )}
        {(tde.vias ?? []).map((v, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 10, padding: '7px 0', borderBottom: '1px solid var(--line)' }}>
            <span style={{ font: '700 10px var(--mono)', color: 'var(--t2)', width: 96, flexShrink: 0 }}>{v.nombre}</span>
            <span style={{ font: '700 11px var(--mono)', color: 'var(--t1)', width: 42, flexShrink: 0, fontVariantNumeric: 'tabular-nums' }}>{v.indice}</span>
            <span style={{ font: '600 10.5px var(--mono)', color: 'var(--t3)', width: 70, flexShrink: 0 }}>{v.ventana}</span>
            <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', flex: 1, minWidth: 0 }}>{v.detalle}</span>
          </div>
        ))}
        {/* la disciplina 44 como campo: si faltan las dos ramas se dice, porque
            el primer gol reasigna las vías y eso se cobra al cerrar */}
        <Reasignacion r={tde.reasignacion} />
        {tde.falsador && (
          <div style={{ marginTop: 10, padding: '9px 12px', borderRadius: 10, background: 'var(--bg3)' }}>
            <span style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)', letterSpacing: '.5px' }}>FALSADOR · </span>
            <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{tde.falsador}</span>
          </div>
        )}
      </section>

      {/* UN ÍNDICE MAL SUMADO QUE NADIE COMPARA ES UNA LECTURA EQUIVOCADA
          DURANTE MESES. Si llegaron los indicadores, el número lo pone la
          aritmética y lo que llegó escrito se muestra al lado. */}
      {/* C1 y SOB2 vienen del DTP: el skill prohíbe re-estimarlos en el TDE */}
      {(tde.heredadoDtp ?? []).length > 0 && (
        <section style={{ padding: '11px 15px', borderRadius: 13, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
          <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.5px', marginBottom: 4 }}>
            HEREDADO DEL DTP · no se re-estima
          </div>
          {tde.heredadoDtp!.map((h, i) => (
            <div key={i} style={{ font: '500 11.5px var(--sans)', color: h.discrepa ? 'var(--down)' : 'var(--t1)' }}>
              {h.indicador}{h.rama ? ` (${h.rama})` : ''} = {h.valor ?? 'sin dato'} · {h.de}{h.discrepa ? ` · se había declarado ${h.declarado}` : ''}
            </div>
          ))}
        </section>
      )}

      {(tde.discrepancia ?? []).length > 0 && (
        <section style={{ padding: '11px 15px', borderRadius: 13, background: 'var(--down-soft)', border: '1px solid color-mix(in oklch,var(--down),transparent 55%)' }}>
          <div style={{ font: '700 9.5px var(--mono)', color: 'var(--down)', letterSpacing: '.5px', marginBottom: 4 }}>
            EL ÍNDICE QUE LLEGÓ NO COINCIDE CON LA CUENTA
          </div>
          {tde.discrepancia!.map((d, i) => (
            <div key={i} style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{d}</div>
          ))}
          <div style={{ font: '500 10px var(--sans)', color: 'var(--t3)', marginTop: 4 }}>manda el calculado</div>
        </section>
      )}

      {c && !c.sinDato && (
        <section style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
          <div style={{ font: '700 10px var(--mono)', color: 'var(--t3)', letterSpacing: '.6px', marginBottom: 10 }}>
            CÓMO SE FORMÓ EL ÍNDICE
          </div>
          {/* MENOS DATO NO ES MÁS RIESGO. El índice promedia sobre los
              indicadores presentes: con pocos, un valor alto pesa como si
              fuera todo el bloque — y el mismo hueco, en el EFE, tira el
              porcentaje al piso. Sin esto se lee «riesgo altísimo». */}
          {c.cobertura && c.cobertura.usados < c.cobertura.nominales && (
            <div style={{ marginBottom: 10, padding: '9px 12px', borderRadius: 10, background: 'var(--mark-soft)' }}>
              <span style={{ font: '700 10px var(--mono)', color: 'var(--mark)' }}>
                {c.cobertura.usados} de {c.cobertura.nominales} indicadores ·{' '}
              </span>
              <span style={{ font: '600 10.5px var(--mono)', color: 'var(--t2)' }}>
                {Object.entries(c.cobertura.porBloque).map(([l, v]) => `${l} ${v}`).join(' · ')}
              </span>
              <div style={{ font: '500 11px var(--sans)', color: 'var(--t1)', marginTop: 4 }}>{c.cobertura.nota}</div>
            </div>
          )}
          {c.bloques && (
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
              {Object.entries(c.bloques).map(([l, v]) => {
                if (v === null || v === undefined) {
                  return (
                    <div key={l} style={{ padding: '8px 11px', borderRadius: 10, background: 'var(--bg3)', minWidth: 76 }}>
                      <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)' }}>BLOQUE {l}</div>
                      <div style={{ font: '600 12px var(--mono)', color: 'var(--t3)' }}>sin dato</div>
                    </div>
                  )
                }
                const crudo = c.bloquesCrudos?.[l]
                const movido = crudo !== null && crudo !== undefined && Math.abs(crudo - v) > 0.001
                return (
                  <div key={l} style={{ padding: '8px 11px', borderRadius: 10, background: movido ? 'var(--mark-soft)' : 'var(--bg3)', minWidth: 76 }}>
                    <div style={{ font: '700 9.5px var(--mono)', color: movido ? 'var(--mark)' : 'var(--t3)' }}>BLOQUE {l}</div>
                    <div style={{ font: '700 15px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>{v.toFixed(3)}</div>
                    {movido && (
                      <div style={{ font: '500 9.5px var(--mono)', color: 'var(--t3)' }}>crudo {crudo!.toFixed(3)}</div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
          {c.sinS && (
            <div style={{ marginBottom: 10, padding: '7px 11px', borderRadius: 10, background: 'var(--mark-soft)', font: '500 11px var(--sans)', color: 'var(--t1)' }}>
              <b style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)' }}>IE SIN S · </b>{c.notaSinS}
            </div>
          )}
          {/* el skill obliga a declarar las compuertas AUNQUE no muevan el número */}
          {(c.compuertasOperadas ?? []).length > 0 && (
            <div style={{ marginBottom: 10 }}>
              <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px', marginBottom: 4 }}>COMPUERTAS OPERADAS</div>
              {c.compuertasOperadas!.map((x, i) => (
                <div key={i} style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', paddingLeft: 10, borderLeft: '2px solid var(--mark)', marginBottom: 3 }}>{x}</div>
              ))}
            </div>
          )}
          {c.riesgo?.regla && (
            <div style={{ font: '500 11px var(--sans)', color: 'var(--t2)', marginBottom: 4 }}>
              {c.riesgo.via && <b style={{ color: 'var(--t1)' }}>vía de mayor riesgo: {c.riesgo.via} · </b>}
              {c.riesgo.regla}
            </div>
          )}
          {c.riesgo?.dual && <div style={{ font: '500 11px var(--sans)', color: 'var(--mark)' }}>{c.riesgo.dual}</div>}
          {c.riesgo?.dosVentanas && <div style={{ font: '500 11px var(--sans)', color: 'var(--mark)' }}>{c.riesgo.dosVentanas}</div>}
          {c.iseNota && <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)' }}>{c.iseNota}</div>}
          {c.formula && (
            <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)', marginTop: 8 }}>
              {c.formula} · bloque P sobre {c.esquemaP}
            </div>
          )}
        </section>
      )}

      {c?.sinDato && (
        <section style={{ padding: '12px 15px', borderRadius: 13, background: 'var(--bg3)' }}>
          <span style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)' }}>SIN ÍNDICE · </span>
          <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{c.porque}</span>
        </section>
      )}

    </div>
  )
}

/** Teorema del Echado del partido. EL ÍNDICE ES POR EQUIPO: si el parte declaró
 *  los dos, se pintan los dos. Guardar uno solo mandaba el del otro a `notas`,
 *  que es prosa y no se puede comprobar contra los goles recibidos. */
function PanelTde({ tde, nombreDe }: { tde: TdeParte; nombreDe: (l: 'a' | 'b') => string }) {
  // local primero, como en todo el resto de la pantalla
  const bloques = [...(tde.bloques ?? [])].sort((x, y) => (x.equipo || 'z').localeCompare(y.equipo || 'z'))
  // la advertencia de escala y las tablas suspendidas son del TEOREMA, no de un
  // equipo: repetirlas por bloque las convierte en decorado y se dejan de leer
  const cal = bloques.map((b) => b.calculado?.calibracion).find(Boolean)
  const susp = bloques.map((b) => b.calculado?.tablasSuspendidas).find(Boolean)
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* LA ADVERTENCIA VA PRIMERO, NO EN UNA NOTA AL PIE. Un IE de 5.0 leído
          solo se entiende como «riesgo medio-alto, más o menos la mitad de las
          veces», y lo observado es 12.5%. La escala está declarada
          sobreestimada por el propio skill y medida acá: si el aviso no está
          antes que el número, el número gana. */}
      {cal && (
        <section style={{ padding: '12px 15px', borderRadius: 13, background: 'var(--mark-soft)', border: '1px solid color-mix(in oklch,var(--mark),transparent 55%)' }}>
          <div style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)', letterSpacing: '.5px', marginBottom: 5 }}>
            ESCALA SOBREESTIMADA · el índice NO es una frecuencia
          </div>
          <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', marginBottom: 6 }}>{cal.nota}</div>
          <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', font: '600 10.5px var(--mono)', color: 'var(--t2)' }}>
            {cal.pMediaDeclarada !== undefined && <span>declarado {cal.pMediaDeclarada}%</span>}
            <span>observado {cal.tasaObservada}%</span>
            <span>n = {cal.casosComputables} · {cal.seEcharon} echada{cal.seEcharon === 1 ? '' : 's'}</span>
          </div>
          <div style={{ font: '500 10px var(--sans)', color: 'var(--t3)', marginTop: 5 }}>{cal.filtro}</div>
        </section>
      )}
      {bloques.length === 1 && bloques[0].equipo && (
        <div style={{ font: '500 10.5px var(--sans)', color: 'var(--t3)' }}>
          Solo hay índice de {nombreDe(bloques[0].equipo as 'a' | 'b')}: del otro equipo no se
          declaró bloque, así que su ventana no se puede comprobar.
        </div>
      )}
      {/* el nombre del equipo ya va en la cabecera de cada bloque: repetirlo
          arriba es ruido, y el TDE ya tiene bastante texto */}
      {bloques.map((b, i) => (
        <BloqueTdeVista key={b.equipo || i} tde={b} nombreDe={nombreDe} />
      ))}
      {susp && (
        <section style={{ padding: '12px 15px', borderRadius: 13, background: 'var(--bg3)' }}>
          <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.5px', marginBottom: 4 }}>
            TABLAS DE PROBABILIDAD SUSPENDIDAS
          </div>
          <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{susp.que}</div>
          <div style={{ font: '500 11px var(--sans)', color: 'var(--t2)', marginTop: 4 }}>{susp.porque}</div>
          <div style={{ font: '500 10px var(--sans)', color: 'var(--t3)', marginTop: 4 }}>
            Se reactivan con: {susp.seReactivanCon}
          </div>
        </section>
      )}
    </div>
  )
}

/** El cierre del caso: qué pasó de verdad (fase B de docs/APRENDIZAJE.md).
 *
 *  Todo lo que se pinta aquí en números lo calculó el backend contra la
 *  ingesta; lo que está en prosa lo escribió Cowork. La distinción importa
 *  porque es lo que hace auditable el pronóstico: nadie puede ajustar el
 *  marcador a la explicación después. */
const FAMILIA_CORTE: Record<string, string> = {
  noPierde: 'sin perder', noGana: 'sin ganar', 'gana2+': 'ganando por 2+', 'gana3+': 'ganando por 3+',
  'pierde2+': 'perdiendo por 2+', anota: 'anotando', recibe: 'recibiendo', ambosMarcan: 'ambos marcan', 'mas2.5': 'más de 2,5',
}
const ESCENARIO_TXT = { ganar: 'Para ganar', empatar: 'Para empatar', perder: 'Si pierde' } as const
const FILA_TXT: Record<string, string> = {
  tactica: 'Táctica central', pelotaParada: 'Pelota parada', reloj: 'Gestión del reloj', base: 'Base',
  campo: 'Condiciones de campo', dato: 'Dato', gatillo: 'Gatillo', errorSistemico: 'Error sistémico',
  psicologico: 'Factor psicológico', goleada: 'Riesgo de goleada',
}

/** LA MATRIZ DE ESCENARIOS: cómo puede darse el partido para cada equipo,
 *  con la probabilidad estimada de cada escenario cuando el skill la da. */
function MatrizEscenarios({ m, nombreDe, dosCol }: { m: MatrizParte; nombreDe: (l: 'a' | 'b') => string; dosCol: string }) {
  if (!m.a && !m.b) return null
  return (
    <section style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
      <div style={{ font: '700 10px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px', textTransform: 'uppercase', marginBottom: 9 }}>
        Matriz de escenarios · cómo puede darse el partido
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 12 }}>
        {(['a', 'b'] as const).map((lado) => {
          const ml = m[lado]
          return (
            <div key={lado} style={{ minWidth: 0, display: 'flex', flexDirection: 'column', gap: 8 }}>
              <div style={{ font: '700 12px var(--sans)', color: 'var(--t1)' }}>{nombreDe(lado)}</div>
              {!ml && <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)' }}>sin escenarios declarados</div>}
              {ml && (['ganar', 'empatar', 'perder'] as const).map((esc) => {
                const { probabilidad, ...filas } = (ml[esc] ?? {}) as Record<string, string> & { probabilidad?: number }
                if (!Object.keys(filas).length && probabilidad == null) return null
                const color = esc === 'ganar' ? 'var(--up)' : esc === 'perder' ? 'var(--down)' : 'var(--mark)'
                return (
                  <div key={esc} style={{ padding: '8px 10px', borderRadius: 9, background: `color-mix(in oklch, ${color}, transparent 90%)`, borderLeft: `3px solid ${color}` }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, font: '700 9.5px var(--mono)', color, letterSpacing: '.4px', textTransform: 'uppercase', marginBottom: 4 }}>
                      <span>{ESCENARIO_TXT[esc]}</span>
                      {probabilidad != null && <span style={{ fontVariantNumeric: 'tabular-nums' }}>{probabilidad} %</span>}
                    </div>
                    {Object.entries(filas).map(([k, t]) => (
                      <div key={k} style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', lineHeight: 1.45 }}>
                        <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)' }}>{FILA_TXT[k] ?? k} · </span>{t}
                      </div>
                    ))}
                  </div>
                )
              })}
            </div>
          )
        })}
      </div>
      {(m.confirma || m.contradice) && (
        <div style={{ display: 'flex', gap: 14, flexWrap: 'wrap', marginTop: 10, font: '500 11px var(--sans)', color: 'var(--t2)' }}>
          {m.confirma && <span><b style={{ color: 'var(--up)' }}>Confirma ·</b> {m.confirma}</span>}
          {m.contradice && <span><b style={{ color: 'var(--down)' }}>Contradice ·</b> {m.contradice}</span>}
        </div>
      )}
    </section>
  )
}

const SEL_1X2: Record<string, string> = { local: 'LOCAL', empate: 'EMPATE', visita: 'VISITA' }

/** El tramo de confianza del 1X2 declarado, el mismo corte que lee Aprendizaje. */

/** «Dijimos LOCAL 62 % (62/23/15) · salió LOCAL ✓ · Brier 0,220 · exacto 1-0 ✓»:
 *  cuánto dijimos, no solo si acertamos. Las probabilidades llegan en % (o en
 *  0-1 en partes viejos: se escalan). */
function ConfianzaUnXDos({ o }: { o: VeredictoParte['objetivo'] }) {
  const u = o.unXDos
  if (!u) return null
  const rep = u.reparto ?? {}
  const vals = ['local', 'empate', 'visita'].map((k) => Number(rep[k] ?? 0))
  const escala = vals.every((x) => x <= 1) && vals.some((x) => x > 0) ? 100 : 1
  const pct = (x: number) => Math.round(x * escala)
  const p = pct(Number(u.probabilidadDeclarada ?? 0))
  const color = (x: boolean | null | undefined) => (x === null || x === undefined ? 'var(--t3)' : x ? 'var(--up)' : 'var(--down)')
  const sep = <span style={{ color: 'var(--t3)' }}> · </span>
  const ex = o.marcadorExacto
  return (
    <span style={{ font: '600 11.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums', flexBasis: '100%', minWidth: 0, lineHeight: 1.6 }}
      title={u.nota || 'tramo de confianza: <40 · 40-49 · 50-59 · 60+'}>
      {u.declarado ? (
        <>
          Dijimos <b style={{ color: 'var(--t1)' }}>{SEL_1X2[u.declarado] ?? u.declarado} {p} %</b>{' '}
          <span style={{ color: 'var(--t3)' }}>({vals.map(pct).join('/')})</span>
          {' '}<span style={{ padding: '1px 6px', borderRadius: 5, background: `color-mix(in oklch, ${COLOR_TRAMO[tramoConfianza(p)]}, transparent 85%)`, font: '700 9.5px var(--mono)', color: COLOR_TRAMO[tramoConfianza(p)] }}>tramo {tramoConfianza(p)}</span>
        </>
      ) : <span style={{ color: 'var(--t3)' }}>sin 1X2 declarado</span>}
      {sep}salió <b style={{ color: 'var(--t1)' }}>{SEL_1X2[u.real] ?? u.real}</b>
      {u.declarado && <b style={{ color: color(u.acerto) }}> {u.acerto ? '✓' : '✗'}</b>}
      {o.brier?.valor !== null && o.brier?.valor !== undefined && (
        <>{sep}<span title={o.brier.escala}>Brier {o.brier.valor.toFixed(3).replace('.', ',')}</span></>
      )}
      {ex && ex.declarado && (
        <>{sep}exacto {ex.declarado} <b style={{ color: color(ex.acerto) }}>{ex.acerto ? '✓' : '✗'}</b></>
      )}
    </span>
  )
}

/** Arriba del ensayo, a la vista (pedido del usuario, 24/10/2026): cuánto
 *  dijimos ANTES del partido y, si ya hay veredicto, cómo salió. */
function PronosticoDelEnsayo({ parte, nombreDe }: { parte: ParteCoworkDTO; nombreDe: (l: 'a' | 'b') => string }) {
  // el semáforo del elegido (11/11/2026): lo calcula el backend en un endpoint
  // que el token de Cowork no lee; sin él, el pronóstico se pinta igual
  const [sem, setSem] = useState<SemaforoElegido | null>(null)
  useEffect(() => {
    let vivo = true
    getDataSource().semaforo([parte.fixtureId]).then((r) => { if (vivo) setSem(r[parte.fixtureId] ?? null) }).catch(() => { /* sin semáforo */ })
    return () => { vivo = false }
  }, [parte.fixtureId, parte.pronostico?.marcador])
  const pr = parte.pronostico?.probabilidades
  const o = parte.veredicto?.objetivo
  const jugado = !!(o?.jugado && o.unXDos)
  const vals = pr ? [pr.local, pr.empate, pr.visita].map((x) => Number(x ?? 0)) : []
  if (!jugado && !vals.some((x) => x > 0)) return null
  const escala = vals.length && vals.every((x) => x <= 1) ? 100 : 1
  const pct = vals.map((x) => Math.round(x * escala))
  const max = Math.max(...pct)
  const sel = pct.filter((x) => x === max).length === 1 ? ['local', 'empate', 'visita'][pct.indexOf(max)] : ''
  const quien = sel === 'local' ? nombreDe('a') : sel === 'visita' ? nombreDe('b') : 'el empate'
  return (
    <section style={{ padding: '12px 15px', marginBottom: 10, borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)', display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
      <span style={{ font: '700 9.5px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px' }}>
        {jugado ? `VEREDICTO ${o!.marcador?.texto ?? ''}` : 'PRONÓSTICO'}
      </span>
      {jugado ? <ConfianzaUnXDos o={o!} /> : (
        <span style={{ font: '600 11.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums', flexBasis: '100%', minWidth: 0, lineHeight: 1.6 }}>
          {sel ? <>Decimos <b style={{ color: 'var(--t1)' }}>{SEL_1X2[sel]} {max} %</b> <span style={{ color: 'var(--t3)' }}>({quien})</span></>
            : <span style={{ color: 'var(--t3)' }}>sin favorito claro</span>}
          {' '}<span style={{ color: 'var(--t3)' }}>({pct.join('/')})</span>
          {sel && <>{' '}<span style={{ padding: '1px 6px', borderRadius: 5, background: `color-mix(in oklch, ${COLOR_TRAMO[tramoConfianza(max)]}, transparent 85%)`, font: '700 9.5px var(--mono)', color: COLOR_TRAMO[tramoConfianza(max)] }}>tramo {tramoConfianza(max)}</span></>}
          {sel && sem && <>{' '}<SemaforoChip s={sem} /></>}
          {parte.pronostico?.marcador && <><span style={{ color: 'var(--t3)' }}> · </span>marcador {parte.pronostico.marcador}</>}
        </span>
      )}
    </section>
  )
}

function BandaVeredicto({ v, nombreDe }: { v: VeredictoParte; nombreDe: (l: 'a' | 'b') => string }) {
  const [abierto, setAbierto] = useState(false)
  const o = v.objetivo
  const m = o.marcador
  const ok = (x: boolean | null | undefined) => (x === null || x === undefined ? 'var(--t3)' : x ? 'var(--up)' : 'var(--down)')
  const marca = (x: boolean | null | undefined) => (x === null || x === undefined ? '—' : x ? '✓' : '✗')
  const VER = {
    acierto: { color: 'var(--up)', soft: 'var(--up-soft)', label: 'ACIERTO' },
    parcial: { color: 'var(--mark)', soft: 'var(--mark-soft)', label: 'PARCIAL' },
    fallo: { color: 'var(--down)', soft: 'var(--down-soft)', label: 'FALLO' },
  } as const

  if (!o.jugado) {
    return (
      <section style={{ padding: '11px 15px', marginBottom: 12, borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
        <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t3)' }}>
          Caso cerrado, pero el marcador todavía no está en nuestra base: {o.motivo}
        </span>
      </section>
    )
  }

  return (
    <section style={{ marginBottom: 12, borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '12px 15px', flexWrap: 'wrap' }}>
        <span style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.6px' }}>VEREDICTO</span>
        <span style={{ font: '800 20px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>{m?.texto}</span>
        {m && !m.terminado && (
          <span style={{ padding: '2px 8px', borderRadius: 6, background: 'var(--mark-soft)', color: 'var(--mark)', font: '700 9px var(--mono)' }}>EN CURSO</span>
        )}
        <ConfianzaUnXDos o={o} />
        {(o.tde?.bloques ?? []).map((t, i) => (
          <span key={t.equipo || i} style={{ font: '600 11.5px var(--mono)', color: ok(t.golEnVentana) }}
            title={t.nota || `ventana ${t.ventana}`}>
            {marca(t.golEnVentana)} ventana TDE
            {(o.tde!.bloques.length > 1 && t.equipo) ? ` · ${nombreDe(t.equipo as 'a' | 'b')}` : ''}
          </span>
        ))}
        {/* el reventón: observación, no veredicto — la burbuja que había antes y qué pasó con ella */}
        {(['a', 'b'] as const).map((lado) => {
          const r = o.reventon?.[lado]
          if (!r || !r.declarado) return null
          const obs = r.observado
          const color = !obs ? 'var(--t3)' : obs.revento ? 'var(--down)' : 'var(--up)'
          return (
            <span key={lado} style={{ font: '600 11.5px var(--mono)', color }}
              title={`${r.nota}${r.declarado.extremo ? ' · tenía alerta K-EXTREMO' : ''}`}>
              {!obs ? '—' : obs.revento ? '↯' : '→'} burbuja {r.declarado.signo}{Math.abs(r.declarado.k).toFixed(0)} · riesgo {r.declarado.riesgo.nivel}
              {!obs ? '' : obs.revento ? ' · reventó' : ' · siguió'} · {nombreDe(lado)}
            </span>
          )
        })}
        {/* la buena espina, contra el resultado: buena = no pierde, mala = pierde */}
        {(['a', 'b'] as const).map((lado) => {
          const e = o.espina?.[lado]
          if (!e || !e.lectura || e.cumplida === null) return null
          return (
            <span key={`esp-${lado}`} style={{ font: '600 11.5px var(--mono)', color: e.cumplida ? 'var(--up)' : 'var(--down)' }}
              title={o.espina?.nota}>
              {e.cumplida ? '✓' : '✗'} K{e.guia === 'condicion' ? (lado === 'a' ? ' local' : ' visita') : ''} {e.lectura} → fue {e.movimiento}{e.vsTarjeta === 'contra' && e.tarjeta ? ` · contra la tarjeta (${e.tarjeta.lectura} ${e.tarjeta.cumplida ? '✓' : '✗'})` : ''} · {nombreDe(lado)}
            </span>
          )
        })}
        {/* ¿se dio el partido por la razón del parte? aparte de si acertó la conclusión */}
        {v.razon && (
          <span style={{ font: '600 11.5px var(--mono)', color: v.razon.cumplida === 'si' ? 'var(--up)' : v.razon.cumplida === 'no' ? 'var(--down)' : 'var(--t2)' }}
            title={v.razon.prueba || 'sin datos para saberlo'}>
            {v.razon.cumplida === 'si' ? '✓' : v.razon.cumplida === 'no' ? '✗' : '·'} la razón: {v.razon.lectura || (v.razon.cumplida === 'sinDatos' ? 'no se sabe' : 'sin conclusión que cruzar')}
          </span>
        )}
        {/* la matriz: qué escenario jugó cada uno y si lo escrito para él apareció */}
        {(['a', 'b'] as const).map((lado) => {
          const mo = o.matriz?.[lado]
          if (!mo || !mo.declarado) return null
          const ap = v.porLado[lado]?.escenario?.aparecio
          return (
            <span key={`mz-${lado}`} style={{ font: '600 11.5px var(--mono)', color: ap === 'si' ? 'var(--up)' : ap === 'no' ? 'var(--down)' : 'var(--t2)' }}
              title={v.porLado[lado]?.escenario?.que || o.matriz?.nota}>
              ▦ {ESCENARIO_TXT[mo.escenario].toLowerCase()}{ap ? ` · lo escrito ${ap === 'si' ? 'apareció' : ap === 'parcial' ? 'apareció en parte' : 'no apareció'}` : ''} · {nombreDe(lado)}
            </span>
          )
        })}
        {/* las otras burbujas que el partido cortó: las grandes o en su récord piden su causa */}
        {(['a', 'b'] as const).flatMap((lado) =>
          (o.otrasFamilias?.[lado]?.cortadas ?? []).filter((c) => c.porExplicar).map((c) => {
            const exp = v.porLado[lado]?.cortes?.find((x) => x.familia === c.familia && x.ambito === c.ambito)
            return (
              <span key={`fc-${lado}-${c.ambito}-${c.familia}`}
                style={{ font: '600 11.5px var(--mono)', color: exp ? 'var(--t2)' : 'var(--mark)' }}
                title={`${c.antes}${exp ? `\n\nPor qué: ${exp.porque}` : '\n\nsin explicar: va en porLado.*.cortes'}`}>
                ✂ {FAMILIA_CORTE[c.familia] ?? c.familia} {c.ambito === 'total' ? '' : `de ${c.ambito} `}({c.partidos}{c.record === 'supera' || c.record === 'iguala' ? ', récord' : ''})
                {exp ? ` · ${exp.mecanismo.replace(/_/g, ' ')}` : ' · sin causa'} · {nombreDe(lado)}
              </span>
            )
          }),
        )}
        <span style={{ flex: 1 }}></span>
        {/* la población del caso: lo que decide si esto cuenta o solo ilustra */}
        <span
          title={v.acredita
            ? 'caso ciego y puntuado antes: acredita validación predictiva'
            : 'el caso fija rúbrica pero NO acredita (docs/APRENDIZAJE.md)'}
          style={{ padding: '3px 9px', borderRadius: 7, font: '700 9.5px var(--mono)', letterSpacing: '.3px', background: v.acredita ? 'var(--up-soft)' : 'var(--bg3)', color: v.acredita ? 'var(--up)' : 'var(--t3)' }}>
          {v.seleccion.toUpperCase().replace('_', ' ')} · {v.modoEvaluacion} · {v.acredita ? 'ACREDITA' : 'NO ACREDITA'}
        </span>
        {/* una excepción declarada viaja PEGADA a la etiqueta que matiza: si se
            escondiera en el detalle, el caso se leería como limpio de un vistazo */}
        {v.mancha && (
          <span title={v.mancha}
            style={{ padding: '3px 9px', borderRadius: 7, font: '700 9.5px var(--mono)', letterSpacing: '.3px', background: 'var(--mark-soft)', color: 'var(--mark)' }}>
            CON SALVEDAD
          </span>
        )}
        <button onClick={() => setAbierto(!abierto)} style={{ display: 'flex', alignItems: 'center', gap: 5, padding: '4px 9px', borderRadius: 8, border: '1px solid var(--line)', background: 'var(--bg)', color: 'var(--t2)', cursor: 'pointer', font: '600 10.5px var(--sans)' }}>
          {abierto ? 'Menos' : 'Detalle'}
          <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" style={{ transform: abierto ? 'rotate(90deg)' : 'none', transition: 'transform .12s' }}><path d="M9 6l6 6-6 6" /></svg>
        </button>
      </div>

      {abierto && (
        <div style={{ padding: '0 15px 14px', display: 'flex', flexDirection: 'column', gap: 10 }}>
          {(['a', 'b'] as const).map((lado) => {
            const l = v.porLado[lado]
            if (!l) return null
            const est = VER[l.veredicto]
            return (
              <div key={lado} style={{ padding: '10px 12px', borderRadius: 11, background: est.soft }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 9, flexWrap: 'wrap', marginBottom: l.queP || l.leccion ? 6 : 0 }}>
                  <span style={{ font: '700 9.5px var(--mono)', color: est.color, letterSpacing: '.4px' }}>{est.label}</span>
                  <span style={{ font: '600 12px var(--sans)', color: 'var(--t1)' }}>{nombreDe(lado)}</span>
                  {l.skill && (
                    <span style={{ padding: '2px 8px', borderRadius: 6, background: 'var(--bg)', font: '600 9.5px var(--mono)', color: 'var(--t2)' }}>{l.skill}</span>
                  )}
                </div>
                {l.queP && <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{l.queP}</div>}
                {l.leccion && (
                  <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', marginTop: 4 }}>
                    <b style={{ color: 'var(--t3)', font: '700 9.5px var(--mono)' }}>LECCIÓN · </b>{l.leccion}
                  </div>
                )}
                {(l.otrasLecciones ?? []).map((x, i) => (
                  <div key={i} style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', marginTop: 4 }}>
                    <b style={{ color: 'var(--t3)', font: '700 9.5px var(--mono)' }}>LECCIÓN {i + 2} · {x.skill}{x.reglaTocada ? ` · ${x.reglaTocada}` : ''} · </b>{x.leccion}
                  </div>
                ))}
              </div>
            )
          })}

          {v.mancha && (
            <div style={{ padding: '9px 12px', borderRadius: 10, background: 'var(--mark-soft)' }}>
              <span style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)', letterSpacing: '.4px' }}>SALVEDAD · </span>
              <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{v.mancha}</span>
            </div>
          )}

          {v.falsador.texto && (
            <div style={{ padding: '9px 12px', borderRadius: 10, background: 'var(--bg3)' }}>
              <span style={{ font: '700 9.5px var(--mono)', color: ok(v.falsador.cumplido), letterSpacing: '.4px' }}>
                FALSADOR {marca(v.falsador.cumplido)} ·{' '}
              </span>
              <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{v.falsador.texto}</span>
            </div>
          )}

          {/* qué rama de la reasignación jugó el partido, por bloque del TDE */}
          {(o.tde?.bloques ?? []).filter((b) => b.reasignacion?.rama && b.reasignacion.rama !== 'sinGoles').map((b, i) => (
            <div key={i} style={{ font: '500 10.5px var(--sans)', color: b.reasignacion!.declarada ? 'var(--t2)' : 'var(--mark)' }}>
              <b style={{ font: '700 9.5px var(--mono)' }}>REASIGNACIÓN · {nombreDe((b.equipo || 'a') as 'a' | 'b')} · </b>
              {b.reasignacion!.rama === 'siMarcaPrimero' ? 'marcó primero' : 'recibió primero'}
              {b.reasignacion!.minuto != null ? ` (${b.reasignacion!.minuto}')` : ''}
              {b.reasignacion!.declarada ? ' · estaba declarada' : ' · NO estaba declarada (disciplina 44)'}
            </div>
          ))}

          {/* la evidencia con la que se comprueba todo lo de arriba */}
          {!!o.evidencia?.goles?.length && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
              <span style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>GOLES</span>
              {o.evidencia.goles.map((g, i) => (
                <span key={i} style={{ padding: '2px 8px', borderRadius: 6, background: 'var(--bg3)', font: '600 10px var(--mono)', color: 'var(--t2)' }}>
                  {g.minuto}&apos; {nombreDe(g.lado)}{g.jugador ? ` · ${g.jugador}` : ''}{g.autogol ? ' (ag)' : ''}
                </span>
              ))}
            </div>
          )}
          {o.evidencia?.nota && (
            <div style={{ font: '500 10.5px var(--sans)', color: 'var(--t3)' }}>{o.evidencia.nota}</div>
          )}
          {!!v.sinPronosticoPrevio?.length && (
            <div style={{ font: '500 10.5px var(--sans)', color: 'var(--mark)' }}>
              Sin pronóstico previo declarado, la cadena no recibe veredicto: {v.sinPronosticoPrevio.join(' · ')}
            </div>
          )}
          <div style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>
            {o.brier?.escala} · cerrado {v.cerradoEn}
            {v.actualizadoEn ? ` · corregido ${v.actualizadoEn}` : ''}
          </div>
        </div>
      )}
    </section>
  )
}

function Reasignacion({ r }: { r?: BloqueTde['reasignacion'] }) {
  const ramas = [['siMarcaPrimero', 'SI MARCA PRIMERO'], ['siRecibePrimero', 'SI RECIBE PRIMERO'],
    ['siLeEmpatan', 'SI LE EMPATAN'], ['siIguala', 'SI IGUALA'], ['siExpulsion', 'SI HAY ROJA']] as const
  const falta = ramas.slice(0, 2).filter(([k]) => !r?.[k]).length
  return (
    <div style={{ marginTop: 10, display: 'flex', flexDirection: 'column', gap: 4 }}>
      {ramas.map(([k, etiqueta]) => {
        const x = r?.[k]
        if (!x) return null
        return (
          <div key={k} style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--line)', flexWrap: 'wrap' }}>
            <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)', width: 130, flexShrink: 0, letterSpacing: '.3px' }}>{etiqueta}</span>
            {x.sob1 != null && <span style={{ font: '700 10.5px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>SOB1 {x.sob1}</span>}
            {x.iseRama != null && (
              <span title={x.iseRamaHeredados?.length ? `del bloque: ${x.iseRamaHeredados.join(', ')}` : 'las tres SOB de la rama'}
                style={{ font: '700 10.5px var(--mono)', color: 'var(--down)', fontVariantNumeric: 'tabular-nums' }}>
                ISE rama {x.iseRama.toFixed(1)}
              </span>
            )}
            {(x.desenlace || x.desenlaceDefecto) && (
              <span title={x.desenlace ? (x.porqueDesenlace || 'el desenlace escrito por el TDE (disciplina 65)')
                : 'sin escribir: la lectura por defecto del ISE de rama (≥ 7 → se rompe)'}
                style={{ font: '700 10.5px var(--mono)', color: (x.desenlace ?? x.desenlaceDefecto) === 'se_rompe' ? 'var(--down)'
                  : (x.desenlace ?? x.desenlaceDefecto) === 'rescata' ? 'var(--up)' : 'var(--t3)' }}>
                {{ se_rompe: 'SE ROMPE', rescata: 'RESCATA', abierto: 'ABIERTO' }[(x.desenlace ?? x.desenlaceDefecto)!]}
                {!x.desenlace && ' (defecto)'}
              </span>
            )}
            <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', flex: 1, minWidth: 0 }}>
              {[x.tipologia, x.nota, x.porqueDesenlace].filter(Boolean).join(' · ')}
            </span>
          </div>
        )
      })}
      {falta > 0 && (
        <div style={{ font: '500 10.5px var(--sans)', color: 'var(--mark)' }}>
          {falta === 2 ? 'Sin reasignación por primer gol' : 'Reasignación a medias'} (disciplina 44): el primer gol
          reasigna las vías y el veredicto va a decir qué rama jugó el partido.
        </div>
      )}
    </div>
  )
}

// ── la sección entera ───────────────────────────────────────────────────────

interface Props {
  parte: ParteCoworkDTO
  matchId: string
  /** claves internas de los equipos: el calendario del bloque G se pide por ahí */
  equipoAKey: string
  equipoBKey: string
  onParte: (p: ParteCoworkDTO) => void
  isMobile: boolean
}

type Tab = 'ensayo' | 'bloques' | 'f' | 'matchup' | 'lectura' | 'tde' | 'dtp' | 'calendario' | 'timeline' | 'documentos'

/** El revisor de coherencia (Jev, docs/JEV.md): qué se le preguntó al parte y
 *  qué no cuadró. En SOMBRA es la única ventana para verlo —la tira no lo
 *  muestra— y sirve para medirlo contra el criterio humano antes de encender
 *  las alertas. Sin clave de Jev dice que no evaluó, no finge un «todo bien». */
/** Una sección plegada con su resumen a la vista: se abre si hace falta. */
function Plegable({ titulo, resumen, alarma, children }: { titulo: string; resumen: string; alarma?: boolean; children: React.ReactNode }) {
  const [abierto, setAbierto] = useState(false)
  return (
    <section style={{ borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
      <button onClick={() => setAbierto(!abierto)} style={{ display: 'flex', alignItems: 'center', gap: 9, width: '100%', padding: '11px 14px', background: 'transparent', border: 0, cursor: 'pointer', textAlign: 'left', flexWrap: 'wrap' }}>
        <span style={{ font: '600 12.5px var(--sans)', color: 'var(--t1)' }}>{titulo}</span>
        <span style={{ font: '600 10px var(--mono)', color: alarma ? 'var(--mark)' : 'var(--t3)', flex: 1, minWidth: 0 }}>{resumen}</span>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--t3)" strokeWidth="2.4" strokeLinecap="round" style={{ transform: abierto ? 'rotate(90deg)' : 'none', transition: 'transform .12s' }}><path d="M9 6l6 6-6 6" /></svg>
      </button>
      {abierto && <div style={{ padding: '0 12px 12px' }}>{children}</div>}
    </section>
  )
}

function RevisorCoherencia({ parte }: { parte: ParteCoworkDTO }) {
  const c = parte.coherencia
  if (!c || c.modo === 'off') return null
  const nombreLado = (eq: string) => eq === 'a' ? parte.partido.equipoA : eq === 'b' ? parte.partido.equipoB : ''
  const enSombra = c.modo === 'sombra'
  const hallazgos = c.hallazgos ?? []
  const titulo = c.simulado ? 'REVISOR SIN CLAVE · NO EVALUÓ'
    : c.error ? 'REVISOR · ERROR'
    : `REVISOR ${enSombra ? 'EN SOMBRA' : 'ACTIVO'} · ${c.preguntas} preguntas · ${hallazgos.length} ${hallazgos.length === 1 ? 'hallazgo' : 'hallazgos'}`
  const color = c.simulado || c.error ? 'var(--t3)' : hallazgos.length ? 'var(--mark)' : 'var(--up)'
  return (
    <section style={{ marginBottom: 14, padding: '10px 13px', borderRadius: 12, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', gap: '4px 10px' }}>
        <span style={{ font: '700 9.5px var(--mono)', letterSpacing: '.4px', color }}>{titulo}</span>
        <span style={{ font: '500 9.5px var(--mono)', color: 'var(--t3)', minWidth: 0, overflowWrap: 'anywhere' }}>
          {c.simulado ? 'Jev responde simulado con confianza 0: no puede haber hallazgos'
            : c.error ? c.error
            : `${c.concuerdan?.length ?? 0} cuadran · ${c.sinConfianza?.length ?? 0} sin confianza · ${c.modelo}${c.oficial === false && c.via ? ` · VÍA ${c.via} (NO OFICIAL)` : ''}${enSombra ? ' · nada de esto va a la tira' : ''}`}
        </span>
      </div>
      {hallazgos.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0,1fr)', gap: 6, marginTop: 8 }}>
          {hallazgos.map((h, i) => (
            <div key={i} style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-start', gap: '4px 8px', minWidth: 0 }}>
              <span style={{ padding: '2px 7px', borderRadius: 6, background: 'var(--bg)', font: '700 9px var(--mono)', color: 'var(--mark)', flexShrink: 0 }}>{h.codigo}</span>
              <span style={{ font: '500 11px var(--sans)', color: 'var(--t1)', flex: '1 1 200px', minWidth: 0 }}>
                {h.equipo !== 'global' && <b style={{ color: 'var(--t2)' }}>[{nombreLado(h.equipo)}] </b>}
                {h.detalle}
                {h.jev && <span style={{ color: 'var(--t3)' }}> · confianza {Math.round(h.jev.confianza * 100)} %</span>}
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}

export function ParteCowork({ parte, matchId, equipoAKey, equipoBKey, onParte, isMobile }: Props) {
  // el ENSAYO va primero y el parte abre en él (pedido del usuario, 24/10/2026);
  // si llegaran varios con id `ensayo`, se muestra el último depositado
  const ultimoDoc = (id: string) => [...parte.documentos].reverse().find((d) => d.id === id)
  const ensayo = ultimoDoc('ensayo')
  const previas = parte.especialistas ?? []
  const conEnsayo = Boolean(ensayo) || previas.length > 0
  const [tab, setTab] = useState<Tab>(conEnsayo ? 'ensayo' : 'bloques')

  // el calendario (bloque G) se pide SOLO al abrir su pestaña: ya está
  // calculado y es gratis, pero son dos requests que nadie pidió si el
  // usuario no entra ahí
  const [cal, setCal] = useState<Record<string, PartidoCalendarioUI[]>>({})
  useEffect(() => {
    if (tab !== 'calendario') return
    for (const k of [equipoAKey, equipoBKey]) {
      if (cal[k]) continue
      loadCalendarioSad(k).then((ps) => setCal((prev) => ({ ...prev, [k]: ps }))).catch(() => { /* el calendario es una ayuda */ })
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab, equipoAKey, equipoBKey])
  const dosCol = isMobile ? 'minmax(0,1fr)' : '1fr 1fr'
  const pendienteXi = parte.estado !== 'confirmado'
  // qué lado sigue congelado: el once del local suele llegar antes que el del
  // visitante, y un aviso que dice "los dos" cuando ya hay uno cerrado se lee
  // como que no sirvió de nada cargarlo
  const faltan = (['a', 'b'] as const).filter((l) => !parte.equipos[l].disponibilidad.resuelto)
  const nombreDe = (l: 'a' | 'b') => (l === 'a' ? parte.partido.equipoA : parte.partido.equipoB)
  const p = parte.pronostico
  const ls = parte.lecturaSad
  // OJO con esta condición: si el parte trae SOLO los indicadores —que es la
  // forma preferida, porque entonces el índice lo calcula el backend— y el
  // bloque sale `sinDato` (por ejemplo, F2 sin salida del motor), no hay `ie`
  // que mirar y la pestaña desaparecería con el TDE adentro.
  // ¿el parte trae rúbrica, o solo el envoltorio? cambia lo que se puede afirmar
  const sinRubrica = (['a', 'b'] as const).every((l) => parte.equipos[l].sinBloques)
  const nEstructurales = parte.alertas.filter((x) => x.tipo === 'estructural').length
  const conTde = (parte.tde?.bloques ?? []).some((b) => b.tipologia || b.ie || b.ise
    || b.vias?.length || b.calculado || Object.keys(b.indicadores ?? {}).length)
  // el DTP estructurado (un bloque por equipo foco) con el toggle de foco
  const dtpBloques = parte.dtp?.bloques ?? []
  const [dtpFoco, setDtpFoco] = useState<'a' | 'b'>('a')
  const dtpSel = dtpBloques.find((b) => b.equipo === dtpFoco) ?? dtpBloques[0]
  // cada documento vive en la pestaña de su skill (24/10/2026): el texto del
  // TDE bajo el Teorema del Echado, el del DTP bajo el DTP y la matriz en la
  // Lectura. «Documentos» queda para lo que no tiene dueño (o su pestaña no
  // está) y desaparece si no queda nada.
  const docTde = conTde ? ultimoDoc('tde') : undefined
  const docDtp = dtpBloques.length ? ultimoDoc('dtp') : undefined
  const docMatriz = ultimoDoc('matriz')
  const ubicados = new Set([ensayo, docTde, docDtp, docMatriz].filter(Boolean))
  const otrosDocs = parte.documentos.filter((d) => !ubicados.has(d))
  const tabs: { k: Tab; label: string }[] = [
    ...(conEnsayo ? [{ k: 'ensayo' as Tab, label: 'Ensayo' }] : []),
    { k: 'bloques', label: 'Bloques EFE' },
    { k: 'f', label: pendienteXi ? 'Bloque F · congelado' : 'Bloque F' },
    { k: 'matchup', label: 'Matchup' },
    { k: 'lectura', label: 'Lectura SAD' },
    ...(conTde ? [{ k: 'tde' as Tab, label: 'Teorema del Echado' }] : []),
    ...(dtpBloques.length ? [{ k: 'dtp' as Tab, label: 'DTP' }] : []),
    { k: 'calendario', label: 'Calendario' },
    ...(parte.timeline ? [{ k: 'timeline' as Tab, label: 'Timeline' }] : []),
    ...(otrosDocs.length ? [{ k: 'documentos' as Tab, label: `Documentos (${otrosDocs.length})` }] : []),
  ]

  return (
    <div>
      {parte.veredicto && <BandaVeredicto v={parte.veredicto} nombreDe={nombreDe} />}

      {/* la marca visible: que nadie lea esto creyendo que el once está cerrado */}
      {pendienteXi && !parte.veredicto && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '11px 15px', marginBottom: 12, borderRadius: 12, background: 'var(--mark-soft)', border: '1px solid color-mix(in oklch,var(--mark),transparent 50%)' }}>
          <span style={{ font: '800 12px var(--mono)', color: 'var(--mark)', letterSpacing: '.4px', flexShrink: 0 }}>
            {faltan.length === 2 ? '⚠️ XI NO CONFIRMADO' : '⚠️ FALTA UN XI'}
          </span>
          <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', flex: 1 }}>
            {/* «todo lo demás ya está cerrado» era falso en un parte sin
                rúbrica: el aviso decía que solo faltaba el once cuando no
                había ni un sub-score */}
            {faltan.length === 2
              ? `Bloque F congelado en los dos: el impacto va en dos ramas hasta que llegue el once.${sinRubrica ? '' : ' Todo lo demás ya está cerrado.'}`
              : `Bloque F cerrado en ${nombreDe(faltan[0] === 'a' ? 'b' : 'a')}; falta el once de ${nombreDe(faltan[0])}, que sigue en dos ramas.`}
          </span>
        </div>
      )}

      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12, flexWrap: 'wrap' }}>
        <span style={{ padding: '5px 11px', borderRadius: 8, font: '700 10px var(--mono)', letterSpacing: '.4px', background: pendienteXi ? 'var(--bg3)' : 'var(--up-soft)', color: pendienteXi ? 'var(--t2)' : 'var(--up)' }}>
          {pendienteXi ? 'PENDIENTE DE ONCE' : 'XI CONFIRMADO'}
        </span>
        <span style={{ font: '500 10px var(--mono)', color: 'var(--t3)' }}>
          parte {parte.version} · depositado {new Date(parte.creadoEn.replace(' ', 'T') + (parte.creadoEn.endsWith('Z') ? '' : 'Z')).toLocaleString()}
        </span>
      </div>

      <section style={{ display: 'flex', gap: 12, padding: '20px 16px', marginBottom: 14, borderRadius: 16, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
        <Anillo eq={parte.equipos.a} />
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6, flexShrink: 0 }}>
          <span style={{ font: '800 13px var(--mono)', color: 'var(--t3)' }}>VS</span>
          {parte.partido.fecha && <span style={{ font: '500 9.5px var(--mono)', color: 'var(--t3)' }}>{parte.partido.fecha}</span>}
        </div>
        <Anillo eq={parte.equipos.b} />
      </section>

      <div className="sad-scroll" style={{ display: 'flex', gap: 6, marginBottom: 14, overflowX: 'auto', paddingBottom: 2 }}>
        {tabs.map((t) => (
          <button key={t.k} onClick={() => setTab(t.k)} style={{ flexShrink: 0, padding: '8px 15px', border: `1px solid ${tab === t.k ? 'color-mix(in oklch,var(--accent),transparent 55%)' : 'var(--line)'}`, borderRadius: 9, cursor: 'pointer', background: tab === t.k ? 'var(--accent-soft)' : 'var(--bg)', color: tab === t.k ? 'var(--accent)' : 'var(--t2)', font: '600 12px var(--sans)', whiteSpace: 'nowrap' }}>{t.label}</button>
        ))}
      </div>

      {tab === 'bloques' && (
        <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
          {(['a', 'b'] as const).map((lado) => (
            <section key={lado} style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
              <div style={{ font: '700 12.5px var(--sans)', marginBottom: 6 }}>{parte.equipos[lado].nombre}</div>
              <Bloques eq={parte.equipos[lado]} />
            </section>
          ))}
        </div>
      )}

      {tab === 'f' && (
        <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
          {(['a', 'b'] as const).map((lado) => (
            <section key={lado} style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
              <div style={{ font: '700 12.5px var(--sans)', marginBottom: 10 }}>{parte.equipos[lado].nombre}</div>
              <PanelF eq={parte.equipos[lado]} />
            </section>
          ))}
        </div>
      )}

      {tab === 'matchup' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <section style={{ padding: '13px 16px', borderRadius: 14, textAlign: 'center', background: parte.matchup.diagnostico === 'FAVORABLE' ? 'var(--up-soft)' : parte.matchup.diagnostico === 'DESFAVORABLE' ? 'var(--down-soft)' : 'var(--bg2)', border: '1px solid var(--line)' }}>
            <div style={{ font: '800 14px var(--mono)', letterSpacing: '.5px', color: parte.matchup.diagnostico === 'FAVORABLE' ? 'var(--up)' : parte.matchup.diagnostico === 'DESFAVORABLE' ? 'var(--down)' : 'var(--t1)' }}>
              MATCHUP {parte.matchup.diagnostico}
              {parte.matchup.favorece && ` · ${nombreDe(parte.matchup.favorece as 'a' | 'b')}`}
            </div>
            <div style={{ font: '500 12px var(--sans)', color: 'var(--t1)', marginTop: 5 }}>{parte.matchup.razon}</div>
            {/* los tres indicadores que SOSTIENEN el diagnóstico: sin ellos la
                etiqueta de arriba no se puede discutir */}
            <div style={{ display: 'flex', gap: 8, justifyContent: 'center', marginTop: 9, flexWrap: 'wrap' }}>
              {([['h2a', 'explota la vulnerabilidad'], ['h2b', 'asimetría por zonas'], ['h2c', 'vida útil del planteo']] as const).map(([k, ayuda]) => {
                const v = parte.matchup[k]
                if (!v || v === 'na') return null
                return (
                  <span key={k} title={ayuda} style={{ padding: '3px 9px', borderRadius: 6, background: 'var(--bg)', font: '700 10px var(--mono)', color: COLOR[v as Semaforo] }}>
                    {k.toUpperCase()} · {v}
                  </span>
                )
              })}
            </div>
          </section>

          <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
            {(['a', 'b'] as const).map((lado) => {
              const perfil = parte.equipos[lado].perfil
              return (
                <section key={lado} style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
                  <div style={{ font: '700 12.5px var(--sans)', marginBottom: 9 }}>{parte.equipos[lado].nombre}</div>
                  {([['Sistema', perfil.sistema], ['Estilo', perfil.estilo], ['Fortaleza', perfil.fortaleza], ['Vulnerabilidad', perfil.vulnerabilidad]] as const).map(([k, v]) => (
                    <div key={k} style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--line)' }}>
                      <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)', width: 96, flexShrink: 0, textTransform: 'uppercase', letterSpacing: '.3px' }}>{k}</span>
                      <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{v || '—'}</span>
                    </div>
                  ))}
                  {parte.equipos[lado].factorX.length > 0 && (
                    <div style={{ marginTop: 10 }}>
                      <div style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)', letterSpacing: '.5px', marginBottom: 5 }}>FACTOR-X</div>
                      {parte.equipos[lado].factorX.map((f, i) => (
                        <div key={i} style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', marginBottom: 3 }}>
                          <b style={{ color: 'var(--t2)' }}>{f.nombre}</b> — {f.contexto}
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              )
            })}
          </div>
        </div>
      )}

      {tab === 'lectura' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {/* LA LECTURA SAD: el juicio que cierra el EFE. No se puede calcular
              y por eso tiene sitio propio en vez de diluirse en el ensayo. */}
          <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
            {([
              ['Módulo operativo', ls.moduloOperativo],
              ['1X2', ls.unXDos.texto + (ls.unXDos.rangoAmpliado ? ' · rango ampliado ±10% (FACTOR-X)' : '')],
              ['Contexto emocional', ls.contextoEmocional],
              ['Dato estructural', ls.datoEstructural],
            ] as const).map(([titulo, texto]) => (
              <section key={titulo} style={{ padding: '13px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
                <div style={{ font: '700 10px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px', textTransform: 'uppercase', marginBottom: 6 }}>{titulo}</div>
                <div style={{ font: '500 12.5px var(--sans)', color: texto.trim() ? 'var(--t1)' : 'var(--t3)', lineHeight: 1.5 }}>
                  {texto.trim() || 'sin dato — el parte llegó sin esta lectura'}
                </div>
              </section>
            ))}
          </div>
          {ls.paradoja && (
            <section style={{ padding: '13px 16px', borderRadius: 14, background: 'var(--mark-soft)', border: '1px solid color-mix(in oklch,var(--mark),transparent 55%)' }}>
              <div style={{ font: '700 10px var(--mono)', color: 'var(--mark)', letterSpacing: '.6px', marginBottom: 6 }}>⚖️ PARADOJA DEL PARTIDO</div>
              <div style={{ font: '500 12.5px var(--sans)', color: 'var(--t1)', lineHeight: 1.5 }}>{ls.paradoja}</div>
            </section>
          )}

          {/* GOLES ACOTADOS (REVENTON §17): calculados al leer, lectura del marcador */}
          {ls.golesAcotados && <GolesAcotadosPartido g={ls.golesAcotados} />}

          {/* REVENTÓN DE LA BURBUJA: los números los calcula el backend al leer
              (docs/REVENTON.md); la línea de abajo es la lectura de Cowork */}
          {(ls.reventonCalculado || ls.reventon) && (
            <section style={{ padding: '13px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
              <div style={{ font: '700 10px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px', textTransform: 'uppercase', marginBottom: 9 }}>Reventón de la burbuja · calculado al leer · guía, no probabilidad</div>
              <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 10 }}>
                {(['a', 'b'] as const).map((l) => {
                  const r = ls.reventonCalculado?.[l]
                  const nombre = l === 'a' ? parte.partido.equipoA : parte.partido.equipoB
                  const color = !r?.riesgo ? 'var(--t3)' : { bajo: 'var(--up)', medio: 'var(--mark)', alto: 'var(--down)', 'muy alto': 'var(--down)', 'sin base': 'var(--t3)' }[r.riesgo.nivel]
                  return (
                    <div key={l} style={{ padding: '10px 12px', borderRadius: 10, background: 'var(--bg)', border: '1px solid var(--line)' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                        <span style={{ font: '700 12px var(--sans)', color: 'var(--t1)', flex: 1, minWidth: 0 }}>{nombre}</span>
                        {r?.riesgo ? (
                          <>
                            <span style={{ padding: '3px 8px', borderRadius: 6, background: `color-mix(in oklch, ${color}, transparent 84%)`, color, font: '700 9.5px var(--mono)', textTransform: 'uppercase' }}>riesgo {r.riesgo.nivel} · {r.riesgo.puntos} pts</span>
                            <span style={{ font: '600 9.5px var(--mono)', color: 'var(--t3)' }}>confianza {r.riesgo.confianza}</span>
                          </>
                        ) : (
                          <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)' }}>{r?.error ?? 'sin burbuja abierta'}</span>
                        )}
                      </div>
                      {r?.extremo?.activo && (
                        <div role="alert" style={{ marginTop: 7, padding: '7px 10px', borderRadius: 8, background: 'color-mix(in oklch, var(--down), transparent 82%)', border: '2px solid var(--down)', font: '700 11px var(--sans)', color: 'var(--down)', lineHeight: 1.4 }}>
                          ⚠ EXTREMO · {r.extremo.motivos.join(' · ')}. No cargar la apuesta a que la racha siga: el riesgo de abajo no lo cuenta.
                        </div>
                      )}
                      {!r?.extremo?.activo && r?.extremo?.cerca && (
                        <div role="alert" style={{ marginTop: 7, padding: '7px 10px', borderRadius: 8, background: 'color-mix(in oklch, var(--mark), transparent 82%)', border: '2px solid var(--mark)', font: '700 11px var(--sans)', color: 'var(--mark)', lineHeight: 1.4 }}>
                          ⚠ CERCA DEL EXTREMO · {r.extremo.motivos.join(' · ')}. No cargar fuerte a que la racha siga: el riesgo de abajo no lo cuenta.
                        </div>
                      )}
                      {r?.actual && (
                        <div style={{ font: '500 10.5px var(--mono)', color: 'var(--t2)', marginTop: 5 }}>
                          burbuja {r.actual.signo} · K {r.actual.k > 0 ? '+' : ''}{r.actual.k.toFixed(1)} · {r.actual.partidos} partido{r.actual.partidos === 1 ? '' : 's'}
                          {r.rival && <> · rival {r.rival.tramo === 'lejos' ? 'lejos de la zona' : r.rival.tramo === 'zona' ? 'en zona' : r.rival.tramo === 'fuerte' ? 'más allá de la zona' : 'muy por encima de la zona'} ({r.rival.nivelProximo.toFixed(2)} vs mediana {r.rival.medianaReventon.toFixed(2)})</>}
                        </div>
                      )}
                      {r?.riesgo && (
                        <ul style={{ margin: '6px 0 0', paddingLeft: 16, font: '500 11px var(--sans)', color: 'var(--t2)', lineHeight: 1.45 }}>
                          {r.riesgo.motivos.map((m, i) => <li key={i}>{m}</li>)}
                        </ul>
                      )}
                      {r?.riesgo?.movimiento && r.actual && (
                        <div style={{ font: '600 10px var(--mono)', color: 'var(--t3)', marginTop: 5, fontVariantNumeric: 'tabular-nums' }}
                          title="guía del backtest (REVENTON §14): con este signo y riesgo, adónde fue la K en el partido siguiente">
                          la K suele: seguir {Math.round(r.riesgo.movimiento.sigue * 100)}% · a cero {Math.round(r.riesgo.movimiento.cero * 100)}% · {r.actual.signo === '+' ? 'a negativa' : 'a positiva'} {Math.round(r.riesgo.movimiento.cambio * 100)}%
                        </div>
                      )}
                      {/* la K de la condición de hoy: la que lee una espina con guía «condición» */}
                      {r?.condicion?.actual && r.condicion.riesgo && (() => {
                        const c = r.condicion!
                        const cc = { bajo: 'var(--up)', medio: 'var(--mark)', alto: 'var(--down)', 'muy alto': 'var(--down)', 'sin base': 'var(--t3)' }[c.riesgo!.nivel]
                        return (
                          <div style={{ marginTop: 7, paddingTop: 7, borderTop: '1px dashed var(--line)', font: '500 10.5px var(--mono)', color: 'var(--t2)', fontVariantNumeric: 'tabular-nums' }}>
                            <span style={{ fontWeight: 700 }}>K de {c.familia}</span> · burbuja {c.actual!.signo} · K {c.actual!.k > 0 ? '+' : ''}{c.actual!.k.toFixed(1)} · {c.actual!.partidos} partido{c.actual!.partidos === 1 ? '' : 's'} ·{' '}
                            <span style={{ color: cc, fontWeight: 700, textTransform: 'uppercase' }}>riesgo {c.riesgo!.nivel}</span>
                            {c.extremo?.activo && <span style={{ color: 'var(--down)', fontWeight: 700 }}> · EXTREMO</span>}
                            {c.riesgo!.movimiento && <div style={{ color: 'var(--t3)', marginTop: 2 }}>la K de {c.familia} suele: seguir {Math.round(c.riesgo!.movimiento.sigue * 100)}% · a cero {Math.round(c.riesgo!.movimiento.cero * 100)}% · al otro signo {Math.round(c.riesgo!.movimiento.cambio * 100)}%</div>}
                          </div>
                        )
                      })()}
                    </div>
                  )
                })}
              </div>
              <div style={{ font: '500 12.5px var(--sans)', color: ls.reventon?.trim() ? 'var(--t1)' : 'var(--t3)', lineHeight: 1.5, marginTop: 10 }}>
                <span style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px', marginRight: 6 }}>LECTURA DE COWORK</span>
                {ls.reventon?.trim() || 'sin lectura — el parte llegó sin esta línea'}
              </div>
              {/* LA BUENA ESPINA: qué le dice al analista la historia de las K de cada
                  equipo para ESTE partido. No es un número del 1X2 (las K no lo
                  mejoran, REVENTON §13.4): es la lectura, y el veredicto la mide */}
              {ls.espina && (ls.espina.a || ls.espina.b) && (
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 9 }}>
                  {(['a', 'b'] as const).map((l) => {
                    const e = ls.espina?.[l]
                    if (!e) return null
                    const color = e.lectura === 'positiva' ? 'var(--up)' : e.lectura === 'negativa' ? 'var(--down)' : e.lectura === 'cero' ? 'var(--mark)' : 'var(--t3)'
                    return (
                      <div key={l} style={{ flex: '1 1 220px', minWidth: 0, padding: '8px 10px', borderRadius: 9, background: `color-mix(in oklch, ${color}, transparent 88%)`, border: `1px solid color-mix(in oklch, ${color}, transparent 60%)` }}>
                        <div style={{ font: '700 10px var(--mono)', color, letterSpacing: '.4px', textTransform: 'uppercase' }}>
                          {ESPINA_TXT[e.lectura]} · {l === 'a' ? parte.partido.equipoA : parte.partido.equipoB}
                        </div>
                        <div style={{ font: '600 9.5px var(--mono)', color: 'var(--t3)', marginTop: 2 }}>
                          {e.guia === 'condicion' ? `leída con la K de ${l === 'a' ? 'local' : 'visita'}` : e.guia === 'pronostico' ? 'sin lectura propia: sigue al 1X2' : 'leída con la K total'}
                        </div>
                        {e.porque && <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', lineHeight: 1.45, marginTop: 4 }}>{e.porque}</div>}
                        {/* la espina de la TARJETA de esa guía: el analista la sigue o
                            va contra ella, y el veredicto mide quién acertó */}
                        {(() => {
                          const rc = ls.reventonCalculado?.[l]
                          const t = e.guia === 'condicion' ? rc?.condicion?.espinaTarjeta : rc?.espinaTarjeta
                          if (!t) return null
                          const contra = e.lectura !== 'neutra' && e.lectura !== t.lectura
                          return (
                            <div style={{ font: '600 9.5px var(--mono)', color: contra ? 'var(--mark)' : 'var(--t3)', marginTop: 4 }}
                              title="la espina que da la tarjeta sola: el movimiento más probable de la guía calibrada">
                              tarjeta: {ESPINA_TXT[t.lectura].toLowerCase()} {Math.round(t.prob * 100)}% ({t.fuerza === 'fuerte' ? 'fuerte' : 'débil'}){contra ? ' · el parte va CONTRA la tarjeta' : e.lectura === 'neutra' ? '' : ' · el parte la sigue'}
                            </div>
                          )
                        })()}
                      </div>
                    )
                  })}
                </div>
              )}
            </section>
          )}

          {parte.matriz && <MatrizEscenarios m={parte.matriz} nombreDe={nombreDe} dosCol={dosCol} />}

          <section style={{ padding: '14px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px solid var(--line)' }}>
            <div style={{ font: '700 10px var(--mono)', color: 'var(--accent)', letterSpacing: '.6px', textTransform: 'uppercase', marginBottom: 9 }}>Pronóstico · tres fuentes declaradas</div>
            <div style={{ display: 'flex', gap: 10, marginBottom: 11, flexWrap: 'wrap' }}>
              {([['Local', p.probabilidades.local], ['Empate', p.probabilidades.empate], ['Visita', p.probabilidades.visita]] as const).map(([k, v]) => (
                <div key={k} style={{ flex: 1, minWidth: 88, padding: '9px 11px', borderRadius: 10, background: 'var(--bg3)', textAlign: 'center' }}>
                  <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.4px' }}>{k.toUpperCase()}</div>
                  <div style={{ font: '800 18px var(--mono)', color: 'var(--t1)', fontVariantNumeric: 'tabular-nums' }}>{v}%</div>
                </div>
              ))}
              {p.marcador && (
                <div style={{ flex: 1, minWidth: 88, padding: '9px 11px', borderRadius: 10, background: 'var(--accent-soft)', textAlign: 'center' }}>
                  <div style={{ font: '700 9.5px var(--mono)', color: 'var(--accent)', letterSpacing: '.4px' }}>MARCADOR</div>
                  <div style={{ font: '800 18px var(--mono)', color: 'var(--accent)' }}>{p.marcador}</div>
                </div>
              )}
            </div>
            {parte.vsMercado && <MarcaMercado v={parte.vsMercado} />}
            {parte.desconfianza && <BloqueDesconfianza d={parte.desconfianza} nombres={{ a: parte.partido.equipoA, b: parte.partido.equipoB }} />}
            {([['Motor de regresión', p.motor], ['Matriz (estimación)', p.matriz], ['Mercado', p.mercado]] as const).map(([k, v]) => (
              <div key={k} style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--line)' }}>
                <span style={{ font: '600 10px var(--mono)', color: 'var(--t3)', width: 128, flexShrink: 0, textTransform: 'uppercase', letterSpacing: '.3px' }}>{k}</span>
                <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{v || '— no se pudo correr (y no se reemplaza por estimación)'}</span>
              </div>
            ))}
            {p.falsador && (
              <div style={{ marginTop: 10, padding: '9px 12px', borderRadius: 10, background: 'var(--bg3)' }}>
                <span style={{ font: '700 9.5px var(--mono)', color: 'var(--mark)', letterSpacing: '.5px' }}>FALSADOR · </span>
                <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{p.falsador}</span>
              </div>
            )}
            {p.entrar && (
              <div title={titleEntrar(p.entrar)} style={{ marginTop: 8, padding: '9px 12px', borderRadius: 10, background: 'var(--bg3)' }}>
                <span style={{ font: '700 9.5px var(--mono)', color: p.entrar.decision === 'noEntraria' ? 'var(--down)' : p.entrar.decision === 'dudo' ? 'var(--mark)' : 'var(--up)', letterSpacing: '.5px' }}>
                  ¿ENTRARÍA? · {p.entrar.decision === 'noEntraria' ? 'NO ENTRARÍA' : p.entrar.decision === 'dudo' ? 'DUDA' : 'ENTRARÍA'}
                  {p.entrar.motivos.length > 0 && ` · ${p.entrar.motivos.map((m) => MOTIVO_ENTRAR[m] ?? m).join(' · ')}`}
                </span>
                {p.entrar.porque && <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}> — {p.entrar.porque}</span>}
              </div>
            )}
            {/* LA CONCLUSIÓN DEL PARTE (20/12/2026, v5.1): a dónde ir en claro, sin porcentaje */}
            {p.conclusion && (
              <div style={{ marginTop: 10, padding: '12px 14px', borderRadius: 12, background: `color-mix(in oklch, ${colorConclusion(p.conclusion.valor)}, var(--bg3) 86%)`, border: `1px solid color-mix(in oklch, ${colorConclusion(p.conclusion.valor)}, transparent 50%)` }}>
                <div style={{ font: '700 9.5px var(--mono)', color: colorConclusion(p.conclusion.valor), letterSpacing: '.5px', marginBottom: 4 }}>CONCLUSIÓN DEL PARTE</div>
                <div style={{ font: '800 16px var(--sans)', color: 'var(--t1)', lineHeight: 1.3 }}>
                  {p.conclusion.frase || textoConclusion(p.conclusion.valor, parte.partido.equipoA, parte.partido.equipoB)}
                </div>
                {p.conclusion.porque && <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', marginTop: 5, lineHeight: 1.45 }}>{p.conclusion.porque}</div>}
              </div>
            )}
            {/* EN QUÉ SE APOYA (02/01/2027): la razón, cómo se vería cumplida y cómo le fue antes a esa regla */}
            {p.razon && (p.razon.porque || p.razon.seVeria || p.razon.fichas.length > 0) && (
              <div style={{ marginTop: 8, padding: '10px 12px', borderRadius: 10, background: 'var(--bg3)', font: '500 11.5px var(--sans)', color: 'var(--t1)', lineHeight: 1.45 }}>
                <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t2)', letterSpacing: '.5px', marginBottom: 4 }}>EN QUÉ SE APOYA</div>
                {p.razon.porque && <div>{p.razon.porque}</div>}
                {p.razon.seVeria && <div style={{ marginTop: 4 }}><b>Si se cumple, se verá:</b> {p.razon.seVeria}</div>}
                {(p.razon.historial ?? []).map((h) => (
                  <div key={h.id} title={`${h.id}: lecciones de partidos anteriores a este. No es una tasa de acierto.`} style={{ marginTop: 5, color: 'var(--t2)', fontSize: 11, fontVariantNumeric: 'tabular-nums', overflowWrap: 'anywhere' }}>
                    {h.titulo || h.id} · {historialEnPalabras(h)}
                  </div>
                ))}
              </div>
            )}
            {/* LA RECONSTRUIDA A CIEGAS (20/12/2026): solo donde el analista no la escribió, rotulada aparte */}
            {!p.conclusion && parte.conclusionReconstruida && (() => {
              const c = parte.conclusionReconstruida
              const col = colorConclusion(c.valor)
              return (
                <div style={{ marginTop: 10, padding: '12px 14px', borderRadius: 12, background: 'var(--bg3)', border: `1px dashed color-mix(in oklch, ${col}, transparent 40%)` }}>
                  <div style={{ font: '700 9.5px var(--mono)', color: col, letterSpacing: '.5px', marginBottom: 4 }}>CONCLUSIÓN RECONSTRUIDA A CIEGAS</div>
                  <div style={{ font: '800 15px var(--sans)', color: 'var(--t1)', lineHeight: 1.3 }}>
                    {c.frase || textoConclusion(c.valor, parte.partido.equipoA, parte.partido.equipoB)}
                  </div>
                  {c.porque && <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', marginTop: 5, lineHeight: 1.45 }}>{c.porque}</div>}
                  <div style={{ font: '500 10.5px var(--sans)', color: 'var(--t3)', marginTop: 6, lineHeight: 1.4 }}>
                    No es del analista: el parte salió sin conclusión y se escribió después leyendo solo el parte, sin el resultado
                    {c.jugado ? ' (el partido ya se había jugado)' : ''}. Se mide aparte.
                  </div>
                </div>
              )
            })()}
          </section>

          {/* CAJA DE SENSIBILIDAD: el hueco declarado, con cuánto movería */}
          {(['a', 'b'] as const).some((l) => parte.equipos[l].sensibilidad?.length > 0) && (
            <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
              {(['a', 'b'] as const).map((lado) => (
                <section key={lado} style={{ padding: '13px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px dashed var(--line)' }}>
                  <div style={{ font: '700 10px var(--mono)', color: 'var(--t3)', letterSpacing: '.6px', marginBottom: 7 }}>
                    CAJA DE SENSIBILIDAD · {parte.equipos[lado].nombre}
                  </div>
                  {(parte.equipos[lado].sensibilidad ?? []).length === 0
                    ? <div style={{ font: '500 11.5px var(--sans)', color: 'var(--t3)' }}>sin huecos declarados</div>
                    : (parte.equipos[lado].sensibilidad ?? []).map((x, i) => (
                      <div key={i} style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--line)' }}>
                        <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t2)', flex: 1, minWidth: 0 }}>si {x.supuesto}</span>
                        <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', flex: 1, minWidth: 0 }}>→ {x.efecto}</span>
                      </div>
                    ))}
                </section>
              ))}
            </div>
          )}

          {parte.pendientes.length > 0 && (
            <section style={{ padding: '13px 16px', borderRadius: 14, background: 'var(--bg2)', border: '1px dashed var(--line)' }}>
              <div style={{ font: '700 10px var(--mono)', color: 'var(--mark)', letterSpacing: '.6px', marginBottom: 7 }}>QUÉ FALTA CERRAR</div>
              <ul style={{ margin: 0, paddingLeft: 18, font: '500 12px var(--sans)', color: 'var(--t1)' }}>
                {parte.pendientes.map((x, i) => <li key={i} style={{ marginBottom: 3 }}>{x}</li>)}
              </ul>
            </section>
          )}

          {docMatriz && <Documento d={docMatriz} />}

          {parte.fuentes.length > 0 && (
            <div style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', wordBreak: 'break-word' }}>Fuentes: {parte.fuentes.join(' · ')}</div>
          )}
        </div>
      )}

      {tab === 'tde' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <PanelTde tde={parte.tde} nombreDe={nombreDe} />
          {docTde && <Documento d={docTde} />}
        </div>
      )}

      {/* DTP de Cowork: checklist del bloque rival (clase calculada) + pizarra */}
      {tab === 'dtp' && dtpSel && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {dtpBloques.length > 1 && (
            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
              {dtpBloques.map((b) => (
                <button key={b.equipo} onClick={() => setDtpFoco(b.equipo)}
                  style={{ padding: '6px 12px', borderRadius: 8, cursor: 'pointer', border: '1px solid var(--line)',
                           background: dtpSel.equipo === b.equipo ? 'var(--bg3)' : 'transparent',
                           color: dtpSel.equipo === b.equipo ? 'var(--t1)' : 'var(--t2)', font: '600 11.5px var(--sans)' }}>
                  foco: {nombreDe(b.equipo)}
                </button>
              ))}
            </div>
          )}
          <PanelDtpCowork b={dtpSel} foco={nombreDe(dtpSel.equipo)} rival={nombreDe(dtpSel.equipo === 'a' ? 'b' : 'a')}
                          fixtureId={parte.fixtureId} isMobile={isMobile} />
          {docDtp && <Documento d={docDtp} />}
        </div>
      )}

      {/* BLOQUE G: el calendario NO viene en el parte — se calcula de nuestra
          base y se pinta con la misma pieza que el resto de la app */}
      {tab === 'calendario' && (
        <div style={{ display: 'grid', gridTemplateColumns: dosCol, gap: 14 }}>
          {([[equipoAKey, parte.partido.equipoA], [equipoBKey, parte.partido.equipoB]] as const).map(([key, nombre]) => (
            <CalendarioSad key={key} titulo={nombre} partidos={cal[key] ?? []} loading={!cal[key]} />
          ))}
        </div>
      )}

      {tab === 'timeline' && parte.timeline && (
        <>
          <div style={{ font: '500 10.5px var(--mono)', color: 'var(--t3)', marginBottom: 10 }}>
            Lo institucional lo escribió Cowork; los partidos, la jornada y el marcador los calcula el backend de nuestra base.
          </div>
          <TimelineComparativo data={parte.timeline} isMobile={isMobile} />
        </>
      )}

      {tab === 'ensayo' && conEnsayo && (
        <div>
          <PronosticoDelEnsayo parte={parte} nombreDe={nombreDe} />
          {parte.vsMercado && <MarcaMercado v={parte.vsMercado} />}
          {ensayo && <Documento d={ensayo} />}
          {previas.length > 0 && <VozEspecialista previas={previas} />}
        </div>
      )}
      {tab === 'documentos' && otrosDocs.length > 0 && (
        <div>
          {otrosDocs.map((d, i) => <Documento key={`${d.id}-${i}`} d={d} />)}
        </div>
      )}

      {/* abajo del ensayo y plegadas (pedido del usuario, 24/10/2026): la
          carga del once y el revisor con la tira de alertas ocupaban la
          pantalla del teléfono antes de llegar a lo que se lee */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 14, marginBottom: 12 }}>
        <Plegable titulo="Alertas y revisor"
          resumen={`${parte.alertas.length} ${parte.alertas.length === 1 ? 'alerta' : 'alertas'}${nEstructurales ? ` · ${nEstructurales} estructural${nEstructurales === 1 ? '' : 'es'}` : ''}`}
          alarma={nEstructurales > 0}>
          <RevisorCoherencia parte={parte} />
          {parte.alertas.length > 0 && (
            <section style={{ display: 'flex', flexDirection: 'column', gap: 7, marginBottom: 14 }}>
              {/* flexWrap + el texto con un mínimo: los códigos de Cowork son frases
                  («EL-EFE-VUELVE-A-QUEDAR-CORTO-CONTRA-EL-MOTOR») y en teléfono la
                  etiqueta en una línea le dejaba al detalle una columna de tres palabras */}
              {parte.alertas.map((a, i) => (
                <div key={i} style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-start', gap: '6px 10px', padding: '9px 13px', borderRadius: 11, background: a.tipo === 'estructural' ? 'var(--down-soft)' : 'var(--mark-soft)', border: `1px solid color-mix(in oklch,${a.tipo === 'estructural' ? 'var(--down)' : 'var(--mark)'},transparent 60%)` }}>
                  <span style={{ padding: '2px 8px', borderRadius: 6, background: 'var(--bg)', font: '700 9.5px var(--mono)', color: a.tipo === 'estructural' ? 'var(--down)' : 'var(--mark)', flexShrink: 0, maxWidth: '100%', overflowWrap: 'anywhere' }}>{a.codigo}</span>
                  <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)', flex: '1 1 220px', minWidth: 0 }}>
                    {a.equipo !== 'global' && (
                      <b style={{ color: 'var(--t2)' }}>
                        [{a.equipo === 'a' ? parte.partido.equipoA
                          : a.equipo === 'b' ? parte.partido.equipoB : 'Ambos'}]{' '}
                      </b>
                    )}
                    {a.detalle}
                  </span>
                </div>
              ))}
            </section>
          )}
        </Plegable>
        <Plegable titulo="Cargar el once" resumen={pendienteXi ? 'pendiente de once' : 'XI confirmado'} alarma={pendienteXi}>
          <CajaOnce parte={parte} matchId={matchId} onParte={onParte} />
        </Plegable>
      </div>
    </div>
  )
}


/** La ventaja del 1X2 sobre el mercado (26/10/2026): el número igual al del
 *  mercado es el mejor pronóstico, no una apuesta con valor. Calculada al leer. */
const COLOR_MERCADO: Record<VentajaMercado['estado'], [string, string]> = {
  'con valor': ['var(--up)', 'var(--up-soft)'],
  'valor en el papel': ['var(--mark)', 'var(--bg3)'],
  'sin ventaja': ['var(--t2)', 'var(--bg3)'],
  'sobre el mercado': ['var(--accent)', 'var(--accent-soft)'],
  'bajo el mercado': ['var(--mark)', 'var(--bg3)'],
}

// EN QUIÉN DESCONFIAR (10/11/2026, usuario): cada pieza con su peso —
// A (ventaja por fuerza) en negrita · C (la racha del elegido) en el parte ·
// D (el descarte, «el otro lado no gana») MUY resaltado cuando hay alerta ·
// E (la tipología no separa) para el analista, en chico
function BloqueDesconfianza({ d, nombres }: { d: DesconfianzaParte; nombres: Record<'a' | 'b', string> }) {
  const activa = d.alerta.activa
  const RES = { local: 'local', empate: 'empate', visita: 'visita' } as const
  const pc = (x: number) => `${Math.round(100 * x)} %`
  const do_ = d.dobleOportunidad
  const b = d.burbujaElegido
  const unPartido = !!b && b.signo === '+' && b.partidos === 1 && (b.riesgo === 'alto' || b.riesgo === 'muy alto')
  return (
    <div style={{ marginBottom: 11, padding: '10px 12px', borderRadius: 10, background: 'var(--bg3)', border: '1px solid var(--line)' }}>
      <div style={{ font: '700 9.5px var(--mono)', color: 'var(--t3)', letterSpacing: '.5px', textTransform: 'uppercase', marginBottom: 7 }}>
        En quién desconfiar
      </div>

      {/* D · el descarte: muy resaltado con alerta */}
      {do_ && (
        <div style={activa
          ? { padding: '10px 12px', borderRadius: 10, border: '2px solid var(--down)', background: 'var(--down-soft)', marginBottom: 9 }
          : { padding: '6px 0', marginBottom: 6 }}>
          {activa && (
            <div style={{ font: '800 10.5px var(--mono)', color: 'var(--down)', letterSpacing: '.6px', marginBottom: 3 }}>⚠ DESCONFIAR DEL ELEGIDO</div>
          )}
          <div style={{ font: activa ? '800 15px var(--sans)' : '600 12px var(--sans)', color: 'var(--t1)' }}>{do_.texto}</div>
          <div style={{ font: '500 11px var(--mono)', color: 'var(--t2)', marginTop: 3, fontVariantNumeric: 'tabular-nums' }}>
            nuestra {do_.nuestra.toFixed(0)} %{do_.casa != null ? ` · la casa ${do_.casa.toFixed(0)} %` : ''}
          </div>
          {activa && d.alerta.motivos.map((m) => (
            <div key={m.codigo} style={{ font: '600 11px var(--sans)', color: 'var(--down)', marginTop: 4 }}>
              {m.codigo === 'SOBRE-LA-CASA' ? 'Sobre la casa' : 'Burbuja de un partido'}: <span style={{ fontWeight: 500, color: 'var(--t1)' }}>{m.detalle}</span>
            </div>
          ))}
        </div>
      )}

      {/* C · la racha del elegido */}
      {b && (
        <div style={{ font: '500 11.5px var(--sans)', color: unPartido ? 'var(--down)' : 'var(--t2)', marginBottom: 5 }}>
          Racha del elegido: {b.signo ?? 'sin'} de {b.partidos ?? 0} partido{b.partidos === 1 ? '' : 's'}{b.riesgo ? `, riesgo ${b.riesgo}` : ''}
          {unPartido ? ' — un solo partido no es una burbuja' : ''}
        </div>
      )}
      <div style={{ font: '500 11px var(--sans)', color: 'var(--t3)', marginBottom: 8 }}>
        Descarte: {RES[d.descarte.resultado]} (nuestra {d.descarte.nuestra.toFixed(0)} %{d.descarte.casa != null ? `, la casa ${d.descarte.casa.toFixed(0)} %` : ''})
      </div>

      {/* A · la ventaja por fuerza: en negrita */}
      {(['a', 'b'] as const).map((l) => {
        const v = d.ventajaPorFuerza[l]
        if (!v) return null
        return (
          <div key={l} style={{ font: '700 12px var(--sans)', color: 'var(--t1)', marginBottom: 3, lineHeight: 1.4 }}>
            {nombres[l]} ({v.prob.toFixed(0)} % según la casa): si va ganando por 1 al descanso, no gana el {pc(v.noGanaCon1)}
            <span style={{ fontWeight: 500, color: 'var(--t2)' }}> · con 2+ de ventaja, el {pc(v.noGanaCon2)}</span>
          </div>
        )
      })}

      {/* E · para el analista */}
      <div style={{ font: '400 10px var(--sans)', color: 'var(--t3)', marginTop: 7, lineHeight: 1.45 }}>
        Para el analista: {d.paraElAnalista}. {d.nota}.
      </div>
    </div>
  )
}

function MarcaMercado({ v }: { v: VentajaMercado }) {
  const [color, fondo] = COLOR_MERCADO[v.estado] ?? COLOR_MERCADO['sin ventaja']
  const nombre = { local: 'Local', empate: 'Empate', visita: 'Visita' } as const
  return (
    <div style={{ marginBottom: 11, padding: '9px 12px', borderRadius: 10, background: fondo, border: `1px solid ${color}` }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
        <span style={{ font: '700 9.5px var(--mono)', color, letterSpacing: '.5px', textTransform: 'uppercase' }}>
          Contra el mercado · {v.estado}
        </span>
        <span style={{ font: '500 11.5px var(--sans)', color: 'var(--t1)' }}>{v.texto}</span>
      </div>
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: 6 }}>
        {(['local', 'empate', 'visita'] as const).map((k) => {
          const x = v.seleccion[k]
          return (
            <span key={k} style={{ font: '500 10.5px var(--mono)', color: k === v.pick ? 'var(--t1)' : 'var(--t3)', fontVariantNumeric: 'tabular-nums' }}>
              {nombre[k]} {x.nuestra.toFixed(0)}/{x.mercado.toFixed(0)} % · cuota {x.cuota.toFixed(2)}
              {x.cuotaJusta ? ` (justa ${x.cuotaJusta.toFixed(2)})` : ''} · {x.valor >= 0 ? '+' : ''}{(x.valor * 100).toFixed(1)} %
            </span>
          )
        })}
      </div>
      {v.historial && (
        <div style={{ font: '500 10.5px var(--sans)', color: 'var(--t2)', marginTop: 5 }}>
          Historial de las selecciones con valor: {v.historial.n === 0 ? 'todavía sin casos cerrados'
            : `${v.historial.ganadas}/${v.historial.n} ganadas · ${v.historial.roi !== null && v.historial.roi >= 0 ? '+' : ''}${v.historial.roi !== null ? (v.historial.roi * 100).toFixed(1) : '—'} % por unidad`}
          {v.historial.confirmado ? ' · confirmado' : ' · sin confirmar (hace falta n suficiente y el intervalo sobre cero)'}
        </div>
      )}
      <div style={{ font: '400 10px var(--sans)', color: 'var(--t3)', marginTop: 5 }}>
        nuestro / mercado sin margen · valor = nuestra × cuota media − 1. No es una recomendación de apuesta.
      </div>
    </div>
  )
}
