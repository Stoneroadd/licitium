import { useQuery } from '@tanstack/react-query'
import { AlertTriangle, Calendar, MapPin, RefreshCw, ShieldCheck, Wallet } from 'lucide-react'
import { KpiCard } from '../components/kpi/KpiCard'
import { api } from '../lib/apiClient'
import type { ResumenDashboard } from '../lib/types'

async function obtenerResumen(): Promise<ResumenDashboard> {
  const { data } = await api.get<ResumenDashboard>('/api/dashboard/resumen')
  return data
}

export function MissionControlPage() {
  const { data, isLoading, error } = useQuery({ queryKey: ['dashboard-resumen'], queryFn: obtenerResumen })

  if (isLoading) return <p>Cargando...</p>
  if (error || !data) return <p className="error-text">No se pudo cargar el panel.</p>

  const sincronizacionLabel = data.ultima_sincronizacion
    ? new Date(data.ultima_sincronizacion).toLocaleString('es-CL')
    : 'nunca'

  return (
    <div>
      <h1 className="page-title">Mission Control</h1>
      <div className="kpi-grid">
        <KpiCard
          title="Oportunidades detectadas (30 días)"
          value={String(data.oportunidades_detectadas_30d)}
          tone="cyan"
          icon={RefreshCw}
        />
        <KpiCard
          title="Cierres próximos 7 días"
          value={String(data.cierres_proximos_7d)}
          tone="amber"
          icon={Calendar}
        />
        <KpiCard
          title="Monto en evaluación/preparación"
          value={data.monto_en_evaluacion_preparacion.toLocaleString('es-CL')}
          unit="CLP"
          tone="green"
          icon={Wallet}
        />
        <KpiCard
          title="Postulaciones pendientes de autorización"
          value={String(data.postulaciones_pendientes_autorizacion)}
          tone={data.postulaciones_pendientes_autorizacion > 0 ? 'red' : 'slate'}
          icon={AlertTriangle}
        />
        <KpiCard
          title="Cobertura regional"
          value={`${data.cobertura_regional}/${data.total_regiones}`}
          tone="cyan"
          icon={MapPin}
        />
        <KpiCard
          title="Última sincronización"
          value={data.ultima_sincronizacion_estado ?? 'sin datos'}
          subtitle={sincronizacionLabel}
          tone="slate"
          icon={ShieldCheck}
        />
      </div>

      <div className="panel">
        <h2 style={{ marginTop: 0, fontSize: 15 }}>Oportunidades por estado</h2>
        <table className="tabla-oportunidades">
          <tbody>
            {Object.entries(data.desglose_por_estado).map(([estado, cantidad]) => (
              <tr key={estado}>
                <td>{estado}</td>
                <td>{cantidad}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
