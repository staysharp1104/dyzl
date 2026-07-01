import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/** 状态码 → 中文 */
export const STATUS_LABELS: Record<string, string> = {
  pending: '待处理',
  collecting: '采集中',
  preview: '待确认',
  cleaning: '清洗中',
  distilling: '分析中',
  completed: '已完成',
  failed: '失败',
}

/** 状态 → badge 颜色 */
export const STATUS_COLORS: Record<string, string> = {
  pending: 'bg-gray-100 text-gray-700',
  collecting: 'bg-blue-100 text-blue-700',
  preview: 'bg-amber-100 text-amber-700',
  cleaning: 'bg-blue-100 text-blue-700',
  distilling: 'bg-purple-100 text-purple-700',
  completed: 'bg-green-100 text-green-700',
  failed: 'bg-red-100 text-red-700',
}
