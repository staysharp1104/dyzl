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

export default function ProfileSection({ data, searchTerm }: Props) {
  if (!data) {
    return <p className="text-slate-400 text-sm">暂无分析结果</p>
  }

  const items: [string, string][] = [
    ['人设标签', Array.isArray(data.persona_tags) ? (data.persona_tags as string[]).join('、') : ''],
    ['目标受众', (data.target_audience as string) || ''],
    ['核心价值主张', (data.value_proposition as string) || ''],
    ['垂直赛道', (data.niche as string) || ''],
    ['变现路径', (data.monetization_path as string) || ''],
  ]

  return (
    <div className="space-y-4">
      {items.map(([label, value]) =>
        value ? (
          <div key={label}>
            <h3 className="text-sm font-medium text-slate-500 mb-1">{label}</h3>
            <p className="text-slate-900">{highlight(value, searchTerm)}</p>
          </div>
        ) : null
      )}

      {(data.persona_tags as string[] | undefined) && (
        <div>
          <h3 className="text-sm font-medium text-slate-500 mb-2">人设标签</h3>
          <div className="flex flex-wrap gap-2">
            {(data.persona_tags as string[]).map((tag: string) => (
              <span
                key={tag}
                className="px-3 py-1 bg-blue-50 text-blue-700 text-sm rounded-full border border-blue-200"
              >
                {highlight(tag, searchTerm)}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
