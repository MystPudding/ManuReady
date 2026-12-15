"""Manuscript-only signals and package inventory. Never echo identity values."""
import re
from io import BytesIO
from pathlib import PurePosixPath
from zipfile import ZipFile

from lxml import etree
from pypdf import PdfReader

from .formatting import normalize, text_size, words

ROLES = {
    'cover': ('投稿信', r'cover[ _-]*(?:letter|note)|投稿信|附信'),
    'title': ('独立标题页', r'title[ _-]*page|标题页|作者信息'),
    'response': ('逐条回复', r'\b(?:response|responses|rebuttal)\b|审稿回复|回复信|逐条回复'),
    'clean': ('清洁稿', r'\bclean\b|清洁稿|清稿|无痕稿'),
    'marked': ('标记稿', r'\b(?:marked|tracked|highlighted|redline|track changes)\b|标记稿|留痕稿|修订痕迹'),
    'checklist': ('报告规范清单', r'check[ _-]*list|报告清单|规范清单'),
    'supplement': ('补充材料', r'supplement|appendix|(?:table|fig(?:ure)?)[ _.-]*s\d|补充|附录'),
}
SECTIONS = {
    'funding': ('基金资助', r'funding(?: statement| information)?|financial support|sources? of funding|基金资助|资金支持|经费来源'),
    'ethics': ('伦理审批', r'ethics?(?:al)? (?:approval(?: and consent to participate)?|statement|declaration|review)|institutional review board statement|伦理(?:声明|审批|审查)'),
    'interest': ('利益冲突', r'(?:declaration of )?(?:conflicts? of interests?|competing interests?|conflicting interests)(?: statement)?|disclosures?|利益冲突(?:声明)?'),
    'consent': ('知情同意', r'informed consent(?: statement)?|consent to participate|知情同意(?:声明)?'),
    'data': ('数据可得性', r'data availability(?: statement)?|availability of data and materials|data sharing statement|数据(?:可得性|可用性|共享)(?:声明)?'),
    'authors': ('作者贡献', r"author(?:s'?|’s)? contributions?(?: statement)?|credit authorship contribution statement|作者贡献"),
}
SECTION_RX = {k: re.compile(r'^(?:' + pattern + r')\s*(?:[:：]\s*(.*)|$)', re.I)
              for k, (_, pattern) in SECTIONS.items()}
