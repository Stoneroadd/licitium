import { useNavigate } from 'react-router-dom'
import { EstadoBadge } from '../oportunidad/EstadoBadge'
import type { OportunidadResumen } from '../../lib/types'

function formatearMonto(monto: number | null, moneda: string | null) {
  if (monto === null) return '—'
  return `${monto.toLocaleString('es-CL')} ${moneda ?? ''}`.trim()
}

function formatearFecha(fecha: string | null) {
  if (!fecha) return '—'
  return new Date(fecha).toLocaleDateString('es-CL')
}

export function TablaOportunidades({ oportunidades }: { oportunidades: OportunidadResumen[] }) {
  const navigate = useNavigate()

  if (oportunidades.length === 0) {
    return <p>No hay oportunidades que calcen con los filtros actuales.</p>
  }

  return (
    <table className="tabla-oportunidades">
      <thead>
        <tr>
          <th>Código</th>
          <th>Nombre</th>
          <th>Región</th>
          <th>Monto</th>
          <th>Cierre</th>
          <th>Estado</th>
        </tr>
      </thead>
      <tbody>
        {oportunidades.map((o) => (
          <tr key={o.id} onClick={() => navigate(`/oportunidades/${o.id}`)}>
            <td>{o.codigo_externo_mp}</td>
            <td>{o.nombre}</td>
            <td>{o.region ?? '—'}</td>
            <td>{formatearMonto(o.monto_estimado, o.moneda)}</td>
            <td>{formatearFecha(o.fecha_cierre)}</td>
            <td>
              <EstadoBadge estado={o.estado} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
