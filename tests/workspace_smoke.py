"""Run from project root with python -m tests.workspace_smoke and Node Playwright."""
import subprocess
from threading import Thread
from pathlib import Path
from manuready.web import Handler, ThreadingHTTPServer

if __name__ == '__main__':
    Path('build').mkdir(exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.archive_home = Path('build/test-archive')
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            subprocess.run(['node', 'tests/workspace.cjs', str(server.server_port)], check=True)
        finally:
            server.shutdown()
