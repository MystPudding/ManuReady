"""Offline snapshots of selected public requirements. See JOURNALS.md for scope."""
from .directory import INDEX, POLICIES

VERIFIED = '2026-12-12'
PROFILES = {}


def register(key, journal, article, source, note, **criteria):
    PROFILES[key] = dict(id=key, journal=journal, article=article, verified=VERIFIED,
                         sources=[source], note=note, **criteria)


IMRAD = ['Introduction', 'Methods', 'Results', 'Discussion']
NM = 'https://www.nature.com/nm/content'
register('nm-article', 'Nature Medicine', 'Article · 原创研究', NM,
         '引言不设标题。Results 与 Online Methods 分小节，Discussion 不分小节。正文不含摘要、方法、文献及图注。',
         abstract=150, no_cite=True, text=4000, scope='exclude_methods', items=6,
         refs=60, sections=['Results', 'Discussion', 'Methods'])
register('nm-brief', 'Nature Medicine', 'Brief Communication · 短篇通讯', NM,
         '正文不分节，另附 Online Methods。总词数含摘要、参考文献与图注。图表数量可由编辑酌情调整。',
         abstract=150, no_cite=True, text=2000, scope='brief', items=2, refs=20, sections=['Methods'])
register('srep', 'Scientific Reports', 'Article · 研究论文',
         'https://www.nature.com/srep/author-instructions/submission-guidelines',
         '篇幅为建议值。正文不含摘要、方法、文献和图注。摘要不用图。图注每图最多 350 词，短稿建议减少图表。',
         abstract=200, advisory=['text', 'abstract', 'title_words'], no_cite=True, plain=True, no_figure=True,
         title_words=20, text=4500, scope='exclude_methods', items=8, refs=60,
         keywords=[0, 6], cover=True, sections=['Data availability', 'Author contributions', 'Competing interests'])

BMC = 'https://link.springer.com/journal/12916/submission-guidelines/'
DECLARATIONS = ['Declarations', 'Ethics approval and consent to participate', 'Consent for publication',
                'Availability of data and materials', 'Competing interests', 'Funding',
                'Authors’ contributions', 'Acknowledgements']
for key, article, slug, headings, parts, note in [
    ('bmc-research', 'Research articles · 研究论文', 'research-articles',
     ['Background', 'Methods', 'Results', 'Discussion', 'Conclusions'],
     ['Background', 'Methods', 'Results', 'Conclusions'],
     '干预性研究需另核查试验注册信息。'),
    ('bmc-review', 'Reviews · 综述', 'reviews', ['Background', 'Conclusions'], [],
     '摘要应有背景、主体及简短结论，请人工核查。')]:
    register(key, 'BMC Medicine', article, BMC + slug,
             note + '声明小节不适用时仍保留标题并说明不适用。',
             abstract=350, no_cite=True, keywords=[3, 10], parts=parts, sections=headings + DECLARATIONS)

BMJ = 'https://bmjopen.bmj.com/pages/authors'
STRENGTHS = 'Strengths and limitations of this study'
register('bmjo-original', 'BMJ Open', 'Original research · 原创研究', BMJ,
         '摘要按适用性列出干预、主要及次要结局和试验注册信息。优势与局限放在摘要后，最多五条，聚焦方法。',
         parts=['Objectives', 'Design', 'Setting', 'Participants', 'Results', 'Conclusions'],
         bullets=5, sections=[STRENGTHS])
register('bmjo-protocol', 'BMJ Open', 'Protocol · 研究方案', BMJ,
         '标题标明研究设计，适用时在摘要末提供注册信息。优势与局限放在摘要后，最多五条。',
         parts=['Introduction', 'Methods and analysis', 'Ethics and dissemination'],
         bullets=5, sections=[STRENGTHS, 'Introduction', 'Methods and analysis', 'Ethics and dissemination',
                   'Authors’ contributions', 'Funding', 'Competing interests'])

