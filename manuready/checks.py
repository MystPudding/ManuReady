import posixpath
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import PurePosixPath as Path

from .readers import BOOKS, PAPERS, IMAGES

REVIEW = '人工复核'
ERROR = '错误'
DEP = re.compile(
    r'\\(includegraphics|input|include|bibliography|addbibresource|'
    r'usepackage|documentclass|includepdf)\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]+)\}')
EXTENSIONS = {
    'includegraphics': sorted(IMAGES | {'.pdf'}), 'input': ['.tex'], 'include': ['.tex'],
    'bibliography': ['.bib'], 'addbibresource': ['.bib'], 'includepdf': ['.pdf'],
    'usepackage': ['.sty'], 'documentclass': ['.cls']
}


def dependencies(docs, files, main, add):
    links = {}
    root = posixpath.dirname(main)
    for name, lines in docs.items():
        if Path(name).suffix.lower() not in {'.tex', '.sty', '.cls'}:
            continue
        for loc, line in lines:
            for cmd, arg in DEP.findall(line):
                for item in map(str.strip, arg.split(',')):
                    package = cmd in ('usepackage', 'documentclass')
                    options = [item] + [item + e for e in EXTENSIONS[cmd]]
                    candidates = [posixpath.normpath(posixpath.join(base, opt))
                                  for base in (root, posixpath.dirname(name)) for opt in options]
                    found = next((p for p in candidates if p in files), None)
                    if found:
                        if cmd in ('input', 'include'):
                            links.setdefault((name, loc), []).append(found)
                    else:
                        uncertain = package or '\\' in item or cmd == 'includegraphics'
                        msg = '请确认本地 TeX 环境可提供' if package else '清单中未找到依赖'
                        add('tex.dependency', name, loc, f'{msg} {item}', REVIEW if uncertain else ERROR)
            if re.search(r'\\input\s+[^{\s]|\\graphicspath|\\import\b', line):
                add('tex.dynamic', name, loc, '请人工确认搜索路径或非标准依赖', REVIEW)
    return links


def in_order(docs, main, links, add, body_files):
    visited = set()

    def expand(name, stack):
        if name in stack:
            add('tex.cycle', name, '', '存在循环引用', ERROR)
            return
        if name in visited:
            return
        visited.add(name)
        for loc, line in docs.get(name, []):
            yield name, loc, line.strip()
            for target in links.get((name, loc), []):
                yield from expand(target, stack | {name})

    yield from expand(main, set())
    body_files.update(visited)
    for name in docs:
        yield from expand(name, set())


TOKEN = re.compile(
    r'(?<![A-Za-z])(?:(supplement(?:ary|al)?|suppl\.?|补充|附|e)[\s._-]*)?'
    r'(fig(?:ure)?s?\.?|tables?|图|表)[\s._-]*(S?)[\s._-]*(\d+)(?!\d)', re.I)
MORE = re.compile(r'\s*(,|、|and|和|[-–—~至])\s*S?(\d+)', re.I)


def numbers(start, tail):
    yield start
    while (m := MORE.match(tail)):
        sep, end = m.groups()
        end = int(end)
        if sep in '-–—~至' and 0 < end-start <= 100:
            yield from range(start+1, end+1)
        else:
            yield end
        tail, start = tail[m.end():], end


def key(m, supp=False):
    prefix, kind, s, num = m.groups()
    kind = '图' if kind.lower().startswith(('f', '图')) else '表'
    return (kind + (' S' if prefix or s or supp else ' '), int(num))


def display(k):
    return k[0] + str(k[1])


