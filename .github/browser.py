from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import os, http.server, threading, json,sys,time
dest=Path('captures')
dest.mkdir(exist_ok=True)
scenario=os.environ.get('SCENARIO','game')
url=os.environ['ENTRY']
if url=='local':
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args): pass
    httpd=http.server.ThreadingHTTPServer(('127.0.0.1',8123),Handler)
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    url='http://127.0.0.1:8123/'
errors=[]
def new(width=390,height=844,ent=None):
    ctx=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=1,is_mobile=width<700,has_touch=True,locale='zh-CN')
    page=ctx.new_page()
    page.set_default_timeout(7000)
    page.on('pageerror',lambda x: errors.append(str(x)[:250]))
    page.on('console',lambda x:print('Console:',x.type,x.text[:130]) if x.type=='error' else None)
    print('GET',page.goto(ent or url,wait_until='domcontentloaded',timeout=40000).status)
    page.evaluate('document.fonts.ready')
    return page
def click(page,key):
    page.locator('[data-do="'+key+'"]').first.tap()
def snap(page,name):
    page.wait_for_timeout(310)
    page.screenshot(path=dest/(name+'.png'), animations='disabled')
    issues=page.evaluate("""()=>[...document.querySelectorAll('button,.slot,.ticket,#bubble,.meter,.inner,nav,.choices')].filter(x=>{const r=x.getBoundingClientRect();return (!x.closest('.inner')&&(r.bottom>innerHeight+1||r.top<0))||r.left< -1||r.right>innerWidth+1||x.scrollWidth>x.clientWidth+3&&x.className!=='counter'}).map(x=>[x.id||x.className,(x.textContent||'').slice(0,10)])""")
    print(name,'overflow',issues[:8],errors)
def solve(page):
    for _ in range(12):
        page.locator('.cargo.guide').first.tap()
        page.wait_for_timeout(130)
    page.wait_for_selector('[data-do="poster"]')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=new()
    try:
        if scenario=='game':
            snap(page,'home')
            click(page,'classic')
            snap(page,'start')
            solve(page)
            snap(page,'done')
            click(page,'poster')
            page.wait_for_selector('.sharepic')
            snap(page,'poster')
            click(page,'back')
            click(page,'next')
            snap(page,'secondary')
            click(page,'pause')
            click(page,'exit')
            click(page,'relay')
            snap(page,'relay-menu')
            click(page,'local')
            snap(page,'relay')
            for _ in range(5):
                page.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];(list.find(e=>want.includes(e.querySelector('img').alt))||list[0]).click()}""")
            snap(page,'handoff')
            assert '蓝方' in page.locator('.handoff').inner_text()
            click(page,'pause')
            click(page,'exit')
            click(page,'rush')
            click(page,'rushNow')
            snap(page,'rush')
            for w,h in [(320,568),(430,932),(1280,856)]:
                tab=new(w,h)
                snap(tab,'home'+str(w))
                click(tab,'classic')
                snap(tab,'board'+str(w))
                tab.close()
        if errors:raise Exception(errors)
    finally:
        snap(page,'last')
        print(errors)
        browser.close()