register('plos-med', 'PLOS Medicine', 'Research Article · 研究论文',
         'https://journals.plos.org/plosmedicine/s/submission-guidelines',
         '短标题最多 70 字符。参考文献按首次引用顺序编号，正文用方括号标注。',
         title_chars=200, abstract=500, preferred=300, no_cite=True, cover=True,
         parts=['Background', 'Methods and Findings', 'Conclusions'], sections=IMRAD)
register('plos-one', 'PLOS ONE', 'Research Article · 研究论文',
         'https://journals.plos.org/plosone/s/submission-guidelines',
         '短标题最多 100 字符。投稿信限一页。方法、结果、讨论可以调整名称与顺序。',
         title_chars=250, abstract=300, no_cite=True, cover=True, sections=IMRAD)

FRONT = 'https://www.frontiersin.org/journals/medicine/for-authors/'
for key, article, limit, items, sections, note in [
    ('original', 'Original Research · 原创研究', 12000, None, IMRAD, '核对研究设计与方法描述。'),
    ('brief', 'Brief Research Report · 研究简报', 4000, 4, IMRAD, '补充材料可单独提交。'),
    ('mini', 'Mini Review · 小综述', 3000, 2, ['Introduction', 'Discussion'], '不含未发表资料或原创数据。'),
    ('systematic', 'Systematic Review · 系统综述', 12000, None, ['Funding'],
     '核查 PICOS、报告规范及适用的 PRISMA 流程图。无专项经费也应说明。'),
    ('trial', 'Clinical Trial · 临床试验', 12000, None, IMRAD,
     '核查公开注册页面、CONSORT 要求及适用的流程图。'),
    ('case', 'Case Report · 病例报告', 3000, 4, ['Introduction', 'Case description', 'Discussion'],
     '图表上限含视频，请手工合计视频。核对时间线、去标识化、知情同意与 CARE 清单内容。')]:
    register('front-' + key, 'Frontiers in Medicine', article, FRONT + 'article-types',
             note + ' 首页注明词数与图表数。正文不计摘要、章节名、图表题注、经费、致谢与文献表。',
             text=limit, scope='body', items=items, sections=sections, keywords=[5, 8],
             trial=key == 'trial', care=key == 'case', needs_abstract=True)
    PROFILES['front-' + key]['sources'].append(FRONT + 'author-guidelines')

JCM = 'https://www.mdpi.com/journal/jcm/instructions'
for key, article in [('article', 'Article · 原创研究'), ('systematic', 'Systematic Review · 系统综述')]:
    register('jcm-' + key, 'Journal of Clinical Medicine', article, JCM,
             '摘要约 250 词。另核查伦理声明、作者信息与图表题注。',
             abstract=250, advisory=['abstract'], keywords=[3, 10],
             parts=['Background/Objectives', 'Methods', 'Results', 'Conclusions'],
             sections=IMRAD + ['Funding', 'Author contributions', 'Conflicts of interest'])
JCI = 'https://www.jci.org/kiosks/authors'
for key, article, limit, note in [
    ('research', 'Research Letter · 研究来信', 1200, '用于聚焦单项研究发现的来信。'),
    ('editor', 'Letter to the Editor · 致编辑信', 850, '核实原文刊期后一个月内投稿，图最多含十个分图。')]:
    register('jci-' + key, 'Journal of Clinical Investigation', article, JCI,
             note + '总词数包括标题页、正文、参考文献、图注或表格。',
             text=limit, scope='full', items=1)


VERIFIED = '2026-12-13'
for slug, title, chars, limit in [
    ('genetics', 'Genetics', 200, 300), ('pathogens', 'Pathogens', None, 300),
    ('biology', 'Biology', 250, None), ('compbiol', 'Computational Biology', None, 300),
    ('ntds', 'Neglected Tropical Diseases', 250, 300),
]:
    register('plos-' + slug, 'PLOS ' + title, 'Research Article · 研究论文',
             f'https://journals.plos.org/plos{slug}/s/submission-guidelines',
             '另核对短标题及数据可得性说明。' + ('摘要按 250–300 词复核。' if slug == 'ntds' else ''),
             title_chars=chars, abstract=limit, needs_abstract=not limit)

