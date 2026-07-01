import type { CollectionPreview } from '../types'

interface Props {
  preview: CollectionPreview
  onConfirm: () => void
  isStarting: boolean
}

function formatTime(iso: string | null): string {
  if (!iso) return '未知'
  const d = new Date(iso)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

export default function DataPreview({ preview, onConfirm, isStarting }: Props) {
  const total = preview.videos.length
  const totalLikes = preview.videos.reduce((s, v) => s + v.likes, 0)
  const totalComments = preview.videos.reduce((s, v) => s + v.comments, 0)
  const avgLikes = total > 0 ? Math.round(totalLikes / total) : 0

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-4">
      {/* 账号信息 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="flex items-center gap-4">
          {preview.account_avatar ? (
            <img src={preview.account_avatar} alt="" className="w-14 h-14 rounded-full object-cover" />
          ) : (
            <div className="w-14 h-14 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-bold text-xl">
              {(preview.account_name || '?')[0]}
            </div>
          )}
          <div>
            <h1 className="text-xl font-bold text-slate-900">{preview.account_name || '未知账号'}</h1>
            {preview.account_desc && <p className="text-sm text-slate-500 mt-1 line-clamp-2">{preview.account_desc}</p>}
          </div>
        </div>
      </div>

      {/* 统计卡片 */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 text-center">
          <p className="text-2xl font-bold text-blue-600">{total}</p>
          <p className="text-xs text-slate-500 mt-1">采集视频</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 text-center">
          <p className="text-2xl font-bold text-orange-600">{avgLikes.toLocaleString()}</p>
          <p className="text-xs text-slate-500 mt-1">平均点赞</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 text-center">
          <p className="text-2xl font-bold text-green-600">{totalComments.toLocaleString()}</p>
          <p className="text-xs text-slate-500 mt-1">总评论</p>
        </div>
      </div>

      {/* 视频列表 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 flex justify-between items-center">
          <h2 className="text-sm font-semibold text-slate-700">视频列表</h2>
          <span className="text-xs text-slate-400">{total} 条</span>
        </div>
        <div className="divide-y divide-slate-100 max-h-96 overflow-y-auto">
          {preview.videos.map((v, i) => (
            <div key={v.video_id} className="px-4 py-3 flex items-center gap-3 hover:bg-slate-50">
              <span className="text-xs text-slate-400 w-6 shrink-0">{i + 1}</span>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-slate-800 truncate">{v.title || '(无标题)'}</p>
                <p className="text-xs text-slate-400 mt-0.5">
                  {formatTime(v.publish_time)} · 👍 {v.likes} · 💬 {v.comments} · 🔄 {v.shares}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 确认按钮 */}
      <div className="flex justify-center">
        <button
          onClick={onConfirm}
          disabled={isStarting}
          className="px-10 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white font-medium rounded-xl transition-colors"
        >
          {isStarting ? '正在启动分析...' : '确认数据无误，开始蒸馏分析'}
        </button>
      </div>
    </div>
  )
}
