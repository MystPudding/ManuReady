"""Local SCIE index. Quartiles are metadata, never format requirements."""
import gzip
import json
from pathlib import Path

# Basic publication identifiers for the supported profiles. No rankings.
TITLES = {
    "1471-2253": "BMC ANESTHESIOLOGY",
    "1471-2105": "BMC BIOINFORMATICS",
    "1472-6750": "BMC BIOTECHNOLOGY",
    "1471-2407": "BMC CANCER",
    "1471-2261": "BMC CARDIOVASCULAR DISORDERS",
    "2661-801X": "BMC CHEMISTRY",
    "2662-7671": "BMC COMPLEMENTARY MEDICINE AND THERAPIES",
    "2730-7182": "BMC ECOLOGY AND EVOLUTION",
    "1471-227X": "BMC EMERGENCY MEDICINE",
    "1472-6823": "BMC ENDOCRINE DISORDERS",
    "1471-230X": "BMC GASTROENTEROLOGY",
    "2730-6844": "BMC GENOMIC DATA",
    "1471-2164": "BMC GENOMICS",
    "1471-2318": "BMC GERIATRICS",
    "1472-6963": "BMC HEALTH SERVICES RESEARCH",
    "1471-2172": "BMC IMMUNOLOGY",
    "1471-2334": "BMC INFECTIOUS DISEASES",
    "1472-6920": "BMC MEDICAL EDUCATION",
    "1472-6939": "BMC MEDICAL ETHICS",
    "1755-8794": "BMC MEDICAL GENOMICS",
    "1471-2342": "BMC MEDICAL IMAGING",
    "1472-6947": "BMC MEDICAL INFORMATICS AND DECISION MAKING",
    "1471-2288": "BMC MEDICAL RESEARCH METHODOLOGY",
    "1741-7015": "BMC MEDICINE",
    "1471-2180": "BMC MICROBIOLOGY",
    "2661-8850": "BMC MOLECULAR AND CELL BIOLOGY",
    "1471-2474": "BMC MUSCULOSKELETAL DISORDERS",
    "1471-2369": "BMC NEPHROLOGY",
    "1471-2377": "BMC NEUROLOGY",
    "1471-2202": "BMC NEUROSCIENCE",
    "1472-6955": "BMC NURSING",
    "1471-2415": "BMC OPHTHALMOLOGY",
    "1472-6831": "BMC ORAL HEALTH",
    "1472-684X": "BMC PALLIATIVE CARE",
    "1471-2431": "BMC PEDIATRICS",
    "2050-6511": "BMC PHARMACOLOGY & TOXICOLOGY",
    "1471-2229": "BMC PLANT BIOLOGY",
    "1471-2393": "BMC PREGNANCY AND CHILDBIRTH",
    "2731-4553": "BMC PRIMARY CARE",
    "1471-244X": "BMC PSYCHIATRY",
    "1471-2458": "BMC PUBLIC HEALTH",
    "1471-2466": "BMC PULMONARY MEDICINE",
    "2052-1847": "BMC SPORTS SCIENCE MEDICINE AND REHABILITATION",
    "1471-2482": "BMC SURGERY",
    "1471-2490": "BMC UROLOGY",
    "1746-6148": "BMC VETERINARY RESEARCH",
    "1472-6874": "BMC WOMENS HEALTH",
    "2056-3132": "BMC ZOOLOGY",
    "0959-535X": "BMJ-BRITISH MEDICAL JOURNAL",
    "2044-6055": "BMJ OPEN",
    "1047-9511": "CARDIOLOGY IN THE YOUNG",
    "0195-668X": "EUROPEAN HEART JOURNAL",
    "1663-4365": "FRONTIERS IN AGING NEUROSCIENCE",
    "2296-987X": "FRONTIERS IN ASTRONOMY AND SPACE SCIENCES",
    "1662-5153": "FRONTIERS IN BEHAVIORAL NEUROSCIENCE",
    "2296-4185": "FRONTIERS IN BIOENGINEERING AND BIOTECHNOLOGY",
    "2297-055X": "FRONTIERS IN CARDIOVASCULAR MEDICINE",
    "2296-634X": "FRONTIERS IN CELL AND DEVELOPMENTAL BIOLOGY",
    "2235-2988": "FRONTIERS IN CELLULAR AND INFECTION MICROBIOLOGY",
    "1662-5102": "FRONTIERS IN CELLULAR NEUROSCIENCE",
    "2296-2646": "FRONTIERS IN CHEMISTRY",
    "1662-5188": "FRONTIERS IN COMPUTATIONAL NEUROSCIENCE",
    "2296-6463": "FRONTIERS IN EARTH SCIENCE",
    "2296-701X": "FRONTIERS IN ECOLOGY AND EVOLUTION",
    "1664-2392": "FRONTIERS IN ENDOCRINOLOGY",
    "2296-598X": "FRONTIERS IN ENERGY RESEARCH",
    "2296-665X": "FRONTIERS IN ENVIRONMENTAL SCIENCE",
    "2624-893X": "FRONTIERS IN FORESTS AND GLOBAL CHANGE",
    "1664-8021": "FRONTIERS IN GENETICS",
    "1662-5161": "FRONTIERS IN HUMAN NEUROSCIENCE",
    "1664-3224": "FRONTIERS IN IMMUNOLOGY",
    "1662-5145": "FRONTIERS IN INTEGRATIVE NEUROSCIENCE",
    "2296-7745": "FRONTIERS IN MARINE SCIENCE",
    "2296-8016": "FRONTIERS IN MATERIALS",
    "2296-858X": "FRONTIERS IN MEDICINE",
    "1664-302X": "FRONTIERS IN MICROBIOLOGY",
    "2296-889X": "FRONTIERS IN MOLECULAR BIOSCIENCES",
    "1662-5099": "FRONTIERS IN MOLECULAR NEUROSCIENCE",
    "1662-5110": "FRONTIERS IN NEURAL CIRCUITS",
    "1662-5129": "FRONTIERS IN NEUROANATOMY",
    "1662-5196": "FRONTIERS IN NEUROINFORMATICS",
    "1664-2295": "FRONTIERS IN NEUROLOGY",
    "1662-5218": "FRONTIERS IN NEUROROBOTICS",
    "1662-453X": "FRONTIERS IN NEUROSCIENCE",
    "2296-861X": "FRONTIERS IN NUTRITION",
    "2234-943X": "FRONTIERS IN ONCOLOGY",
    "2296-2360": "FRONTIERS IN PEDIATRICS",
    "1663-9812": "FRONTIERS IN PHARMACOLOGY",
    "2296-424X": "FRONTIERS IN PHYSICS",
    "1664-042X": "FRONTIERS IN PHYSIOLOGY",
    "1664-462X": "FRONTIERS IN PLANT SCIENCE",
    "1664-0640": "FRONTIERS IN PSYCHIATRY",
    "2296-2565": "FRONTIERS IN PUBLIC HEALTH",
    "2296-875X": "FRONTIERS IN SURGERY",
    "2571-581X": "FRONTIERS IN SUSTAINABLE FOOD SYSTEMS",
    "1663-3563": "FRONTIERS IN SYNAPTIC NEUROSCIENCE",
    "1662-5137": "FRONTIERS IN SYSTEMS NEUROSCIENCE",
    "2297-1769": "FRONTIERS IN VETERINARY SCIENCE",
    "1355-6037": "HEART",
    "2753-670X": "INTERDISCIPLINARY CARDIOVASCULAR AND THORACIC SURGERY",
    "2380-6583": "JAMA CARDIOLOGY",
    "2168-6068": "JAMA DERMATOLOGY",
    "2168-6106": "JAMA INTERNAL MEDICINE",
    "0098-7484": "JAMA-JOURNAL OF THE AMERICAN MEDICAL ASSOCIATION",
    "2574-3805": "JAMA NETWORK OPEN",
    "2168-6149": "JAMA NEUROLOGY",
    "2374-2437": "JAMA ONCOLOGY",
    "2168-6165": "JAMA OPHTHALMOLOGY",
    "2168-6181": "JAMA OTOLARYNGOLOGY-HEAD & NECK SURGERY",
    "2168-6203": "JAMA PEDIATRICS",
    "2168-622X": "JAMA PSYCHIATRY",
    "2168-6254": "JAMA SURGERY",
    "0021-9738": "JOURNAL OF CLINICAL INVESTIGATION",
    "2077-0383": "JOURNAL OF CLINICAL MEDICINE",
    "0007-5027": "LABORATORY MEDICINE",
    "0028-0836": "NATURE",
    "2041-1723": "NATURE COMMUNICATIONS",
    "1078-8956": "NATURE MEDICINE",
    "0028-4793": "NEW ENGLAND JOURNAL OF MEDICINE",
    "1544-9173": "PLOS BIOLOGY",
    "1553-734X": "PLOS COMPUTATIONAL BIOLOGY",
    "1553-7404": "PLOS GENETICS",
    "1549-1277": "PLOS MEDICINE",
    "1935-2735": "PLOS NEGLECTED TROPICAL DISEASES",
    "1932-6203": "PLOS ONE",
    "1553-7366": "PLOS PATHOGENS",
    "2096-5168": "RESEARCH",
    "2045-2322": "SCIENTIFIC REPORTS"
}
snapshot = Path(__file__).with_name('scie.json.gz')
if snapshot.is_file():
    with gzip.open(snapshot, 'rt', encoding='utf-8') as stream:
        INDEX = {item['id']: item for item in json.load(stream)}
