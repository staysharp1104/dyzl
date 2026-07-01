interface SeriesPlan {
  name?: string
  videos?: number[]
}

interface Props {
  data: Record<string, unknown> | null
  searchTerm: string
}

function highlight(text: string, term: string) {
  if (!term) return text
  const parts = text.split(new RegExp(`(${term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi'))
  return parts.map((part, i) =>
    part.toLowerCase() === term.toLowerCase()
      ? <mark key={i} className="bg-yellow-200 rounded px-0.5">{part}</mark>
      : part
  )
}

export default function StrategySection({ data, searchTerm }: Props) {
  if (!data) {
    return <p className="text-slate-400 text-sm">暂无分析结果</p>
  }

  const series = (data.series_planning || []) as SeriesPlan[]

  const items: [string, string][] = [
    ['更新频率', (data.frequency as string) || ''],
    ['发布时间', (data.posting_time as string) || ''],
    ['互动策略', (data.interaction_strategy as string) || ''],
    ['变现路径', (data.monetization as string) || ''],
  ]

  return (
    <div className="space-y-6">
      {items.map(([label, value]) =>
        value ? (
          <div key={label}>
            <h3 className="text-sm font-medium text-slate-500 mb-1">{label}</h3>
            <p className="text-slate-900">{highlight(value, searchTerm)}</p>
          </div>
        ) : null
      )}

      {series.length > 0 && (
        <div>
          <h3 className="text-sm font-medium text-slate-500 mb-2">系列内容规划</h3>
          <div className="space-y-2">
            {series.map((s, idx) => (
              <div key={idx} className="border border-slate-200 rounded-lg p-3">
                <p className="text-sm font-medium text-slate-800">{highlight(s.name || '', searchTerm)}</p>
                {s.videos && s.videos.length > 0 && (
                  <p className="text-xs text-slate-400 mt-1">包含视频: #{s.videos.map(v => v + 1).join(', #')}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
