import unittest
from io import BytesIO
from pathlib import Path

from docx import Document

from manuready.core import run
from manuready.directory import INDEX, directory_profile
from manuready.journals import PROFILES, catalog
from manuready.readers import walk_files
from manuready.report import render


def rows(profile, text, extra=None):
    files = {'main.tex': text.encode(), **(extra or {})}
    report = run(files, main='main.tex', profile=profile)
    return {row['field']: row for row in report['journal']['rows']}


class Journals(unittest.TestCase):
    def test_library(self):
        self.assertEqual(len({p['journal'] for p in catalog()}), 128)
        self.assertEqual(len(catalog()), 256)
        self.assertEqual(sum(not p.get('level') for p in catalog()), 121)
        names = {(d['alias'] or d['name']).upper() for d in INDEX.values()}
        self.assertTrue(all(p['journal'].upper() in names for p in catalog()))
        files = walk_files([Path(__file__).resolve().parents[1]/'examples/current'])
        for p in catalog():
            with self.subTest(profile=p['id']):
                result = run(files, 'main.tex', profile=p['id'])
                self.assertTrue(p['sources'][0].startswith('https://'))
                self.assertIn(p['sources'][0], render(result))
                self.assertEqual(len(result['journal']['rows']), len(p['criteria']))
                self.assertNotIn('file.parse', {i['code'] for i in result['issues']})

    def test_directory(self):
        self.assertIn(len(INDEX), (128, 9441))
        if len(INDEX) == 9441:
            self.assertEqual({d['zone'] for d in INDEX.values() if d['zone']}, {1, 2, 3, 4})
            self.assertTrue({'Q1', 'Q2', 'Q3', 'Q4'} <= {q for d in INDEX.values() for _, q in d['ranks']})
        else:
            self.assertTrue(all(not d['ranks'] and d['zone'] is None for d in INDEX.values()))
        for key, d in INDEX.items():
            self.assertEqual(directory_profile(key, {})['journal'], d['alias'] or d['name'])

    def test_directory_limits(self):
        f = {'main.txt': b'Abstract: one two three\nIntroduction\nBody.'}
        result = run(f, target='1078-8956', limits={'abstract': 2})
        self.assertIn('自定', render(result))
        self.assertIn('format.abstract', {i['code'] for i in result['issues']})
        self.assertNotIn('abstract', run(f, target='1078-8956')['journal']['profile'])
        for kwargs in [dict(target='unknown'), dict(target='1078-8956', profile='plos-one'),
                       dict(target='1078-8956', limits={'items': -1}),
                       dict(target='1078-8956', limits={'sources': 1})]:
            with self.assertRaises(ValueError):
                run(f, **kwargs)

    def test_additional_guides(self):
        self.assertEqual(PROFILES['bmc-12872-case']['keywords'], [3, 10])
        self.assertEqual(PROFILES['nejm-original']['text'], 2700)
        self.assertEqual(PROFILES['icvts-original']['items'], 7)
        r = rows('bmc-12872-research', 'Abstract\n' + 'word ' * 351 + '\nIntroduction\nMain.')
        self.assertEqual(r['abstract']['status'], '提示')
        named = {p['journal'].upper() for p in catalog() if not p.get('level')}
        quartiles = {q for d in INDEX.values() if (d['alias'] or d['name']).upper() in named
                     for _, q in d['ranks']}
        if len(INDEX) == 9441:
            self.assertTrue({'Q1', 'Q2', 'Q3', 'Q4'} <= quartiles)

    def test_plos_limits(self):
        def abstract(n):
            return rows('plos-med', 'Abstract\n' + 'study '*n + '\nIntroduction')['abstract']
        self.assertEqual(abstract(300)['status'], '未见异常')
        self.assertIn('未超上限', abstract(301)['observed'])
        self.assertIn('未超上限', abstract(500)['observed'])
        self.assertIn('超过上限', abstract(501)['observed'])

    def test_bmc_structured(self):
        r = rows('bmc-research', '''Abstract
Background
Very important.
Methods
Study.
Results
Some findings.
Conclusions
Summary.
Keywords: sample; results; study
Background
We report.
Methods
Details.''')
        self.assertEqual(r['parts']['status'], '未见异常')
        self.assertEqual(r['keywords']['observed'], '3')
        self.assertEqual(r['abstract']['observed'], '10')
        self.assertIn('Results', r['sections']['observed'])
        self.assertIn('Declarations', r['sections']['observed'])

    def test_nature_scope(self):
        text = r'''\begin{abstract}Synthetic study\end{abstract}
Introduction
one two three
Results
four five
Discussion
six
Methods
omit these words
References
omit this too
Figure legends
Figure 1. Title
Table 1. Title
Table S1. Title'''
        result = rows('nm-article', text)
        self.assertEqual(result['text']['observed'], '6')
        self.assertEqual(result['items']['observed'], '2')
        self.assertEqual(result['abstract']['observed'], '2')
        self.assertEqual(result['sections']['status'], '未见异常')
        self.assertGreater(int(rows('nm-brief',text)['text']['observed']), 8)

    def test_sr_structure(self):
        r = rows('srep', r'''\title{A small retrospective study}
\begin{abstract}
Background: Reason.
Results: Details \cite{test}.
\end{abstract}
Keywords: A, B, C, D, E, F, G
Introduction
Study''', {'Cover Letter.docx': b'not a docx'})
        self.assertEqual(r['title_words']['observed'], '4')
        self.assertEqual(r['no_cite']['status'], '人工复核')
        self.assertEqual(r['plain']['status'], '人工复核')
        self.assertEqual(r['keywords']['status'], '提示')
        self.assertEqual(r['cover']['status'], '未见异常')

    def test_docx_title(self):
        doc = Document()
        doc.add_heading('Trial title', 0)
        doc.add_paragraph('Abstract')
        doc.add_paragraph('Summary')
        doc.add_heading('Introduction', 1)
        buf = BytesIO()
        doc.save(buf)
        review = run({'a.docx':buf.getvalue()}, profile='plos-one')['journal']
        self.assertEqual(review['rows'][0]['observed'], '11')

    def test_conditional_files(self):
        r = rows('front-case','Abstract\nSummary.\nIntroduction', {'CARE checklist.txt':b'Checklist'})
        self.assertEqual(r['care']['status'],'未见异常')
        r = rows('front-trial','Abstract\nTrial NCT12345678.\nIntroduction')
        self.assertEqual(r['trial']['status'], '未见异常')
        self.assertEqual(rows('front-trial','Abstract\nNo trial.\nIntroduction')['trial']['status'],'人工复核')

    def test_bmj_bullets(self):
        sample = ('Abstract\nObjectives: Example\nStrengths and limitations of this study\n'
                  + '• Test statement\n'*6 + 'Introduction\n')
        check = rows('bmjo-original', sample)['bullets']
        self.assertEqual((check['observed'], check['status']), ('6', '提示'))

    def test_unreliable(self):
        self.assertEqual(rows('nm-article','Abstract\n研究摘要\nIntroduction')['abstract']['status'],'人工复核')
        self.assertEqual(rows('plos-med','Abstract\nMissing end')['abstract']['status'],'人工复核')
        with self.assertRaises(ValueError):
            run({'main.tex': b'paper'}, profile='unknown')

    def test_custom_overlay(self):
        result = run({'main.tex': b'Abstract\nA.\nIntroduction'}, profile='nm-article',
                     raw_rules='{"required_files":["form.docx"],"name":"Group"}')
        self.assertEqual(result['rules']['name'], 'Group')
        self.assertEqual(result['journal']['profile'], PROFILES['nm-article'])
        self.assertIn('journal.file', {i['code'] for i in result['issues']})
        self.assertIn('format.sections', {i['code'] for i in result['issues']})
