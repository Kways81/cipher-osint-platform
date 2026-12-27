import { colors } from '../theme/colors'
import type { CaseOut } from '../types'

type BadgeProps =
  | { type: 'priority'; value: CaseOut['priority'] }
  | { type: 'status'; value: CaseOut['status'] }

export default function RiskBadge({ type, value }: BadgeProps) {
  const color =
    type === 'priority'
      ? colors.priority[value as CaseOut['priority']]
      : colors.status[value as CaseOut['status']]

  return (
    <span
      className="inline-block px-2 py-0.5 rounded text-xs font-mono font-medium uppercase tracking-wide"
      style={{ backgroundColor: `${color}22`, color }}
    >
      {value}
    </span>
  )
}
