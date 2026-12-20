export interface OportunidadResumen {
  id: number
  codigo_externo_mp: string
  nombre: string
  tipo: string
  region: number | null
  monto_estimado: number | null
  moneda: string | null
  fecha_cierre: string | null
  estado: string
}

export interface OportunidadDetalle extends OportunidadResumen {
  fuente: string
  fecha_publicacion: string | null
  organismo_id: number | null
  unspsc_codigos: string[] | null
}

export interface ResumenDashboard {
  oportunidades_detectadas_30d: number
  desglose_por_estado: Record<string, number>
  cierres_proximos_7d: number
  monto_en_evaluacion_preparacion: number
  postulaciones_pendientes_autorizacion: number
  ultima_sincronizacion: string | null
  ultima_sincronizacion_estado: string | null
  cobertura_regional: number
  total_regiones: number
}
