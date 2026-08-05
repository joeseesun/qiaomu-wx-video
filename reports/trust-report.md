# Trust Report

- 模式：Governed
- Owner：向阳乔木
- 上游：`ltaoo/wx_channels_download` v260714
- 远程执行：禁止；Release 下载后先校验固定 SHA-256
- 在线解析：固定按 `sph.litao.workers.dev` → `wx-dl.qiaomu.ai` 自动执行，不逐次确认，只发送分享链接
- 高权限：根证书、系统代理分别授权
- 数据：Cookie、登录态、设备信息和抓包内容不得离开本机；分享链接会发送给固定 Worker
- rollback boundary：恢复启动前代理快照，只停止本次进程
- Secret scan：本地规则扫描已运行；真实分享 token 不得进入公开夹具
- Human review：`missing evidence`
- Review cadence：每月、上游升级或微信大版本升级时复核
