"""Independent bilingual search cues. A match is only a lead for the reviewer."""
import re
from .formatting import normalize

SOURCES = {
    'consort': ('CONSORT 2025', 'https://www.bmj.com/content/389/bmj-2024-081123'),
    'strobe': ('STROBE', 'https://www.strobe-statement.org/checklists/'),
    'prisma': ('PRISMA 2020', 'https://www.prisma-statement.org/prisma-2020-checklist'),
}

CUES = {
'consort': r"""
1a 标题中的随机试验标识 randomi[sz]ed|随机
1b 结构化摘要 abstract|摘要
2 注册平台、编号与日期 clinicaltrials\.gov|registration|NCT\d+|ChiCTR|注册
3 方案与统计分析计划获取途径 protocol|statistical analysis plan|研究方案|统计分析计划
4 数据与代码获取方式 data (sharing|availability)|code availability|数据共享|数据可得
5a 资助及资助者角色 funder|funding|financial support|资助|基金
5b 作者利益冲突 competing interests?|conflicts? of interest|利益冲突
6 背景与研究依据 rationale|background|研究背景|研究依据
7 获益与风险相关研究目标 objectives?|we aimed|研究目的|研究目标
8 患者及公众参与 public involvement|patient involvement|患者参与|公众参与
9 试验设计与分配比例 trial design|parallel.group|crossover|allocation ratio|试验设计|分配比例
10 试验开始后的方案变更 amendment|protocol change|protocol deviation|方案变更|方案修订
11 研究场所与地区 setting|centres?|centers?|hospitals?|研究地点|中心|医院
12a 参与者纳排条件 eligib|inclusion criteria|exclusion criteria|纳入标准|排除标准
12b 研究中心及干预实施者资质 site eligibility|qualifications?|eligible (sites|centres|centers)|资质|中心资格
13 干预与对照细节 intervention|comparator|placebo|干预|对照
14 预设结局与测量时间 primary (outcome|endpoint)|secondary outcome|主要结局|主要终点
15 不良事件定义与评估 adverse event|harms?|safety assessment|不良事件|安全性评估
16a 样本量计算及假设 sample size|statistical power|样本量|检验效能
16b 中期分析与停止规则 interim analys|stopping (rule|criter)|中期分析|停止标准
17a 随机序列生成者与方法 sequence generation|random sequence|computer.generated|随机序列
17b 随机类型与限制 stratifi|block random|permuted block|分层随机|区组
18 分配隐藏 allocation conceal|opaque envelope|central random|分配隐藏|密封信封
19 招募及分配人员的序列访问权限 access to the (allocation|sequence)|assigned participants|enrolled participants|分配人员|序列访问
20a 实施盲法的对象 blinded|masking|open.label|盲法|开放标签
20b 盲法实现与干预相似性 indistinguishable|identical (appearance|placebo)|blinding procedure|外观一致|盲法实施
21a 组间比较的统计方法 statistical (methods|analysis)|between.group|统计方法|统计分析
21b 纳入分析的人员及分组 intention.to.treat|per.protocol|analysis population|意向性|分析集
21c 缺失数据处理 missing (data|values)|imputation|缺失|插补
21d 其他分析的预设情况 subgroup|sensitivity analys|post.hoc|亚组|敏感性分析
22a 各组分配与分析人数 participant flow|flow (chart|diagram)|were randomi[sz]ed|流程图|随机分配
22b 随机后失访及排除原因 lost to follow|withdraw|dropout|失访|退出
23a 招募与随访起止时间 recruit|follow.up period|招募|随访时间
23b 试验终止原因 termination|stopped early|trial ended|提前终止|试验结束
24a 实际干预与依从性 adherence|compliance|received the intervention|依从性|实际接受
24b 各组伴随治疗 concomitant|co.intervention|合并用药|伴随治疗
25 各组基线特征 baseline characteristics|demographic|基线特征|人口学
26 各组分析人数、效应量与精度 confidence interval|95\s*%\s*CI|effect size|置信区间|效应量
27 各组不良事件结果 adverse events?|harms?|不良事件|不良反应
28 其他分析结果 subgroup|sensitivity analys|exploratory analys|亚组|敏感性分析
29 结果解释及获益风险权衡 interpretation|discussion|benefit.risk|讨论|结果解释
30 偏倚、精度与外推局限 limitations?|generali[sz]ability|局限|外推性
""",
'strobe': r"""
1a 题名或摘要中的设计类型 cohort|case.control|cross.sectional|队列|病例对照|横断面
1b 摘要中的方法和发现 abstract|摘要
2 背景与研究依据 background|rationale|研究背景|研究依据
3 目标及预设假设 objectives?|hypothesi|we aimed|目的|假设
4 研究设计关键特征 study design|prospective|retrospective|研究设计|前瞻性|回顾性
5 场所、招募及时间范围 setting|recruitment|between \d{4}|研究地点|招募
6a 研究对象来源与选择 eligibility|inclusion criteria|excluded|纳入标准|排除标准
6b 匹配标准与匹配数量 matched|matching|匹配
7 结局、暴露与混杂变量定义 exposure|outcome|confound|暴露|结局|混杂
8 数据来源及测量方式 data source|measurement|questionnaire|数据来源|测量|问卷
9 控制偏倚的措施 bias|偏倚
10 样本量依据 study size|sample size|样本量
11 连续变量处理及分组 quantitative|continuous variables?|quartiles?|连续变量|四分位
12a 统计模型与混杂控制 statistical (methods|analysis)|adjusted for|regression|统计分析|回归
12b 亚组与交互作用分析 subgroup|interaction|亚组|交互作用
12c 缺失数据处理 missing|imputation|缺失|插补
12d 失访、匹配或抽样设计处理 loss to follow|matching|sampling (strategy|design)|失访|匹配|抽样
12e 敏感性分析方法 sensitivity analys|敏感性分析
13a 各阶段参与人数 participants were|participants included|screened|纳入.{0,10}人|筛选
13b 未参与原因 non.participation|declined|reasons for exclusion|拒绝|排除原因
13c 研究流程图 flow ?(chart|diagram)|流程图
14a 研究人群特征 baseline|demographic|基线|人口学
14b 各变量缺失人数 missing values|missing data|缺失值|缺失数据
14c 队列的随访时长 follow.up (duration|time|period)|person.years|随访时间|人年
15 结局、暴露计数或汇总 incidence|prevalence|events?|cases|发生率|患病率|例数
16a 原始和调整效应估计与精度 unadjusted|adjusted|95\s*%\s*CI|置信区间|调整后
16b 连续变量分组界值 cut.off|threshold|quartile|界值|阈值|分位数
16c 相对风险对应的绝对风险 absolute risk|绝对风险
17 其他分析结果 subgroup|sensitivity analys|interaction|亚组|敏感性分析|交互
18 主要结果与目标的联系 key findings|main findings|we found|主要结果|主要发现
19 局限与偏倚方向 limitations?|direction of bias|局限|偏倚方向
20 结果的谨慎解释 interpretation|discussion|讨论|解释
21 结果外推性 generali[sz]ability|external validity|外推|推广性|外部效度
22 经费及资助者角色 funding|sponsor|financial support|资助|基金
""",
'prisma': r"""
1 标题中标明系统综述 systematic review|系统综述|系统评价
2 摘要及摘要清单 abstract|摘要
3 综述依据与知识缺口 background|rationale|knowledge gap|背景|研究依据
4 综述问题和目的 objective|review question|we aimed|目的|研究问题
5 纳入排除标准与分组 eligibility|inclusion criteria|exclusion criteria|纳入标准|排除标准
6 检索来源和最后检索日期 databases?|PubMed|Embase|数据库|检索日期
7 完整检索策略及限制 search (strategy|strategies|terms|string)|检索式|检索策略
8 筛选流程与独立审核 screening|study selection|independent reviewers|文献筛选|独立筛选
9 数据提取方式 data (extraction|collection)|extracted data|数据提取
10a 结局的定义和选取 outcomes?|endpoints?|结局|终点
10b 其余变量及假设 other variables|covariates|study characteristics|assumptions|其他变量|研究特征
11 偏倚风险评价方法 risk of bias|ROB ?2|ROBINS.I|偏倚风险
12 效应指标 effect measures?|odds ratio|risk ratio|mean difference|效应量|比值比
13a 各次合成的研究资格 eligible for (the )?(synthesis|meta)|grouped studies|纳入合成|合并标准
13b 合成前数据准备 data conversion|data preparation|imputed|数据转换|插补
13c 列表与图形展示方法 forest plot|tabulat|森林图|列表展示
13d 合成方法、模型和软件 random.effects|fixed.effects|meta.analysis model|随机效应|固定效应
13e 异质性来源的探索方法 heterogeneity|meta.regression|异质性|元回归
13f 敏感性分析方法 sensitivity analys|敏感性分析
14 缺失结果引起的报告偏倚评价 reporting bias|publication bias|funnel plot|发表偏倚|漏斗图
15 证据确定性评价方法 GRADE\b|certainty of evidence|证据质量|证据确定性
16a 检索及筛选数量与流程图 records (identified|screened)|flow diagram|流程图|检索到
16b 排除的研究与理由 excluded studies|reasons for exclusion|排除原因|排除的研究
17 纳入研究及其特征 study characteristics|characteristics of (the )?included|研究特征|纳入研究的特征
18 各研究偏倚评价结果 high risk of bias|low risk of bias|偏倚风险评价|高偏倚风险
19 各研究结果与精度 individual studies|forest plot|单项研究|森林图
20a 各合成的研究特征和偏倚概况 contributing studies|included studies|纳入研究
20b 合成效应与异质性结果 pooled|summary estimate|I[²2]|合并效应|汇总估计
20c 异质性探索结果 subgroup|meta.regression|亚组|元回归
20d 敏感性分析结果 sensitivity analys|敏感性分析
21 缺失结果引起的偏倚风险结果 publication bias|reporting bias|Egger|发表偏倚|报告偏倚
22 各结局的证据确定性结果 certainty of (the )?evidence|low certainty|证据确定性|低确定性
23a 结合既有证据解释结果 previous studies|consistent with|discussion|讨论|既往研究
23b 纳入证据的局限 limitations of (the )?evidence|study limitations|证据局限|研究局限
23c 综述过程的局限 limitations of (this|our|the) review|review limitations|综述局限|本综述的局限
23d 实践、政策和研究启示 implications|future research|未来研究|启示
24a 注册信息 PROSPERO|registration|CRD\d+|注册
24b 方案获取方式 protocol|方案
24c 方案变更说明 amendment|protocol deviation|方案变更|方案修订
25 资助来源与角色 funding|financial support|资助|基金
26 利益冲突 competing interests?|conflicts? of interest|利益冲突
27 数据、代码与材料可用性 data availability|code availability|data sharing|数据可得|数据共享|代码可用
"""
}


def review(key, lines):
    if not key:
        return None
    if not isinstance(key, str) or key not in SOURCES:
        raise ValueError('请选择支持的报告规范')
    body = []
    for file, loc, line in lines:
        parts = normalize(line)
        if any(re.fullmatch(r'(?i)references|bibliography|参考文献', p.rstrip(':：')) for p in parts):
            break
        if line.strip():
            body.append((file, loc, line))
    rows = []
    for spec in CUES[key].strip().splitlines():
        num, label, pattern = spec.split(' ', 2)
        rx = re.compile(pattern, re.I)
        hits = []
        selected = body
        if num in ('1', '1a') and key != 'strobe':
            selected = [r for r in body if re.search(r'(?i)^(?:\\title\{|(?:full )?title\s*[:：])', r[2])][:1] or body[:1]
        for file, loc, line in selected:
            match = rx.search(line)
            if match:
                hits.append(f'{file} · {loc} · {match[0]}')
            if len(hits) == 2 or (num in ('1', '1a') and key != 'strobe'):
                break
        rows.append(dict(number=num, label=label, hits=hits, decision='待核对'))
    name, url = SOURCES[key]
    return dict(key=key, name=name, url=url, rows=rows)
