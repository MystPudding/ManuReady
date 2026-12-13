"""Regenerate synthetic binary fixtures only. Requires reportlab."""
from pathlib import Path
from docx import Document
from openpyxl import Workbook
from reportlab.pdfgen.canvas import Canvas

base = Path(__file__).parent
current = base/'current'
supp = current/'supplement'
old = base/'previous'
(old/'supplement').mkdir(parents=True, exist_ok=True)
(old/'main.tex').write_text((current/'main.tex').read_text(encoding='utf8').replace('120','105')
                            .replace('0.03','0.05'), encoding='utf8')
(old/'notes.txt').write_text('Draft notes')
for folder, size in [(supp, 119), (old/'supplement', 105)]:
    book = Workbook()
    sheet = book.active
    sheet.title = 'Table S1'
    sheet.append(['ID', 'Group', 'Contact', 'N', 'Cases', 'P', 'HR'])
    sheet.append(['A01', 'Total', 'demo@example.invalid', size, 47, 0.04, 1.24])
    sheet.append(['A02', None, 'synthetic', 40, 10, 0.2, 1.1])
    sheet.append(['A02', None, 'synthetic', 40, 10, 0.2, 1.1])
    book.save(folder/'Table S1.xlsx')

doc = Document()
doc.add_heading('Synthetic appendix', 0)
doc.add_paragraph('Sample size: 120. Cases: 48. HR=1.25. P = 0.03.')
doc.add_paragraph('Table S2. Synthetic outcome')
doc.add_paragraph('Table S2. Duplicate caption')
doc.save(supp/'appendix.docx')
pdf = Canvas(str(supp/'summary.pdf'), invariant=True)
pdf.drawString(70, 720, 'Synthetic follow-up: N=120, cases=48, HR=1.25, P=0.03.')
pdf.showPage()
pdf.save()