register('bmj-research', 'The BMJ', 'Research · 研究论文',
         'https://www.bmj.com/about-bmj/resources-authors/article-types',
         '结构式摘要常用 250–300 词。CONSORT 或 PRISMA 摘要可按需放宽到 400 词。',
         abstract=400, preferred=300, advisory=['abstract'])
for kind, label, refs in [('original', 'Original research', 30), ('meta', 'Meta-analysis', 50)]:
    register('heart-' + kind, 'Heart', label, 'https://heart.bmj.com/pages/authors',
             '使用结构化摘要。另核对研究要点及适用的报告规范。',
             abstract=300, text=3000, scope='body', items=8, refs=refs, strict_refs=True)
for kind, label in [('clinical', 'Clinical Research Article'), ('translation', 'Translational Science Article')]:
    register('ehj-' + kind, 'European Heart Journal', label,
             'https://academic.oup.com/eurheartj/pages/General_Instructions',
             '另交结构化图形摘要。单图最多 6 个分图，转化研究另核对 Translational Perspective。',
             text=5000, scope='body', keywords=[0, 6], refs=100, strict_refs=True, abstract=250, no_cite=True)
register('jama-original', 'JAMA', 'Original Investigation · 原创研究',
         'https://jamanetwork.com/journals/jama/pages/instructions-for-authors',
         '按研究设计另核对摘要结构、Key Points 及报告清单。', text=3000, scope='body', items=5)

for suffix in ('', 'Network Open', 'Cardiology', 'Internal Medicine', 'Dermatology',
               'Ophthalmology', 'Neurology', 'Oncology', 'Pediatrics', 'Psychiatry',
               'Surgery', 'Otolaryngology'):
    slug = 'jama' + suffix.lower().replace(' ', '')
    name = ('JAMA ' + suffix).strip()
    if suffix == 'Otolaryngology':
        name += '-Head & Neck Surgery'
    source = f'https://jamanetwork.com/journals/{slug}/pages/instructions-for-authors'
    register(slug + '-trial', name, 'Randomized Clinical Trial · 随机临床试验', source,
             '图表合计含 CONSORT 流程图。另核对注册、方案、摘要及报告清单。',
             text=3000, scope='body', items=5, needs_abstract=True, trial=True)
register('nature-article', 'Nature', 'Article · 研究论文',
         'https://www.nature.com/nature/for-authors/formatting-guide',
         '摘要对应文首带引用的概述段，无明确标签时请人工计数。文献建议值针对主文。',
         abstract=200, advisory=['abstract'], refs=50)
register('ncomms-article', 'Nature Communications', 'Article · 研究论文',
         'https://www.nature.com/documents/ncomms-submission-guide.pdf',
         '按简版投稿指南提示，初投稿格式灵活，请以当前说明为准。另查 LaTeX 参考文献位置。',
         abstract=150, no_cite=True, text=5000, scope='exclude_methods', items=10, refs=70,
         advisory=['abstract', 'text', 'items'])
PROFILES['ncomms-article']['sources'].append('https://www.nature.com/ncomms/submit/how-to-submit')
register('research-article', 'Research', 'Research Article · 研究论文',
         'https://spj.science.org/page/research/for-authors',
         '另核对分节小标题和文件格式。', abstract=250, sections=['Introduction'])
for kind in ('Original', 'Special'):
    key = 'nejm-' + kind.lower()
    register(key, 'NEJM · New England Journal of Medicine', kind + ' Article',
             'https://www.nejm.org/author-center/article-types',
             '初次投稿。字数从引言计至讨论或结论，另核对补充文件和修订要求。',
             text=2700, scope='body', items=5, refs=40, strict_refs=True, needs_abstract=True)
