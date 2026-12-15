import base64
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .core import run
from .guide import parse
from .archive import archive
from .online import fetch_guide, verify
from .redact import anonymize
from .directory import INDEX, POLICIES
from .journals import catalog
from .readers import walk_files
from .report import render

ROOT = Path(__file__).parent
TOKEN = secrets.token_urlsafe(32)


def unpack(items):
    files = {}
    for name, value in items:
        if name in files or not name or '..' in name.split('/'):
            raise ValueError('文件名重复或无效')
        files[name] = base64.b64decode(value, validate=True)
    return files


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def log_message(self, *args):
        pass

    def reply(self, data, mime='text/plain', status=200):
        body = data.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy', "default-src 'none'; style-src 'self' 'unsafe-inline'; "
                         "script-src 'self'; connect-src 'self'; frame-src 'self' blob:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def binary(self, data, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def valid(self):
        host = self.headers.get('Host')
        return host in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')

    def do_GET(self):
        if self.valid() and self.path == '/journals':
            return self.reply(json.dumps(catalog(), ensure_ascii=False), 'application/json')
        if self.valid() and self.path == '/directory':
            return self.reply(json.dumps(dict(entries=list(INDEX.values()), policies=POLICIES),
                                         ensure_ascii=False, separators=(',', ':')), 'application/json')
        pages = {'/studio.js': ('studio.js','text/javascript'), '/studio.css': ('studio.css','text/css'),
                 '/workspace.js': ('workspace.js', 'text/javascript'),
                 '/tools.js': ('tools.js', 'text/javascript'), '/ui.js': ('ui.js', 'text/javascript'),
                 '/': ('index.html', 'text/html'), '/style.css': ('style.css', 'text/css'),
                 '/app.js': ('app.js', 'text/javascript')}
        if not self.valid() or self.path not in pages:
            return self.reply('', status=404)
        name, mime = pages[self.path]
        theme = getattr(self.server, 'theme', '')
        page = (ROOT/name).read_text(encoding='utf8').replace('__TOKEN__', TOKEN)
        self.reply(page.replace('__THEME__', theme), mime)

    def do_POST(self):
        if not self.valid() or self.path not in ('/check', '/theme', '/guide', '/fetch', '/doi', '/archive', '/pdf', '/redact', '/render') or self.headers.get('X-ManuReady') != TOKEN:
            return self.reply('页面已过期，请重新打开后选择文件', status=403)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 96 * 1024**2:
                return self.reply('请求过大，请改用命令行', status=413)
            payload = json.loads(self.rfile.read(size))
            def respond(obj):
                return self.reply(json.dumps(obj, ensure_ascii=False), 'application/json')
            if not isinstance(payload, dict):
                raise ValueError('请求无效')
            if self.path == '/fetch':
                return respond(fetch_guide(payload.get('url')))
            if self.path == '/doi':
                refs = payload.get('references')
                if not isinstance(refs, list) or len(refs) > 10000:
                    raise ValueError('请分批处理文献')
                return respond(verify(refs))
            if self.path == '/archive':
                return respond(archive(payload, getattr(self.server, 'archive_home', None)))
            if self.path == '/render':
                return respond(dict(html=render(payload['result'])))
            if self.path == '/pdf':
                from .pdf_report import pdf
                try:
                    return self.binary(pdf(payload['result']), 'application/pdf')
                except ValueError:
                    raise
                except Exception as exc:
                    raise ValueError('PDF 排版失败，请检查字体，或改用 HTML 导出') from exc
            if self.path == '/redact':
                docs = unpack(payload['files'])
                if len(docs) != 1:
                    raise ValueError('每次仅处理一份文稿')
                name, data = next(iter(docs.items()))
                try:
                    copy = anonymize(name, data, payload.get('terms', []))
                except Exception as exc:
                    raise ValueError('脱敏失败，请检查文件、词条长度或加密状态。原文未改动。') from exc
                return self.binary(copy, 'application/octet-stream')
            if self.path == '/theme':
                value = payload.get('value')
                if value not in ('auto', 'light', 'dark') or not hasattr(self.server, 'theme_path'):
                    return self.reply('主题设置无效', status=400)
                self.server.theme_path.write_text(value, encoding='ascii')
                self.server.theme = value
                return self.reply('ok')
            if self.path == '/guide':
                candidates = parse(payload.get('text', ''), unpack(payload.get('files', [])))
                return self.reply(json.dumps(candidates, ensure_ascii=False), 'application/json')
            profile = payload.get('profile')
            references = []
            options = dict(standard=payload.get('standard'), references=references, target=payload.get('target'), limits=payload.get('limits'),
                           guide=payload.get('guide'), settings=payload.get('settings'))
            if payload.get('demo'):
                example = ROOT.parent/'examples'
                result = run(walk_files([example/'current']), 'main.tex',
                             walk_files([example/'previous']), None if profile or options['target'] or options['guide'] else (example/'journal.json').read_bytes(),
                             profile, **options)
            else:
                result = run(unpack(payload['files']), payload['main'],
                             unpack(payload['old']) or None, payload.get('rules'), profile, **options)
            self.reply(json.dumps(dict(result=result, html=render(result), references=references), ensure_ascii=False), 'application/json')
        except ValueError as e:
            self.reply(str(e), status=400)
        except Exception:
            self.reply('检查过程中出现内部错误。请尝试单独检查正文以定位问题。', status=500)


def serve(port):
    with ThreadingHTTPServer(('127.0.0.1', port), Handler) as server:
        print(f'ManuReady  http://127.0.0.1:{server.server_port}   Ctrl+C 退出', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
