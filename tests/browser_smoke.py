"""Optional end-to-end test. Run from project root with python -m tests.browser_smoke."""
from pathlib import Path
from threading import Thread
from shutil import which
import os
from playwright.sync_api import sync_playwright
from manuready.web import Handler, ThreadingHTTPServer

with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, sync_playwright() as driver:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = driver.chromium.launch(executable_path=os.getenv('CHROME_PATH') or which('chromium'))
    page = browser.new_page()
    page.set_default_timeout(5000)
    errors, requests = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda req: requests.append(req.url))
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    for width in [1280, 375]:
        page.set_viewport_size(dict(width=width, height=920))
        assert page.evaluate('document.body.scrollWidth <= innerWidth')
    page.wait_for_selector('body[data-ready=true]')
    page.click('#demo')
    page.wait_for_selector('dialog[open]')
    page.wait_for_selector('#output')
    report = page.frame_locator('iframe')
    report.get_by_text('投稿文件清单').wait_for()
    assert 'main.tex' in report.locator('h1').inner_text()
    page.click('#back')
    page.set_input_files('#files', 'examples/current/supplement/appendix.docx')
    page.click('#start')
    page.wait_for_selector('#output')
    assert 'appendix.docx' in report.locator('h1').inner_text()
    page.click('#back')
    page.click('#clear')
    page.set_input_files('#folder', Path('examples/current').resolve())
    page.set_input_files('#oldDir', Path('examples/previous').resolve())
    page.set_input_files('#rule', 'examples/journal.json')
    page.click('#start')
    page.wait_for_selector('#output')
    report.get_by_text('投稿文件清单').wait_for()
    assert '版本差异' in report.locator('body').inner_text()
    for key in ['html', 'json']:
        with page.expect_download() as event:
            page.click('#'+key)
        assert 'metric.conflict' in event.value.path().read_text(encoding='utf8')
    page.click('#back')
    page.click('#clear')
    assert page.is_disabled('#start')
    page.set_viewport_size(dict(width=1280,height=900))
    page.click('#libraryTab')
    page.click('#policiesTab')
    page.wait_for_selector('#cards section')
    assert page.locator('#cards section').count()==24
    page.fill('#search', 'BMC Medicine')
    assert page.locator('#cards section').count()==2
    for box in page.locator('#cards input').all():
        box.check()
    page.click('#compare')
    assert '350' in page.locator('#comparison').inner_text()
    page.locator('#comparison button.link').nth(1).click()
    assert page.input_value('#profile')=='bmc-research'
    page.select_option('#journal','Nature Medicine')
    assert '4,000' in page.locator('#preview').inner_text()
    page.select_option('#profile','nm-brief')
    assert '2,000' in page.locator('#preview').inner_text()
    page.select_option('#profile','nm-article')
    page.wait_for_selector('body[data-ready=true]')
    page.click('#demo')
    page.wait_for_selector('dialog[open]')
    page.wait_for_selector('#output')
    report.get_by_text('投稿文件清单').wait_for()
    assert 'Nature Medicine' in report.locator('body').inner_text()
    page.select_option('#severity','format.')
    assert report.locator('.issue-group article:visible').count()>0
    page.fill('#find','abcdef123456')
    assert page.locator('#matches').inner_text()=='0 项发现'
    page.click('#back')
    for width in [1280,375]:
        page.set_viewport_size(dict(width=width,height=960))
        assert page.evaluate('document.body.scrollWidth <= innerWidth')
    assert not errors, errors
    assert all(r.startswith(('http://127.0.0.1:', 'blob:', 'about:')) for r in requests), requests
    browser.close()
    server.shutdown()
print('Browser flow passed')