PROFILES['nejm-original'].update(abstract=250, parts=['Background', 'Methods', 'Results', 'Conclusions'])
PROFILES['nejm-original']['sources'].append('https://www.nejm.org/page/author-center/manuscript-submission')
register('cty-original', 'Cardiology in the Young', 'Original Article · 研究论文',
         'https://www.cambridge.org/core/journals/cardiology-in-the-young/information/author-instructions/preparing-your-materials',
         '总词数含标题页和文献。图、表各限 2 项，需分开复核。', abstract=250,
         scope='full', text=4500, sections=IMRAD)
register('labmed-research', 'Laboratory Medicine', 'Original Research · 研究论文',
         'https://academic.oup.com/LabMed/pages/General_Instructions',
         '双匿名审稿。摘要按 150–200 词复核，请检查独立标题页和 Word 文稿。',
         abstract=200, parts=['Background', 'Methods', 'Results', 'Conclusions'])
for kind, label, total, maximum, refs in [
    ('original', 'Original Article', 4500, 7, 40), ('review', 'Review Article & Meta-analysis', 6500, 8, 80)
]:
    register('icvts-' + kind, 'Interdisciplinary CardioVascular and Thoracic Surgery', label,
             'https://academic.oup.com/ICVTS/pages/Submission_Online',
             '按全文估算。请另核对关键词、摘要、图例及表格是否已完整计入。',
             abstract=250, keywords=[3, 6], parts=['Objectives', 'Methods', 'Results', 'Conclusions'],
             text=total, scope='full', items=maximum, refs=refs, strict_refs=True)

# Journal number, journal name, four-part research abstract, checked case-report guide.
BMC_GUIDES = [
    (12859, 'BMC Bioinformatics', False, False),
    (12860, 'BMC Molecular and Cell Biology', False, False),
    (12862, 'BMC Ecology and Evolution', False, False),
    (12863, 'BMC Genomic Data', False, False),
    (12864, 'BMC Genomics', False, False),
    (12865, 'BMC Immunology', False, False),
    (12866, 'BMC Microbiology', False, False),
    (12868, 'BMC Neuroscience', False, False),
    (12870, 'BMC Plant Biology', False, False),
    (12871, 'BMC Anesthesiology', True, True),
    (12872, 'BMC Cardiovascular Disorders', True, True),
    (12873, 'BMC Emergency Medicine', True, False),
    (12874, 'BMC Medical Research Methodology', True, False),
    (12875, 'BMC Primary Care', True, False),
    (12876, 'BMC Gastroenterology', True, True),
    (12877, 'BMC Geriatrics', True, True),
    (12879, 'BMC Infectious Diseases', True, True),
    (12880, 'BMC Medical Imaging', True, False),
    (12882, 'BMC Nephrology', True, True),
    (12883, 'BMC Neurology', True, True),
    (12884, 'BMC Pregnancy and Childbirth', True, True),
    (12885, 'BMC Cancer', True, False),
    (12886, 'BMC Ophthalmology', True, True),
    (12887, 'BMC Pediatrics', True, True),
    (12888, 'BMC Psychiatry', True, True),
    (12889, 'BMC Public Health', True, False),
    (12890, 'BMC Pulmonary Medicine', True, True),
    (12891, 'BMC Musculoskeletal Disorders', True, True),
    (12893, 'BMC Surgery', True, True),
    (12894, 'BMC Urology', True, True),
    (12896, 'BMC Biotechnology', False, False),
    (12902, 'BMC Endocrine Disorders', True, True),
    (12903, 'BMC Oral Health', True, True),
    (12904, 'BMC Palliative Care', True, True),
    (12905, 'BMC Womens Health', True, True),
    (12906, 'BMC Complementary Medicine and Therapies', True, True),
    (12909, 'BMC Medical Education', True, False),
    (12910, 'BMC Medical Ethics', True, True),
    (12911, 'BMC Medical Informatics and Decision Making', True, True),
    (12912, 'BMC Nursing', True, False),
    (12913, 'BMC Health Services Research', True, False),
    (12917, 'BMC Veterinary Research', False, False),
    (12920, 'BMC Medical Genomics', True, True),
    (13065, 'BMC Chemistry', False, False),
    (13102, 'BMC Sports Science Medicine and Rehabilitation', True, False),
    (40360, 'BMC Pharmacology & Toxicology', True, False),
    (40850, 'BMC Zoology', False, False),
]
for number, name, structured, case in BMC_GUIDES:
    base = f'https://link.springer.com/journal/{number}/submission-guidelines/'
    register(f'bmc-{number}-research', name, 'Research article · 研究论文', base + 'research-article',
             '摘要不引文献。另核对适用的研究报告规范、注册信息和声明。',
             abstract=350, keywords=[3, 10], no_cite=True,
             parts=['Background', 'Methods', 'Results', 'Conclusions'] if structured else [])
    if case:
        register(f'bmc-{number}-case', name, 'Case report · 病例报告', base + 'case-report',
                 '另核查患者同意、匿名化要求及病例报告清单。',
                 abstract=350, keywords=[3, 10], no_cite=True,
                 parts=['Background', 'Case presentation', 'Conclusions'])

