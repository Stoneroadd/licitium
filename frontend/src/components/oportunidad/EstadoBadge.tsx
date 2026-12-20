const ESTADOS_EXITO = new Set(['PAGO'])
const ESTADOS_DESCARTE = new Set(['DESCARTADA', 'DESIERTA', 'REVOCADA', 'INADMISIBLE', 'NO_ADJUDICADA'])

const ETIQUETAS: Record<string, string> = {
  DETECTADA: 'Detectada',
  EN_EVALUACION: 'En evaluación',
  SELECCIONADA: 'Seleccionada',
  PREPARACION_DOCUMENTAL: 'Preparación documental',
  PREPARACION_TECNICA: 'Preparación técnica',
  PREPARACION_ECONOMICA: 'Preparación económica',
  REVISION_FINAL: 'Revisión final',
  PRESENTADA: 'Presentada',
  ADJUDICADA: 'Adjudicada',
  CONTRATO: 'Contrato',
  EJECUCION: 'Ejecución',
  RECEPCION_CONFORME: 'Recepción conforme',
  FACTURACION: 'Facturación',
  PAGO: 'Pago',
  DESCARTADA: 'Descartada',
  DESIERTA: 'Desierta',
  REVOCADA: 'Revocada',
  INADMISIBLE: 'Inadmisible',
  NO_ADJUDICADA: 'No adjudicada',
}

export function EstadoBadge({ estado }: { estado: string }) {
  const clase = ESTADOS_EXITO.has(estado)
    ? 'es-terminal-exito'
    : ESTADOS_DESCARTE.has(estado)
      ? 'es-terminal-descarte'
      : ''
  return <span className={`estado-badge ${clase}`}>{ETIQUETAS[estado] ?? estado}</span>
}
