# BB Browser

你的浏览器就是 API。AI 代理通过 Chrome 控制浏览器（使用你的登录态），获取公域和私域信息。

## Source

- **Repository**: https://github.com/epiral/bb-browser
- **Version**: 0.14.2
- **License**: MIT

## Included Skills

| Skill | Description |
|-------|-------------|
| **bb-browser** | 强大的信息获取与浏览器自动化工具。可访问任意网页、内部系统、登录后页面，执行表单填写、信息提取、页面操作。支持 site 系统（36 平台 103 命令一键调用）、带登录态的 fetch、网络请求拦截与 mock、操作录制等高级功能。 |
| **bb-browser-openclaw** | Turn any website into a CLI command. 36 platforms, 103 commands — Twitter, Reddit, GitHub, YouTube, Zhihu, Bilibili, Weibo, and more. |

## Copied Support Files

- **bb-browser**: `references/` (adapter-development.md, fetch-and-network.md, site-system.md, snapshot-refs.md)

## Omitted Files

- `.github/` — CI and issue templates
- `.husky/` — git hooks
- `packages/`, `web/` — source code and daemon implementation
- `Dockerfile` — container build
- `pnpm-lock.yaml`, `turbo.json`, `tsconfig.*.json`, `tsup.config.*` — build tooling
- `AGENTS.md`, `CHANGELOG.md`, `PRIVACY.md`, `README.zh-CN.md`, `LICENSE`
- `clip.json`, `eslint.config.mjs`, `release-please-config.json`, `.release-please-manifest.json`
- `.gitignore`, `.gitattributes`

## Prerequisites

bb-browser 需要安装 `bb-browser` CLI 工具和 Chrome 浏览器才能使用。请参考项目 README 进行安装：

```bash
# 安装依赖
pnpm install
pnpm build

# 或使用 npx
npx bb-browser
```

## Installation

### Local Install

```bash
qodercli plugin install --scope local /path/to/bb-browser
```

### Uninstall

```bash
qodercli plugin uninstall --scope local bb-browser
```
