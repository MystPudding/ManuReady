import base64
import json
import subprocess
import sys
import tempfile
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from docx import Document
from openpyxl import Workbook
from pypdf import PdfWriter

from manuready.core import run, rules_from
from manuready.readers import walk_files
from manuready.report import render
from manuready.web import Handler, TOKEN, unpack

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT/'examples'


def codes(result):
    return {i['code'] for i in result['issues']}


def as_bytes(doc):
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


class Checks(unittest.TestCase):
    def test_full_submission(self):
        result = run(walk_files([EX/'current']), 'main.tex', walk_files([EX/'previous']),
                     (EX/'journal.json').read_bytes())
        self.assertEqual(len(result['files']), 5)
        self.assertTrue(all(f['blocks'] for f in result['files']))
        self.assertEqual(codes(result), {
            'ref.identity', 'ref.uncited', 'ref.missing', 'figure.duplicate', 'figure.order',
            'figure.uncited', 'figure.missing', 'figure.repeat', 'metric.conflict',
            'sheet.duplicate', 'sheet.null', 'sheet.required', 'sheet.privacy', 'tex.dependency',
            'journal.file', 'journal.section', 'journal.references'})
        metrics = [i['message'] for i in result['issues'] if i['code'] == 'metric.conflict']
        self.assertEqual(len(metrics), 4)
        for message in metrics:
            for source in ('main.tex', 'summary.pdf', 'appendix.docx', 'Table S1.xlsx'):
                self.assertIn(source, message)
        changes = {item['file']: item for item in result['changes']}
        self.assertEqual(changes['notes.txt']['state'], '删除')
        self.assertIn('105', changes['main.tex']['details'][0])
        self.assertIn('120', changes['main.tex']['details'][0])
        self.assertEqual(changes['refs.bib']['state'], '新增')
        self.assertNotIn('demo@example', render(result))
        self.assertNotIn('demo@example', json.dumps(result))

    def test_clean_docx(self):
        doc = Document()
        for line in ['See Figures 1–2 and Supplementary Table 1 [1, 2].',
                     'See Figure 1 again.', 'Figure 1. Recruitment', 'Figure 2. Follow-up',
                     'References', '[1] Synthetic Study Alpha', '[2] Synthetic Study Beta']:
            doc.add_paragraph(line)
        result = run({'main.docx': as_bytes(doc), 'Table S1.xlsx':
                      (EX/'current/supplement/Table S1.xlsx').read_bytes()}, 'main.docx')
        self.assertTrue(all(c.startswith('sheet.') for c in codes(result)), result)

    def test_clean_tex(self):
        files = {
            'main.tex': br'''% \input{missing}
See \ref{fig1} and \cite{a}.
\input{parts/results}
\bibliography{refs}''',
            'parts/results.tex': br'''\section{Results}
\begin{figure}\caption{A}\label{fig1}\end{figure}''',
            'refs.bib': b'@article{a,title={A synthetic example}}'}
        result = run(files, 'main.tex', files, '{"required_sections":["Results"]}')
        self.assertFalse(result['issues'], result)
        self.assertEqual(result['changes'], [])

    def test_tex_dependencies(self):
        result = run({'a.tex': br'''\input{b}
\includegraphics[width=2cm]{plot}
\ref{missing}\label{same}''', 'b.tex': br'\input{a}\label{same}'}, 'a.tex')
        self.assertTrue({'tex.dependency','tex.reference','tex.cycle','tex.label'} <= codes(result))

    def test_chinese_numbering(self):
        result = run({'正文.txt': '参见图1、图2及补充表1，文献[1-3]。\n图1：流程\n图2：结果\n参考文献\n1. A\n3. B'.encode(),
                      '补充表1.xlsx': as_bytes(Workbook())}, '正文.txt')
        self.assertIn('ref.missing', codes(result))
        self.assertFalse(any(k.startswith('figure.') for k in codes(result)))

    def test_supplement_self_reference(self):
        result = run({'main.txt': b'No figures', 'sup.txt': b'See Table S1.\nTable S1. Example'}, 'main.txt')
        self.assertIn('figure.uncited', codes(result))

    def test_metric_equivalence(self):
        result = run({'a.txt': '样本量为120，病例数48，P＝0.030，HR=1.0'.encode(),
                      'b.txt': b'120 subjects, n=120, 48 cases, P = .03, HR=1'}, 'a.txt')
        self.assertNotIn('metric.conflict', codes(result))

    def test_metric_inequality_and_ci(self):
        result = run({'a.txt': b'P<.05, 95% CI (0.6-1.2)',
                      'b.txt': b'P=.05, 95% CI (0.6-1.3)'}, 'a.txt')
        self.assertEqual(sum(i['code']=='metric.conflict' for i in result['issues']), 2)

    def test_word_table(self):
        doc = Document()
        table = doc.add_table(rows=2, cols=2)
        for i, values in enumerate([['N', 'P'], ['20', '.04']]):
            for j, value in enumerate(values):
                table.cell(i, j).text = value
        result = run({'a.docx': as_bytes(doc), 'b.txt': b'21 cases P=.05'}, 'a.docx')
        self.assertEqual(sum(i['code']=='metric.conflict' for i in result['issues']), 2)

    def test_sheet_number(self):
        book = Workbook()
        book.active.title = 'Table S3'
        result = run({'Table S1.xlsx': as_bytes(book), 'a.txt': b'See Table S1.'})
        self.assertTrue({'figure.sheet','figure.gap','figure.uncited'} <= codes(result))

    def test_privacy_and_formula(self):
        book = Workbook()
        sheet = book.active
        sheet.append(['id', 'id', '姓名', 'code', 'result'])
        sheet.append([0, 2, 'Test', '13800000000', '=1+1'])
        result = run({'a.xlsx': as_bytes(book)})
        self.assertTrue({'sheet.privacy','sheet.formula','sheet.header'} <= codes(result))
        self.assertNotIn('sheet.null', codes(result))
        self.assertNotIn('13800000000', render(result))

    def test_failures_and_escape(self):
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        pdf = BytesIO()
        writer.write(pdf)
        result = run({'scan.pdf': pdf.getvalue(), 'broken.docx': b'bad',
                      '<script>.doc': b'old', 'x.tex': b'\xff'},'scan.pdf')
        self.assertTrue({'pdf.scan','file.unsupported','file.parse'} <= codes(result))
        self.assertNotIn('<script>', render(result))
        self.assertIn('&lt;script&gt;', render(result))

    def test_rules(self):
        for raw in ('{"foo":1}', '{"max_references":-1}', '{"private_fields":[0]}', '[]'):
            with self.assertRaises(ValueError):
                rules_from(raw)
        result = run({'a.txt': b'a'*1048577}, raw_rules='{"max_file_mb":1}')
        self.assertIn('journal.size', codes(result))

    def test_web_optional_rules(self):
        doc = Document()
        doc.add_paragraph('A manuscript without a template.')
        encoded = base64.b64encode(as_bytes(doc)).decode('ascii')
        upload = dict(files=[['paper.docx', encoded]], main='paper.docx', old=[])
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = Thread(target=server.serve_forever, args=(0.05,))
            thread.start()
            try:
                for options, expected in [
                    (dict(profile=''), '通用医学期刊'),
                    (dict(profile='nm-article'), 'Nature Medicine'),
                    (dict(profile='', rules='{"name":"Custom"}'), 'Custom'),
                ]:
                    with self.subTest(options=options):
                        conn = HTTPConnection(*server.server_address, timeout=5)
                        try:
                            conn.request('POST', '/check', json.dumps(upload | options),
                                         {'X-ManuReady': TOKEN, 'Content-Type': 'application/json'})
                            response = conn.getresponse()
                            body = response.read().decode()
                        finally:
                            conn.close()
                        self.assertEqual(response.status, 200, body)
                        report = json.loads(body)
                        self.assertEqual(report['result']['rules']['name'], expected)
                        self.assertGreater(report['result']['files'][0]['blocks'], 0)
                        self.assertIn('paper.docx', report['html'])
            finally:
                server.shutdown()
                thread.join()

    def test_web_home_sponsor_links(self):
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = Thread(target=server.serve_forever, args=(0.05,))
            thread.start()
            try:
                conn = HTTPConnection(*server.server_address, timeout=5)
                try:
                    conn.request('GET', '/')
                    response = conn.getresponse()
                    html = response.read().decode('utf8')
                    csp = response.getheader('Content-Security-Policy', '')
                finally:
                    conn.close()
                self.assertEqual(response.status, 200)
                self.assertIn("default-src 'none'", csp)
                self.assertIn('href="https://www.patreon.com/cw/PuddingMyst" target="_blank" rel="noopener noreferrer">Support on Patreon</a>', html)
                self.assertIn('href="https://ifdian.net/a/MystPudding" target="_blank" rel="noopener noreferrer">在爱发电支持我</a>', html)
            finally:
                server.shutdown()
                thread.join()

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            unpack([('../a.txt', 'eA==')])
        with self.assertRaises(ValueError):
            run({}, None)
        with self.assertRaises(ValueError):
            walk_files([EX/'current/main.tex', EX/'previous/main.tex'])

    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            args = [sys.executable,'-m','manuready','check',str(EX/'current'),
                    '--main','main.tex','--out',folder,'--strict']
            proc = subprocess.run(args, cwd=ROOT, capture_output=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            result = json.loads((Path(folder)/'report.json').read_bytes())
            self.assertEqual((Path(folder)/'report.html').read_text(encoding='utf8'), render(result))


if __name__ == '__main__':
    unittest.main()
