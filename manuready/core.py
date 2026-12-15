import difflib
import fnmatch
import hashlib
import json
from pathlib import PurePosixPath as Path

from . import checks, workflow, standards, online
from datetime import datetime
from .guide import confirmed
from .directory import directory_profile
from .formatting import audit, paper_structure, PROFILES
from .readers import BOOKS, PAPERS, extract

DEFAULTS = dict(name='通用医学期刊', required_files=[], required_sections=[],
                required_fields=[], unique_fields=['ID', 'id', '编号'],
                private_fields=[], max_references=0, max_file_mb=0)


def rules_from(raw):
    custom = json.loads(raw) if raw else {}
    if not isinstance(custom, dict):
        raise ValueError('规则必须是 JSON 对象')
    for k, v in custom.items():
        if k not in DEFAULTS or type(v) is not type(DEFAULTS[k]):
            raise ValueError(f'未知规则或类型错误 {k}')
        if isinstance(v, list) and not all(isinstance(i, str) and i for i in v):
            raise ValueError(f'{k} 必须为非空字符串组成的数组')
        if isinstance(v, int) and v < 0:
            raise ValueError(f'{k} 不得为负数')
    return DEFAULTS | custom


def differences(files, docs, previous, rules, add):
    changes = []
    for name in sorted(files.keys() | previous.keys()):
        if files.get(name) == previous.get(name):
            continue
        state = '新增' if name not in previous else '删除' if name not in files else '修改'
        details = []
        if state == '修改':
            try:
                before = list(extract(name, previous[name], rules, lambda *args: None))
                after = docs.get(name, [])
                if not before or not after:
                    raise ValueError
                matcher = difflib.SequenceMatcher(None, [s for _, s in before], [s for _, s in after])
                for tag, i, j, a, b in matcher.get_opcodes():
                    if tag == 'equal':
                        continue
                    def summary(rows):
                        if not rows:
                            return '—'
                        loc = rows[0][0]
                        if Path(name).suffix.lower() in BOOKS:
                            return f'{loc} 起 {len(rows)} 条'
                        return f'{loc} ' + ' '.join(v for _, v in rows)[:200]
                    details.append(summary(before[i:j]) + ' → ' + summary(after[a:b]))
                if not details:
                    details.append('提取文本相同，请检查排版或元数据')
            except Exception:
                details.append('仅检测到二进制变化，无法比较文本')
            if not details or details[0].startswith(('仅检测', '提取文本')):
                add('diff.binary', name, '', details[0], '人工复核')
        changes.append(dict(file=name, state=state, details=details))
    return changes


def run(files, main=None, previous=None, raw_rules=None, profile=None, *, target=None, limits=None, settings=None, guide=None, standard=None, references=None):
    if not files:
        raise ValueError('请先选择文件')
    if profile and profile not in PROFILES:
        raise ValueError('未找到期刊策略')
    if target and profile:
        raise ValueError('期刊目录与专属策略不能同时指定')
    if limits and not target:
        raise ValueError('请先选择目录期刊')
    strategy = directory_profile(target, limits) if target else PROFILES.get(profile)
    if guide is not None:
        if strategy:
            raise ValueError('自定指南与内置策略请任选一种')
        strategy = confirmed(guide)
    settings = workflow.validate(settings)
    rules = rules_from(raw_rules)
    if strategy and not raw_rules:
        rules['name'] = strategy['journal']
    issues, docs, inventory = [], {}, []
    def add(code, file, location, message, level='提示'):
        issues.append(dict(level=level, code=code, file=file, location=location, message=message))

    candidates = [p for p in sorted(files) if Path(p).suffix.lower() in PAPERS]
    if main and main not in candidates:
        raise ValueError('正文应为清单中的 .tex、.docx、.pdf、.txt 或 .md 文件')
    if not main:
        main = min(candidates, key=workflow.main_rank, default='')
        if len(candidates) > 1:
            add('main.auto', main, '', '已自动选择正文，请确认选择正确', '人工复核')
        if not main:
            add('main.none', '', '', '未提供正文，仅执行可用检查', '人工复核')
    for name, data in sorted(files.items()):
        def emit(code, loc, message, level='提示'):
            add(code, name, loc, message, level)
        try:
            docs[name] = list(extract(name, data, rules, emit))
            if Path(name).suffix.lower() in PAPERS | BOOKS and not any(s.strip() for _, s in docs[name]):
                emit('file.empty', '', '未提取到有效内容', '人工复核')
        except Exception as e:
            emit('file.parse', '', f'解析失败（{type(e).__name__}），请检查加密、编码或格式', '人工复核')
        if rules['max_file_mb'] and len(data) > rules['max_file_mb'] * 1024 ** 2:
            emit('journal.size', '', '文件超过期刊大小限制', '错误')
        inventory.append(dict(file=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                              blocks=len(docs.get(name, [])), main=name == main))

    links = checks.dependencies(docs, files, main, add)
    body_files = set()
    lines = list(checks.in_order(docs, main, links, add, body_files))
    # Keep reviewer correspondence and duplicate manuscript versions out of text comparisons.
    companions = {name for name in files if name not in body_files and
                  Path(name).suffix.lower() in PAPERS and
                  any(workflow.matches(name, role) for role in ('cover', 'title', 'response', 'clean', 'marked'))}
    lines = [row for row in lines if row[0] not in companions]
    items = checks.figures(lines, files, main, body_files, add)
    checks.metrics(lines, add)
    count = checks.references(lines, add)
    if 0 < rules['max_references'] < count:
        add('journal.references', main, '', f'识别到 {count} 条文献，超过期刊限制', '提示')
    for pattern in rules['required_files']:
        if not any(fnmatch.fnmatchcase(p, pattern) for p in files):
            add('journal.file', '', '', f'缺少投稿文件 {pattern}', '错误')
    body = '\n'.join(s for name, _, s in lines if name in body_files).casefold()
    for section in rules['required_sections']:
        if section.casefold() not in body:
            add('journal.section', main, '', f'正文未检出 {section}', '人工复核')
    review = None
    manuscript = [row for row in lines if row[0] in body_files]
    structure = paper_structure(manuscript, strategy or {})
    overview = workflow.overview(manuscript, files, main, items, count, structure, settings, add)
    overview['companions'] = sorted(companions)
    checklist = standards.review(standard, manuscript)
    if references is not None:
        references.extend(online.bibliography(row for row in lines if row[0] in body_files or
                                            row[0].lower().endswith(('.bib','.bbl'))))
    if strategy:
        review = audit(strategy, manuscript, files, main, items, count, add, structure=structure)
    changes = None if previous is None else differences(files, docs, previous, rules, add)
    issues.sort(key=lambda item: ['错误', '提示', '人工复核'].index(item['level']))
    return dict(main=main, rules=rules, files=inventory, issues=issues, changes=changes, journal=review, overview=overview,
                checked_at=datetime.now().astimezone().isoformat(timespec='seconds'), standard=checklist)
