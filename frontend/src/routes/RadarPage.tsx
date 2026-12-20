import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { FiltrosRadar, type FiltrosRadarValue } from '../components/radar/FiltrosRadar'
import { TablaOportunidades } from '../components/radar/TablaOportunidades'
import { api } from '../lib/apiClient'
import type { OportunidadResumen } from '../lib/types'

async function buscarOportunidades(filtros: FiltrosRadarValue): Promise<OportunidadResumen[]> {
  const params: Record<string, string | number> = {}
  if (filtros.region) params.region = filtros.region
  if (filtros.texto) params.texto = filtros.texto
  if (filtros.montoMin) params.monto_min = filtros.montoMin
  if (filtros.montoMax) params.monto_max = filtros.montoMax
  const { data } = await api.get<OportunidadResumen[]>('/api/radar', { params })
  return data
}

export function RadarPage() {
  const [filtros, setFiltros] = useState<FiltrosRadarValue>({})
  const { data, isLoading, error } = useQuery({
    queryKey: ['radar', filtros],
    queryFn: () => buscarOportunidades(filtros),
  })

  return (
    <div>
      <h1 className="page-title">Radar nacional de oportunidades</h1>
      <FiltrosRadar value={filtros} onChange={setFiltros} />
      <div className="panel">
        {isLoading && <p>Buscando...</p>}
        {error && <p className="error-text">No se pudo cargar el radar.</p>}
        {data && <TablaOportunidades oportunidades={data} />}
      </div>
    </div>
  )
}
