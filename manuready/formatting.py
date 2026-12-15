"""Conservative English-language format estimates from extracted manuscript text."""
import re
from .journals import PROFILES, criteria, STRENGTHS

ALIASES = {
    'Methods': ['Method', 'Online Methods', 'Materials and Methods', 'Methods and Materials',
                'Materials & Methods', 'Patients and Methods'],
    'Author contributions': ["Authors' contributions", 'Author contribution'],
    'Authors’ contributions': ['Author contributions'],
    'Acknowledgements': ['Acknowledgments'],
    'Competing interests': ['Competing interests statement', 'Competing interest statement',
                            'Declaration of competing interest', 'Declaration of competing interests',
                            'Declaration of conflicting interests', 'Conflicts of interest', 'Conflict of interest'],
    'Data availability': ['Data availability statement', 'Availability of data and materials'],
    'Funding': ['Funding statement', 'Funding information'],
    'Case description': ['Case presentation'],
    'Conclusions': ['Conclusion'],
    'Objectives': ['Objective'],
}
HEADINGS = {'Introduction', 'Background', 'Methods', 'Results', 'Discussion', 'Conclusions',
            'References', 'Bibliography', 'Figure legends', 'Funding', 'Acknowledgements',
            'Declarations', 'Author contributions', 'Competing interests', 'Data availability',
            'Methods and analysis', 'Ethics and dissemination', STRENGTHS,
            'Ethics approval', 'Ethics statement', 'Informed consent', 'Conflicts of interest'}
BACK = {'References', 'Bibliography', 'Figure legends', 'Funding', 'Acknowledgements',
        'Declarations', 'Author contributions', 'Competing interests', 'Data availability',
        'Ethics approval', 'Ethics statement', 'Informed consent', 'Conflicts of interest'}


def pattern(name):
    return '(?:' + '|'.join(re.escape(x.replace('’', "'")) for x in [name]+ALIASES.get(name, [])) + ')'


def heading(name, text, inline=False):
    boundary = r'(?<!\w)' if inline else r'^'
    return re.search(boundary + pattern(name) + r'\s*(?:[:：]|$)', text, re.I | re.M)


def normalize(text):
    text = text.replace('’', "'")
    text = re.sub(r'\\begin\{abstract\}', '\nAbstract\n', text)
    text = re.sub(r'\\end\{abstract\}', '\nEND_ABSTRACT\n', text)
    text = re.sub(r'\\(?:sub)*section\*?\{([^{}]+)\}', r'\n\1\n', text)
    text = re.sub(r'\\(title|keywords?)\{([^{}]+)\}', r'\n\1: \2\n', text)
    text = re.sub(r'\\(?:textbf|textit|emph)\{([^{}]+)\}', r'\1', text)
    text = re.sub(r'(?im)^\s*(?:#+\s*|\d+(?:\.\d+)*\.?\s+(?=[a-z]))', '', text)
    return [line.strip() for line in text.splitlines() if line.strip()]


def split_paper(lines, p):
    title, keywords, abstract = '', '', []
    body, in_abstract, ended = [], False, False
    skip_keyword = False
    parts = p.get('parts', [])
    explicit = 'END_ABSTRACT' in lines
    for i, line in enumerate(lines):
        if skip_keyword:
            skip_keyword = False
            continue
        if m := re.match(r'(?i)^(?:full )?title\s*[:：]\s*(.+)', line):
            title = m[1]
            continue
        if m := re.match(r'(?i)^abstract\b\s*[:：]?\s*(.*)', line):
            in_abstract = True
            body.clear()
            if m[1]:
                abstract.append(m[1])
            continue
        if m := re.match(r'(?i)^key\s*words?\s*(?:[:：]\s*(.*)|$)', line):
            skip_keyword = not m[1]
            if not in_abstract and not ended:
                body.clear()
            keywords = m[1] or (lines[i+1] if i+1 < len(lines) else '')
            ended, in_abstract = True, False
            continue
        if line == 'END_ABSTRACT':
            ended, in_abstract = True, False
            continue
        if in_abstract:
            # A structured abstract may itself contain Methods or Results.
            is_part = any(heading(k, line) for k in parts)
            repeated = any(heading(k, line) and heading(k, '\n'.join(abstract), True) for k in parts)
            subhead = bool(re.match(r'(?i)^(background|methods|results|conclusions?)\s*[:：]', line))
            if not explicit and (repeated or (not is_part and not subhead and
                                              any(heading(k, line) for k in HEADINGS))):
                in_abstract, ended = False, True
            else:
                abstract.append(line)
                continue
        body.append(line)
    return title, keywords, '\n'.join(abstract), body, ended


def words(text):
    if not text or re.search('[一-鿿]', text):
        return None
    clean = re.sub(r'\\(?:label|input|include|includegraphics|begin|end|bibliography)\b(?:\[[^\]]*\])?\{[^}]*\}', '', text)
    clean = re.sub(r'\\[A-Za-z]+', '', clean)
    return len(re.findall(r"[^\W_]+(?:[-'][^\W_]+)*", clean)) or None