for entry in INDEX.values():
    if entry['policy'] != 'Frontiers' or not entry['name'].startswith('FRONTIERS IN '):
        continue
    name = entry['name'].title().replace(' In ', ' in ').replace(' And ', ' and ')
    if name == 'Frontiers in Medicine':
        continue
    for kind, label, limit, abstract, items in [
        ('original', 'Original Research', 12000, 350, 15),
        ('review', 'Review', 12000, 350, 15),
        ('brief', 'Brief Research Report', 4000, 250, 4),
    ]:
        key = 'front-' + entry['id'] + '-' + kind
        register(key, name, label, POLICIES['Frontiers'][0], POLICIES['Frontiers'][1],
                 level='publisher', text=limit, scope='body', abstract=abstract,
                 items=items, keywords=[5, 8])
        PROFILES[key]['sources'].append('https://www.frontiersin.org/guidelines/author-guidelines')


def criteria(profile):
    """Single source of labels shared by the CLI, rule preview and exported audit."""
    p = profile
    for field, name, unit in [
        ('title_words', '标题', '词'), ('title_chars', '标题', '字符'),
        ('abstract', '摘要', '词'), ('text', '全文' if p.get('scope') in ('full','brief') else '正文', '词'),
        ('items', '主图表合计', '项'), ('refs', '参考文献', '条')]:
        if p.get(field):
            if field in p.get('custom', []):
                name += '（自定）'
            advisory = field in p.get('advisory', []) or (field == 'refs' and not p.get('strict_refs') and field not in p.get('custom', []))
            prefix = '建议 ≤ ' if advisory else '≤ '
            if field == 'abstract' and p['id'].startswith('jcm-'):
                prefix = '约 '
            value = prefix + f'{p[field]:,} {unit}'
            if field == 'abstract' and p.get('min_abstract'):
                value = f"{p['min_abstract']}–{p[field]} 词"
            if field == 'abstract' and p.get('preferred'):
                value += f'，建议 ≤ {p["preferred"]}'
            yield field, name, value
    if p.get('bullets'):
        yield 'bullets', '优势与局限', f"≤ {p['bullets']} 条"
    if p.get('keywords'):
        low, high = p['keywords']
        yield 'keywords', '关键词', (f'{low}–{high}' if low else f'≤ {high}') + ' 个'
    if p.get('parts'):
        yield 'parts', '摘要小节', ' · '.join(p['parts'])
    elif p.get('needs_abstract') and not p.get('abstract'):
        yield 'needs_abstract', '摘要', '包含摘要'
    if p.get('sections'):
        yield 'sections', '正文栏目', ' · '.join(p['sections'])
    for key, name, rule in [
        ('plain', '摘要结构', '不分小节'), ('no_figure', '摘要图示', '不含图示'), ('no_cite', '摘要引用', '不引用文献'),
        ('cover', '投稿信', '单独文件'), ('trial', '试验注册', '摘要含注册号'),
        ('care', 'CARE 清单', '作为附件提交')]:
        if p.get(key):
            yield key, name, rule


def catalog():
    return [dict(p, criteria=list(criteria(p))) for p in PROFILES.values()]
