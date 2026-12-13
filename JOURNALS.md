# ManuReady 期刊策略库

## 公开仓库默认收录范围 · 2026-12-13

- 公开仓库默认内置 **128 本期刊的 256 个稿型组合**（83 本期刊 121 项期刊专属规则 + 45 本期刊 135 项 Frontiers 稿型通则），以及 8 家出版商通则（Springer Nature、Wiley、Taylor & Francis、Elsevier、Sage、MDPI、IEEE、Frontiers），**不包含**任何第三方 JCR 或中科院分区快照。
- 第三方分区快照 `manuready/scie.json.gz` 未核实公开再分发权限，已通过 `.gitignore` 排除。缺少该快照时，`manuready/directory.py` 会自动回退为内置 128 本期刊基础目录（不含分区字段）。

## 可选本地目录扩展口径（非公开分发） · 2026-12-13

- 检索目录来自 [LovenSar/CCF_RANK](https://github.com/LovenSar/CCF_RANK)，使用 2026-02-16 的 SCIE 名单，保留 9,441 个唯一主刊号。第三方数据可能含匹配误差和过期信息。收录状态请向 [Master Journal List](https://mjl.clarivate.com/) 核实，分区请以所在机构采用的版本为准。
- 按数据源标明的 **JCR 2025** 和 **中科院 2025** 分开显示。9,360 条至少有一个有效学科 Q 值，9,371 条有中科院大类分区。JCR 按任一学科匹配，不取单一最高分区。中科院按大类过滤，详情列小类供检索。空值不推断。
- 目录预检覆盖全部刊号。可以填入摘要、正文、标题字符、主图表和参考文献的上限。自填值在报告中标明，切换期刊时清除。单独输入上限不会改变系统策略或原稿。
- 期刊专属规则包含 83 本期刊的 121 个组合，覆盖 JCR Q1 至 Q4。新增官方指南包括 [NEJM](https://www.nejm.org/author-center/article-types)、[Heart](https://heart.bmj.com/pages/authors)、[European Heart Journal](https://academic.oup.com/eurheartj/pages/General_Instructions)、[The BMJ](https://www.bmj.com/about-bmj/resources-authors/article-types)、[JAMA](https://jamanetwork.com/journals/jama/pages/instructions-for-authors)、[BMC Cardiovascular Disorders](https://link.springer.com/journal/12872/submission-guidelines/research-article)、[Laboratory Medicine](https://academic.oup.com/LabMed/pages/General_Instructions) 等。每一项的具体指南保存在策略和导出报告中。部分策略仅收录指南中的部分条件。
- 另有 45 本期刊的 135 个组合沿用 [Frontiers 稿型通则](https://www.frontiersin.org/for-authors/where-to-publish/article-types)，实际接收的稿型由具体栏目决定。出版商通则按目录出版商字段匹配，相关来源及提示见 manuready/directory.py。若指南另有规定，以目标期刊为准。
- 目录快照存放在 `manuready/scie.json.gz`。如需重建，将上述数据源的 `ccf_scie_rank_2026.json` 保存为 `build/scie.json`，执行 `python scripts/make_directory.py`。脚本检查原始 Git blob 标识、目录日期和条数。更换版本前应核对字段、来源及使用条件。本次仅在本地使用，尚未核实数据快照的公开再分发权限。

## 原有策略

以下初版规则的核对日期为 2026-12-12。下表为从官方作者指南选取的格式要求，按英文稿件设计。链接仅在主动打开时访问。该库是本地快照，未获期刊背书，不会自动同步。投稿前请复查对应稿型、修订阶段和最新政策。

## 来源与适用范围

| 期刊与官方来源 | 策略 ID | 已收录的重点 |
|---|---|---|
| [Nature Medicine](https://www.nature.com/nm/content) | nm-article | Article 摘要 150 词，正文 4,000 词，图表 6 项，文献建议 60 条。正文排除方法、摘要、参考文献与图注 |
| [Nature Medicine](https://www.nature.com/nm/content) | nm-brief | Brief Communication 摘要 150 词，2,000 词口径含摘要、文献和图注，另附 Online Methods。图表通常 2 项，文献建议 20 条 |
| [Scientific Reports](https://www.nature.com/srep/author-instructions/submission-guidelines) | srep | Article 建议标题 20 词、非结构式摘要 200 词、正文 4,500 词、文献 60 条。图表 8 项，关键词最多 6 个。另核查数据可用性、作者贡献和利益冲突 |
| [BMC Medicine 研究论文](https://link.springer.com/journal/12916/submission-guidelines/research-articles) | bmc-research | 摘要 350 词，四段式，3 至 10 个关键词。检测主要章节和 Declarations 下的声明标题 |
| [BMC Medicine 综述](https://link.springer.com/journal/12916/submission-guidelines/reviews) | bmc-review | 摘要 350 词，3 至 10 个关键词，核对背景、结论和声明，人工查摘要是否有背景、主体和简短结论 |
| [BMJ Open](https://bmjopen.bmj.com/pages/authors) | bmjo-original、bmjo-protocol | 原创研究和研究方案分别核对结构式摘要，核对优势与局限小节及其最多 5 条项目符号。干预和注册等按适用性复核 |
| [PLOS Medicine](https://journals.plos.org/plosmedicine/s/submission-guidelines) | plos-med | 研究论文标题 200 字符。摘要含 Background、Methods and Findings、Conclusions，建议不超过 300 词，最多 500 词，摘要无引用 |
| [PLOS ONE](https://journals.plos.org/plosone/s/submission-guidelines) | plos-one | 研究论文标题 250 字符，摘要最多 300 词，不引文献，投稿信单独提供 |
| [Frontiers in Medicine 稿型](https://www.frontiersin.org/journals/medicine/for-authors/article-types) · [作者指南](https://www.frontiersin.org/journals/medicine/for-authors/author-guidelines) | front-original、front-systematic、front-trial | 原创研究、系统综述和临床试验正文分别上限 12,000 词，关键词 5 至 8 个；按稿型核对栏目、经费或注册号 |
| [Frontiers in Medicine 稿型](https://www.frontiersin.org/journals/medicine/for-authors/article-types) · [作者指南](https://www.frontiersin.org/journals/medicine/for-authors/author-guidelines) | front-brief、front-mini、front-case | 研究简报 4,000 词及 4 项图表，小综述 3,000 词及 2 项图表，病例报告 3,000 词及 4 项展示材料。病例报告还核对 CARE 文件名，视频需手工计入 |
| [Journal of Clinical Medicine](https://www.mdpi.com/journal/jcm/instructions) | jcm-article、jcm-systematic | 原创研究及系统综述，四段式摘要约 250 词，3 至 10 个关键词。约数只作提示 |
| [Journal of Clinical Investigation](https://www.jci.org/kiosks/authors) | jci-research、jci-editor | 研究来信 1,200 词，致编辑信 850 词，均限 1 项图表。总数含标题页、正文、文献及图注或表格。致编辑信另查刊期和分图数 |

## 规则如何使用

- 网页打开“期刊库”，可搜索稿型、关键字或 ID。勾选两至三种策略进行比较，点击“使用此策略”返回检查页。切换期刊后首个稿型自动选中，请确认稿件类型。保留已选文件即可重新检查。通用医学期刊只执行基础规则。
- 期刊要求与导入 JSON 分开执行。两者限制不同会分别出现在报告里。模拟示例在未选策略时使用内置模拟规则，选择期刊后用该期刊替代模拟规则。试用示例不读取用户自选文件或规则。
- 网页报告支持按严重程度、期刊格式及关键词过滤发现。保存始终导出完整报告。JSON 中 journal.profile 保存来源与规则快照，journal.rows 保存逐项检测结果。未启用时 journal 为 null。
- 本地开发者可以修改 manuready/journals.py，登记官网、稿型、要求及核对日期。新增检测字段时同时更新 criteria、formatting.py 和 tests/test_journals.py。规则不从用户文件中加载可执行代码。

## 识别条件与人工核查

1. **题目和摘要**。建议使用 LaTeX 的 title 命令、摘要环境或独立 Abstract 章节。Word 可用第一段的 Title 样式，纯文本或 PDF 可用单行 “Title: …”。关键词用 “Keywords: …” 后接逗号或分号分隔的短语。结构化摘要的小节名可单独成行或以冒号结尾。没有可靠边界时查看原文，尤其留意无标题的引言。
2. **篇幅口径**。从正文和引入文件估算英文词数，使用常见标题划分范围，不做中文分词。数字、连字符、引文、嵌套宏、表内文字、图注换行、PDF 分栏、外部 BibTeX 排版均可能影响实际值。总词数含文献的稿件建议检查排版后的全文，并用投稿系统复核。图表按识别出的正文题注去重并排除 S 编号；文献按整包文献键去重，未必等于正文最终引文数。
3. **条件性要求**。稿件是否适用伦理声明或试验注册、报告规范、是否去标识化，仍由作者确认。投稿信识别 Cover Letter、投稿信等文件名。CARE 仅匹配标有 CARE 的附件。临床注册仅识别常见号码格式，不联网验证。BMJ 项目符号仅识别可提取的圆点、连字符、星号等，Word 自动列表可能无法读取。
4. **结果判读**。格式项只能产生提示或人工复核，不据此断定稿件不合格。“未见异常”只覆盖能提取的文字和已配置的检查项。稿型特有的人工核对事项在规则详情及报告中单独列出。文献体例、图像质量、投稿时限、具体声明内容等仍需核对原始指南。
