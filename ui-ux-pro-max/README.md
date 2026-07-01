# UI/UX Pro Max

UI/UX 设计智能工具集 — 为 AI 编码代理提供专业的 UI/UX 设计能力。

## Source

- **Repository**: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- **License**: MIT

## Included Skills

| Skill | Description |
|-------|-------------|
| **ui-ux-pro-max** | 核心技能 — 50+ 样式、161 色调板、57 种字体配对、161 产品类型、99 UX 指南、25 图表类型，覆盖 10 种技术栈 |
| **design** | 综合设计：品牌标识、设计 Token、UI 样式、Logo 生成、CIP 交付物、HTML 演示、横幅、图标、社交媒体图片 |
| **design-system** | Token 架构、组件规范、幻灯片生成。三层 Token（原始→语义→组件）、CSS 变量、间距/字体规范 |
| **brand** | 品牌语调、视觉标识、消息框架、资产管理、品牌一致性检查 |
| **banner-design** | 为社交媒体、广告、网站 Hero、创意素材和印刷品设计横幅，支持多种艺术方向和 AI 生成视觉 |
| **slides** | 创建战略性的 HTML 演示文稿，集成 Chart.js、设计 Token、响应式布局 |
| **ui-styling** | 使用 shadcn/ui + Tailwind CSS 创建美观、可访问的用户界面 |

## Copied Support Files

- **ui-ux-pro-max**: `data/` (31 CSV 数据文件), `scripts/` (core.py, design_system.py, search.py)
- **design**: `data/` (CIP/icon/logo 数据集), `references/` (17 篇参考文档), `scripts/` (CIP/icon/logo 生成脚本)
- **design-system**: `data/` (幻灯片数据), `references/` (7 篇参考文档), `scripts/` (7 个脚本), `templates/`
- **brand**: `references/` (10 篇参考文档), `scripts/` (4 个脚本), `templates/`
- **banner-design**: `references/` (banner-sizes-and-styles.md)
- **slides**: `references/` (5 篇参考文档)
- **ui-styling**: `canvas-fonts/` (28 个字体许可证文件), `LICENSE.txt`

## Omitted Files

- `screenshots/` — 项目截图
- `cli/` — CLI 工具源代码
- `README.zh.md`, `README.zh-CN.md` — 多语言 README
- `.gitignore`

## Installation

### Local Install

```bash
qodercli plugin install --scope local /path/to/ui-ux-pro-max
```

### Uninstall

```bash
qodercli plugin uninstall --scope local ui-ux-pro-max
```
