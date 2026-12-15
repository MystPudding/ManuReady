<div align="center">

<img src="docs/images/logo.svg" alt="ManuReady Logo" width="84" height="84" />

# ManuReady

**ManuReady 医学论文投稿预检工具**

> Less formatting. More science.
>
> Science is hard enough. Formatting shouldn't be.
>
> 少一点格式烦恼，多一点真正的科研。

[English](README.md) | 简体中文

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-2563EB?style=flat-square)](LICENSE)
[![Python 3.11 | 3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](#安装与快速开始)
[![Local by default](https://img.shields.io/badge/Processing-Local%20by%20default-188867?style=flat-square)](#隐私与本地数据处理)

[![Support on Patreon](https://img.shields.io/badge/Patreon-Support%20My%20Work-FF424D?style=for-the-badge&logo=patreon&logoColor=white)](https://www.patreon.com/cw/PuddingMyst)
[![Support on Afdian](https://img.shields.io/badge/%E7%88%B1%E5%8F%91%E7%94%B5-%E6%94%AF%E6%8C%81%E6%88%91%E7%9A%84%E5%88%9B%E4%BD%9C-946CE6?style=for-the-badge)](https://ifdian.net/a/MystPudding)

<br />

<img src="docs/images/cover.png" alt="ManuReady 品牌封面图" width="860" />

</div>

---

## v0.2.0 新功能

[进阶功能与隐私说明](docs/0.2.0-进阶功能.md) · [使用说明与界面示例](docs/0.2.0-使用说明.md) · 按下方步骤构建后，Windows 程序位于 `dist/ManuReady.exe`。

新增初投与返修流程、指南限额提取、材料与声明核对、可选匿名检查和报告概览。官网指南抓取与 Crossref DOI 核对需主动发起。

## 项目简介

**ManuReady** 是由 **PuddingMyst** 开发的开源本地医学论文投稿预检工具。Windows 桌面版（`pywebview` + Microsoft Edge WebView2）、命令行（CLI）与本地中文网页共用同一套 Python 检查引擎。

- **无需账号、API 密钥或外部模型**。
- **本地优先**。常规检查与 PDF、HTML、JSON 导出均可离线使用。
- **不绑定固定模板**：直接导入现有稿件目录或单个附件即可开始核对。

## 解决的实际问题

在论文初投或修回前，科研团队常需在紧张时间内逐项核对多份文件。ManuReady 帮助你提前发现容易疏漏的机械性问题：

- **跨文件统计数值不一致**：例如正文写 `N = 120` 而 `Table S1.xlsx` 为 `119`，或多文件间 `P`、`HR`、`OR`、`RR`、均值、`SD`、`95% CI` 存在出入。
- **图表与补充材料编号错漏**：识别正文与补充材料中的缺号、重复题注、附件与工作表名不一致、漏引、同段重复引用及首次出现顺序异常。
- **参考文献与 LaTeX 依赖缺失**：静态核查数字引用、BibTeX/bibitem、重复 DOI、缺失或未引用条目，以及缺失的 `\input` / `\includegraphics`、重复 `\label` 与循环引用。
- **Excel 表格质量与脱敏风险**：检测表头缺失或重名、空值、整行重复、指定主键重复、未计算公式，以及潜在姓名、电话、邮箱、身份证号、病历号等敏感列提醒。
- **目标期刊格式口径繁杂**：集中核对摘要与正文词数、结构化摘要小节、关键词数量、主图表上限、必备声明栏目与修订前后变动。

## 已实现的核心功能

| 模块 | 已实现能力与边界 |
|---|---|
| **正文与补充编号** | 识别 `Figure 1`、`Fig. S1`、`Table S1`、`Supplementary Table 1`、`eTable 1`、`图1`、`补充表1` 等。检查缺号、题注重复、附件与工作表名不一致、缺引用、同段重复及首次出现顺序。复杂子图与非标准命名需人工复核。 |
| **跨文件数据一致性** | 对比不同文件同类指标的取值集合，含 `N`、样本量、病例数、`P`、`HR`、`OR`、`RR`、均值、`SD` 及常见英文 `95% CI`。每文件优先显示最多四个差异值与首次位置，不做统计重算或单位换算。 |
| **参考文献与 LaTeX** | 支持方括号数字引用及范围、编号文献列表、`\cite`、`\bibitem` 和 `.bib`；检查未列出、未引用、重复编号及重复 DOI。静态检查 `\input`、`\include`、`\includegraphics`、`\bibliography`、`\addbibresource`、`\includepdf`、`\label`/`\ref` 与循环引用，不调用 TeX 引擎。 |
| **Excel 质量与隐私提示** | 检查 `.xlsx`、`.xlsm`、`.xls` 首行字段名、非空行空值、整行及指定列重复、未计算公式，以及潜在个人标识列名与内容提醒。不计算公式，不运行宏。 |
| **内置期刊策略库** | 公开仓库内置 **128 本期刊的 256 个稿型组合**（**83 本期刊的 121 项期刊专属规则** + **45 本期刊的 135 项 Frontiers 稿型通则**），以及 **8 家出版商通则**（Springer Nature、Wiley、Taylor & Francis、Elsevier、Sage、MDPI、IEEE、Frontiers）。支持 2 至 3 项并排比较、按指南手动填写本次上限及导入自定义 JSON 规则。详见 [JOURNALS.md](JOURNALS.md)。 |
| **修订前后版本对比** | 通过 `--previous` 或网页“修订前版本”按相对路径对比新旧文件的新增、删除与文本块改动；二进制/排版变动列入人工复核。 |
| **六项本地投稿工具箱** | 字数统计（含英文词/汉字/字符与上限差值）、按排版宽度估算图片 DPI、英文投稿信草稿、DOI 本地提取去重、10 项投稿清单、按审稿人整理逐条回复（均支持一键复制与 TXT 导出，输入仅保留在当前窗口）。 |
| **离线报告与主题** | 导出独立离线 HTML 与含 SHA-256 指纹的 JSON 报告；报告页支持按严重程度、期刊格式与关键词实时过滤；侧边栏支持浅色、深色与跟随系统主题。 |

## 实际支持的文件格式

| 类别 | 支持扩展名 | 提取口径与已知限制 |
|---|---|---|
| **正文稿件** | `.docx`、`.pdf`、`.tex`、`.txt`、`.md` | `.docx` 提取正文段落与顶层表格（旧 `.doc` 请先另存为 `.docx`，修订痕迹与图形对象触发人工复核）；`.pdf` 按页提取内置文本，**不含 OCR**（扫描页触发人工复核）；`.tex`/`.txt`/`.md` 按 UTF-8 读取，LaTeX 自动忽略 `%` 注释。 |
| **电子表格** | `.xlsx`、`.xlsm`、`.xls` | 默认首行为字段名，跳过空白行；不计算公式、不运行宏；旧版 `.xls` 可能仅提供缓存值。 |
| **文献与 TeX 辅助** | `.bib`、`.bbl`、`.sty`、`.cls` | 按 UTF-8 文本静态解析，用于文献核对与依赖追踪。 |
| **图片附件** | `.png`、`.jpg`、`.jpeg`、`.tiff`、`.tif`、`.eps`、`.svg` | 进入文件清单并参与 LaTeX 依赖匹配，不做图内文字识别。工具箱中的图片 DPI 估算支持 PNG、JPEG、WebP。 |
| **自定义规则** | `.json` | 纯声明式 JSON 配置（见 [examples/journal.json](examples/journal.json)），不执行脚本。 |

- **大小限制**：网页与桌面版单次导入新旧两版合计上限 **70 MiB**，更大材料请使用命令行；Office 压缩格式（`.docx`/`.xlsx`/`.xlsm`）内置 200 MB 解压上限保护。

## 产品截图与示例报告

以下截图均来自项目内置的虚构模拟示例（`examples/`），不包含任何真实稿件、真实患者数据或未授权第三方分区表。

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/home.png" alt="投稿检查主界面" />
      <p align="center"><sub><b>投稿检查主界面</b> — 拖拽导入文件/目录、修订对比与检查策略选择</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/policy.png" alt="期刊专属策略预览" />
      <p align="center"><sub><b>期刊策略预览</b> — 选定目标期刊与稿型后叠加核对官方格式要求</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/report.png" alt="离线检查报告界面" />
      <p align="center"><sub><b>检查报告</b> — 按错误、提示、人工复核分组，支持搜索筛选与 PDF/HTML/JSON 导出</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/tools.png" alt="本地投稿工具箱" />
      <p align="center"><sub><b>投稿工具箱</b> — 匿名副本与六项本机辅助工具，辅助整理投稿材料</sub></p>
    </td>
  </tr>
</table>

- 虚构示例报告预览：[通用示例报告 (HTML)](examples/report/report.html) · [JSON 结果](examples/report/report.json) · [Nature Medicine 专项示例报告 (HTML)](examples/nature/report.html)

## 安装与快速开始

### 1. 源码运行（网页入口与命令行）

建议使用 Python **3.11** 或 **3.12**（已在 Python 3.12 实测通过）。

```bash
git clone https://github.com/MystPudding/ManuReady.git
cd ManuReady

python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m manuready web
```

在本机浏览器访问 <http://127.0.0.1:8765/>，点击 **“试用示例稿件”** 体验内置模拟检查。按 `Ctrl+C` 停止服务；端口冲突时可用 `python -m manuready web --port 8766`。

**断网 / 隔离环境安装**：在相同系统和 Python 版本的联网机下载离线包后转移至目标机安装：

```bash
python -m pip download -r requirements.txt -d wheels
python -m pip install --no-index --find-links wheels -r requirements.txt
```

### 2. 从源码构建 Windows 桌面版（可选）

需 Windows 10/11 x64、Microsoft Edge WebView2 Runtime 与 Python 3.12：

```powershell
python -m pip install -r requirements-desktop.txt
python -m unittest -v
python scripts/build_desktop.py
$test = Start-Process .\dist\ManuReady.exe -ArgumentList '--self-test' -WindowStyle Hidden -PassThru -Wait
$test.ExitCode
```

返回 `0` 表示自测通过（自动验证内嵌窗口、期刊目录与稿型策略、进度完成及报告导出链接）。桌面版关闭窗口即停止临时回环服务，在 `%LOCALAPPDATA%\ManuReady\0.2.0\` 保存可选项目、规则版本、外观主题偏好及故障日志（`startup.log` / `self-test.log`）。源码构建成品未签名，公开分发可执行文件前请单独核实所打包依赖的再分发条件。

## 使用示例

### 检索内置期刊策略

```bash
# 列出全部 256 项内置期刊与稿型策略
python -m manuready journals

# 查看指定策略的核对项与官方来源
python -m manuready journals nm-article

# 在内置目录中按刊名或 ISSN 检索
python -m manuready journals --search Nature
```

### 命令行执行投稿检查

```bash
# 完整示例：当前稿件 + 修订前版本 + 自定义期刊 JSON 规则
python -m manuready check examples/current --main main.tex --previous examples/previous --rules examples/journal.json --out reports/demo

# 使用内置期刊稿型策略（Nature Medicine Article）
python -m manuready check examples/current --main main.tex --profile nm-article --out reports/nature

# 按 ISSN 使用目录与出版商通则预检（Nature Medicine: 1078-8956）
python -m manuready check examples/current --main main.tex --issn 1078-8956 --out reports/directory

# 单独检查 Word、PDF 或 Excel 文件
python -m manuready check examples/current/supplement/appendix.docx "examples/current/supplement/Table S1.xlsx" --main appendix.docx --out reports/word
python -m manuready check examples/current/supplement/summary.pdf --out reports/pdf
python -m manuready check "examples/current/supplement/Table S1.xlsx" --out reports/sheet
```

- **退出码**：正常生成报告返回 `0`；附加 `--strict` 后只要存在任意发现即返回 `1`；参数错误返回 `2`。
- **报告输出**：默认写入 `reports/report.html` 与 `reports/report.json`，输出目录须与输入目录分开。

### 自定义期刊规则（`examples/journal.json`）

复制 [examples/journal.json](examples/journal.json) 按需修改，只需填写覆盖项；未知键或类型不符会报错。

| 键 | 默认值与含义 |
|---|---|
| `name` | `通用医学期刊`，报告显示名称 |
| `required_files` | `[]`，逐项要求至少一份匹配文件（区分大小写，Python `fnmatch` 通配符） |
| `required_sections` | `[]`，在正文及引入源码中不区分大小写查找子串 |
| `required_fields` | `[]`，每个工作表都必须包含的字段名（区分大小写） |
| `unique_fields` | `["ID", "id", "编号"]`，逐列检查非空值唯一性（整体替换默认值） |
| `private_fields` | `[]`，追加不区分大小写的潜在敏感列名 |
| `max_references` | `0`，识别到的不同文献键上限（`0` 关闭） |
| `max_file_mb` | `0`，单文件大小上限，按 MiB 计（`0` 关闭） |

### 运行测试

```bash
# 单元测试与期刊策略测试（共 51 项）
python -m unittest -v

# 可选：本地网页端到端烟雾测试（需 Playwright 与 Chromium）
python -m pip install playwright
python -m playwright install chromium
python -m tests.browser_smoke
```

## 技术栈与项目架构

- **检查引擎与 CLI**：Python 3.11+ 标准库（`http.server`、`argparse`、`difflib`、`zipfile`、`unittest`）及 `python-docx`、`pypdf`、`openpyxl`、`xlrd`。
- **本地前端**：原生 HTML / CSS / JavaScript，无任何外部 CDN 或第三方运行时资源。
- **Windows 桌面壳（可选）**：`pywebview`（Edge WebView2）、`Pillow`、`PyInstaller`。

```text
ManuReady/
├── manuready/
│   ├── __main__.py       # 命令行入口（journals / web / check）
│   ├── core.py           # 调度引擎、文件清单、规则加载与修订差异
│   ├── readers.py        # DOCX / PDF / TeX / Excel / BibTeX 静态提取器
│   ├── checks.py         # 图表编号、跨文件指标一致性、参考文献与 LaTeX 检查
│   ├── journals.py       # 128 本期刊的 256 项内置稿型策略
│   ├── directory.py      # 期刊基础目录与 8 家出版商通则
│   ├── formatting.py     # 正文结构拆分与词数/图表/栏目估算
│   ├── report.py         # 独立离线 HTML 报告渲染器
│   ├── web.py            # 仅绑定 127.0.0.1 的本地 HTTP 服务（令牌校验与 CSP）
│   └── index.html / style.css / app.js / ui.js / tools.js
├── desktop.py            # Windows WebView2 桌面入口与 --self-test 自测
├── scripts/
│   ├── build_desktop.py  # PyInstaller 桌面打包脚本
│   └── make_directory.py # 可选的本地第三方目录快照重建脚本（非公开分发）
├── examples/             # 虚构模拟稿件、规则示例及示例报告
├── tests/                # 单元测试与浏览器端到端烟雾测试
├── docs/                 # 品牌视觉、产品截图及发布说明草稿
├── JOURNALS.md           # 期刊官方来源、规则口径与核对日期
└── requirements*.txt     # 核心依赖与桌面构建依赖
```

## 隐私与本地数据处理

- **仅监听本机回环**：本地服务只绑定 `127.0.0.1`，校验 `Host` 头与每次启动随机生成的 `X-ManuReady` 请求令牌，并设置严格的 `Content-Security-Policy`（`default-src 'none'`）。请勿部署到共享主机或对外转发端口。
- **默认离线**。官网更新由用户点击触发。核对 DOI 时仅向 Crossref 查询选中的 DOI。主动保存的报告和规则版本进入本机未加密的 projects.sqlite3。
- **静态安全检查**：不编译 TeX、不计算 Excel 公式、不运行宏，也不改写输入文件。
- **妥善保管报告**：导出的 PDF/HTML/JSON 报告和终端日志可能包含文件名、列名、统计片段和修订原文，请按原稿保密等级保管。
- **无恶意文件隔离**：文档解析器以当前用户权限运行，请使用机构批准的设备且仅处理可信文件。详见 [SECURITY.md](SECURITY.md)。

## 项目发展路线图

以下方向属于**后续规划**，尚未实现：

- 网页与桌面界面的中英文双语界面切换。
- 持续扩充经官方作者指南核实并标注日期的医学期刊策略。
- 增强作者-年份制引文、上标数字引文及多文件 Word 稿件检查能力。
- 探索 macOS / Linux 桌面封装与自动化 CI 测试工作流。

## 参与开源贡献

欢迎提交带有官方链接与核对日期的期刊规则修正、基于虚构数据的回归测试、可访问性优化及文档改进：

- 提交前请阅读 [参与贡献指南](CONTRIBUTING.md)、[社区行为准则](CODE_OF_CONDUCT.md) 与 [安全与隐私政策](SECURITY.md)。
- 可使用 [问题反馈模板](.github/ISSUE_TEMPLATE/bug_report.yml) 或 [功能建议/期刊规则模板](.github/ISSUE_TEMPLATE/feature_request.yml)；**切勿上传真实未发表稿件、患者信息或凭据**。

## 支持我的创作

**为好奇心加油，为创造力充电，让世界变得好用一点。**

ManuReady 源于一个简单的想法：用技术让复杂的事情简单一点。

除了 ManuReady，我也在尝试开发各种实用工具、开源软件、AI 工作流，以及一些由好奇心驱动的创意实验。

如果 ManuReady 为你节省了时间，或者你喜欢我的创作理念，欢迎通过以下平台支持我的独立开发：

- Patreon：https://www.patreon.com/cw/PuddingMyst
- 爱发电：https://ifdian.net/a/MystPudding

每一份支持，都将帮助我持续维护现有项目、探索新的想法，并将更多有趣的创意变成现实。

赞助完全自愿，不影响 ManuReady 开源功能的正常使用。

感谢你的支持！

## 开源协议

本项目采用 **Apache License 2.0** 协议开源，详见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。

- 核心运行依赖均采用与 Apache-2.0 兼容的宽松开源协议（`python-docx`：MIT、`pypdf`：BSD-3-Clause、`openpyxl`：MIT、`xlrd`：BSD）；可选桌面构建依赖为 `pywebview`（BSD-3-Clause）、`Pillow`（MIT-CMU）与 `PyInstaller`（GPLv2-or-later 含 bootloader 例外条款）。
- 第三方期刊分区快照（`manuready/scie.json.gz`）因公开再分发许可尚未核实，未随本公开仓库分发；详见 [JOURNALS.md](JOURNALS.md)。

## 学术用途及检查结果局限性说明

- ManuReady 仅作为**投稿前辅助核对工具**，旨在减少人工疏漏，不能替代作者审阅、统计学审核、伦理审查、专业脱敏或期刊编辑部核验。
- 自动规则依赖可提取文本与启发式匹配，**“未见异常”不代表稿件完全符合投稿要求**。
- 扫描版 PDF、图片内文字、复杂分栏、页眉脚注、文本框、Word 修订痕迹、单位换算及不同分析人群等情形仍须人工核查。
- Excel 隐私提示不会自动清除身份信息，也无法证明数据已完全符合脱敏合规要求。
- 内置期刊策略为依据公开作者指南整理的本地快照（核对日期见 [JOURNALS.md](JOURNALS.md)），未获任何期刊或出版商背书，投稿前请务必以目标期刊最新官方指南为准。