def text_size(lines, scope, ended):
    if scope == 'full':
        return words(' '.join(re.sub(r'(?i)^title:\s*', '', line)
                              for line in lines if line != 'END_ABSTRACT'))
    if not ended:
        return None
    skip = False
    content = []
    for line in lines:
        tag = next((h for h in HEADINGS if heading(h, line)), None)
        if tag in BACK and scope != 'brief':
            skip = True
            continue
        if tag and ':' not in line and '：' not in line:
            skip = (tag == 'Methods' and scope in ('exclude_methods', 'brief')) or (
                tag in BACK and scope != 'brief')
            continue
        if not skip and (scope == 'brief' or not re.match(r'(?i)^(?:figure|fig\.|table)\s*\d+[.:]|^\\caption', line)):
            content.append(line)
    return words(' '.join(content))


def paper_structure(lines, p):
    clean = normalize('\n'.join(s for _, _, s in lines))
    if p.get('id') == 'nature-article':
        clean = [re.sub(r'(?i)^summary(?=\s*[:：]|$)', 'Abstract', line) for line in clean]
    return clean, split_paper(clean, p)


def audit(key, lines, files, main, items, refs, add, *, structure=None):
    p = key if isinstance(key, dict) else PROFILES[key]
    clean, (title, keywords, abstract, body, ended) = structure or paper_structure(lines, p)
    body_text = '\n'.join(body)
    kw_count = len([x for x in re.split('[,;，；]', keywords) if x.strip()]) if keywords else None
    # Only use the article body after the abstract for ordinary word limits.
    scope = p.get('scope')
    source = clean if scope == 'full' else list(body)
    if scope == 'brief':
        source.insert(0, abstract)
    text = text_size(source, scope, ended) if scope else None
    bullets = 0
    if p.get('bullets'):
        active = False
        for line in body:
            if heading(STRENGTHS, line):
                active = True
            elif active and any(heading(h, line) for h in HEADINGS):
                break
            elif active and re.match(r'^(?:[•*–-]|\\item\b)', line):
                bullets += 1
    stats = dict(bullets=bullets or None, title_words=words(title), title_chars=len(title) or None,
                 abstract=words(abstract) if ended else None, text=text, items=items or None,
                 refs=refs or None, keywords=kw_count)
    has_cite = re.search(r'\\\w*cite\w*\b|\[\d+[\d, –-]*\]|\([^()]*\b(?:19|20)\d{2}[a-z]?\)', abstract)
    checks = {
        'plain': not any(heading(h, abstract, True) for h in ['Background', 'Methods', 'Results', 'Conclusions']),
        'no_cite': not has_cite,
        'no_figure': not re.search(r'(?i)\\includegraphics|\\begin\{figure|\bfig(?:ure)?\.?\s*\d', abstract),
        'needs_abstract': bool(abstract),
        'trial': bool(re.search(r'(?i)\b(?:NCT|ISRCTN|ChiCTR[-A-Z]*|ACTRN|DRKS|UMIN|CTRI/)[ /0-9-]{5,}', abstract)),
        'cover': any(re.search(r'(?i)cover[ _-]?(?:letter|note)|投稿信|附信', f) for f in files if f != main),
        'care': any(re.search(r'(?i)(?<![a-z])CARE(?![a-z])', f) for f in files if f != main),
    }
    rows = []
    for field, label, expected in criteria(p):
        warning = ''
        if not clean and field not in ('care', 'cover'):
            warning, observed = '人工复核', '正文不可用'
        elif field in stats:
            n = stats[field]
            observed = f'{n:,}' if n is not None else '未可靠识别'
            if n is None:
                warning = '人工复核'
            elif field == 'keywords':
                if not p[field][0] <= n <= p[field][1]:
                    warning = '提示'
            elif field == 'abstract' and n < p.get('min_abstract', 0):
                warning = '提示'
            elif n > p[field]:
                warning = '提示'
                if field == 'abstract' and p.get('preferred'):
                    observed += '（超过上限）'
            elif field == 'abstract' and n > p.get('preferred', n):
                observed += '（超建议值，未超上限）'
                warning = '提示'
        elif field in ('parts', 'sections'):
            text = abstract if field == 'parts' else body_text
            if field == 'sections' and p.get('level') == 'directory':
                text = '\n'.join(clean)
            missing = [k for k in p[field] if not heading(k, text, field == 'parts')]
            observed = '未检出 ' + '、'.join(missing) if missing else '已识别全部栏目'
            if missing:
                warning = '人工复核'
            elif field == 'parts' and not ended:
                observed, warning = '摘要边界不明', '人工复核'
        else:
            negative = field in ('plain', 'no_cite', 'no_figure')
            if negative and (not abstract or not ended):
                observed, warning = '摘要边界不明', '人工复核'
            elif not checks[field]:
                observed, warning = ('发现疑似匹配' if negative else '未识别'), '人工复核'
            else:
                observed = '未见异常' if negative else '已识别'
        if warning:
            add('format.' + field, main, label, f'{label}（{expected}） · {observed}', warning)
        rows.append(dict(field=field, label=label, expected=expected, observed=observed,
                         status=warning or '未见异常'))
    return dict(profile=p, rows=rows)