IDENTITY = {
    'email': ('邮箱地址', re.compile(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')),
    'orcid': ('ORCID', re.compile(r'\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b', re.I)),
    'byline': ('作者信息标记', re.compile(r'^(?:authors?|author names?|institutions?|作者名单|作者姓名|署名)\s*[:：]', re.I)),
    'contact': ('作者或通讯地址标记', re.compile(
        r'corresponding author|correspondence to|^affiliations?\s*[:：]|\\(?:author|affiliation)\s*\{|通讯作者|作者单位', re.I)),
}


def validate(raw):
    if raw is None:
        raw = {}
    if not isinstance(raw, dict) or set(raw) - {'stage', 'blind', 'required', 'declarations'}:
        raise ValueError('检查设置无效')
    stage, blind = raw.get('stage', 'initial'), raw.get('blind', False)
    if stage not in ('initial', 'revision') or type(blind) is not bool:
        raise ValueError('投稿阶段或匿名审稿设置无效')
    result = dict(stage=stage, blind=blind)
    for key, choices in [('required', ROLES), ('declarations', SECTIONS)]:
        default = ['response', 'clean', 'marked'] if key == 'required' and stage == 'revision' else []
        values = raw.get(key, default)
        if not isinstance(values, list) or any(not isinstance(v, str) or v not in choices for v in values):
            raise ValueError('需要核对的项目无效')
        result[key] = list(dict.fromkeys(values))
    return result


def matches(path, role):
    stem = PurePosixPath(path).stem.replace('_', ' ')
    suffix = PurePosixPath(path).suffix.lower()
    documents = ('.docx', '.tex', '.txt', '.pdf', '.md', '.rtf', '.doc')
    if role != 'supplement' and suffix not in documents:
        if role != 'checklist' or suffix not in ('.xls', '.xlsx'):
            return False
    if role in ('clean', 'marked', 'response') and re.search(
            r'(?i)\b(?:data(?:set)?|survey|outcomes?|analysis|rates?|fig(?:ure)?|table|supplement(?:ary)?)\b', stem):
        return False
    return bool(re.search(ROLES[role][1], stem, re.I))


def main_rank(path):
    stem = PurePosixPath(path).stem.lower()
    if stem in ('main', 'manuscript', '正文'):
        return 0
    if matches(path, 'clean'):
        return 1
    if any(matches(path, role) for role in ('cover', 'response', 'title', 'marked', 'checklist', 'supplement')):
        return 4
    return 2 if re.search(r'manuscript|正文|main text', stem) else 3


def declarations(lines, selected, main, add):
    rows = {}
    pending = None
    for name, loc, line in lines:
        if not line:
            continue
        for part in normalize(line):
            if re.fullmatch(r'(?:References|Bibliography|参考文献)[:：]?', part, re.I):
                return declaration_results(rows, selected, main, add)
            key = next((k for k, rx in SECTION_RX.items() if rx.match(part)), None)
            if key:
                if key not in rows or not rows[key][2]:
                    rows[key] = (name, loc, bool(SECTION_RX[key].match(part)[1]))
                pending = key
            elif pending:
                if not re.fullmatch(r'acknowledg[e]?ments?|declarations|appendix|references|discussion|methods|results|conclusions?', part, re.I):
                    f, place, _ = rows[pending]
                    rows[pending] = (f, place, True)
                pending = None
    return declaration_results(rows, selected, main, add)


def declaration_results(rows, selected, main, add):
    results = []
    for key, (label, _) in SECTIONS.items():
        name, loc, content = rows.get(key, ('', '', False))
        state = '已定位' if content else '仅标题' if name else '未定位'
        if key in selected and not content:
            add('declaration.' + key, name or main, loc, f'{label} · {state}，请核查适用性与声明内容', '人工复核')
        results.append(dict(label=label, status=state, file=name, location=loc, required=key in selected))
    return results


def inventory(files, main, selected, add):
    rows = []
    for key, (label, _) in ROLES.items():
        names = [name for name in files if (name != main or key in ('clean', 'marked')) and matches(name, key)]
        valid = [n for n in names if files[n] and (PurePosixPath(n).suffix.lower() not in
                 ('.txt', '.md', '.tex') or files[n].strip())]
        if key in selected and not valid:
            add('package.'+key, main, '', f'未按文件名识别到非空的{label}，请确认是否已单独提供', '人工复核')
        rows.append(dict(label=label, files=names, required=key in selected,
                         status='已匹配' if valid else '空文件' if names else '未匹配'))
    return rows


def metadata(name, data, flag):
    ext = PurePosixPath(name).suffix.lower()
    try:
        if ext == '.docx':
            with ZipFile(BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > 200_000_000:
                    raise ValueError('oversize')
                for part in z.namelist():
                    if not re.fullmatch(r'docProps/(core|app)\.xml|word/(document|comments|header\d+|footer\d+)\.xml', part):
                        continue
                    root = etree.fromstring(z.read(part), parser=etree.XMLParser(resolve_entities=False, no_network=True))
                    if part.startswith('docProps/'):
                        for tag, label in [('creator','作者'), ('lastModifiedBy','最后保存者'), ('Company','单位'), ('Manager','管理者')]:
                            if any((e.text or '').strip() for e in root.iter('{*}'+tag)):
                                flag('properties', name, part, 'Word 属性含'+label+'字段')
                    elif 'comments' in part and any(True for _ in root.iter('{*}comment')):
                        flag('comments', name, part, '存在批注，可能保留审阅者身份')
                    elif part == 'word/document.xml':
                        if any(True for tag in ('ins', 'del', 'moveFrom', 'moveTo') for _ in root.iter('{*}'+tag)):
                            flag('revisions', name, part, '存在修订记录，请核查修订者信息')
                    else:
                        text = ''.join(e.text or '' for e in root.iter('{*}t'))
                        if any(rx.search(text) for _, rx in IDENTITY.values()):
                            flag('margin', name, part, '页眉或页脚含联系方式或作者标记')
                if 'docProps/custom.xml' in z.namelist():
                    flag('custom', name, 'Word 自定义属性', '自定义属性可能包含身份信息')
                if any(b'mailto:' in z.read(f).lower() for f in z.namelist() if f.endswith('.rels')):
                    flag('mailto', name, 'Word 超链接', '文档含电子邮件链接')
        elif ext == '.pdf':
            pdf = PdfReader(BytesIO(data))
            if (pdf.metadata or {}).get('/Author'):
                flag('properties', name, 'PDF 属性', '文档属性含作者字段')
            if pdf.xmp_metadata and pdf.xmp_metadata.dc_creator:
                flag('xmp', name, 'PDF XMP', '嵌入元数据含创作者')
            for index, page in enumerate(pdf.pages,1):
                if any(item.get_object().get('/T') for item in (page.get('/Annots') or [])):
                    flag('annotation', name, f'第 {index} 页', 'PDF 批注含署名字段')
                    break
    except Exception:
        flag('unreadable', name, '文档属性', '匿名信息未能完整读取，请手动检查')


def blind_review(lines, files, main, add):
    seen = set()
    def flag(code, name, loc, message):
        if (code, name, message) not in seen:
            add('blind.'+code, name, loc, message, '人工复核')
            seen.add((code, name, message))
    for name, loc, line in lines:
        for key, (label, rx) in IDENTITY.items():
            if rx.search(line):
                flag(key, name, loc, '正文含'+label+'，请确认是否暴露身份')
    if main:
        metadata(main, files[main], flag)
    if not any(text.strip() for _, _, text in lines):
        flag('empty', main, '', '未取得可核查的正文，不能判断匿名情况')
    return len(seen)


def overview(lines, files, main, items, refs, structure, settings, add):
    _, (title, _, abstract, body, ended) = structure
    stats = dict(title_chars=len(title) or None, title_words=words(title),
                 abstract=words(abstract) if ended else None, text=text_size(body, 'body', ended),
                 items=items or None, refs=refs or None)
    return dict(settings=settings, stats=stats,
                materials=inventory(files, main, settings['required'], add),
                declarations=declarations(lines, settings['declarations'], main, add),
                identity=blind_review(lines, files, main, add) if settings['blind'] else None)
