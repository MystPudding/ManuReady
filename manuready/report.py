import json
from collections import Counter
from html import escape
from pathlib import Path


def render(result):
    counts = Counter(i['level'] for i in result['issues'])
    page = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>ManuReady · 投稿检查报告</title><style>',
            Path(__file__).with_name('style.css').read_text(encoding='utf8'),
            '</style><body><main class="report"><small>ManuReady　/　投稿检查报告</small>',
            f'<h1>{escape(result["main"] or "文件检查")}</h1>',
            f'<p>{escape(result["rules"]["name"])} · {len(result["files"])} 份文件</p>']
    if result.get('journal'):
        page.append(strategy(result['journal']))
    for level, color in [('错误', 'red'), ('提示', 'amber'), ('人工复核', 'blue')]:
        page.append(f'<details open class="issue-group" data-level="{level}"><summary><span class="{color}">{level}　{counts[level]}</span></summary>')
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
                    f'</strong><p>{f["bytes"]:,} 字节　{f["blocks"]} 个文本块<br>SHA-256　{f["sha256"]}</p></article>')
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
                '<p>词数为英文文本估算。图表按正文题注去重，文献按整包识别。未见异常仅代表本次规则未触发。</p>'
                '<div class="sources">')
    for i, url in enumerate(p['sources'], 1):
        html.append(f'<a href="{escape(url)}" target="_blank" rel="noreferrer noopener">官方指南 {i} ↗</a>')
    if p['sources']:
        html.append('<small>' + escape(p['verified']) + ' 核对</small>')
    html.append('</div></details>')
    return ''.join(html)
