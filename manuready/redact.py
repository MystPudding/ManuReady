"""Produce a new review copy. Never overwrite a supplied document."""
from io import BytesIO
import re
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import PurePosixPath
from urllib.parse import unquote
from lxml import etree
from .workflow import IDENTITY

MASK = '[Anonymous]'


def anonymize(name, data, terms):
    if not isinstance(terms, list) or len(terms) > 50 or any(
            not isinstance(t, str) or not 1 < len(t.strip()) <= 120 for t in terms):
        raise ValueError('每行填写 2 至 120 个字符，最多 50 项')
    patterns = [IDENTITY[k][1].pattern for k in ('email','orcid')]
    patterns += [re.escape(t.strip()) for t in sorted(terms, key=len, reverse=True)]
    pattern = re.compile('|'.join(patterns), re.I)
    suffix = PurePosixPath(name).suffix.lower()
    if suffix in ('.txt', '.md', '.tex'):
        return pattern.sub(MASK, data.decode('utf-8-sig')).encode('utf8')
    if suffix != '.docx':
        raise ValueError('请使用 DOCX 或 UTF-8 的 TXT、MD、TEX 文件')
    target = BytesIO()
    with ZipFile(BytesIO(data)) as doc, ZipFile(target, 'w', ZIP_DEFLATED) as out:
        if sum(i.file_size for i in doc.infolist()) > 200000000 or len(set(doc.namelist())) != len(doc.namelist()):
            raise ValueError('文档过大或包含重复的文件部件')
        if 'word/document.xml' not in doc.namelist():
            raise ValueError('未找到 Word 正文')
        for path in doc.namelist():
            if re.search(r'(?i)vbaproject|_xmlsignatures|encryptedpackage', path):
                raise ValueError('不处理含宏、签名或加密部件的文档')
            raw = doc.read(path)
            if path.startswith('docProps/thumbnail'):
                continue
            if not path.endswith(('.xml', '.rels')):
                out.writestr(path, raw)
                continue
            root = etree.fromstring(raw, parser=etree.XMLParser(resolve_entities=False, no_network=True))
            if root.getroottree().docinfo.doctype:
                raise ValueError('不支持带 DTD 的文件')
            if path.startswith('docProps/'):
                for element in list(root):
                    if path == 'docProps/custom.xml' or etree.QName(element).localname in (
                            'creator','lastModifiedBy','Company','Manager','title','subject',
                            'description','keywords','identifier','lastPrinted','created','modified'):
                        root.remove(element)
            if path.endswith('.rels') or path == '[Content_Types].xml':
                for element in list(root):
                    dest = element.get('Target', element.get('PartName',''))
                    if 'docProps/thumbnail' in dest:
                        root.remove(element)
                    elif element.get('TargetMode') == 'External' and (
                            dest.lower().startswith(('mailto:', 'file:')) or pattern.search(unquote(dest))):
                        element.set('Target','about:blank')
            if path.startswith('word/'):
                for para in root.iter('{*}p'):
                    # Preserve unaffected text and formatting when a match spans runs.
                    runs = [e for e in para.iter() if isinstance(e.tag, str) and
                            etree.QName(e).localname in ('t','delText','instrText','delInstrText') and e.text]
                    text = ''.join(e.text for e in runs)
                    offsets, pos = [], 0
                    for e in runs:
                        offsets.append((e, pos, pos+len(e.text)))
                        pos += len(e.text)
                    for match in reversed(list(pattern.finditer(text))):
                        a, b = match.span()
                        for e, start, end in offsets:
                            if end <= a or start >= b:
                                continue
                            e.text = e.text[:max(a-start, 0)] + (MASK if start <= a else '') + e.text[b-start:]
            for element in root.iter():
                if not isinstance(element.tag, str):
                    continue
                tag = etree.QName(element).localname
                if tag in ('commentRangeStart','commentRangeEnd','commentReference','comment','commentEx',
                           'commentId','commentExtensible','person') and path.startswith('word/') and element is not root:
                    element.getparent().remove(element)
                    continue
                for key, value in element.attrib.items():
                    if etree.QName(key).localname in ('author','initials','userId','providerId'):
                        element.set(key, 'Anonymous')
                    elif etree.QName(key).localname in ('descr','title','tooltip','instr'):
                        element.set(key, pattern.sub(MASK, value))
                if element.text and (path.startswith(('customXml/','docProps/')) or
                                     (path.startswith('word/') and tag in ('t','delText','instrText','delInstrText'))):
                    if MASK not in element.text:
                        element.text = pattern.sub(MASK, element.text)
            out.writestr(path, etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True))
    return target.getvalue()
