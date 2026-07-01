import { useParams } from 'react-router-dom'
import { useTask, useResult, usePreview, useStartDistill } from '../api/tasks'
import TaskProgress from '../components/TaskProgress'
import DataPreview from '../components/DataPreview'
import DistillReport from '../components/DistillReport'
import { useEffect } from 'react'

export default function ResultPage() {
  const { taskId } = useParams<{ taskId: string }>()
  const { data: task, isLoading } = useTask(taskId)
  const resultQuery = useResult(taskId)
  const previewQuery = usePreview(taskId)
  const startDistillMutation = useStartDistill()

  // 当任务完成时自动拉取结果
  useEffect(() => {
    if (task?.status === 'completed') {
      resultQuery.refetch()
    }
  }, [task?.status])

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <p className="text-slate-500">加载中...</p>
      </div>
    )
  }

  if (!task) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <p className="text-slate-500">任务不存在</p>
      </div>
    )
  }

  // 采集预览状态 → 显示视频列表 + 确认蒸馏按钮
  if (task.status === 'preview') {
    if (previewQuery.isLoading) {
      return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center">
          <p className="text-slate-500">加载预览数据...</p>
        </div>
      )
    }
    if (!previewQuery.data) {
      return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center">
          <p className="text-slate-500">预览数据不存在</p>
        </div>
      )
    }
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
        <DataPreview
          preview={previewQuery.data}
          onConfirm={() => taskId && startDistillMutation.mutate(taskId)}
          isStarting={startDistillMutation.isPending}
        />
      </div>
    )
  }

  // 任务进行中 → 显示进度
  if (!['completed', 'failed'].includes(task.status)) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 p-6">
        <div className="max-w-lg mx-auto pt-20">
          <div className="bg-white rounded-2xl shadow-lg p-8 space-y-4">
            <h2 className="text-lg font-semibold text-center text-slate-700">分析进行中</h2>
            <TaskProgress
              status={task.status}
              progressPercent={task.progress_percent}
              currentStage={task.current_stage}
              collectedCount={task.collected_count}
              maxVideos={task.max_videos}
            />
          </div>
        </div>
      </div>
    )
  }

  // 失败状态
  if (task.status === 'failed') {
    return (
      <div className="min-h-screen bg-slate-50 p-6">
        <div className="max-w-lg mx-auto pt-20">
          <div className="bg-white rounded-2xl shadow-lg p-8 text-center space-y-3">
            <h2 className="text-lg font-semibold text-red-600">分析失败</h2>
            <p className="text-sm text-slate-600">{task.error_message || '未知错误'}</p>
          </div>
        </div>
      </div>
    )
  }

  // 完成状态 → 展示结果
  if (resultQuery.isLoading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <p className="text-slate-500">加载结果中...</p>
      </div>
    )
  }

  const result = resultQuery.data

  return (
    <div className="min-h-screen bg-slate-50">
      {result && <DistillReport result={result} taskId={task.id} />}
    </div>
  )
}
