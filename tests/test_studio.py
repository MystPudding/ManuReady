import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from urllib.error import HTTPError

from docx import Document
from pypdf import PdfReader

from manuready import online
from manuready.core import run
from manuready.archive import archive
from manuready.guide import confirmed
from manuready.journals import PROFILES
from manuready.redact import anonymize
from manuready.report import render
from manuready.standards import review

SAMPLE = b'# A systematic review\nAbstract: Test.\nIntroduction\nExample [1].\n## References\n1. Page. Review. 2021. https://doi.org/10.1136/bmj.n71.'


class Online(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Path('build').mkdir(exist_ok=True)

    def test_website_candidates(self):
        data = b'<main><nav><p>Title 10 words</p></nav><h2>Abstract</h2><p>Not exceed 300 words</p><p>Use reference number [19]</p><p>Short title 100 characters</p></main>'
        self.assertEqual([r['value'] for r in online.extract_online(data,'text/html')],[300])
        with patch.object(online, 'download') as load:
            with self.assertRaises(ValueError):
                online.fetch_guide('https://example.invalid')
            load.assert_not_called()

    def test_profile_overlay(self):
        base = PROFILES['plos-one']
        rule = dict(name='test', limits={'abstract':123}, base='plos-one', url=base['sources'][0])
        p = confirmed(rule)
        self.assertTrue(p['cover'])
        self.assertEqual(p['abstract'],123)
        self.assertEqual(base['abstract'],300)
        with self.assertRaises(ValueError):
            confirmed(dict(rule,url='https://example.invalid'))

    def test_doi_consent_and_payload(self):
        refs = []
        with patch.object(online,'download') as call:
            out=run({'main.md':SAMPLE,'Cover letter.txt':b'References\n10.1000/PRIVATE'}, references=refs)
            call.assert_not_called()
            self.assertNotIn('citation',json.dumps(out))
            self.assertEqual([r['doi'] for r in refs],['10.1136/bmj.n71'])
            data={'message':{'DOI':refs[0]['doi'],'title':['Fake title with example'],
                             'author':[{'family':'Page'}],'published':{'date-parts':[[2022]]}}}
            call.return_value = json.dumps(data).encode(), 'application/json'
            result=online.verify(refs*2)
            self.assertEqual(call.call_count,1)
            self.assertEqual(call.call_args.args[0],'https://api.crossref.org/works/10.1136/bmj.n71')
            self.assertIn('年份存疑',result[0]['comparison'])
            self.assertIn('首作者匹配',result[0]['comparison'])
            self.assertNotIn('citation',result[0])

    def test_unavailable(self):
        with patch.object(online,'download',side_effect=HTTPError('test',404,'test',{},None)):
            self.assertEqual(online.metadata('10.1234/foo')['state'],'Crossref 未收录')
        with self.assertRaises(ValueError):
            online.metadata('https://anything')

    def test_guide_versions(self):
        url=PROFILES['plos-one']['sources'][0]
        with TemporaryDirectory(dir='build') as d:
            for n in (20,35):
                archive(dict(action='save',kind='guide',project='plos-one | '+url,
                             data=dict(name='PLOS ONE',url=url,base='plos-one',limits={'refs':n})), d)
            self.assertEqual(len(archive(dict(kind='guide'),d)),2)
            self.assertEqual(archive({},d),[])


class Studio(unittest.TestCase):
    def test_checklists(self):
        for key, (n, total) in {'consort':(30,42),'strobe':(22,34),'prisma':(27,42)}.items():
            result=run({'main.md':SAMPLE},standard=key)
            rows=result['standard']['rows']
            self.assertEqual(len(set(r['number'] for r in rows)),total)
            self.assertEqual({int(re.match(r'\d+',r['number'])[0]) for r in rows},set(range(1,n+1)))
            self.assertTrue(all(r['decision']=='待核对' for r in rows))
            self.assertIn('未定位',render(result))
        self.assertTrue(rows[0]['hits'])
        with self.assertRaises(ValueError):
            review('unknown',[])

    def test_reference_section_not_evidence(self):
        lines=[('test','L1','Title: randomised trial'),('test','L2','## References'),('test','L3','Sample size calculation')]
        rows={r['number']:r for r in review('consort',lines)['rows']}
        self.assertTrue(rows['1a']['hits'])
        self.assertFalse(rows['16a']['hits'])

    def test_word_copy(self):
        doc=Document()
        doc.core_properties.author='Real Person'
        p=doc.add_paragraph()
        p.add_run('Real ').bold=True
        p.add_run('Person: test@')
        p.add_run('example.org; nothing else.')
        doc.add_comment(p.runs[0], text='Author note', author='Real Person', initials='RP')
        doc.sections[0].header.paragraphs[0].text='Real Person'
        data=BytesIO()
        doc.save(data)
        original=data.getvalue()
        new=anonymize('manuscript.docx',original,['Real Person'])
        self.assertIn('Real ', Document(BytesIO(original)).paragraphs[0].text)
        with ZipFile(BytesIO(new)) as z:
            text=b''.join(z.read(n) for n in z.namelist())
            for banned in (b'Real Person',b'test@',b'example.org',b'Author note'):
                self.assertNotIn(banned,text)
        copy=Document(BytesIO(new))
        self.assertIn('nothing else',copy.paragraphs[0].text)
        self.assertEqual(copy.paragraphs[0].text.count('[Anonymous]'),2)
        self.assertTrue(copy.paragraphs[0].runs[0].bold)

    def test_text_copy(self):
        self.assertEqual(anonymize('x.txt',b'0000-0001-2345-678X',[]),b'[Anonymous]')
        with self.assertRaises(ValueError):
            anonymize('x.pdf',b'%PDF',[])

    def test_history(self):
        Path('build').mkdir(exist_ok=True)
        with TemporaryDirectory(dir='build') as d:
            self.assertEqual(archive({},d),[])
            self.assertEqual(list(Path(d).iterdir()),[])
            data=run({'main.md':SAMPLE},standard='strobe')
            key=archive(dict(action='save',project='X',data=data),d)['id']
            archive(dict(action='rename',id=key,project='Y'),d)
            self.assertEqual(archive({},d)[0]['project'],'Y')
            self.assertEqual(archive(dict(action='read',id=key),d)['data'],data)
            archive(dict(action='delete',id=key),d)
            self.assertEqual(archive({},d),[])

    def test_pdf_layout(self):
        from manuready.pdf_report import pdf
        import os
        if not os.getenv('MANUREADY_FONT') and os.name!='nt':
            self.skipTest('requires a CJK TrueType font')
        data=run({'稿件'+'very-long-name-'*10+'.md':SAMPLE},standard='prisma')
        data['standard']['rows'][0]['decision']='已确认'
        pdfdata=pdf(data)
        reader=PdfReader(BytesIO(pdfdata))
        text='\n'.join(page.extract_text() for page in reader.pages)
        self.assertGreater(len(reader.pages),1)
        for phrase in ('PRISMA','已确认','投稿预检报告','文件清单'):
            self.assertIn(phrase,text)
