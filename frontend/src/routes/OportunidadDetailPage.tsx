import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { EstadoBadge } from '../components/oportunidad/EstadoBadge'
import { api } from '../lib/apiClient'
import { TRANSICIONES } from '../lib/maquinaEstados'
import type { OportunidadDetalle } from '../lib/types'

async function obtenerDetalle(id: string): Promise<OportunidadDetalle> {
  const { data } = await api.get<OportunidadDetalle>(`/api/oportunidades/${id}`)
  return data
}

export function OportunidadDetailPage() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [mensajeError, setMensajeError] = useState<string | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['oportunidad', id],
    queryFn: () => obtenerDetalle(id!),
    enabled: Boolean(id),
  })

  const transicion = useMutation({
    mutationFn: (estadoNuevo: string) =>
      api.patch(`/api/oportunidades/${id}/estado`, { estado_nuevo: estadoNuevo }),
    onSuccess: () => {
      setMensajeError(null)
      queryClient.invalidateQueries({ queryKey: ['oportunidad', id] })
      queryClient.invalidateQueries({ queryKey: ['dashboard-resumen'] })
    },
    onError: (err) => {
      if (axios.isAxiosError(err)) {
        setMensajeError(err.response?.data?.detail ?? 'No se pudo cambiar el estado')
      }
    },
  })

  if (isLoading || !data) return <p>Cargando...</p>

  const siguientesEstados = TRANSICIONES[data.estado] ?? []

  return (
    <div>
      <h1 className="page-title">{data.nombre}</h1>
      <div className="panel" style={{ marginBottom: 16 }}>
        <p>
          <strong>Código:</strong> {data.codigo_externo_mp}
        </p>
        <p>
          <strong>Estado actual:</strong> <EstadoBadge estado={data.estado} />
        </p>
        <p>
          <strong>Monto estimado:</strong> {data.monto_estimado?.toLocaleString('es-CL') ?? '—'} {data.moneda}
        </p>
        <p>
          <strong>Región:</strong> {data.region ?? '—'}
        </p>
        <p>
          <strong>Fuente:</strong> {data.fuente}
        </p>
      </div>

      {siguientesEstados.length > 0 && (
        <div className="panel">
          <h2 style={{ marginTop: 0, fontSize: 15 }}>Cambiar estado</h2>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {siguientesEstados.map((estado) => (
              <button
                key={estado}
                className="btn-primary"
                style={{ width: 'auto' }}
                disabled={transicion.isPending}
                onClick={() => transicion.mutate(estado)}
              >
                → {estado}
              </button>
            ))}
          </div>
          {mensajeError && <p className="error-text">{mensajeError}</p>}
        </div>
      )}
    </div>
  )
}