def figures(lines, files, main, body_files, add):
    definitions, refs, labels = defaultdict(list), [], {}
    counters = defaultdict(int)
    env = None
    pending = None
    for name, loc, line in lines:
        if Path(name).suffix.lower() != '.tex':
            continue
        supp = bool(re.search(r'supp|补充', name, re.I) and name != main)
        for match in re.finditer(
            r'\\(begin|end)\{(figure|table)\*?\}|\\(caption)\b|\\label\{([^}]+)\}', line):
            event, kind, caption, label = match.groups()
            if event:
                env = ('图' if kind == 'figure' else '表') if event == 'begin' else None
                pending = None
            elif caption and env:
                group = env + (' S' if supp else ' ')
                counters[group] += 1
                pending = group, counters[group]
                definitions[pending].append((name, loc))
            elif label:
                if label in labels:
                    add('tex.label', name, loc, f'重复标签 {label}', ERROR)
                labels[label] = pending
        if re.search(r'\\(?:setcounter|appendix|renewcommand\{\\the(?:figure|table))', line):
            add('figure.custom', name, loc, '存在自定义编号，请复核自动推断的顺序', REVIEW)
    for name in files:
        path = Path(name)
        if name == main or path.suffix.lower() not in BOOKS | IMAGES | {'.pdf', '.docx'}:
            continue
        if m := TOKEN.match(path.stem):
            definitions[key(m)].append((name, '文件名'))
    for name, loc, line in lines:
        ext = Path(name).suffix.lower()
        if ext not in PAPERS | BOOKS:
            continue
        if ext in BOOKS:
            if line == loc and (m := TOKEN.match(line)):
                k = key(m)
                file_token = TOKEN.match(Path(name).stem)
                if file_token and key(file_token) != k:
                    add('figure.sheet', name, loc, '工作表编号与文件名不同，请检查是否为多表附件', REVIEW)
                if not any(f == name and l == '文件名' for f, l in definitions[k]):
                    definitions[k].append((name, loc))
            continue
        if ext == '.tex':
            line = DEP.sub('', line)
        events = []
        if ext == '.tex':
            events.extend((m.start(), m) for m in re.finditer(
                r'\\(?:auto|c|C|eq|page)?ref\{([^}]+)\}', line))
            # Do not mistake label keys such as fig1 for plain-text mentions.
            line = re.sub(r'\\(?:label|(?:auto|c|C|eq|page)?ref|\w*cite\w*)\{[^}]*\}',
                          lambda m: ' ' * len(m[0]), line)
        events.extend((m.start(), m) for m in TOKEN.finditer(line))
        for _, m in sorted(events, key=lambda e: e[0]):
            if m.re != TOKEN:
                for label in map(str.strip, m[1].split(',')):
                    if label not in labels:
                        add('tex.reference', name, loc, f'未找到标签 {label}', ERROR)
                    elif labels[label]:
                        refs.append((labels[label], name, loc))
                continue
            k = key(m)
            tail = line[m.end():]
            caption = (not line[:m.start()].strip() and
                       (not tail or re.match(r'^[.:：。)\s、-]', tail)) and
                       not re.match(r'^\s*(shows?|presents?|illustrates?|lists?|summarizes?|and\b|显示|所示|中|为|可见)', tail, re.I)
                       and not MORE.match(tail))
            if caption:
                definitions[k].append((name, loc))
            else:
                for n in numbers(k[1], tail):
                    refs.append(((k[0], n), name, loc))
    seen, high, local = set(), defaultdict(int), set()
    if not definitions and not refs:
        add('figure.unknown', main, '', '未识别图表编号，请核查是否有未标注的图表或附件', REVIEW)
    for k, name, loc in refs:
        tag = display(k)
        if (k, name, loc) in local:
            add('figure.repeat', name, loc, f'同一段落或行多次引用 {tag}', REVIEW)
        local.add((k, name, loc))
        if k in seen:
            continue
        seen.add(k)
        if k not in definitions:
            add('figure.missing', name, loc, f'未找到 {tag} 的题注或对应文件', REVIEW)
        if k[1] != high[k[0]] + 1:
            add('figure.order', name, loc, f'{tag} 首次引用顺序异常，上一个最大编号为 {high[k[0]]}')
        high[k[0]] = max(high[k[0]], k[1])
    cited_in_body = {k for k, name, _ in refs if name in body_files}
    for group in sorted({k[0] for k in definitions}):
        previous = 0
        for num in sorted(n for g, n in definitions if g == group):
            if num > previous + 1:
                name, loc = definitions[(group, num)][0]
                add('figure.gap', name, loc, f'{group}{num} 之前有缺号，请核查 {group}{previous+1} 起的编号', REVIEW)
            previous = num
    for k, places in definitions.items():
        name, loc = places[0]
        if k not in cited_in_body:
            add('figure.uncited', name, loc, f'{display(k)} 未发现正文引用', REVIEW)
        for i, (f, l) in enumerate(places):
            if any((l == '文件名') == (prev == '文件名') for _, prev in places[:i]):
                add('figure.duplicate', f, l, f'{display(k)} 编号重复，首处见 {name} {loc}', REVIEW)

    return sum(1 for (group, _), places in definitions.items()
               if 'S' not in group and any(name in body_files for name, _ in places))


