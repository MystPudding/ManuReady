"""Extract possible upper limits from a selected guide, never apply without review."""
import re
from pathlib import PurePosixPath

from .readers import extract

FIELDS = {
    'abstract': ('摘要词数', r'\babstract\b|摘要'),
    'text': ('正文词数', r'\b(?:main text|body text|main body|text body)\b|正文'),
    'title_chars': ('标题字符', r'\btitle\b|标题|题目'),
    'title_words': ('标题词数', r'\btitle\b|标题|题目'),
    'refs': ('参考文献条数', r'\breferences?\b|参考文献'),
    'items': ('图表总数', r'figures?\s*(?:and/or|and|&|\+|or)\s*tables?|tables?\s*(?:and/or|and|&|\+|or)\s*figures?|display items|图表(?:合计|总数)?'),
}
NUMBER = re.compile(r'(?<![\d.,])(?:\d{1,3}(?:,\d{3})+|\d{1,7})(?!\d|[.,]\d)')


def parse(text='', files=None):
    if files:
        if len(files) != 1:
            raise ValueError('每次请选择一份指南')
        name, data = next(iter(files.items()))
        if PurePosixPath(name).suffix.lower() not in ('.txt', '.md', '.pdf', '.docx') or len(data) > 10*1024**2:
            raise ValueError('请使用 10 MiB 以内的 PDF、DOCX、TXT 或 MD 指南')
        try:
            lines = list(extract(name, data, {}, lambda *args: None))
        except Exception as exc:
            raise ValueError('无法读取这份指南，请粘贴可复制的文字') from exc
    else:
        if not isinstance(text, str) or len(text) > 150000:
            raise ValueError('请粘贴不超过 15 万字符的目标稿型要求')
        lines = [(f'第 {n} 行', line) for n, line in enumerate(text.splitlines(), 1)]
    if not any(line.strip() for _, line in lines):
        raise ValueError('没有可解析的指南文字，请粘贴或导入文本型文件')
    results = []
    if sum(len(line) for _, line in lines) > 500000:
        raise ValueError('指南文字较长，请仅粘贴目标稿型的相关段落')
    for loc, line in lines:
        for segment in re.split(r'[。；;\n]|(?<=\.)\s+|,\s+(?=[A-Za-z])', line):
            segment = segment.strip()
            if not segment or len(segment) > 360:
                continue
            if re.search(r'(?i)\b(?:short title|running title|running head|reference number|for example|e\.g\.|cite the)\b|短标题|例如|\[\d+\]', segment):
                continue
            nums = NUMBER.findall(segment)
            if len(nums) != 1 or re.search(r'(?i)\b(?:min(?:imum)?|at least|unlimited|no limit|more than|no fewer than|not less than|fewer than|less than|approximately)\b|至少|最低|不少于|不限|不低于|少于|大于|[<>≥]|(?<!不)超过|(?<!不)多于',
                                          re.sub('(?i)(?:no|not) more than', '', segment)):
                continue
            n = int(nums[0].replace(',', ''))
            if not 1 <= n <= 1000000:
                continue
            keys = []
            for key, (_, pattern) in FIELDS.items():
                if not re.search(pattern, segment, re.I):
                    continue
                if key == 'title_chars' and not re.search('(?i)characters?|字符', segment):
                    continue
                if key in ('abstract', 'text', 'title_words') and not re.search(r'(?i)\bwords?\b|词', segment):
                    continue
                if key in ('items','refs') and re.search(r'(?i)\b(?:words?|characters?|pages?|years?)\b|词|字符|页|年', segment):
                    continue
                if key == 'items' and re.search('(?i)each|分别|各', segment):
                    continue
                keys.append(key)
            if len(keys) == 1:
                results.append(dict(key=keys[0], value=n, location=loc, quote=segment))
                if len(results) >= 100:
                    return results
    return results


def confirmed(guide):
    if not isinstance(guide, dict):
        raise ValueError('请确认指南设置')
    name, limits = guide.get('name'), guide.get('limits')
    if not isinstance(name, str) or not name.strip() or len(name) > 120:
        raise ValueError('请输入不超过 120 字符的指南名称')
    if not isinstance(limits, dict) or not limits or any(
            k not in FIELDS or type(v) is not int or not 1 <= v <= 1000000 for k, v in limits.items()):
        raise ValueError('请至少确认一项上限，数值应为 1–1,000,000 的整数')
    if guide.get('base'):
        from .journals import PROFILES
        base = PROFILES.get(guide['base']) if isinstance(guide['base'], str) else None
        if not base or guide.get('url') not in base['sources']:
            raise ValueError('请重新选择与稿型匹配的官网来源')
        updated = dict(base)
        if 'abstract' in limits:
            for k in ('min_abstract','preferred'):
                if updated.get(k, 0) > limits['abstract']:
                    updated.pop(k)
        updated.update(limits)
        updated['custom'] = list(limits)
        updated['advisory'] = [k for k in updated.get('advisory', []) if k not in limits]
        if 'text' in limits and not updated.get('scope'):
            updated['scope'] = 'body'
        updated['article'] += ' · 本地限额'
        updated['note'] += ' 已采用用户确认的官网限额。原稿型的其余规则保留，核对日期仅指内置版本。'
        updated['local_source'] = {k:str(guide.get(k,''))[:500] for k in ('url','digest','retrieved')}
        return updated
    return dict(id='user-guide', journal=name.strip(), article='已确认的自定指南', sources=[],
                note='上限由用户确认，按常规正文口径估算。请核实适用稿型及计数范围。',
                level='personal', scope='body', custom=list(limits), **limits)
