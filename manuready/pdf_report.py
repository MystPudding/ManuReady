"""Local A4 report with embedded TrueType subsets and repeating section headers."""
from collections import Counter
from datetime import datetime
from io import BytesIO
from pathlib import Path
import os
from threading import Lock
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

LOCK = Lock()
INK, BLUE, GRAY = '#182c47', '#125fcd', '#536781'
W = A4[0]-88


def fonts():
    if 'MR' in pdfmetrics.getRegisteredFontNames():
        return
    root = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
    font = os.getenv('MANUREADY_FONT') or next((str(root/n) for n in ('msyh.ttc','simsun.ttc','simhei.ttf')
                                               if (root/n).exists()), None)
    if not font:
        raise ValueError('未找到中文字体，请通过 MANUREADY_FONT 指定支持中文的 TrueType 字体')
    pdfmetrics.registerFont(TTFont('MR', font))
    bold = root / 'msyhbd.ttc'
    pdfmetrics.registerFont(TTFont('MRB', str(bold) if bold.exists() else font))


def page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor(BLUE))
    canvas.roundRect(44, 789, 22, 22, 6, fill=1, stroke=0)
    canvas.setStrokeColor(colors.white)
    canvas.setLineWidth(2)
    canvas.lines([(49,800,54,795),(54,795,62,805)])
    canvas.setFont('Helvetica-Bold', 13)
    canvas.setFillColor(colors.HexColor(INK))
    canvas.drawString(74, 796, 'ManuReady')
    canvas.setFillColor(colors.HexColor(GRAY))
    canvas.setFont('MR', 9)
    canvas.drawRightString(A4[0]-44, 796, '投稿预检报告    /    '+doc.stamp)
    canvas.setLineWidth(.5)
    canvas.setStrokeColor(colors.HexColor('#d7e2f1'))
    canvas.line(44, 778, A4[0]-44, 778)
    canvas.line(44, 49, A4[0]-44, 49)
    canvas.drawString(44, 31, '仅供作者复核    ·    报告可能包含未发表内容，请妥善保存')
    canvas.drawRightString(A4[0]-44, 31, '第 %02d 页' % doc.page)
    canvas.restoreState()