METRIC = re.compile(
    r'(?<![a-z])(?P<key>sample[ _]size|participants?|subjects?|patients?|cases?|n|p(?:[ _-]?value)?|or|hr|rr|'
    r'样本量|病例数|患者数|例数|置信区间下限|置信区间上限|均值|mean|sd|p值)'
    r'\s*(?:为|是|[:：])?\s*(?P<op>[=<>≤≥]?)\s*'
    r'(?P<val>-?(?:\d+(?:\.\d+)?|\.\d+)(?:[Ee][+-]?\d+)?%?)'
    r'|(?P<count>\d+)\s*(?P<unit>patients?\b|cases?\b|participants?\b|subjects?\b|例)', re.I)


def metrics(lines, add):
    results = defaultdict(lambda: defaultdict(dict))
    for name, loc, line in lines:
        if Path(name).suffix.lower() not in PAPERS | BOOKS:
            continue
        line = line.replace('＝', '=').replace('＜', '<').replace('＞', '>').replace('$', '')
        line = re.sub(r'\\(?:textbf|mathrm|textit)\{([^}]+)\}', r'\1', line)
        line = re.sub(r'(?i)95\s*%\s*CI\s*[:=]?\s*[\[(]?\s*(-?[\d.]+)\s*(?:[-–,—]|to)\s*(-?[\d.]+)',
                      r'置信区间下限=\1 置信区间上限=\2', line)
        for m in METRIC.finditer(line):
            label = (m['key'] or m['unit']).lower()
            if label == 'or' and not m['op'] and m['key'] != 'OR':
                continue
            label = ('样本量' if label in ('n', 'sample_size', 'sample size', '样本量', 'participant', 'participants', 'subject', 'subjects') else
                     '病例数' if label in ('例', '病例数', '患者数', '例数', 'case', 'cases', 'patient', 'patients')
                     else 'P' if label.startswith('p') else label.upper())
            val = m['val'] or m['count']
            number = Decimal(val.rstrip('%'))
            op = m['op'] or '='
            results[label][name].setdefault((op, number, val.endswith('%')), (loc, op + val))
    # If authors used different count labels in separate files, invite review
    # without merging a case subgroup with the total of the same manuscript.
    sizes, cases = results.get('样本量', {}), results.get('病例数', {})
    if sizes and cases and sizes.keys().isdisjoint(cases):
        results['样本量或病例数'] = sizes | cases
    for label, sources in results.items():
        if len(sources) < 2 or len({frozenset(values) for values in sources.values()}) == 1:
            continue
        evidence = []
        common = set.intersection(*(set(v) for v in sources.values()))
        for name, values in sources.items():
            # Prefer conflicting evidence even when there are many endpoints.
            for index in sorted(values, key=lambda k: k in common)[:4]:
                loc, value = values[index]
                evidence.append(f'{name} {loc} {label}{value}')
        add('metric.conflict', next(iter(sources)), '',
            '跨文件取值不同，请核实人群、终点与精度（每文件最多 4 个值） ' + '；'.join(evidence), REVIEW)


