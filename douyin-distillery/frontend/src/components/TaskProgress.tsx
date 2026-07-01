/** 任务进度组件 */
interface TaskProgressProps {
  status: string
  progressPercent: number
  currentStage: string
  collectedCount?: number
  maxVideos?: number
}

const STAGE_LABELS: Record<string, string> = {
  pending: '等待处理',
  collecting: '正在采集视频数据...',
  preview: '等待确认',
  cleaning: '正在清洗文本内容...',
  distilling: 'AI 正在分析内容...',
  completed: '分析完成',
  failed: '分析失败',
}

export default function TaskProgress({ status, progressPercent, currentStage, collectedCount, maxVideos }: TaskProgressProps) {
  const color = status === 'failed' ? 'bg-red-500' : status === 'completed' ? 'bg-green-500' : 'bg-blue-500'

  return (
    <div className="space-y-2">
      <div className="flex justify-between text-sm">
        <span className="text-slate-600">{currentStage || STAGE_LABELS[status] || status}</span>
        <span className="font-medium text-slate-700">{Math.round(progressPercent)}%</span>
      </div>
      <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ease-out ${color}`}
          style={{ width: `${Math.max(progressPercent, 5)}%` }}
        />
      </div>
      {collectedCount !== undefined && maxVideos && status === 'collecting' && (
        <p className="text-xs text-slate-400">已采集 {collectedCount}/{maxVideos} 条</p>
      )}
      {status === 'failed' && (
        <p className="text-xs text-red-500">{currentStage}</p>
      )}
    </div>
  )
}
