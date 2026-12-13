"""ManuReady native Windows host. No fixed port or separately managed service."""
from pathlib import Path
import os
import sys
import threading
import time
import traceback
import ctypes

HOME = Path(os.getenv('LOCALAPPDATA', Path.home())) / 'ManuReady'
TEST = '--self-test' in sys.argv


def main():
    import webview
    from manuready.web import Handler, ThreadingHTTPServer

    webview.settings['ALLOW_DOWNLOADS'] = True
    webview.settings['ALLOW_FILE_URLS'] = False
    webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER'] = True
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.theme_path = HOME / 'appearance.txt'
        value = server.theme_path.read_text('ascii', errors='ignore') if server.theme_path.is_file() else ''
        server.theme = value if value in ('light', 'dark') else 'auto'
        url = f'http://127.0.0.1:{server.server_port}/'
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        window = webview.create_window('ManuReady', url, width=1240, height=830,
                                       min_size=(850, 610), text_select=True, hidden=TEST,
                                       background_color='#17181C' if server.theme == 'dark' else '#F6F7FA')
        passed = []

        def smoke():
            try:
                if not window.events.loaded.wait(30):
                    raise RuntimeError('Window failed to load')
                for _ in range(80):
                    if window.evaluate_js("document.body.dataset.ready === 'true' && [128, 9441].includes(entries.length) && profiles.length === 256"):
                        break
                    time.sleep(.15)
                else:
                    raise RuntimeError('Journal catalog unavailable')
                window.evaluate_js("document.getElementById('demo').click()")
                for _ in range(100):
                    if window.evaluate_js("""!document.querySelector('#output').hidden &&
                        document.querySelector('progress').value === 100 &&
                        document.querySelector('#html').href.startsWith('blob:') &&
                        document.querySelector('#json').href.startsWith('blob:') &&
                        document.querySelector('iframe').contentDocument.querySelectorAll('.issue-group article').length === 24"""):
                        passed.append(True)
                        break
                    time.sleep(.2)
                if not passed:
                    raise RuntimeError('Embedded demo failed')
            except Exception:
                (HOME / 'self-test.log').write_text(traceback.format_exc(), encoding='utf8')
            finally:
                window.destroy()

        try:
            webview.start(smoke if TEST else None, gui='edgechromium', private_mode=True)
        finally:
            server.shutdown()
            thread.join()
        return 0 if not TEST or passed else 1


if __name__ == '__main__':
    HOME.mkdir(parents=True, exist_ok=True)
    try:
        sys.exit(main())
    except Exception:
        (HOME / 'startup.log').write_text(traceback.format_exc(), encoding='utf8')
        if not TEST:
            ctypes.windll.user32.MessageBoxW(None, f'无法打开窗口。请检查 WebView2 运行时。\n日志位于 {HOME}', 'ManuReady', 16)
        sys.exit(1)