def references(lines, add):
    lines_by_file = defaultdict(list)
    for name, loc, line in lines:
        lines_by_file[name].append((loc, line))
    entries, citations, identities = {}, {}, {}
    sections = set()
    numbering = {}
    first_style = {}

    def define(key, name, loc, body):
        if key in entries:
            add('ref.duplicate', name, loc, f'文献编号或键 {key} 重复，首处见 ' + ' '.join(entries[key]))
        entries.setdefault(key, (name, loc))
        doi = re.search(r'10\.\d{4,9}/[-._;()/:\w]+', body, re.I)
        title = re.search(r'title\s*=\s*[{"]([^}"]+)', body, re.I)
        normalized = re.sub(r'[\W_]', '', (title[1] if title else body).lower())
        ids = [normalized] if len(normalized) >= 12 else []
        if doi:
            ids.append(doi[0].rstrip('.,;)').lower())
        for identity in ids:
            if identity in identities:
                add('ref.identity', name, loc, f'与文献 {identities[identity]} 的 DOI 或文本重复', REVIEW)
                break
            identities[identity] = key

    for name, loc, line in lines:
        ext = Path(name).suffix.lower()
        if ext in BOOKS:
            continue
        if ext == '.bib':
            if loc != lines_by_file[name][0][0]:
                continue
            body = '\n'.join(s for _, s in lines_by_file[name])
            for m in re.finditer(r'(?ims)^\s*@(?!comment|string|preamble)\w+\s*[{(]\s*([^,]+),(.*?)(?=^\s*@|\Z)', body):
                define(m[1].strip(), name, 'L'+str(body.count('\n', 0, m.start())+1), m[2])
            continue
        if re.fullmatch(r'(?:#{1,6}\s*)?(?:references|bibliography|参考文献)\s*[:：]?', line, re.I):
            sections.add(name)
            continue
        entry = re.match(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}(.*)', line)
        if entry:
            define(entry[1], name, loc, entry[2])
            continue
        if name not in sections and re.match(r'^\[\d+\]\s+.*(?:\b(?:19|20)\d\d\b|doi:|10\.\d{4,9}/)', line, re.I):
            sections.add(name)
        if name in sections:
            if m := re.match(r'(?:\[(\d+)\]|(\d+)[.)、])\s*(.*)', line):
                prefix = line[:m.start(3)].strip()
                style = '[]' if m[1] else prefix[-1]
                num = int(m[1] or m[2])
                if first_style.setdefault(name, style) != style:
                    add('ref.style', name, loc, '文献列表编号样式与首条不同，请统一括号或标点', REVIEW)
                if name in numbering and num != numbering[name] + 1 and num != numbering[name]:
                    add('ref.sequence', name, loc, f'文献列表编号从 {numbering[name]} 跳至 {num}', REVIEW)
                numbering[name] = num
                define(m[1] or m[2], name, loc, m[3])
            continue
        for keys in re.findall(r'\\(?:[a-zA-Z]*cite[a-zA-Z]*)\*?(?:\[[^\]]*\])*\{([^}]+)\}', line):
            for k in keys.split(','):
                citations.setdefault(k.strip(), (name, loc))
        if ext != '.tex':
            for first, tail in re.findall(r'\[(\d+)([,\s\d、–—-]*)\]', line):
                for num in numbers(int(first), tail):
                    citations.setdefault(str(num), (name, loc))
    for k, (name, loc) in citations.items():
        if k not in entries and k != '*':
            add('ref.missing', name, loc, f'引用 {k} 未找到对应文献', REVIEW)
    for k, (name, loc) in entries.items():
        if k not in citations and '*' not in citations:
            add('ref.uncited', name, loc, f'文献 {k} 未找到引用', REVIEW)
    if not entries and not citations:
        add('ref.unknown', '', '', '未识别参考文献或引用，请确认格式及完整性', REVIEW)
    return len(entries)
