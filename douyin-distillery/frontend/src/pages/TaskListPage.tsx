import { useNavigate } from 'react-router-dom'
import { useTasks, useDeleteTask, useRetryTask } from '../api/tasks'
import { STATUS_LABELS, STATUS_COLORS } from '../lib/utils'
import TaskProgress from '../components/TaskProgress'

export default function TaskListPage() {
  const navigate = useNavigate()
  const { data: tasks, isLoading } = useTasks()
  const deleteMutation = useDeleteTask()
  const retryMutation = useRetryTask()

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-50 p-6">
        <div className="max-w-4xl mx-auto">
          <p className="text-slate-500">加载中...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold text-slate-900">分析任务</h1>
          <button
            onClick={() => navigate('/')}
            className="px-4 py-2 text-sm bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            新建任务
          </button>
        </div>

        {(!tasks || tasks.length === 0) ? (
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-12 text-center">
            <p className="text-slate-400">暂无任务</p>
            <button
              onClick={() => navigate('/')}
              className="mt-4 text-blue-600 hover:text-blue-700 underline text-sm"
            >
              创建第一个分析任务
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            {tasks.map((task) => (
              <div
                key={task.id}
                className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 hover:shadow-md transition-shadow"
              >
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <span className="font-medium text-slate-800">{task.account_name || task.account_id}</span>
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_COLORS[task.status] || ''}`}>
                      {STATUS_LABELS[task.status] || task.status}
                    </span>
                  </div>
                  <span className="text-xs text-slate-400">
                    {new Date(task.created_at).toLocaleString('zh-CN')}
                  </span>
                </div>

                <TaskProgress
                  status={task.status}
                  progressPercent={task.progress_percent}
                  currentStage={task.current_stage}
                />

                <div className="flex gap-2 mt-3">
                  {task.status === 'completed' && (
                    <button
                      onClick={() => navigate(`/tasks/${task.id}`)}
                      className="px-3 py-1.5 text-xs bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
                    >
                      查看结果
                    </button>
                  )}
                  {['completed', 'failed'].includes(task.status) && (
                    <button
                      onClick={() => retryMutation.mutate(task.id)}
                      className="px-3 py-1.5 text-xs border border-slate-300 rounded-lg hover:bg-slate-50"
                    >
                      重新分析
                    </button>
                  )}
                  <button
                    onClick={() => deleteMutation.mutate(task.id)}
                    className="px-3 py-1.5 text-xs border border-red-200 text-red-600 rounded-lg hover:bg-red-50"
                  >
                    删除
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
