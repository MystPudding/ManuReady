"""Rebuild the local SCIE index from a pinned third-party snapshot."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / 'build/scie.json').read_bytes()
if hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest() != 'aefe5a1565de45b8606bb5e2bae4fc8ab02e6c4b':
    raise ValueError('Source changed. Verify the edition and schema before updating.')
data = json.loads(raw)['scie_journal_catalog']
assert data['snapshot_date'] == '2026-02-16'
directory = []
for row in data['list']:
    ranks = row['rankings']
    categories = ranks.get('jcr_2025', {}).get('categories', [])
    major = ranks.get('cas_2025', {}).get('major_category', {})
    title = row['journal_title']
    issns = list(dict.fromkeys(filter(None, [row['issn'], row['eissn']])))
    directory.append(dict(id=issns[0], issn=issns, name=title, publisher=row['publisher_name'],
                          field=major.get('name_cn', ''), zone=major.get('zone'),
                          topics=[v['category'] for v in ranks.get('cas_2025', {}).get('minor_categories', [])],
                          subjects=row['web_of_science_categories'],
                          ranks=[[cat['category'], cat['quartile']] for cat in categories]))
assert len(directory) == len(set(d['id'] for d in directory)) == 9441
out = ROOT / 'manuready/scie.json.gz'
out.write_bytes(gzip.compress(json.dumps(directory, ensure_ascii=False, separators=(',', ':')).encode(), mtime=0))
print(len(directory), out.stat().st_size)
