"""The only outbound requests. No user-supplied hosts or manuscript text."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from lxml import html

from .guide import parse
from .journals import PROFILES

SOURCES = frozenset(u for p in PROFILES.values() for u in p['sources'] if u.startswith('https://'))
DOMAINS = {urlsplit(u).netloc for u in SOURCES}
DOI = re.compile(r'(?<![a-z0-9])10\.\d{4,9}/[-._;()/:a-z0-9+]{1,180}(?![-._;()/:a-z0-9+])', re.I)


class Redirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != 'https' or target.netloc not in DOMAINS or urlsplit(req.full_url).netloc not in DOMAINS:
            raise ValueError('官网重定向到未收录站点，请手动导入指南')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url, limit, timeout=10):
    request = Request(url, headers={'User-Agent': 'ManuReady/0.2.0 (local manuscript checker)',
                                    'Accept': 'application/json' if url.startswith('https://api.crossref.org/') else
                                    'text/html,application/pdf,application/xhtml+xml'})
    with build_opener(Redirect()).open(request, timeout=timeout) as response:
        content = response.read(limit+1)
        if len(content) > limit:
            raise ValueError('官网响应过大，请改为本地导入')
        return content, response.headers.get_content_type()


def extract_online(data, kind):
    if data.startswith(b'%PDF'):
        return parse(files={'guide.pdf': data})
    if kind not in ('text/html', 'application/xhtml+xml'):
        raise ValueError('暂不支持该页面类型，请粘贴原文')
    parser = html.HTMLParser(encoding='utf-8', no_network=True)
    doc = html.fromstring(data, parser=parser)
    for node in doc.xpath('//script|//style|//nav|//footer|//noscript|//svg|//form'):
        node.drop_tree()
    root = (doc.xpath('//main|//article') or [doc])[0]
    for br in root.xpath('.//br'):
        br.tail = '\n'+(br.tail or '')
    blocks, section = [], ''
    for node in root.xpath('.//p|.//li[not(.//p)]|.//tr|.//h2|.//h3|.//h4|.//dd'):
        value = ' '.join(' '.join(node.itertext()).split())
        if node.tag in ('h2','h3','h4'):
            section = value if re.fullmatch(r'(?i)abstract|main text|title|references', value) else ''
        elif section and re.match(r'(?i)^(?:not exceed|no more than|up to|maximum|limit|must not exceed|\d+ words)', value):
            value = section + ' · ' + value
        if value and value not in blocks[-3:]:
            blocks.append(value)
    if not blocks:
        blocks = root.text_content().splitlines()
    text = '\n'.join(blocks)
    if not text.strip() or len(text) > 150000:
        raise ValueError('官网页面无法完整解析，请粘贴目标稿型原文')
    return parse(text)


def fetch_guide(url):
    if not isinstance(url, str) or url not in SOURCES:
        raise ValueError('请选择内置官网来源')
    try:
        data, kind = download(url, 10*1024**2)
        rows = extract_online(data, kind)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError('无法读取官网，可能存在网络、访问限制或动态加载。请粘贴或导入指南。') from exc
    if not rows:
        raise ValueError('官网未提取到明确限额，已保留原规则。请按稿型粘贴原文。')
    return dict(url=url, retrieved=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                digest=sha256(data).hexdigest(), candidates=rows)


def bibliography(lines):
    """Find DOI strings in reference sections or bibliographies only."""
    result, active, citation = [], set(), {}
    for name, loc, line in lines:
        if name.lower().endswith(('.bib', '.bbl')) or re.match(
                r'(?i)^(?:#{1,6}\s*|\\section\*?\{)?(?:references|bibliography|参考文献)\s*[}:：]?\s*$', line):
            active.add(name)
        if re.match(r'(?i)^(?:#{1,6}\s*)?(?:appendix|supplementary material|figure legends|acknowledg[e]?ments)\s*$', line):
            active.discard(name)
        start = re.match(r'^(?:\[\d+\]|\d+[.)、]\s|\\bibitem|@\w+\s*[{(])', line)
        if name not in active and not start:
            continue
        if start or name not in citation:
            citation[name] = ''
        citation[name] = (citation[name]+' '+line)[-2400:]
        for match in DOI.finditer(line):
            doi = match[0].rstrip('.,;:').lower()
            while doi.endswith(')') and doi.count(')') > doi.count('('):
                doi = doi[:-1]
            if not doi.split('/', 1)[1]:
                continue
            result.append(dict(doi=doi, file=name, location=loc, citation=citation[name]))
            citation[name] = ''
    return result


def metadata(doi):
    if not isinstance(doi, str) or not DOI.fullmatch(doi):
        raise ValueError('DOI 格式无效')
    try:
        data, _ = download('https://api.crossref.org/works/'+quote(doi, safe='/'), 2*1024**2, 7)
        record = json.loads(data)['message']
        if record['DOI'].lower() != doi.lower():
            return {'state': '返回的 DOI 不一致'}
        years = {str(record.get(k, {}).get('date-parts', [[]])[0][0]) for k in
                 ('published', 'published-print', 'published-online', 'issued')
                 if (record.get(k, {}).get('date-parts') or [[]])[0]}
        def first(key):
            return re.sub('<[^>]+>', '', (record.get(key) or [''])[0])[:500]
        return dict(state='已登记', title=first('title'), journal=first('container-title'),
                    author=(record.get('author') or [{}])[0].get('family', '')[:120],
                    years=sorted(years))
    except HTTPError as exc:
        return {'state': {404: 'Crossref 未收录', 429: '请求受限，请稍后重试'}.get(exc.code, '服务暂不可用')}
    except (URLError, OSError, ValueError, KeyError, IndexError, AttributeError, TypeError):
        return {'state': '网络或记录异常'}


def compare(ref, info):
    # Citation text is discarded before the result leaves this function.
    row = {key: ref[key] for key in ('doi', 'file', 'location')}
    row.update(info)
    if info['state'] != '已登记':
        return row
    text = DOI.sub('', ref['citation']).lower()
    tokens = lambda s: set(re.findall(r'[^\W_]{3,}', s.lower()))
    words = tokens(info['title'])
    checks = []
    years = re.findall(r'\b(?:19|20)\d{2}\b', text)
    if years and info['years']:
        checks.append('年份相符' if set(years) & set(info['years']) else '年份存疑')
    if len(words) >= 4 and len(tokens(text)) >= 4:
        coverage = len(words & tokens(text))/len(words)
        checks.append('题名相近' if coverage >= .8 else '题名待核对')
    if info['author'] and len(text.strip()) > 15:
        checks.append('首作者匹配' if info['author'].casefold() in text.casefold() else '首作者待核对')
    row['comparison'] = ' · '.join(checks) or '引文信息不足'
    return row


def verify(refs):
    records = {}
    start = time.monotonic()
    for ref in refs:
        if ref['doi'] not in records:
            if len(records) >= 100 or time.monotonic()-start > 60:
                break
            if records:
                time.sleep(.25)
            records[ref['doi']] = metadata(ref['doi'])
            if records[ref['doi']]['state'] in ('请求受限，请稍后重试','网络或记录异常','服务暂不可用'):
                break
    return [compare(r, records.get(r['doi'], {'state': '本次未查询'})) for r in refs]