def pdf(result):
    with LOCK:
        fonts()
        stream = BytesIO()
        doc = SimpleDocTemplate(stream, pagesize=A4, leftMargin=38,rightMargin=38,topMargin=75,bottomMargin=58,
                                title='ManuReady 投稿预检报告', author='ManuReady')
        doc.stamp = result.get('checked_at', datetime.now().isoformat(timespec='minutes'))[:16].replace('T',' ')
        story = []

        def p(value, size=9, color=INK, bold=False, **kwargs):
            style = ParagraphStyle('cell', fontName='MRB' if bold else 'MR', textColor=colors.HexColor(color),
                                   fontSize=size, leading=size*1.55, wordWrap='CJK', **kwargs)
            return Paragraph(escape(str(value or '—')).replace('\n','<br/>'), style)

        def section(text):
            story.append(CondPageBreak(145))
            story.append(p(text, 13, INK, True, spaceBefore=14, spaceAfter=7))

        def grid(titles, rows, ratios):
            data = [[p(v, 9, BLUE, True) for v in titles]]
            for row in rows:
                data.append([p(v, 9, INK if i == 0 else GRAY) for i,v in enumerate(row)])
            table = Table(data, colWidths=[W*r for r in ratios], repeatRows=1, splitInRow=1, hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9f2ff')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f8fc')]),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),
                ('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),8)]))
            story.append(table)
        o = result['overview']
        counts = Counter(r['level'] for r in result['issues'])
        stage = '返修投稿' if o['settings']['stage']=='revision' else '初次投稿'
        story.extend([p(stage+'   /   '+result['rules']['name'],10,BLUE,True),Spacer(1,5),
                      p(result['main'] or '附件检查',18,INK,True),Spacer(1,12)])
        cards = Table([[p(k,10,GRAY) for k in ('错误','提示','人工复核','文件总数')],
                       [p(str(v),20,c,True) for v,c in zip([counts['错误'],counts['提示'],counts['人工复核'],len(result['files'])],
                                                          ['#c32f3e','#995900',BLUE,INK])]],colWidths=[W/4]*4)
        cards.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#f1f6fc')),
                                    ('LEFTPADDING',(0,0),(-1,-1),14),('TOPPADDING',(0,0),(-1,0),10),
                                    ('BOTTOMPADDING',(0,1),(-1,-1),9)]))
        story += [cards, Spacer(1,12)]
        grid(['标题词数','标题字符','摘要词数','正文词数','主图表','参考文献'],
             [[o['stats'][k] for k in ('title_words','title_chars','abstract','text','items','refs')]], [1/6]*6)
        story.append(p('英文词数为估算值，横线表示未可靠识别。'+
                       ('匿名检查未启用。' if o['identity'] is None else f'匿名风险线索 {o["identity"]} 项，须复核附件。'),9,GRAY,spaceBefore=6))
        if result.get('journal'):
            j = result['journal']
            section(j['profile']['journal']+' · '+j['profile']['article'])
            grid(['检查项','要求','实测','状态'], [[r[x] for x in ('label','expected','observed','status')]
                 for r in j['rows']], [.22,.31,.30,.17])
            story.append(p(j['profile']['note'],9,GRAY,spaceBefore=6))
            if j['profile'].get('local_source'):
                source = j['profile']['local_source']
                story.append(p(source['url']+' · '+source['retrieved'],8,GRAY,spaceBefore=4))
        for level in ('错误','提示','人工复核'):
            if counts[level]:
                section(f'{level}    /    {counts[level]} 项')
                grid(['问题与建议','位置与代码'],[[r['message'],r['file']+' '+r['location']+'\n'+r['code']]
                     for r in result['issues'] if r['level']==level],[.62,.38])
        section('材料与声明')
        grid(['项目','要求','状态','文件或位置'],[[r['label'],'必查' if r['required'] else '可选',r['status'],
             '、'.join(r['files']) if 'files' in r else (r['file']+' '+r['location']).strip()]
             for r in o['materials']+o['declarations']], [.24,.12,.16,.48])
        if o.get('companions'):
            story.append(p('正文比对已排除　'+'、'.join(o['companions']),9,GRAY,spaceBefore=6))
        check = result.get('standard')
        if check:
            section(check['name']+'    /    报告规范逐项复核')
            story.append(p('候选位置仅为检索线索。复核状态由使用者填写。  '+check['url'],9,GRAY,spaceAfter=6))
            grid(['条目','检索线索','作者复核'], [[r['number']+'  '+r['label'],'\n'.join(r['hits']) or '未定位',r['decision']]
                 for r in check['rows']], [.38,.44,.18])
        if result.get('doi'):
            section('Crossref    /    DOI 核对')
            grid(['引文与位置','登记信息','核对结果'],[[r['doi']+'\n'+r['file']+' '+r['location'],
                  r.get('title','')+'\n'+' · '.join(filter(None,[r.get('author'),r.get('journal'),'/'.join(r.get('years',[]))])),
                  r['state']+'\n'+r.get('comparison','')+'\n'+r.get('checked','')[:10]] for r in result['doi']], [.31,.42,.27])
        if result.get('changes'):
            section('版本变动')
            grid(['文件','内容'],[[r['state']+' '+r['file'],'\n'.join(r['details'])] for r in result['changes']],[.34,.66])
        section('文件清单')
        grid(['文件','字节数','SHA-256'],[[r['file'],str(r['bytes']),r['sha256']] for r in result['files']],[.35,.15,.5])
        doc.build(story,onFirstPage=page,onLaterPages=page)
        return stream.getvalue()
