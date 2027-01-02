// Las fichas que disparan en un partido de demo (DEUDA 51, etapa 3): un catálogo
// chico con la MISMA forma que GET /analisis/cowork/{id}/fichas. Las reales salen
// de backend/analisis/disparo.py sobre .claude/skills/*/reglas.yaml.
import type { FichasPartidoDTO } from '../api/types'

export function fichasCoworkDemo(fixtureId: number, skill?: string, ids?: string[]): FichasPartidoDTO {
  const skills: FichasPartidoDTO['skills'] = [
    {
      skill: 'teorema-del-echado',
      principios: [{ id: 'TDE-T-echada-no-es-bloque-bajo', texto: 'Echarse es replegar las líneas sin controlarlo; un bloque bajo entrenado no es echada.' }],
      fichas: [{
        id: 'TDE-P0b-ficha-minima', titulo: 'La ficha mínima del motor se revisa antes de investigar',
        regla: 'Antes de puntuar se lee el TDE del motor y se declara como sinDato lo que falte.',
        aplica_cuando: 'Siempre que el bloque use la salida del motor.', disparo: 'dato',
        se_escribe_en: 'tde.bloques[].sinDato', verifica: 'dato', chequeo: null,
        ejemplo: 'Partido de demo.', contraejemplo: null, va_con: [], cede_ante: [],
        porQue: ['dato sin `dispara`: vale siempre (falla hacia abierto)'],
      }],
      aMedioSaber: [{
        id: 'TDE-D16-expulsion-desdoble', titulo: 'La expulsión desdobla la lectura',
        aplica_cuando: 'Hubo una roja en el último partido del equipo.',
      }],
      total: 2,
    },
    {
      skill: 'efe-clasificador',
      principios: [{ id: 'EFE-P-pre-ciego', texto: 'Todo el EFE se declara antes del pitazo y sin el resultado a la vista.' }],
      fichas: [{
        id: 'EFE-A-banco-que-dirige', titulo: 'Se puntúa sobre el banco que dirige',
        regla: 'El bloque A se puntúa sobre quien dirige el partido.',
        aplica_cuando: 'El DT cambió, fue anunciado o está suspendido en la semana del partido.', disparo: 'dato',
        se_escribe_en: 'equipos.{lado}.dt', verifica: 'recibo', chequeo: 'DT-VS-BANCO, DT-DISCREPANCIA, DT-SIN-DT',
        ejemplo: null, contraejemplo: null, va_con: [], cede_ante: [],
        porQue: ['condición cambio_dt_reciente'],
        historial: { sostuvo: 6, malAplicada: 2 },
      }],
      aMedioSaber: [],
      total: 1,
    },
  ]
  // ?ids=: las pedidas enteras, disparen o no (abre una ficha del índice)
  if (ids && ids.length) {
    const pedidas = new Set(ids)
    return {
      fixtureId, conParte: false, condiciones: {},
      skills: skills
        .map((s) => ({ ...s, principios: [], aMedioSaber: undefined,
          fichas: [...s.fichas, ...(s.aMedioSaber ?? []).map((f) => ({ ...f, regla: f.titulo }))]
            .filter((f) => pedidas.has(f.id)) }))
        .filter((s) => s.fichas.length > 0),
    }
  }
  return {
    fixtureId,
    conParte: false,
    skills: skill ? skills.filter((s) => s.skill === skill) : skills,
    condiciones: { copa_nacional: false, amistoso: false, sin_once: true, con_once: false, cambio_dt_reciente: true, con_cuota: true, dt_interino: null },
    condicionesSinDato: ['dt_interino'],
    condicionesNoImplementadas: [],
  }
}
