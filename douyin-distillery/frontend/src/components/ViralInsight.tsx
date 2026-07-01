interface TitleFormula {
  pattern?: string
  example?: string
}

interface HookType {
  type?: string
  ratio?: number
  example?: string
}

interface ViralPattern {
  name?: string
  description?: string
  case_videos?: number[]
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

export default function ViralInsight({ data, searchTerm }: Props) {
  if (!data) {
    return <p className="text-slate-400 text-sm">暂无分析结果</p>
  }

  const topicPreferences = (data.topic_preferences || []) as string[]
  const titleFormulas = (data.title_formulas || []) as TitleFormula[]
  const hookTypes = (data.hook_types || []) as HookType[]
  const patterns = (data.patterns || []) as ViralPattern[]

  return (
    <div className="space-y-6">
      {/* 选题偏好 */}
      {topicPreferences.length > 0 && (
        <div>
          <h3 className="font-medium text-slate-900 mb-2">选题偏好</h3>
          <div className="flex flex-wrap gap-2">
            {topicPreferences.map((t) => (
              <span key={t} className="px-3 py-1.5 bg-purple-50 text-purple-700 text-sm rounded-full border border-purple-200">
                {highlight(t, searchTerm)}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* 标题公式 */}
      {titleFormulas.length > 0 && (
        <div>
          <h3 className="font-medium text-slate-900 mb-2">标题公式</h3>
          <div className="space-y-2">
            {titleFormulas.map((f, idx) => (
              <div key={idx} className="bg-slate-50 rounded-lg p-3 border border-slate-200">
                <p className="text-sm font-medium text-slate-700">{highlight(f.pattern || '', searchTerm)}</p>
                {f.example && <p className="text-xs text-slate-500 mt-0.5">示例：{f.example}</p>}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 开头钩子 */}
      {hookTypes.length > 0 && (
        <div>
          <h3 className="font-medium text-slate-900 mb-2">开头钩子类型</h3>
          <div className="space-y-2">
            {hookTypes.map((h, idx) => (
              <div key={idx} className="flex items-center gap-3">
                <span className="text-sm text-slate-700 min-w-[80px]">{highlight(h.type || '', searchTerm)}</span>
                {h.ratio !== undefined && (
                  <div className="flex-1 bg-slate-100 rounded-full h-2">
                    <div className="bg-purple-500 h-full rounded-full" style={{ width: `${h.ratio}%` }} />
                  </div>
                )}
                {h.ratio !== undefined && <span className="text-xs text-slate-500 w-8">{h.ratio}%</span>}
                {h.example && <span className="text-xs text-slate-400 flex-1">{h.example}</span>}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 内容规律 */}
      {patterns.length > 0 && (
        <div>
          <h3 className="font-medium text-slate-900 mb-2">内容规律</h3>
          <div className="grid gap-3">
            {patterns.map((p, idx) => (
              <div key={idx} className="border border-slate-200 rounded-lg p-3">
                <h4 className="font-medium text-sm text-slate-800">{highlight(p.name || '', searchTerm)}</h4>
                <p className="text-sm text-slate-600 mt-1">{p.description}</p>
                {p.case_videos && p.case_videos.length > 0 && (
                  <p className="text-xs text-slate-400 mt-1">案例视频: #{p.case_videos.map(v => v + 1).join(', #')}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
