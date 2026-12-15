import unittest
from io import BytesIO

from docx import Document
from pypdf import PdfWriter

from manuready.core import run
from manuready.guide import parse, confirmed
from manuready.report import render
from manuready.workflow import validate


def codes(result):
    return {row['code'] for row in result['issues']}


def as_doc(document):
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


class GuideTests(unittest.TestCase):
    def test_bilingual_limits(self):
        text = ('Abstract: no more than 250 words. Main text up to 3,500 words.\n'
                '标题最多 120 字符；参考文献上限 40 条。图表合计不超过 6 项。\nTitle: 20 words')
        candidates = parse(text)
        self.assertEqual({item['key']: item['value'] for item in candidates},
                         dict(title_chars=120, refs=40, text=3500, abstract=250, items=6, title_words=20))
        self.assertEqual(candidates[0]['location'], '第 1 行')
        self.assertIn('250 words', candidates[0]['quote'])

    def test_skip_ambiguous(self):
        self.assertEqual(parse('At least 100 words in Abstract\nAbstract: 150–250 words\n'
                               'Title: minimum 80 characters\nTables and figures: 5 each\n'
                               'References published in the last 5 years.\n正文不少于 5 词。Abstract: 2.5 words'), [])
        rows = parse('Abstract: 250 words\nAbstract: 200 words')
        self.assertEqual([r['value'] for r in rows], [250, 200])

    def test_files(self):
        doc = Document()
        doc.add_paragraph('Abstract: up to 300 words')
        self.assertEqual(parse(files={'guide.docx': as_doc(doc)})[0]['value'], 300)
        for f in ({'bad.pdf': b''}, {'n.md': b'', 's.txt': b''}, {'exe.exe': b'x'}, {'z.txt': b' '}):
            with self.assertRaises(ValueError):
                parse(files=f)

    def test_confirm_and_escape(self):
        for limits in ({'abstract': False}, {'abc': 1}, {}, {'refs': -1}, {'text': 1000001}):
            with self.assertRaises(ValueError):
                confirmed({'name': 'Test', 'limits': limits})
        files = {'main.md': b'# First test report\n## Abstract\nOne two three\n## Introduction\nHello world'}
        guide = dict(name='<img src=x>', limits={'abstract': 2, 'text': 2, 'title_words': 2})
        result = run(files, guide=guide)
        self.assertEqual(result['overview']['stats']['text'], 2)
        self.assertIn('format.abstract', codes(result))
        self.assertIn('format.title_words', codes(result))
        self.assertNotIn('format.text', codes(result))
        self.assertNotIn('<img src=x>', render(result))
        self.assertIsNone(run(files)['journal'])


class WorkspaceTests(unittest.TestCase):
    def test_files_and_roles(self):
        files = {'A_response.txt': b'email: hidden@example.org\nReferences\n[1] Dummy',
                 'Clean manuscript.md': b'Abstract: okay\nIntroduction\nSee [1].\n## References\n[1] A study.',
                 'Marked.docx': b'', 'cover_letter.txt': b'   ', 'Title_Page.md': b'H.',
                 'Supplementary.xlsx': b'', 'clean_data.csv': b'abc'}
        result = run(files, settings=dict(stage='revision', blind=True))
        self.assertEqual(result['main'], 'Clean manuscript.md')
        self.assertEqual(result['overview']['identity'], 0)
        self.assertEqual(result['overview']['stats']['refs'], 1)
        self.assertNotIn('ref.duplicate', codes(result))
        self.assertNotIn('package.response', codes(result))
        self.assertIn('package.marked', codes(result))
        self.assertEqual(result['overview']['materials'][0]['status'], '空文件')
        self.assertNotIn('clean_data.csv', result['overview']['companions'])
        self.assertFalse([c for c in codes(run(files, settings=dict(stage='revision', required=[])))
                          if c.startswith('package.')])

    def test_declaration_boundaries(self):
        main = ('# Title: Example\n## Abstract\nExample\n## Introduction\nText here.\n'
                '## Funding\n## Ethics approval\nApproved.\n利益冲突声明：无。\n'
                '## References\nInformed consent: fake reference text.')
        settings = dict(declarations=['funding', 'ethics', 'interest', 'consent'])
        r = run({'main.md': main.encode()}, settings=settings)
        self.assertEqual([x['status'] for x in r['overview']['declarations'][:4]],
                         ['仅标题', '已定位', '已定位', '未定位'])
        self.assertEqual({c for c in codes(r) if c.startswith('declaration.')},
                         {'declaration.funding', 'declaration.consent'})
        self.assertEqual(r['overview']['stats']['text'], 2)
        self.assertNotIn('declaration.funding', codes(run({'main.md': main.encode()})))

    def test_blind_word(self):
        doc = Document()
        doc.core_properties.author = 'Synthetic Author'
        doc.add_paragraph('Corresponding author: example@example.org')
        doc.add_paragraph('ORCID 0000-0001-2345-6789')
        doc.sections[0].header.paragraphs[0].text = 'private@example.org'
        files = {'main.docx': as_doc(doc)}
        self.assertIsNone(run(files)['overview']['identity'])
        result = run(files, settings=dict(blind=True))
        self.assertTrue({'blind.email', 'blind.orcid', 'blind.properties', 'blind.contact', 'blind.margin'} <= codes(result))
        for value in ('Synthetic Author', '@example.org', '0000-0001-2345-6789'):
            self.assertNotIn(value, render(result))

    def test_blind_pdf(self):
        pdf, stream = PdfWriter(), BytesIO()
        pdf.add_blank_page(width=150, height=150)
        pdf.add_metadata({'/Author': 'Sensitive Name'})
        pdf.write(stream)
        result = run({'main.pdf': stream.getvalue()}, settings=dict(blind=True))
        self.assertTrue({'blind.properties', 'blind.empty'} <= codes(result))
        self.assertNotIn('Sensitive Name', render(result))

    def test_markdown_references(self):
        result = run({'main.md': b'Text [1,3].\n## References\n1. One\n[3] Three'})
        self.assertTrue({'ref.style', 'ref.sequence'} <= codes(result))
        self.assertNotIn('ref.missing', codes(result))

    def test_options(self):
        for raw in ({'blind': 'no'}, {'stage': None}, {'required': ['unknown']}, {'declarations': 'funding'}):
            with self.assertRaises(ValueError):
                validate(raw)
        self.assertFalse(validate(None)['blind'])
