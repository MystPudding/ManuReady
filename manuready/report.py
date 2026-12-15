import json
from collections import Counter
from html import escape
from pathlib import Path


def dashboard(data, counts):
    settings = data['settings']
    stage = '返修投稿' if settings['stage'] == 'revision' else '初次投稿'
    identity = data['identity']
    blind = '匿名检查未启用' if identity is None else f'匿名风险线索 {int(identity)} 项'
    result = [f'<div class="summary-strip"><div class="overview-title"><strong>{stage}</strong>'
              f'<span>{blind}</span></div><div class="metrics">']
    for key, label in [('title_words', '标题词数'), ('title_chars', '标题字符'), ('abstract', '摘要词数'),
                       ('text', '正文词数'), ('items', '主图表'), ('refs', '参考文献')]:
        value = data['stats'][key]
        value = f'{value:,}' if value is not None else '—'
        result.append(f'<div><small>{label}</small><strong>{value}</strong></div>')
    result.append('</div><div class="counts">')
    for level, color in [('错误', 'red'), ('提示', 'amber'), ('人工复核', 'blue')]:
        result.append(f'<span class="{color}">{level}　{counts[level]}</span>')
    result.append('</div></div><p class="count-note">英文词数为估算值，正文按常规口径统计。'
                  '“—”表示未可靠识别。若期刊另有计数要求，请以策略表为准。</p>')
    rows = data['materials'] + data['declarations']
    selected = [r for r in rows if r['required']]
    pending = sum(r['status'] not in ('已匹配', '已定位') for r in selected)
    message = f'已选 {len(selected)} 项 · 待核对 {pending} 项' if selected else '查看识别结果'
    result.append(f'<details class="inventory"><summary>材料与声明　<small>{message}</small></summary>'
                  '<p>材料按文件名及文件大小匹配，声明按标题与相邻文字定位。内容是否完整、是否适用仍需人工确认。</p>'
                  '<div class="table-scroll"><table><tr><th>项目</th><th>要求</th><th>识别结果</th><th>位置</th></tr>')
    for row in rows:
        location = '、'.join(row['files']) if 'files' in row else ' '.join([row['file'], row['location']]).strip()
        label = '必查' if row['required'] else '可选'
        color = 'amber' if row['required'] and row['status'] not in ('已匹配', '已定位') else ''
        result.append(f'<tr><td>{escape(row["label"])}</td><td>{label}</td>'
                      f'<td class="{color}">{escape(row["status"])}</td><td>{escape(location or "—")}</td></tr>')
    result.append('</table></div>')
    if data['companions']:
        result.append('<p>按文件名识别为配套文件，未纳入正文与引用比对　' +
                      escape('、'.join(data['companions'])) + '</p>')
    if identity is not None:
        result.append('<p>匿名检查仅覆盖正文中的部分身份标记和主文档常见属性。请另查图片、附件、文件名和修订记录。</p>')
    result.append('</details><p id="noMatches" hidden>没有符合条件的发现，请更换关键词或筛选项。</p>')
    return ''.join(result)


def matrix(labels, rows):
    return ('<div class="table-scroll"><table><tr>' + ''.join('<th>'+escape(x)+'</th>' for x in labels) +
            '</tr>' + ''.join('<tr>'+''.join('<td>'+escape(str(x))+'</td>' for x in row)+'</tr>'
                             for row in rows)+'</table></div>')


