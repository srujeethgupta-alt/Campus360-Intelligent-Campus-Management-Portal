"""Exercise real browser controls against a disposable store. Run python -m tests.browser."""
import logging
import secrets
from io import BytesIO
from PIL import Image
import tempfile
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from werkzeug.serving import make_server
from tests.support import PORTRAITS, create_app

ROOT = Path(__file__).resolve().parents[1]
logging.getLogger("werkzeug").setLevel(logging.ERROR)


def exercise(page, url, out):
    password = secrets.token_urlsafe(18)
    reference = PORTRAITS[0]
    page.set_default_timeout(4500)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda m: print(m.text) if m.type == "error" else None)
    page.on("dialog", lambda d: d.accept())
    def click(label):
        page.get_by_role("button", name=label, exact=True).click()
    def login(role, uid):
        click(role)
        page.fill('[name=id]', uid)
        page.fill('[name=password]', password)
        page.locator('[type=submit]').click()
        page.wait_for_url(url+"/"+role.lower())
    def account(uid, name, photo=False):
        page.fill('#account [name=uid]', uid)
        page.fill('#account [name=name]', name)
        page.fill('#account [name=password]', password)
        if photo and reference.is_file():
            page.set_input_files('#photo-file', reference)
        click('Save account')
        expect(page.locator('#editor')).not_to_be_visible(timeout=12000)
        expect(page.locator('#view')).to_contain_text(name)
    page.goto(url)
    page.screenshot(path=out/'setup.png')
    page.fill('[name=name]', 'Portal Admin')
    page.fill('[name=id]', 'admin')
    page.fill('[name=password]', password)
    page.locator('[type=submit]').click()
    click('+ Add student')
    account('S01', "Ana O'Neil", True)
    click('+ Add student')
    account('S02', 'Test Student')
    page.fill('#search input', 'ana')
    expect(page.locator('tbody tr')).to_have_count(1)
    click('Edit')
    page.fill('#account [name=cgpa]', '0')
    click('Save account')
    expect(page.locator('#editor')).not_to_be_visible()
    expect(page.locator('tbody tr')).to_have_count(2)
    page.screenshot(path=out/'admin.png')
    click('Faculty')
    click('+ Add faculty')
    account('F01','Faculty One')
    click('Sign out')
    page.wait_for_url(url+'/')
    page.screenshot(path=out/'login.png')
    login('Faculty','F01')
    click('Live attendance')
    expect(page.locator('.live-dialog')).to_contain_text('No faces in view',timeout=12000)
    page.screenshot(path=out/'live.png')
    page.evaluate("window.testStream=document.querySelector('.preview video').srcObject")
    click('Review register')
    expect(page.locator('.live-dialog')).to_have_count(0)
    assert not page.evaluate('window.testStream.active')
    # Exercise the successful transition from the overlay to the editable roster.
    # The independent backend tests cover the challenge and actual model inference.
    def checked_frame(route):
        route.fulfill(json={'matched':[{'name':"Ana O'Neil",'roll':'S01'},
                                      {'name':'Test Student','roll':'S02'}],
                            'faces':[{'status':'checked','name':"Ana O'Neil",'roll':'S01','box':[.1,.2,.2,.4]},
                                     {'status':'checked','name':'Test Student','roll':'S02','box':[.6,.2,.2,.4]}]})
    page.route('**/attendance/live/frame',checked_frame)
    click('Live attendance')
    expect(page.locator('.live-dialog')).to_contain_text('2 / 2 checked')
    click('Review register')
    expect(page.locator('td select').first).to_have_value('Present')
    expect(page.locator('td select').last).to_have_value('Present')
    page.unroute('**/attendance/live/frame',checked_frame)
    click('Reset changes')
    if reference.is_file():
        page.set_input_files('#view input[type=file]', reference)
    else:
        # Exercise the photo review UI without requiring an enrolled person.
        blank = BytesIO()
        Image.new('RGB', (320, 240), 'gray').save(blank, 'JPEG')
        def photo_result(route):
            route.fulfill(json={'matched':[{'roll':'S01','name':"Ana O'Neil"}],
                                'faces_detected':1,'live_verified':False})
        page.route('**/faculty/attendance/face', photo_result, times=1)
        page.set_input_files('#view input[type=file]', {
            'name':'blank.jpg', 'mimeType':'image/jpeg', 'buffer':blank.getvalue()})
    expect(page.locator('#view')).to_contain_text('Photo reference only',timeout=12000)
    expect(page.locator('td select').first).to_have_value('')
    page.locator('td select').first.select_option('Present')
    click('Unmarked → absent')
    click('Save attendance')
    expect(page.locator('#notice')).to_contain_text('Saved 2')
    click('Marks')
    expect(page.locator('td input')).to_have_count(6)
    for field,value in zip(page.locator('td input').all(),('0','18','78')):
        field.fill(value)
    click('Save marks')
    expect(page.locator('#notice')).to_contain_text('Saved 1')
    click('Attendance')
    expect(page.locator('td select').last).to_have_value('Absent')
    page.locator('td select').last.select_option('Present')
    click('Save attendance')
    expect(page.locator('#view small')).to_contain_text('2 present')
    page.wait_for_load_state('networkidle')
    click('Reports')
    expect(page.locator('tbody tr')).to_have_count(2)
    page.screenshot(path=out/'reports.png')
    click("Ana O'Neil")
    expect(page.locator('#details')).to_contain_text('96')
    page.keyboard.press("Escape")
    click('AI Assistant')
    click('What are the average marks?')
    expect(page.locator('.conversation')).to_contain_text('96.0/140')
    page.screenshot(path=out/'assistant.png')
    page.select_option('#filters [name=branch]','ds')
    click('How many students are enrolled?')
    expect(page.locator('.conversation')).to_contain_text('No students enrolled')
    click('Sign out')
    page.wait_for_url(url+'/')
    page.set_viewport_size({'width':390,'height':844})
    login('Student','s01')
    expect(page.locator('#view')).to_contain_text('100.0%')
    page.screenshot(path=out/'mobile.png',full_page=True)
    click('Marks')
    expect(page.locator('td').nth(1)).to_have_text('0')
    click('Attendance')
    with page.expect_download() as download:
        click('Export CSV')
    assert 'Present' in Path(download.value.path()).read_text(encoding='utf8')
    page.locator('[data-tab=profile]').click()
    expect(page.locator('#view')).to_contain_text("Ana O'Neil")
    click('AI Assistant')
    page.fill('.composer input','What is my CD attendance?')
    click('Ask →')
    expect(page.locator('.conversation')).to_contain_text('1/1 attended')
    page.fill('.composer input','What about ML?')
    click('Ask →')
    expect(page.locator('.conversation')).to_contain_text('No classes recorded')
    page.screenshot(path=out/'assistant-mobile.png',full_page=True)
    click('Clear chat')
    expect(page.locator('.speech')).to_have_count(1)
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    click('Sign out')
    page.wait_for_url(url+'/')
    assert not errors, errors
    print('Browser checks passed')


if __name__ == '__main__':
    out=ROOT/'.test-output'
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        app=create_app({'DATABASE':Path(tmp)/'test.sqlite3','MONGO_URI':None,'TESTING':True})
        server=make_server('127.0.0.1',0,app,threaded=True)
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.chromium.launch(channel='chrome',headless=True,
            args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
        page=browser.new_page(viewport={'width':1366,'height':850})
        try:
            exercise(page,'http://127.0.0.1:'+str(server.server_port),out)
        except Exception:
            page.screenshot(path=out/'failure.png')
            print(page.locator('body').inner_text()[:1000])
            raise
        finally:
            browser.close()
            server.shutdown()
            server.server_close()

