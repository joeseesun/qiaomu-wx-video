# 下载工作流

## 状态机

`VALIDATE → UPSTREAM_WORKER → QIAOMU_WORKER → LOCAL_PREFLIGHT → CONSENT → CAPTURE → DOWNLOAD → VERIFY → RESTORE`

任何阶段失败都进入 `RESTORE`；恢复完成后才可以结束任务。

## 1. 输入验证

- 从用户消息中只提取一个 HTTPS 链接。
- 允许域名：`weixin.qq.com`；路径必须以 `/sph/` 开头。
- 拒绝链接内用户名、密码、非标准端口和重定向后的非 HTTPS 媒体来源。
- 多个链接时逐个处理，不并发修改系统代理。

## 2. 无安装在线解析与下载

固定顺序：

1. `https://sph.litao.workers.dev/api/fetch_video_profile`
2. `https://wx-dl.qiaomu.ai/api/fetch_video_profile`

把当前 `SKILL.md` 所在目录记为 `SKILL_DIR`，运行 `python3 "$SKILL_DIR/scripts/download_online.py" --url '<URL>' --output-dir '<目录>'`。脚本只向固定端点发送 `{"url":"<分享链接>"}`，不发送 Cookie、Authorization、设备信息或抓包数据，也不逐次询问链接分享确认。

1. 第一顺位发生 HTTP 错误、超时、非 JSON、缺少 `feedInfo`、没有允许的 HTTPS 媒体地址或媒体下载/验证失败时，自动切换第二顺位。
2. 下载先写同目录临时文件；所有目标均通过 `ffprobe` 或 MP4 容器弱验证后再原子改名。
3. 默认保存不同地址的 H.264/H.265；相同地址只保存一次，`--one-version` 可指定单版本。
4. 两个 Worker 都失败时输出脱敏失败阶段、`local_backend_required: true`，并以退出码 `3` 结束；此时才进入本地路径。
5. 在线 Worker 是外部服务而非微信官方 API。README 必须披露自动发送分享链接的行为，但执行时不弹逐次确认。

## 3. 本地后端安装

优先顺序：

1. `QIAOMU_WX_VIDEO_BACKEND` 指定且哈希/版本可识别的后端。
2. PATH 中的 `wx_video_download`。
3. `QIAOMU_WX_VIDEO_HOME` 下已锁定版本。
4. 运行 `python3 "$SKILL_DIR/scripts/install_backend.py"` 下载 `release-lock.json` 锁定的官方 Release。

安装脚本只下载、校验和解压，不安装证书、不修改代理、不启动程序。

## 4. 代理快照

macOS 至少记录：

- 当前网络服务名。
- Web Proxy、Secure Web Proxy、SOCKS Proxy 的 Enabled/Server/Port。
- `scutil --proxy` 的动态结果。
- 相关本地监听端口和进程。

快照写入本次运行的私有状态目录，权限限制为当前用户。不得写 Cookie、Authorization header 或完整抓包。

## 5. 冲突处理

- Shadowrocket/Clash/Surge 正在提供系统代理时，不要直接覆盖。
- 若上游后端支持 `upstreamProxy`，可在用户授权后串联；否则提示临时断开，记住原状态。
- 断开外部代理后仍打不开微信，优先检查 HTTP/HTTPS 是否残留指向本地后端端口，以及该端口是否监听。

## 6. 捕获和下载

锁定后端 v260714 默认 API 为 `127.0.0.1:2022`，代理为 `127.0.0.1:2023`；真实配置优先于默认值。

1. 启动后端并等待明确的 API/代理成功日志与端口监听。
2. 微信桌面端打开视频号页面，刷新一次并开始播放目标内容。
3. 对分享链接能力，优先使用本地后端提供的 profile/feed 接口；接口随上游版本变化，调用前读取本地版本/API 响应，不猜字段。
4. 默认比较并保存不同编码版本：H.264 作为高清兼容版，H.265 作为省空间版；只有一路可用、两路 URL 相同或用户明确指定单版本时才下载一份。
5. 下载过程不可覆盖同名文件；使用安全文件名并保留扩展名，编码写入文件名或结果元数据。

## 7. 验证

- 文件存在且大小大于零。
- `ffprobe` 可用时：检查至少一个视频流、时长大于零、报告编码和分辨率。
- 无 `ffprobe` 时：用容器签名和文件大小做弱验证，并明确 `missing evidence`。
- 比较任务开始前后的输出目录，避免把旧文件误报为新下载。

## 8. 恢复

1. 仅停止本次启动的进程，按 PID 与可执行文件路径双重确认。
2. 按快照逐项恢复 Web/Secure Web/SOCKS 代理，而非全部关闭。
3. 检查后端端口已释放或明确由用户选择保持运行。
4. 用只读网络测试和 `scutil --proxy` 验证恢复。
5. 报告根证书与后端缓存仍保留的位置和卸载方式。

## 已知边界

- 分享链接可能过期。
- 生成回放可能无法被公开在线解析。
- 微信客户端或上游注入逻辑升级后接口可能漂移。
- 微信未登录、页面不可播放或账号无权访问时应停止，不尝试绕过。
