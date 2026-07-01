import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import client from './client'
import type { TaskCreateRequest, TaskCreateResponse, TaskDetail, TaskSummary, DistillResult, CollectionPreview } from '../types'

/** 获取任务列表 */
export function useTasks() {
  return useQuery({
    queryKey: ['tasks'],
    queryFn: async () => {
      const { data } = await client.get<{ tasks: TaskSummary[] }>('/tasks')
      return data.tasks
    },
    refetchInterval: 5000,
  })
}

/** 获取单个任务详情 (轮询) */
export function useTask(taskId: string | undefined) {
  return useQuery({
    queryKey: ['task', taskId],
    queryFn: async () => {
      const { data } = await client.get<TaskDetail>(`/tasks/${taskId}`)
      return data
    },
    enabled: !!taskId,
    refetchInterval: (query) => {
      const status = query.state.data?.status
      return status && !['completed', 'failed', 'preview'].includes(status) ? 3000 : false
    },
  })
}

/** 获取蒸馏结果 */
export function useResult(taskId: string | undefined) {
  return useQuery({
    queryKey: ['result', taskId],
    queryFn: async () => {
      const { data } = await client.get<DistillResult>(`/results/${taskId}`)
      return data
    },
    enabled: !!taskId,
  })
}

/** 创建任务 */
export function useCreateTask() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: TaskCreateRequest) => {
      const { data } = await client.post<TaskCreateResponse>('/tasks', body)
      return data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['tasks'] }),
  })
}

/** 删除任务 */
export function useDeleteTask() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (taskId: string) => {
      await client.delete(`/tasks/${taskId}`)
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['tasks'] }),
  })
}

/** 重试任务 */
export function useRetryTask() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (taskId: string) => {
      const { data } = await client.post<TaskCreateResponse>(`/tasks/${taskId}/retry`)
      return data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['tasks'] }),
  })
}

/** 获取采集预览 */
export function usePreview(taskId: string | undefined) {
  return useQuery({
    queryKey: ['preview', taskId],
    queryFn: async () => {
      const { data } = await client.get<CollectionPreview>(`/tasks/${taskId}/preview`)
      return data
    },
    enabled: !!taskId,
  })
}

/** 启动蒸馏 */
export function useStartDistill() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (taskId: string) => {
      const { data } = await client.post<TaskCreateResponse>(`/tasks/${taskId}/distill`)
      return data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['task'] }),
  })
}
