# Changelog · 更新记录

## v0.2.0 — 2026-12-15

- 新增按需抓取官网限额、保存版本及 Crossref DOI 核对。
- 新增三套逐项报告规范、匿名审稿副本、项目记录与 A4 PDF 导出。
- [使用范围与隐私说明](docs/0.2.0-进阶功能.md) · [示例报告](docs/示例-投稿预检报告.pdf)

- Added initial and revision workflows, guideline extraction, reporting checklists, blinded copies, local history, PDF export and optional Crossref DOI lookup.

- 增加初投、返修设置和可选匿名审稿检查，可指定七类投稿材料、六类声明。
- 支持从粘贴文字或本地指南文件提取六类候选限额。用户确认后可导出并复用。
- 报告新增正文统计、材料与声明清单和问题分类筛选。修复 Markdown 文献标题识别，提示数字编号格式不统一和跳号。
- 桌面端增加版本信息和指南自检。命令行同步支持阶段、材料、声明、匿名与指南选项。
- 详见[使用说明](docs/0.2.0-使用说明.md)。

## v0.1.0 — 2026-12-13

First public open-source release under Apache-2.0. 首次基于 Apache-2.0 协议公开发布。

- Introduced the ManuReady brand, Apache-2.0 licensing (`LICENSE`, `NOTICE`), bilingual documentation (`README.md`, `README.zh-CN.md`), and community governance templates. 启用 ManuReady 名称、Apache-2.0 协议、双语文档与社区治理模板。
- Added a Windows desktop host (`pywebview` + Edge WebView2), light/dark/system themes, a staged progress dialog, and six local submission toolbox utilities. 增加 Windows 桌面入口、浅色/深色/自动主题、分阶段进度提示及六项本地投稿工具。
- Included 256 built-in article-type profiles across 128 journals (121 journal-specific + 135 Frontiers publisher-level) and 8 publisher general policies. Third-party ranking snapshots remain excluded from the public repository. 内置 128 本期刊的 256 个稿型组合与 8 家出版商通则；未核实再分发权限的第三方分区快照不随公开仓库分发。
- Added optional GitHub Sponsorships (`.github/FUNDING.yml`) and a lightweight collapsible support entry in the local UI. 新增可选 GitHub 赞助入口与软件内轻量化支持开发者入口。
- Fixed web uploads without an optional custom JSON rule file and ensured desktop external links open in the system default browser. 修复未上传可选 JSON 规则时的检查异常，并确保桌面端外部链接通过系统默认浏览器打开。

See the [v0.1.0 release notes](docs/RELEASE_NOTES.md).
