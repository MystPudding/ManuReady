"""Local extractors. Never compile TeX, evaluate formulas or follow embedded links."""
import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook
from pypdf import PdfReader
import xlrd

BOOKS = {'.xlsx', '.xlsm', '.xls'}
PAPERS = {'.docx', '.pdf', '.tex', '.txt', '.md'}
IMAGES = {'.png', '.jpg', '.jpeg', '.tiff', '.tif', '.eps', '.svg'}
PRIVACY = re.compile(
    r'姓名|住址|电话|手机|病历号|身份证|出生日期|邮箱|住院号|微信|'
    r'\b(?:name|full name|first name|last name|patient id|mrn|phone|mobile|'
    r'address|e-?mail|dob|date of birth|ssn)\b', re.I)
IDENTIFIER = re.compile(
    r'[\w.+-]+@[\w.-]+\.\w+|(?<!\d)(?:1[3-9]\d{9}|\d{17}[\dxX])(?!\d)')


def walk_files(paths, exclude=()):
    files = {}
    for path in map(Path, paths):
        if path.is_symlink() or not path.exists():
            raise ValueError(f'路径无效或为符号链接 {path}')
        for f in sorted(path.rglob('*')) if path.is_dir() else [path]:
            if f.is_symlink() or not f.is_file() or f.resolve() in exclude:
                continue
            key = f.relative_to(path).as_posix() if path.is_dir() else f.name
            if key in files:
                raise ValueError(f'相对路径冲突 {key}')
            files[key] = f.read_bytes()
    if not files:
        raise ValueError('没有可检查的文件')
    return files


def sheets(data, ext):
    if ext == '.xls':
        book = xlrd.open_workbook(file_contents=data)
        for sheet in book.sheets():
            yield sheet.name, (sheet.row_values(i) for i in range(sheet.nrows))
    else:
        book = load_workbook(BytesIO(data), read_only=True, keep_links=False)
        try:
            for sheet in book:
                sheet.reset_dimensions()
                yield sheet.title, sheet.values
        finally:
            book.close()


def inspect_sheet(title, rows, rules, emit):
    rows = iter(rows)
    header = [str(v or '').strip() for v in next(rows, [])]
    yield f'{title} 第1行', ' | '.join(header)
    if not any(header):
        emit('sheet.header', title, '首行无有效字段名', '人工复核')
    for field in rules['required_fields']:
        if field not in header:
            emit('sheet.required', title, f'缺少必填字段 {field}', '错误')
    for i, name in enumerate(header):
        if not name or header.count(name) > 1:
            emit('sheet.header', f'{title} 第{i+1}列', '字段名为空或重复')
    sensitive = {i for i, name in enumerate(header)
                 if PRIVACY.search(name.replace('_', ' ')) or
                 name.casefold() in [f.casefold() for f in rules['private_fields']]}
    keys = set(rules['unique_fields'])
    seen, duplicates, blanks, formulas = {}, {}, {}, []
    for num, raw in enumerate(rows, 2):
        values = [str(v).strip() if v is not None else '' for v in raw]
        if not any(values):
            continue
        values += [''] * (len(header) - len(values))
        for i, value in enumerate(values):
            if IDENTIFIER.search(value):
                sensitive.add(i)
            if value.startswith('='):
                formulas.append(num)
            if not value:
                blanks.setdefault(i, []).append(num)
            elif i >= len(header):
                if i not in seen:
                    emit('sheet.header', f'{title} 第{i+1}列', '数据列缺少字段名')
                    seen[i] = num
            elif header[i] in keys:
                record(seen, duplicates, i, value, num)
        record(seen, duplicates, -1, tuple(values), num)
        yield f'{title} 第{num}行', ' | '.join(
            f'{name}={v}' for name, v in zip(header, values) if v)
    for i in sorted(sensitive):
        emit('sheet.privacy', f'{title} 第{i+1}列', '可能含个人标识，请核查脱敏', '人工复核')
    if formulas:
        emit('sheet.formula', title, '含公式，未计算其结果', '人工复核')
    for group, code, desc in [(blanks, 'null', '空值'), (duplicates, 'duplicate', '重复')]:
        for i, nums in group.items():
            col = '整行' if i == -1 else f'第{i+1}列'
            loc = ', '.join(map(str, sorted(set(nums))[:8]))
            emit('sheet.' + code, f'{title} {col}', f'{desc}，涉及行号（最多 8 个） {loc}')


def record(seen, duplicates, column, value, num):
    first = seen.setdefault((column, value), num)
    if first != num:
        duplicates.setdefault(column, []).extend((first, num))


def extract(name, data, rules, emit):
    ext = Path(name).suffix.lower()
    if ext in {'.docx', '.xlsx', '.xlsm'}:
        with ZipFile(BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > 200_000_000:
                raise ValueError('archive too large')
    if ext in BOOKS:
        for title, rows in sheets(data, ext):
            yield title, title
            yield from inspect_sheet(title, rows, rules, emit)
        return
    if ext == '.docx':
        doc = Document(BytesIO(data))
        if re.search(r'<w:(?:del|ins|drawing)\b', doc.element.xml):
            emit('word.objects', '', '含修订或图形对象，请核查未提取内容', '人工复核')
        for i, part in enumerate(doc.iter_inner_content(), 1):
            if isinstance(part, Paragraph):
                title = part.style and part.style.name == 'Title' and i == 1
                yield f'段块 {i}', ('Title: ' if title else '') + part.text
            else:
                headers = []
                for j, row in enumerate(part.rows, 1):
                    values = [c.text.strip() for c in row.cells]
                    if j == 1:
                        headers = values
                    elif len(headers) == len(values):
                        values = [f'{h}={v}' if h else v for h, v in zip(headers, values)]
                    yield f'段块 {i} 行 {j}', ' | '.join(values)
    elif ext == '.pdf':
        for i, page in enumerate(PdfReader(BytesIO(data)).pages, 1):
            text = page.extract_text() or ''
            if not text.strip():
                emit('pdf.scan', f'第{i}页', '无可提取文本，请人工阅读或 OCR', '人工复核')
            for j, line in enumerate(text.splitlines(), 1):
                yield f'第{i}页 行{j}', line
    elif ext in PAPERS | {'.bib', '.bbl', '.sty', '.cls'}:
        first = True
        for i, line in enumerate(data.decode('utf-8-sig').splitlines(), 1):
            if first and line.strip():
                first = False
                if ext == '.md' and (m := re.fullmatch(r'#\s+(.+?)\s*#*', line.strip())):
                    if not re.match(r'(?i)(?:title|abstract|introduction|references|bibliography)\b|参考文献', m[1]):
                        line = 'Title: ' + m[1]
            if ext in {'.tex', '.sty', '.cls'}:
                line = re.split(r'(?<!\\)%', line)[0].replace(r'\%', '%')
            yield f'L{i}', line
    elif ext not in IMAGES:
        emit('file.unsupported', '', '格式未解析，已列入清单', '人工复核')
    else:
        emit('file.image', '', '仅核对文件名与依赖，请复核图中内容', '人工复核')
