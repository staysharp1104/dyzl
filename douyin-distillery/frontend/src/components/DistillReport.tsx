import { useState } from 'react'
import type { DistillResult } from '../types'
import ProfileSection from './ProfileSection'
import ContentTree from './ContentTree'
import KnowledgeSection from './KnowledgeSection'
import ViralInsight from './ViralInsight'
import StrategySection from './StrategySection'

interface Props {
  result: DistillResult
  taskId: string
}

const TABS = [
  { key: 'profile', label: '账号定位' },
  { key: 'framework', label: '内容体系' },
  { key: 'knowledge', label: '核心知识' },
  { key: 'viral', label: '爆款规律' },
  { key: 'strategy', label: '运营策略' },
]

export default function DistillReport({ result, taskId }: Props) {
  const [activeTab, setActiveTab] = useState('profile')
  const [searchTerm, setSearchTerm] = useState('')

  const accountName = result.account_name || '未知账号'

  return (
    <div className="max-w-5xl mx-auto p-6 space-y-4">
      {/* 顶部账号信息 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="flex items-center gap-4">
          {result.account_avatar ? (
            <img src={result.account_avatar} alt="" className="w-14 h-14 rounded-full object-cover" />
          ) : (
            <div className="w-14 h-14 rounded-full bg-blue-100 flex items-center justify-center text-blue-600 font-bold text-xl">
              {accountName[0]}
            </div>
          )}
          <div>
            <h1 className="text-xl font-bold text-slate-900">{accountName}</h1>
            {result.account_desc && <p className="text-sm text-slate-500 mt-1">{result.account_desc}</p>}
            <p className="text-xs text-slate-400 mt-1">采集视频：{result.raw_video_count} 条</p>
          </div>
        </div>
      </div>

      {/* 搜索 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-3">
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="搜索关键词..."
          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      {/* Tab 导航 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="flex border-b border-slate-200">
          {TABS.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
                activeTab === tab.key
                  ? 'text-blue-600 border-b-2 border-blue-600 bg-blue-50/50'
                  : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="p-6">
          {activeTab === 'profile' && <ProfileSection data={result.profile} searchTerm={searchTerm} />}
          {activeTab === 'framework' && <ContentTree data={result.content_framework} searchTerm={searchTerm} />}
          {activeTab === 'knowledge' && <KnowledgeSection data={result.knowledge_base} searchTerm={searchTerm} />}
          {activeTab === 'viral' && <ViralInsight data={result.viral_patterns} searchTerm={searchTerm} />}
          {activeTab === 'strategy' && <StrategySection data={result.strategy} searchTerm={searchTerm} />}
        </div>
      </div>

      {/* 底部操作 */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 flex gap-3 justify-center">
        <button
          onClick={() => {
            const a = document.createElement('a')
            a.href = `/api/export/${taskId}?format=md`
            a.click()
          }}
          className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded-lg transition-colors"
        >
          导出 Markdown
        </button>
        <button
          onClick={() => {
            const a = document.createElement('a')
            a.href = `/api/export/${taskId}?format=xlsx`
            a.click()
          }}
          className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white text-sm rounded-lg transition-colors"
        >
          导出 Excel
        </button>
      </div>
    </div>
  )
}
