import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'
import { ArrowDownRight, ArrowRight, ArrowUpRight } from 'lucide-react'
import { useAnimatedNumber } from '../../hooks/useAnimatedNumber'
import { usePrefersReducedMotion } from '../../hooks/usePrefersReducedMotion'

type Tone = 'green' | 'cyan' | 'amber' | 'red' | 'slate'
type TrendDirection = 'up' | 'down' | 'flat'

interface Props {
  title: string
  value: string
  unit?: string
  subtitle?: string
  trend?: string
  trendDirection?: TrendDirection
  tone?: Tone
  icon: LucideIcon
}

function parseNumericValue(value: string) {
  const match = value.match(/^([+-]?)(\d[\d.,]*)(.*)$/)
  if (!match) return null
  const [, sign, rawNumber, suffix] = match
  const hasComma = rawNumber.includes(',')
  const normalized = hasComma ? rawNumber.replace(/\./g, '').replace(',', '.') : rawNumber.replace(/\./g, '')
  const numeric = Number(normalized) * (sign === '-' ? -1 : 1)
  if (!Number.isFinite(numeric)) return null
  return { numeric, suffix }
}

function AnimatedKpiValue({ value }: { value: string }) {
  const reducedMotion = usePrefersReducedMotion()
  const parsed = parseNumericValue(value)
  const animated = useAnimatedNumber(parsed?.numeric ?? 0, {
    enabled: Boolean(parsed) && !reducedMotion,
    initialValue: 0,
    durationMs: 700,
  })

  if (!parsed) return <>{value}</>
  return (
    <>
      {animated.toLocaleString('es-CL', { maximumFractionDigits: 0 })}
      {parsed.suffix}
    </>
  )
}

function TrendIcon({ direction }: { direction: TrendDirection }) {
  if (direction === 'up') return <ArrowUpRight size={14} />
  if (direction === 'down') return <ArrowDownRight size={14} />
  return <ArrowRight size={14} />
}

/** Adaptado de NORTHMINE2 `ExecutiveKpiCard.tsx` (componente agnóstico de dominio). */
export function KpiCard({ title, value, unit, subtitle, trend, trendDirection = 'flat', tone = 'cyan', icon: Icon }: Props) {
  return (
    <motion.article
      className={`kpi-card tone-${tone}`}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: 'easeOut' }}
    >
      <div className="kpi-topline">
        <span className="kpi-icon">
          <Icon size={18} />
        </span>
        <span>{title}</span>
      </div>
      <div className="kpi-value-row">
        <div className="kpi-value">
          <AnimatedKpiValue value={value} />
        </div>
        {unit && <span className="kpi-unit">{unit}</span>}
      </div>
      <div className="kpi-bottomline">
        <span>{subtitle}</span>
        {trend && (
          <strong className={`kpi-trend trend-${trendDirection}`}>
            <TrendIcon direction={trendDirection} />
            {trend}
          </strong>
        )}
      </div>
    </motion.article>
  )
}