else:
    INDEX = {key: dict(id=key, issn=[key], name=name, field='', zone=None, ranks=[],
                       subjects=[], topics=[], publisher='FRONTIERS MEDIA SA'
                       if name.startswith('FRONTIERS IN ') else '')
             for key, name in TITLES.items()}

ALIASES = {'JAMA-JOURNAL OF THE AMERICAN MEDICAL ASSOCIATION': 'JAMA',
           'BMJ-BRITISH MEDICAL JOURNAL': 'The BMJ', 'LANCET': 'The Lancet',
           'NEW ENGLAND JOURNAL OF MEDICINE': 'NEJM · New England Journal of Medicine'}
POLICIES = {
    'Springer Nature': ('https://www.springernature.com/gp/journal-policies/15369670',
                        '采用该政策的原创研究需说明数据可得性，请确认本刊是否适用。', ['Data availability']),
    'Wiley': ('https://authors.wiley.com/author-resources/Journal-Authors/open-access/data-sharing-citation/data-sharing-policy.html',
              '研究与综合分析类稿件请说明数据可得性，包括无法共享的情形。', ['Data availability']),
    'Taylor & Francis': ('https://authorservices.taylorandfrancis.com/data-sharing-policies/basic/',
                         '基础政策鼓励提供数据可得性声明。具体刊物可能采用其他政策。', ['Data availability']),
    'Elsevier': ('https://www.elsevier.com/about/policies-and-standards/publishing-ethics',
                 '核查潜在利益和资助披露，部分期刊在系统内单独收集。', ['Competing interests', 'Funding']),
    'Sage': ('https://www.sagepub.com/journals/publication-ethics-policies/declaration-of-conflicting-interests',
             '复核作者利益披露和声明位置。', ['Competing interests']),
    'MDPI': ('https://www.mdpi.com/ethics', '请复核数据可得性声明及其内容。', ['Data availability']),
    'IEEE': ('https://journals.ieeeauthorcenter.ieee.org/wp-content/uploads/sites/7/IEEE-Editorial-Style-Manual-for-Authors.pdf',
             '编辑手册建议英文摘要为 150–250 词、单段，并列出 Index Terms。', ['Index Terms']),
    'Frontiers': ('https://www.frontiersin.org/for-authors/where-to-publish/article-types',
                  '出版商稿型通则。请核查目标栏目是否接收该稿型及是否另有限制。', []),
}


