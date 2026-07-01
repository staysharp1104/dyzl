interface Category {
  name?: string
  percentage?: number
  sub_topics?: string[]
  template?: string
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

export default function ContentTree({ data, searchTerm }: Props) {
  if (!data) {
    return <p className="text-slate-400 text-sm">暂无分析结果</p>
  }

  const categories = (data.categories || []) as Category[]

  if (categories.length === 0) {
    return <p className="text-slate-400 text-sm">暂无分类数据</p>
  }

  return (
    <div className="space-y-4">
      {categories.map((cat, idx) => (
        <div key={idx} className="border border-slate-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="font-medium text-slate-900">{highlight(cat.name || `分类${idx + 1}`, searchTerm)}</h3>
            {cat.percentage !== undefined && (
              <span className="text-sm font-medium text-blue-600">{cat.percentage}%</span>
            )}
          </div>

          {/* 进度条 */}
          {cat.percentage !== undefined && (
            <div className="w-full bg-slate-100 rounded-full h-2 mb-3">
              <div
                className="bg-blue-500 h-full rounded-full"
                style={{ width: `${cat.percentage}%` }}
              />
            </div>
          )}

          {/* 二级选题 */}
          {cat.sub_topics && cat.sub_topics.length > 0 && (
            <div className="mb-2">
              <span className="text-xs text-slate-500">选题方向：</span>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {cat.sub_topics.map((topic: string) => (
                  <span key={topic} className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded">
                    {highlight(topic, searchTerm)}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* 结构模板 */}
          {cat.template && (
            <div>
              <span className="text-xs text-slate-500">内容结构模板：</span>
              <p className="text-sm text-slate-700 mt-0.5">{highlight(cat.template, searchTerm)}</p>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
