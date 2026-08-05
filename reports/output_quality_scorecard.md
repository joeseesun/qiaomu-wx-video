# Output Quality Scorecard

## 当前证据

- 包结构、URL 预检、14 条触发夹具：本地自动验证通过。
- 已把真实漏触发话术“下载这个微信视频：https://weixin.qq.com/sph/...”固化为 `reported_false_negative` 回归样例，并让触发测试校验 frontmatter 描述的关键路由词。
- 固定上游版本：v260714；macOS arm64 归档 SHA-256 已由本地下载件复核。
- 实际操作记录：在 macOS Apple Silicon 上安装并启动过上游后端，定位过系统代理残留导致微信页面无法加载的问题。
- 安装证明：本 skill 已从官方 Release 下载 macOS arm64 归档，匹配锁定 SHA-256，安全解压并读取版本 `260714`。
- 2026-07-23 `scripts/download_online.py` 端到端实测：上游 Worker 对一个用户授权样例返回 HTTP 500（内部解析 HTTP 401），脚本自动回退乔木 Worker；H.264 与 H.265 均下载完成并通过 `ffprobe`，两版均为 1280×720、122.048 秒。报告不保存真实分享 token。
- 2026-08-05 用新的真实 `/sph/` 链接回归强制路由：上游 Worker 直接成功；H.264（21,021,736 字节）与 H.265（13,275,834 字节）均为 576×1024、185.667 秒并通过 `ffprobe`。在线路径未启动本地后端，系统代理保持启动前状态；报告不保存真实分享 token。

## 缺失证据

- `missing evidence`：从 GitHub 仓库通过 `npx skills add` 的公开安装证明（仓库尚未发布）。
- `missing evidence`：由本 skill 自动完成的一次生成回放端到端下载。
- `missing evidence`：代理快照与恢复脚本的自动化回归。
- `missing evidence`：Windows/Linux 实机运行。
- `missing evidence`：独立人工安全审计和 blind review。

在这些证据补齐前，README 不得声称“全平台”“一键无感”“100% 成功”或“已生产验证”。