def policy(pub):
    if pub.startswith(('SPRINGER', 'NATURE PORTFOLIO')) or pub == 'BMC':
        return 'Springer Nature'
    if pub.startswith('WILEY'):
        return 'Wiley'
    if 'ELSEVIER' in pub:
        return 'Elsevier'
    if pub.startswith('TAYLOR & FRANCIS'):
        return 'Taylor & Francis'
    if pub.startswith('SAGE PUBLICATIONS'):
        return 'Sage'
    if pub == 'FRONTIERS MEDIA SA':
        return 'Frontiers'
    if pub in ('IEEE', 'MDPI'):
        return pub
    return ''


for entry in INDEX.values():
    entry['policy'] = policy(entry['publisher'])
    entry['alias'] = ALIASES.get(entry['name'], '')


def directory_profile(target, limits):
    entry = INDEX.get(target)
    if not entry:
        raise ValueError('请重新选择目录期刊')
    pub = entry['policy']
    url, note, sections = POLICIES.get(pub, ('', '尚未收录本刊专属要求，请按作者指南复核。', []))
    p = dict(id='directory-' + target, journal=entry['alias'] or entry['name'],
             article=pub + ' · 出版商通则' if pub else '通用预检',
             sources=[url] if url else [], verified='2026-12-13', level='directory',
             note=f"ISSN {target}。{note} 栏目仅作提示，不代表本刊强制要求。",
             sections=sections, needs_abstract=True)
    if pub == 'IEEE':
        p.update(abstract=250, min_abstract=150, plain=True)
    if limits:
        if not isinstance(limits, dict) or any(
                k not in ('text', 'abstract', 'items', 'refs', 'title_chars')
                or type(v) is not int or not 1 <= v <= 1000000 for k, v in limits.items()):
            raise ValueError('自定上限需要填写 1 到 1,000,000 的整数')
        p.update(limits, scope='body', custom=list(limits))
        if 'abstract' in limits:
            p.pop('min_abstract', None)
        p['note'] += ' 标注“自定”的数值来自用户输入。'
    return p
