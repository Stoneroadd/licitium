import { REGIONES } from '../../lib/regiones'

export interface FiltrosRadarValue {
  region?: number
  texto?: string
  montoMin?: number
  montoMax?: number
}

interface Props {
  value: FiltrosRadarValue
  onChange: (value: FiltrosRadarValue) => void
}

export function FiltrosRadar({ value, onChange }: Props) {
  return (
    <div className="filtros-radar">
      <input
        type="text"
        placeholder="Buscar por nombre..."
        value={value.texto ?? ''}
        onChange={(e) => onChange({ ...value, texto: e.target.value || undefined })}
      />
      <select
        value={value.region ?? ''}
        onChange={(e) => onChange({ ...value, region: e.target.value ? Number(e.target.value) : undefined })}
      >
        <option value="">Todas las regiones</option>
        {REGIONES.map((r) => (
          <option key={r.codigo} value={r.codigo}>
            {r.nombre}
          </option>
        ))}
      </select>
      <input
        type="number"
        placeholder="Monto mínimo"
        value={value.montoMin ?? ''}
        onChange={(e) => onChange({ ...value, montoMin: e.target.value ? Number(e.target.value) : undefined })}
      />
      <input
        type="number"
        placeholder="Monto máximo"
        value={value.montoMax ?? ''}
        onChange={(e) => onChange({ ...value, montoMax: e.target.value ? Number(e.target.value) : undefined })}
      />
    </div>
  )
}
