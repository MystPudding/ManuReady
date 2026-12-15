import argparse
import json
from pathlib import Path
from .core import run
from .workflow import ROLES, SECTIONS
from .directory import INDEX
from .journals import PROFILES, criteria
from .readers import walk_files
from .report import render


def main():
    parser = argparse.ArgumentParser(prog='manuready')
    commands = parser.add_subparsers(dest='command', required=True)
    listing = commands.add_parser('journals', help='列出期刊与稿型，指定 ID 查看详细要求')
    listing.add_argument('id', nargs='?', choices=PROFILES)
    listing.add_argument('--search', help='在 SCIE 目录中查找刊名、ISSN 或学科')
    web = commands.add_parser('web', help='启动本机网页')
    web.add_argument('--port', type=int, default=8765)
    check = commands.add_parser('check', help='检查文件或目录')
    check.add_argument('paths', nargs='+')
    check.add_argument('--main', help='正文相对路径，用 / 分隔')
    check.add_argument('--previous', nargs='+', help='旧版文件或目录')
    group = check.add_mutually_exclusive_group()
    group.add_argument('--profile', choices=PROFILES, help='期刊与稿型 ID')
    group.add_argument('--issn', help='使用 ISSN 选择目录预检')
    group.add_argument('--guide', type=Path, help='导入已确认的指南 JSON')
    check.add_argument('--standard', choices=['consort','strobe','prisma'])
    check.add_argument('--pdf', action='store_true', help='同时导出 PDF 报告')
    check.add_argument('--blind', action='store_true', help='核查正文匿名风险')
    check.add_argument('--stage', choices=['initial', 'revision'], default='initial')
    check.add_argument('--require', choices=ROLES, action='append', help='覆盖阶段默认材料，可重复指定')
    check.add_argument('--declare', choices=SECTIONS, action='append', default=[])
    check.add_argument('--rules', type=Path)
    check.add_argument('--out', type=Path, default=Path('reports'))
    check.add_argument('--strict', action='store_true', help='有任何发现时退出码为 1')
    args = parser.parse_args()
    try:
        if args.command == 'journals':
            if args.search:
                for entry in INDEX.values():
                    text = ' '.join([entry['name'], entry['alias'], *entry['issn'], *entry['topics'], *entry['subjects']])
                    if args.search.casefold() in text.casefold():
                        print(entry['id'], entry['name'], entry['policy'] or '通用预检', sep='  ')
                return 0
            for key, p in PROFILES.items():
                if args.id and args.id != key:
                    continue
                print(key, p['journal'], p['article'], sep='  ')
                if args.id:
                    for _, title, expected in criteria(p):
                        print(' ·', title, expected)
                    print(p['note'], p['verified'], *p['sources'], sep='\n')
            return 0
        if args.command == 'web':
            from .web import serve
            return serve(args.port)
        for path in args.paths + (args.previous or []):
            if Path(path).resolve() == args.out.resolve():
                raise ValueError('报告目录必须与输入目录分开')
        outputs = {(args.out / name).resolve() for name in ('report.json', 'report.html', 'report.pdf')}
        files = walk_files(args.paths, outputs)
        previous = walk_files(args.previous, outputs) if args.previous else None
        target = None
        if args.issn:
            matches = [d['id'] for d in INDEX.values() if args.issn.upper() in d['issn']]
            if len(matches) != 1:
                parser.error('该 ISSN 未唯一匹配目录条目')
            target = matches[0]
        result = run(files, args.main, previous, args.rules.read_bytes() if args.rules else None,
                     args.profile, target=target, standard=args.standard,
                     guide=json.loads(args.guide.read_bytes()) if args.guide else None,
                     settings=dict(blind=args.blind, stage=args.stage, declarations=args.declare,
                                   **({'required': args.require} if args.require else {})))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out/'report.html').write_text(render(result), encoding='utf8')
        (args.out/'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
        if args.pdf:
            from .pdf_report import pdf
            (args.out/'report.pdf').write_bytes(pdf(result))
        for item in result['issues']:
            print(item['level'], item['file'], item['location'], item['message'])
        print(f"{len(files)} 个文件，{len(result['issues'])} 项发现。报告位于 {args.out.resolve()}")
        return int(args.strict and bool(result['issues']))
    except (ValueError, OSError) as e:
        parser.error(str(e))


if __name__ == '__main__':
    raise SystemExit(main())