def render(result):
    counts = Counter(i['level'] for i in result['issues'])
    page = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>ManuReady · 投稿检查报告</title><style>',
            Path(__file__).with_name('style.css').read_text(encoding='utf8'),
            '</style><body><main class="report"><small>ManuReady　/　投稿检查报告</small>',
            f'<h1>{escape(result["main"] or "文件检查")}</h1>',
            f'<p>{escape(result["rules"]["name"])} · {len(result["files"])} 份文件</p>']
    if result.get('overview'):
        page.append(dashboard(result['overview'], counts))
    if result.get('journal'):
        page.append(strategy(result['journal']))
    if result.get('standard'):
        review = result['standard']
        count = sum(r['decision'] != '待核对' for r in review['rows'])
        page.append('<details class="standard"><summary>' + escape(review['name']) +
                    f'　已复核 {count} / {len(review["rows"])} 项</summary>'
                    '<p>候选位置来自关键词匹配，请结合研究设计逐项判断。待核对项不计入错误。</p>')
        page.append(matrix(['条目','候选位置','作者复核'],
                     [(r['number']+' '+r['label'], ' ｜ '.join(r['hits']) or '未定位',r['decision']) for r in review['rows']]))
        page.append('<p>'+escape(review['url'])+'</p></details>')
    if result.get('doi'):
        page.append('<details class="doi" open><summary>Crossref · DOI 核对　'+str(len(result['doi']))+' 条</summary>'
                    '<p>登记信息与引文相似度仅供核对。未收录的 DOI 可能由其他机构登记。</p>')
        page.append(matrix(['文献与位置','元数据','结果'],
                     [(r['doi']+' · '+r['file']+' '+r['location'],
                       ' · '.join(filter(None,[r.get('title'),r.get('author'),r.get('journal'),'/'.join(r.get('years',[]))])) or '—',
                       r['state']+' '+r.get('comparison','')+' '+r.get('checked','')[:10]) for r in result['doi']]))
        page.append('</details>')
    for level, color in [('错误', 'red'), ('提示', 'amber'), ('人工复核', 'blue')]:
        page.append(f'<details open class="issue-group" data-level="{level}"><summary><span class="{color}">{level}　<b>{counts[level]}</b></span></summary>')
        for issue in result['issues']:
            if issue['level'] == level:
                page.append('<article data-code="' + escape(issue['code']) + '"><strong>' + escape(issue['message']) + '</strong><p>' +
                            escape('　'.join(issue[k] for k in ('file', 'location', 'code'))) + '</p></article>')
        page.append('</details>')
    if result['changes'] is not None:
        page.append(f'<details open><summary>版本差异　{len(result["changes"])} 个文件变动</summary>')
        for change in result['changes']:
            page.append('<article><strong>' + escape(change['state']+'　'+change['file']) + '</strong>')
            page.extend(f'<p>{escape(line)}</p>' for line in change['details'])
            page.append('</article>')
        page.append('</details>')
    page.append('<details open><summary>投稿文件清单</summary>')
    for f in result['files']:
        page.append('<article><strong>' + ('正文　' if f['main'] else '') + escape(f['file']) +
                    f'</strong><p>{f["bytes"]:,} 字节　{f["blocks"]} 个文本块<br>SHA-256　{escape(f["sha256"])}</p></article>')
    page.append('</details><details><summary>本次规则</summary><pre>' +
                escape(json.dumps(result['rules'], ensure_ascii=False, indent=2)) +
                '</pre></details><p>仅供投稿前辅助核对。图表、统计及文献依赖文本规则，请人工核对扫描页、图像、'
                '复杂排版和不同分析人群。报告可能含敏感文件名或修订原文，请妥善保存。</p></main></body></html>')
    return ''.join(page)


def strategy(review):
    p = review['profile']
    label = '出版商通则 · ' if p.get('level') == 'publisher' else ''
    html = ['<details open><summary>' + escape(p['journal'] + ' · ' + label + p['article']) + '</summary>',
            '<div class="table-scroll"><table><tr><th>检查项</th><th>核对标准</th><th>检测值或结果</th><th>状态</th></tr>']
    for row in review['rows']:
        color = {'提示': 'amber', '人工复核': 'blue'}.get(row['status'], '')
        html.append('<tr>' + ''.join('<td>' + escape(row[field]) + '</td>'
                                    for field in ['label', 'expected', 'observed']) +
                    f'<td class="{color}">' + escape(row['status']) + '</td></tr>')
    html.append('</table></div><p>人工核对 · ' + escape(p['note']) + '</p>'
                '<p>词数为英文文本估算。图表按正文题注去重，文献按未排除的文件识别。未见异常仅代表本次规则未触发。</p>'
                '<div class="sources">')
    if p.get('local_source'):
        source = p['local_source']
        html.append('<p>本地限额来源　'+escape(source['url'])+' · 抓取时间 '+escape(source['retrieved'])+'</p>')
    for i, url in enumerate(p['sources'], 1):
        if not url.startswith('https://'):
            continue
        html.append(f'<a href="{escape(url)}" target="_blank" rel="noreferrer noopener">官方指南 {i} ↗</a>')
    if p['sources']:
        html.append('<small>' + escape(p['verified']) + ' 核对</small>')
    html.append('</div></details>')
    return ''.join(html)
