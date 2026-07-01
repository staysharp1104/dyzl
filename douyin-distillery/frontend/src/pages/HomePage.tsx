import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useCreateTask } from '../api/tasks'
import TaskProgress from '../components/TaskProgress'

export default function HomePage() {
  const navigate = useNavigate()
  const [accountId, setAccountId] = useState('')
  const [maxVideos, setMaxVideos] = useState(30)
  const [analysisTemplate, setAnalysisTemplate] = useState('general')

  const createMutation = useCreateTask()

  const handleSubmit = async () => {
    if (!accountId.trim()) return
    try {
      const result = await createMutation.mutateAsync({
        account_id: accountId.trim(),
        max_videos: maxVideos,
        analysis_template: analysisTemplate,
      })
      navigate(`/tasks/${result.task_id}`)
    } catch {
      // error handled by react-query
    }
  }

  if (createMutation.isPending) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-100 p-4">
        <div className="w-full max-w-md bg-white rounded-2xl shadow-lg p-8 space-y-4">
          <h2 className="text-lg font-semibold text-center text-slate-700">任务创建中...</h2>
          <TaskProgress status="pending" progressPercent={0} currentStage="" />
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-100 p-4">
      <div className="w-full max-w-lg bg-white rounded-2xl shadow-lg p-8 space-y-6">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-slate-900">抖音账号内容蒸馏工具</h1>
          <p className="mt-2 text-sm text-slate-500">输入抖音账号，AI 自动萃取知识体系与运营方法论</p>
        </div>

        <div className="space-y-4">
          <input
            type="text"
            value={accountId}
            onChange={(e) => setAccountId(e.target.value)}
            placeholder="粘贴抖音账号链接或输入抖音号"
            className="w-full px-4 py-3 border border-slate-300 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />

          <div className="flex gap-3">
            <select
              value={maxVideos}
              onChange={(e) => setMaxVideos(Number(e.target.value))}
              className="flex-1 px-3 py-2.5 border border-slate-300 rounded-xl text-sm bg-white"
            >
              <option value={30}>最近 30 条</option>
              <option value={50}>最近 50 条</option>
            </select>
            <select
              value={analysisTemplate}
              onChange={(e) => setAnalysisTemplate(e.target.value)}
              className="flex-1 px-3 py-2.5 border border-slate-300 rounded-xl text-sm bg-white"
            >
              <option value="general">通用内容分析</option>
              <option value="knowledge">干货知识萃取</option>
              <option value="viral">爆款规律拆解</option>
            </select>
          </div>

          {createMutation.isError && (
            <p className="text-sm text-red-500">创建失败：{(createMutation.error as Error).message}</p>
          )}

          <button
            onClick={handleSubmit}
            disabled={!accountId.trim() || createMutation.isPending}
            className="w-full py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white font-medium rounded-xl transition-colors"
          >
            {createMutation.isPending ? '创建中...' : '开始蒸馏分析'}
          </button>
        </div>

        <div className="text-center">
          <a href="/tasks" className="text-sm text-blue-600 hover:text-blue-700 underline underline-offset-2">
            查看历史分析结果
          </a>
        </div>
      </div>
    </div>
  )
}
