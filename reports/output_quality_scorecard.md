# Output Quality Scorecard

## 当前证据

- 包结构、URL 预检、11 条触发夹具：本地自动验证通过。
- 固定上游版本：v260714；macOS arm64 归档 SHA-256 已由本地下载件复核。
- 实际操作记录：在 macOS Apple Silicon 上安装并启动过上游后端，定位过系统代理残留导致微信页面无法加载的问题。
- 安装证明：本 skill 已从官方 Release 下载 macOS arm64 归档，匹配锁定 SHA-256，安全解压并读取版本 `260714`。

## 缺失证据

- `missing evidence`：从 GitHub 仓库通过 `npx skills add` 的公开安装证明（仓库尚未发布）。
- `missing evidence`：由本 skill 自动完成的一次普通视频端到端下载。
- `missing evidence`：由本 skill 自动完成的一次生成回放端到端下载。
- `missing evidence`：代理快照与恢复脚本的自动化回归。
- `missing evidence`：Windows/Linux 实机运行。
- `missing evidence`：独立人工安全审计和 blind review。

在这些证据补齐前，README 不得声称“全平台”“一键无感”“100% 成功”或“已生产验证”。
