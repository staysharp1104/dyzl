/** 任务状态类型 */
export type TaskStatus =
  | 'pending'
  | 'collecting'
  | 'preview'
  | 'cleaning'
  | 'distilling'
  | 'completed'
  | 'failed'

/** 任务摘要 */
export interface TaskSummary {
  id: string
  account_id: string
  account_name: string | null
  status: TaskStatus
  progress_percent: number
  current_stage: string
  created_at: string
}

/** 任务详情 */
export interface TaskDetail extends TaskSummary {
  account_avatar: string | null
  account_desc: string | null
  max_videos: number
  analysis_template: string
  collected_count: number
  error_message: string | null
  completed_at: string | null
}

/** 蒸馏结果（5维度） */
export interface DistillResult {
  task_id: string
  account_name: string | null
  account_avatar: string | null
  account_desc: string | null
  profile: Record<string, unknown> | null
  content_framework: Record<string, unknown> | null
  knowledge_base: Record<string, unknown> | null
  viral_patterns: Record<string, unknown> | null
  strategy: Record<string, unknown> | null
  raw_video_count: number
}

/** 创建任务请求 */
export interface TaskCreateRequest {
  account_id: string
  max_videos?: number
  analysis_template?: string
}

/** 创建任务响应 */
export interface TaskCreateResponse {
  task_id: string
  status: string
  created_at: string
}

/** 采集预览 - 单条视频 */
export interface PreviewVideoItem {
  video_id: string
  title: string
  likes: number
  comments: number
  shares: number
  publish_time: string | null
}

/** 采集预览响应 */
export interface CollectionPreview {
  account_name: string | null
  account_avatar: string | null
  account_desc: string | null
  videos: PreviewVideoItem[]
}
