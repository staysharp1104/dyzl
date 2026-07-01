interface KnowledgePoint {
  text?: string
  video_refs?: number[]
  frequency?: number
}

interface Quote {
  text?: string
  video_refs?: number[]
}

interface KnowledgeTopic {
  name?: string
  points?: KnowledgePoint[]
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

export default function KnowledgeSection({ data, searchTerm }: Props) {
  if (!data) {
    return <p className="text-slate-400 text-sm">暂无分析结果</p>
  }

  const topics = (data.topics || []) as KnowledgeTopic[]
  const quotes = (data.quotes || []) as Quote[]

  return (
    <div className="space-y-6">
      {topics.length === 0 && quotes.length === 0 && (
        <p className="text-slate-400 text-sm">暂无知识点数据</p>
      )}

      {/* 知识点主题 */}
      {topics.map((topic, idx) => (
        <div key={idx}>
          <h3 className="font-medium text-slate-900 mb-3 text-base">
            {idx + 1}. {highlight(topic.name || '未分类', searchTerm)}
          </h3>
          <div className="space-y-2">
            {topic.points?.map((point, pidx) => (
              <div
                key={pidx}
                className="pl-4 border-l-2 border-blue-300 py-1"
              >
                <p className="text-sm text-slate-700">{highlight(point.text || '', searchTerm)}</p>
                <div className="flex gap-3 mt-1 text-xs text-slate-400">
                  {point.frequency !== undefined && <span>出现 {point.frequency} 次</span>}
                  {point.video_refs && point.video_refs.length > 0 && (
                    <span>来源视频: #{point.video_refs.map(v => v + 1).join(', #')}</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}

      {/* 金句 */}
      {quotes.length > 0 && (
        <div>
          <h3 className="font-medium text-amber-700 mb-3 text-base border-t pt-4">💡 金句汇总</h3>
          <div className="space-y-2">
            {quotes.map((q, idx) => (
              <div key={idx} className="bg-amber-50 border border-amber-200 rounded-lg p-3">
                <p className="text-sm text-amber-900 italic">"{highlight(q.text || '', searchTerm)}"</p>
                {q.video_refs && q.video_refs.length > 0 && (
                  <p className="text-xs text-amber-600 mt-1">来源视频: #{q.video_refs.map(v => v + 1).join(', #')}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
