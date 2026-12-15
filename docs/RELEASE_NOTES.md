# ManuReady Release Notes · 版本说明

## v0.2.0 · 2026-12-15

Choose an initial submission or revision, check required files and declarations, and review limits extracted from author guidelines. Work through reporting checklists, prepare a blinded copy, save local snapshots and export an A4 PDF. Review the copy manually before sharing.

初投与返修可分别配置材料和声明要求。支持从指南提取限额、逐项核查报告规范、生成匿名副本、保存本地记录和导出 A4 PDF。分享匿名副本前请人工复核。

Guideline downloads and Crossref lookups are optional. Only selected DOIs go to Crossref. Local records are unencrypted. The source distribution includes 128 journals and 256 article profiles.

官网抓取和 DOI 查询均需主动发起。仅选中的 DOI 会发送到 Crossref。本地记录未加密。源码版包含 128 本期刊和 256 项稿型策略。

[English](../README.md) · [简体中文](../README.zh-CN.md) · [Sample PDF / 示例报告](示例-投稿预检报告.pdf)

## v0.1.0 — First Public Open-Source Release

> Less formatting. More science.
> Science is hard enough. Formatting shouldn't be.

## Highlights

ManuReady is an open-source, 100% local manuscript pre-submission checker for medical researchers, sharing one Python checking engine across the command line, local web interface, and Windows desktop host (`pywebview` + Edge WebView2).

### Core Checking Engine
- **Cross-file consistency & numbering**: Validates figure, table, and supplementary item numbering (`Figure 1`, `Fig. S1`, `Table S1`, `eTable 1`, `图1`, `补充表1`, etc.), missing/uncited/duplicate captions, first-citation order, and cross-file numeric metric discrepancies (`N`, sample size, cases, `P`, `HR`, `OR`, `RR`, mean, `SD`, `95% CI`).
- **References & LaTeX static inspection**: Checks numeric citations, BibTeX/bibitem keys, duplicate DOIs, missing/uncited entries, and LaTeX `\input`, `\include`, `\includegraphics`, `\bibliography`, `\addbibresource`, `\includepdf`, `\label`/`\ref`, and include cycles without compiling TeX.
- **Excel quality & privacy hints**: Inspects `.xlsx`, `.xlsm`, and `.xls` workbooks for missing/duplicate headers, blank cells, duplicate rows/keys, un-evaluated formulas, and potential personally identifiable columns or values (names, phones, emails, IDs, MRNs).
- **Revision comparison**: Compares current and previous submission folders (`--previous`) to summarize added, removed, and modified files and text blocks.
- **Offline reports**: Generates self-contained HTML reports (with in-UI filtering by severity, journal format code, and keyword) and structured JSON reports with SHA-256 file fingerprints.

### Journal Policy Library
- Ships with **256 built-in article-type profiles across 128 journals**:
  - **121 journal-specific profiles across 83 journals** derived from public author guidelines (including *Nature Medicine*, *Scientific Reports*, *BMC Medicine*, *BMJ Open*, *PLOS Medicine*, *PLOS ONE*, *NEJM*, *The BMJ*, *JAMA*, *Heart*, *European Heart Journal*, *JCI*, *JCM*, and more).
  - **135 publisher-level profiles across 45 Frontiers journals** plus general policy hints for **8 publishers** (Springer Nature, Wiley, Taylor & Francis, Elsevier, Sage, MDPI, IEEE, Frontiers).
- Side-by-side comparison for up to 3 journals or profiles, custom per-check limits, and custom JSON rule overlays (`examples/journal.json`).
- **Clean open-source distribution**: Third-party ranking snapshots (`manuready/scie.json.gz`) are intentionally excluded from the public repository because redistribution rights are unverified.

### Submission Toolbox & Desktop Host
- **Six local utilities**: word/character counter, figure DPI estimator by print width, English cover letter draft generator, local DOI extractor & deduplicator, 10-item submission checklist, and reviewer response organizer.
- **Local privacy architecture**: Binds strictly to `127.0.0.1`, enforces a per-session `X-ManuReady` token and strict Content Security Policy, makes zero external runtime requests, and supports light, dark, and system themes.
- **Windows desktop build**: Source build script (`scripts/build_desktop.py`) and embedded `--self-test` verification for Windows 10/11 x64 with WebView2.

### Open-Source Governance & Sponsorship
- Licensed under **Apache-2.0** (`LICENSE`, `NOTICE`).
- Bilingual documentation (`README.md`, `README.zh-CN.md`), contribution guidelines, community code of conduct, security policy, issue/PR templates, and optional sponsorship links (GitHub Sponsor button via `.github/FUNDING.yml` and a lightweight collapsible entry in the UI).

### Verification
- `python -m unittest -v`: 30/30 unit tests passing on Python 3.12 in both standard open-source mode (128 built-in journals, no external ranking snapshot) and local extended directory mode.

### Important Notice
ManuReady is an auxiliary pre-submission checker. Automated findings do not replace author review, statistical verification, ethics review, de-identification audits, or official publisher submission checks.

---

## v0.1.0 — 首次公开发布说明

> 少一点格式烦恼，多一点真正的科研。

## 核心亮点

ManuReady 是一款完全本地运行的开源医学论文投稿预检工具，命令行、本地中文网页与 Windows 桌面入口共用同一套 Python 检查引擎，无需账号、API 密钥或外部模型。

- **跨文件核对与编号检查**：核对正文与补充材料的图表编号、缺号、漏引、重复题注、首次引用顺序，以及多文件间 `N`、样本量、病例数、`P`、`HR`、`OR`、`RR`、均值、`SD`、`95% CI` 等统计数值差异。
- **参考文献与 LaTeX 静态检查**：无需编译 TeX 即可核对数字引用、BibTeX/bibitem、重复 DOI、未引用/缺失文献，以及 `\input`、`\include`、`\includegraphics`、`\label`/`\ref` 与循环引用。
- **Excel 数据质量与脱敏提示**：检查 `.xlsx`/`.xlsm`/`.xls` 的表头缺失或重名、空值、整行或主键重复、未计算公式，以及潜在个人标识列与内容提示。
- **修订前后对比与离线报告**：支持 `--previous` 对比新旧两版变动，导出独立离线 HTML 与含 SHA-256 指纹的 JSON 报告。
- **内置期刊策略库**：开源仓库默认内置 **128 本期刊的 256 个稿型组合**（83 本期刊 121 项期刊专属规则 + 45 本期刊 135 项 Frontiers 稿型通则）及 8 家出版商通则，支持 2–3 项并排比较、自定义上限与 JSON 规则叠加。第三方分区快照（`manuready/scie.json.gz`）因再分发许可未核实，未随公开仓库发布。
- **六项本地投稿工具箱**：字数统计、按排版尺寸估算图片 DPI、英文投稿信草稿、DOI 本地提取去重、10 项投稿清单、审稿回复整理。
- **本地隐私与开源治理**：服务仅监听 `127.0.0.1`，零外部运行时请求、零遥测；采用 **Apache-2.0** 协议开源，配套完整双语文档、社区模板与完全自愿的独立开发赞助入口。

### 局限性提示
本工具仅用于投稿前辅助核对，不能替代作者审阅、统计学审核、伦理与脱敏审查或目标期刊最新官方作者指南。
