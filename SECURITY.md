# Security and privacy · 安全与隐私

用户主动抓取官网指南时会访问所选公开网址。经确认后，所选 DOI 将发送至 Crossref。项目快照和限额版本保存在本机未加密的 SQLite 数据库中，可能含修订原文。不能将脱敏副本视为完全匿名，请人工检查。

The user can fetch selected public guidelines and send selected DOIs to Crossref. The unencrypted local SQLite database can contain revision excerpts. Always inspect review copies manually.

Security fixes target the current main branch. Use an institution-approved device. Only open files from trusted sources. Document parsers run with the permissions of the current user. They do not provide malware isolation.

安全修复面向当前主分支。请使用机构批准的设备，仅检查可信文件。文档解析器以当前用户权限运行，没有恶意文件隔离能力。

Use **Security → Report a vulnerability** on GitHub if available. If that option is unavailable, open an issue asking the maintainer to enable private reporting, without technical details. Include the version, environment, impact and a minimal synthetic reproduction in the private report. Never attach real manuscripts, credentials, reviewer correspondence or patient records.

请优先使用 GitHub 的私密漏洞报告入口。若未启用，仅公开请求启用该渠道，不要公开技术细节。私下提供版本、环境、影响和最小虚构复现材料。不得附上真实稿件、账号凭据、审稿信件或患者记录。

Keep exported reports, screenshots and logs private. Reports can include file names, numerical results and excerpts from drafts. External links open only on request. GitHub badges in documentation are remote images. The checking interface does not load them.

导出报告可能包含文件名、统计结果和修订片段，请按原稿级别保护报告、截图及日志。软件仅在主动点击时打开外部链接。文档中的在线徽章不会加载到检查界面中。
