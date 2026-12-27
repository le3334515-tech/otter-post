from playwright.sync_api import sync_playwright
from pathlib import Path
import os
dest=Path('captures')
dest.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,locale='zh-CN',user_agent='Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Mobile Safari/537.36')
    page.on('pageerror',lambda x: print(str(x)[:130]))
    print(page.goto(os.environ['ENTRY'],wait_until='domcontentloaded',timeout=35000).status)
    for i,ms in enumerate([3500,9000,12000]):
        page.wait_for_timeout(ms)
        page.screenshot(path=dest/f'init{i}.jpg',quality=90)
    for i,tap in enumerate(os.environ.get('TAPS','').split()):
        x,y,ms=map(int,tap.split(','))
        page.touchscreen.tap(x,y)
        page.wait_for_timeout(ms)
        page.screenshot(path=dest/f'step{i:02}.jpg',quality=90)
    browser.close()
