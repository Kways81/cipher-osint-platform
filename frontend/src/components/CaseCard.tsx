import type { CaseOut } from '../types'
import RiskBadge from './RiskBadge'

interface Props {
  caseItem: CaseOut
}

export default function CaseCard({ caseItem }: Props) {
  const date = new Date(caseItem.created_at).toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })

  return (
    <div className="flex items-start gap-4 p-4 bg-cipher-surface border border-cipher-border rounded-lg hover:border-cipher-muted transition-colors">
      <div className="flex-1 min-w-0">
        <p className="text-cipher-primary font-medium truncate">{caseItem.title}</p>
        {caseItem.description && (
          <p className="text-cipher-secondary text-sm line-clamp-2 mt-0.5">
            {caseItem.description}
          </p>
        )}
      </div>
      <div className="flex items-center gap-2 shrink-0">
        <RiskBadge type="priority" value={caseItem.priority} />
        <RiskBadge type="status" value={caseItem.status} />
        <span className="text-cipher-muted text-xs font-mono">{date}</span>
      </div>
    </div>
  )
}
