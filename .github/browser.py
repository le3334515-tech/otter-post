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
    opt=dict(record_video_dir=str(dest/'video'),record_video_size={'width':width,'height':height}) if scenario in ('praise','tour','relay-film') else {}
    ctx=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=1,is_mobile=width<700,has_touch=True,locale='zh-CN',**opt)
    page=ctx.new_page()
    page.set_default_timeout(15000 if scenario.endswith('webkit') else 8500)
    page.on('pageerror',lambda x: errors.append(str(x)[:250]))
    page.on('console',lambda x:print('Console:',x.type,x.text[:130]) if x.type=='error' else None)
    print('GET',page.goto(ent or url,wait_until='domcontentloaded',timeout=40000).status)
    page.evaluate('document.fonts.ready')
    if (not ent or ent==url) and scenario not in ('story','story-webkit','panels','tour','tour-webkit') and page.locator('.cinema').count():
        page.locator('[data-do=leaveStory]').tap()
        page.wait_for_selector('.cinema',state='detached')
    return page
def click(page,key):
    page.locator('[data-do="'+key+'"]:not([inert] *)').first.tap()
def receipt(tab,mode):
    import base64
    click(tab,'poster')
    img=tab.locator('.sharepic')
    img.wait_for(state='visible',timeout=16000)
    data=img.evaluate("""async e=>{await e.decode()
        const c=document.createElement('canvas')
        c.width=e.naturalWidth;c.height=e.naturalHeight
        c.getContext('2d').drawImage(e,0,0)
        return c.toDataURL().split(',')[1]}""")
    (dest/('card-'+mode+'.png')).write_bytes(base64.b64decode(data))
    snap(tab,'poster-'+mode)
    click(tab,'back')
def snap(page,name):
    page.wait_for_timeout(310)
    page.screenshot(path=dest/(name+'.png'), animations='disabled')
    ids=page.locator('[id]').evaluate_all("xs=>xs.map(x=>x.id)")
    assert len(ids)==len(set(ids)),[key for key in ids if ids.count(key)>1]
    issues=page.evaluate("""()=>[...document.querySelectorAll('button,.slot,.ticket,#bubble,.meter,.inner,nav,.choices')].filter(x=>{const r=x.getBoundingClientRect();return (!x.closest('.inner')&&(r.bottom>innerHeight+1||r.top<0))||r.left< -1||r.right>innerWidth+1||x.scrollWidth>x.clientWidth+3&&x.className!=='counter'}).map(x=>[x.id||x.className,(x.textContent||'').slice(0,10)])""")
    print(name,'overflow',issues[:8],errors)
    frame=page.evaluate("""()=>{const rect=id=>{const x=document.querySelector(id)?.getBoundingClientRect();return x?[x.left,x.top,x.right,x.bottom]:null};return {stage:rect('#screen'),panel:rect('.sheet'),view:[innerWidth,innerHeight],scroll:[scrollX,scrollY],body:[...document.body.children].map(x=>x.tagName).slice(0,8)}}""")
    w,h=frame['view']
    if name.startswith('lobby') or issues:print('Bounds',name,frame)
    for box in (frame['stage'],frame['panel']):
        if box and not (box[0]>=-1 and box[1]>=-1 and box[2]<=w+1 and box[3]<=h+1):
            errors.append('bounds '+name+' '+str(frame))
def solve(page):
    for _ in range(12):
        page.locator('.cargo.guide').first.tap()
        page.wait_for_timeout(130)
    page.wait_for_selector('[data-do="poster"]')
def fix_game_seed(page):
    # Stable level-generation draw only. All UI interactions and rules are real.
    page.evaluate("""()=>{const rand=crypto.getRandomValues.bind(crypto)
       crypto.getRandomValues=x=>x instanceof Uint32Array&&x.length===1?x.fill(1):rand(x)
    }""")
proof2="20 22 10 00 02 11 01 01 12 00 02 01 21 11 20 21 22 21 02 20 22 20 22 12 00 21 22 21 20 10 00 11 01 02 02 12 01 22 20 21 00 00 10 01 11 12 10 10 12 11 02 10 12 11".split()
with sync_playwright() as p:
    browser=p.webkit.launch() if scenario=='webkit' or scenario.endswith('-webkit') else p.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=new()
    try:
        if scenario in ('shop','shop-webkit','orders','orders-webkit'):
            def vault():
                return page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            def load_state(**kw):
                page.evaluate("""patch=>{const k='bay.post.game.v1',s=JSON.parse(localStorage.getItem(k))
                 localStorage.setItem(k,JSON.stringify({...s,...patch}))}""",kw)
                page.reload(wait_until='domcontentloaded')
                page.wait_for_selector('.shopEntry')
                page.evaluate('document.fonts.ready')
            def ver():
                return page.evaluate("new URL(document.querySelector('script[type=module]').src).searchParams.get('b')")
            def press(name):click(page,name)
            def pose(root):
                return page.locator(root+' .otter').first.get_attribute('data-look')
        if scenario in ('shop','shop-webkit'):
            sizes=[]
            report={'version':ver(),'layouts':sizes}
            def inspect_view(name):
                snap(page,name)
                data=page.evaluate("""()=>{
                  const sel=s=>document.querySelector(s),rect=e=>e.getBoundingClientRect(),issue=[]
                  const ui=sel('.page-shop'),r=rect(sel('#screen'))
                  const area=ui?ui.querySelector('.inner'):null
                  const overlap=(a,b)=>a.right>b.left+1&&b.right>a.left+1&&a.bottom>b.top+1&&b.bottom>a.top+1
                  const boxes=[...(ui||sel('.wallet')).querySelectorAll('button')]
                  for(const [i,button] of boxes.entries()){
                    const b=rect(button),key=button.dataset.do
                    if(!button.disabled&&!button.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2)))issue.push(['blocked',key])
                    if(b.left<r.left-1||b.right>r.right+1||b.top<r.top-1||b.bottom>r.bottom+1)issue.push(['outside',key])
                    if(!button.matches('.counter,.close')&&(button.scrollWidth>button.clientWidth+2||button.scrollHeight>button.clientHeight+2))issue.push(['overflow',key,button.scrollWidth-button.clientWidth,button.scrollHeight-button.clientHeight])
                    for(const other of boxes.slice(i+1))if(overlap(rect(other),b))issue.push(['overlap',key,other.dataset.do])
                  }
                  if(ui){
                    for(const e of ui.querySelectorAll('.swingSign,.marketTab,.goodTile strong,.priceTag,.shopCoins,.swingSign strong,.marketFoot>span')){
                      if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1)issue.push(['copy',e.className||e.textContent,e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight])
                    }
                    const sign=rect(sel('.swingSign'))
                    for(const part of sel('.swingSign').children){
                      const a=rect(part)
                      if(a.top<sign.top-1||a.bottom>sign.bottom+1||a.left<sign.left||a.right>sign.right)issue.push(['outside sign',part.textContent])
                    }
                    if(overlap(rect(sel('.shopCoins')),rect(sel('.page-shop h2')))||overlap(rect(sel('.shopCoins')),rect(sel('.page-shop .close'))))issue.push(['balance'])
                    for(const x of ui.querySelectorAll('.lookIcon use'))if(x.getBBox().width<200)issue.push(['missing hat',x.getAttribute('href')])
                    for(const x of ui.querySelectorAll('img'))if(!x.naturalWidth)issue.push(['image',x.src])
                  }
                  return {stage:[innerWidth,innerHeight],issue,scroll:area?area.scrollHeight-area.clientHeight:0}
                }""")
                sizes.append(dict(name=name,**data))
                if data['issue'] or data['scroll']>2:print('SHOP CHECK',name,data,flush=True)
            assert vault()['coins']==100
            inspect_view('home')
            press('shop')
            assert pose('.tryOn')=='citrus'
            inspect_view('shop')
            for w,h in [(320,480),(320,568),(360,640),(390,844),(430,932),(1280,800)]:
                page.set_viewport_size(dict(width=w,height=h))
                inspect_view('hats-'+str(w)+'x'+str(h))
                press('shelf-stock')
                press('inspect-wand')
                inspect_view('props-'+str(w)+'x'+str(h))
                assert page.locator('.buyIt').is_disabled()
                press('inspect-heart')
                assert page.locator('.buyIt').get_attribute('data-action')=='full'
                press('shelf-looks')
            page.set_viewport_size(dict(width=390,height=844))
            press('inspect-berry')
            assert pose('.tryOn')=='berry'
            assert vault()['wardrobe']['wearing']=='pilot'
            inspect_view('berry')
            press('sale')
            expect(page.locator('.page-earn')).to_contain_text('经典闯关')
            snap(page,'income')
            press('back')
            press('inspect-citrus')
            press('sale')
            snap(page,'confirm')
            expect(page.locator('.bill')).to_contain_text('100')
            press('back')
            assert vault()['coins']==100
            press('sale')
            press('checkout')
            assert vault()['coins']==20 and vault()['wardrobe']=={'owned':['pilot','citrus'],'wearing':'citrus'}
            assert page.locator('.buyIt').is_disabled()
            page.wait_for_timeout(1400)
            inspect_view('equipped')
            press('inspect-pilot')
            press('sale')
            assert vault()['coins']==20 and vault()['wardrobe']['wearing']=='pilot'
            page.locator('[data-do="inspect-pilot"]').focus()
            page.keyboard.press('ArrowRight')
            assert pose('.tryOn')=='citrus'
            page.locator('.buyIt').press('Enter')
            assert vault()['coins']==20
            page.keyboard.press('Escape')
            assert pose('.rider.first')=='citrus'
            assert page.locator('#purse').inner_text()=='20'
            page.reload()
            page.wait_for_selector('.shopEntry')
            assert pose('.rider.first')=='citrus' and pose('.rider.second')=='sailor'
            snap(page,'dressed')
            press('classic')
            assert pose('.actor')=='citrus'
            snap(page,'in-game')
            solve(page)
            expect(page.locator('.shopReceipt')).to_contain_text('已领 50 金币')
            assert vault()['coins']==70
            snap(page,'result')
            press('shop')
            press('inspect-luna')
            snap(page,'luna')
            press('back')
            assert vault()['coins']==70 and len(vault()['record'])==1
            page.evaluate('window.otterRewardedVideo=async()=>true')
            press('bonus')
            page.wait_for_selector('.shopReceipt')
            assert vault()['coins']==170
            press('shop')
            press('back')
            assert vault()['coins']==170 and len(vault()['record'])==1
            assert not page.locator('[data-do="bonus"]').count()
            report['firstPurchase']={'price':80,'remaining':20,'pass':70,'afterBonus':170}
            print('PASS all size shelves, cancellation, insufficient funds, keyboard, outfits, first reward and no duplicate bonuses')
            press('home')
            load_state(level=10,cleared=9,coins=800,energy=4,inventory=[0,0,0,0],active=None)
            press('classic')
            page.locator('.cargo:enabled').first.tap()
            press('pause')
            press('exit')
            prior=vault()['active']
            press('shop')
            press('shelf-stock')
            press('inspect-parcel')
            inspect_view('bundle')
            press('sale')
            snap(page,'bill')
            press('checkout')
            assert vault()['coins']==500 and vault()['inventory']==[1]*4
            press('inspect-add')
            inspect_view('supplies')
            press('sale')
            page.locator('[data-do="checkout"]').evaluate('e=>{e.click();e.click()}')
            assert vault()['coins']==420 and vault()['inventory']==[2,1,1,1]
            assert vault()['active']==prior
            press('back')
            press('energy')
            press('shop')
            inspect_view('refill')
            press('sale')
            press('checkout')
            assert vault()['coins']==370 and vault()['energy']==5
            assert page.locator('.buyIt').is_disabled()
            press('back')
            expect(page.locator('.page-energy')).to_contain_text('5 / 5')
            press('back')
            press('classic')
            assert vault()['active']==prior
            press('prop-0')
            press('use-0')
            assert vault()['inventory']==[1]*4 and vault()['coins']==370 and len(vault()['active']['tray'])==6
            snap(page,'stocked')
            press('pause')
            press('exit')
            report['restock']={'before':800,'after':370,'inventory':vault()['inventory'],'energy':vault()['energy'],'tray':6}
            print('PASS stock purchase, simultaneous repeat click, active game preserved, energy recovery, use inventory once')
            preferences={**vault()['settings'],'motion':False}
            load_state(coins=999999,settings=preferences,energy=5,inventory=[99,0,2,1])
            page.set_viewport_size(dict(width=320,height=480))
            inspect_view('wallet-small')
            press('shop')
            for look in ['pilot','citrus','berry','crab','whale','luna']:
                press('inspect-'+look)
                assert pose('.tryOn')==look
                inspect_view('small-'+look)
            press('shelf-stock')
            for item in ['heart','add','wand','mix','bag','parcel']:
                press('inspect-'+item)
                inspect_view('small-'+item)
                if item in ['heart','add','parcel']:assert page.locator('.buyIt').is_disabled()
            assert page.evaluate("document.querySelector('.page-shop').getAnimations({subtree:true}).length")==0
            press('inspect-mix')
            press('sale')
            page.evaluate("""()=>{const orig=Storage.prototype.setItem
               Storage.prototype.setItem=function(k,v){if(k==='bay.post.game.v1')throw new Error('no space');orig.call(this,k,v)}}""")
            press('checkout')
            expect(page.locator('#toast')).to_contain_text('未扣金币')
            assert vault()['coins']==999999 and vault()['inventory']==[99,0,2,1]
            press('back')
            page.set_viewport_size(dict(width=390,height=844))
            # Undo this tab's intentional storage outage. Check both the
            # in-page hash navigation and a completely fresh shop entry.
            page.reload(wait_until='domcontentloaded')
            page.wait_for_selector('.shopEntry')
            page.goto(url+'#shop')
            page.wait_for_selector('.page-shop')
            press('back')
            page.goto(url+'?entry=shop#shop')
            page.wait_for_selector('.page-shop')
            assert vault()['coins']==999999 and vault()['wardrobe']['wearing']=='citrus'
            press('inspect-whale')
            press('sale')
            press('checkout')
            assert vault()['coins']==999399
            press('back')
            press('relay')
            press('local')
            assert pose('.actor')=='pilot'
            print('PASS full limits, failed storage, reduced motion, direct shop link and team uniforms')
            # A direct shop link is often opened beside a paused game. The
            # next pick must not restore the old wallet or reset the shelf.
            load_state(level=10,cleared=9,active=None,coins=800,inventory=[0]*4,energy=4,
                       wardrobe={'owned':['pilot'],'wearing':'pilot'})
            press('classic')
            page.locator('.cargo:enabled').first.tap()
            press('pause')
            at_pause=vault()['active']
            other_store=page.context.new_page()
            other_store.on('pageerror',lambda e:errors.append(str(e)[:180]))
            other_store.goto(url+'#shop',wait_until='domcontentloaded',timeout=40000)
            other_store.wait_for_selector('.page-shop')
            for key in ('inspect-citrus','sale','checkout','shelf-stock','inspect-parcel','sale','checkout',
                        'inspect-heart','sale','checkout'):
                click(other_store,key)
            expect(other_store.locator('.shopCoins')).to_have_text('370')
            expect(page.locator('[data-do="prop-0"] b')).to_have_text('1')
            assert vault()['active']==at_pause and vault()['coins']==370
            other_store.close()
            press('resume')
            expect(page.locator('.actor .otter').first).to_have_attribute('data-look','citrus')
            assert vault()['active']==at_pause
            page.locator('.cargo:enabled').first.tap()
            assert vault()['active']['seq']==at_pause['seq']+1
            press('prop-0')
            expect(page.locator('.page-prop')).to_contain_text('库存 1 件')
            press('use-0')
            press('pause')
            press('exit')
            page.reload(wait_until='domcontentloaded')
            page.wait_for_selector('.shopEntry')
            again=vault()
            assert pose('.rider.first')=='citrus' and again['wardrobe']['wearing']=='citrus'
            assert again['energy']==5 and again['coins']==370 and again['inventory']==[0,1,1,1]
            assert again['active']['seed']==at_pause['seed'] and len(again['active']['tray'])==6
            report['twoTabs']={'coins':again['coins'],'inventory':again['inventory'],'energy':again['energy'],
                               'wearing':again['wardrobe']['wearing'],'sameShelf':True}
            print('PASS paused game, separate shop tab, another pick, inventory use and refresh')
            report['problems']=[v for v in sizes if v['issue'] or v['scroll']>2]
            (dest/'shop.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
            assert not report['problems'],report['problems'][:3]
            print('PASS checked shop visual bounds',len(sizes))
        if scenario in ('orders','orders-webkit'):
            report={'version':ver(),'unique':[]}
            load_state(level=2,cleared=1,active=None,variant=0)
            page.evaluate("""()=>{const rand=crypto.getRandomValues.bind(crypto)
              crypto.getRandomValues=x=>x instanceof Uint32Array&&x.length===1?x.fill(5):rand(x)}""")
            press('classic')
            for key in '22 20 10 12 01 00 02 02 11 01 10 21 20 21 12 11'.split():
                press('take-'+'-'.join(key))
                active=vault()['active']
                tickets=[o['type'] for o in active['orders'] if o]
                assert len(tickets)==len(set(tickets))
                report['unique'].append(tickets)
            assert active['orders'][1]=={'id':3,'type':1,'have':1,'need':3}
            assert active['queue'][0]['id']==6
            page.wait_for_timeout(500)
            snap(page,'first-in')
            press('take-2-2')
            expect(page.locator('#o1 strong')).to_have_text('2 / 3')
            assert vault()['active']['orders'][1]['id']==3
            snap(page,'first-filled')
            print('PASS second level actual 17 taps. Same-type ticket waits for older one on the right')
            press('pause')
            press('exit')
            # Model the exact older save: the skipped ticket was on the left.
            active['queue'][0],active['orders'][0]=active['orders'][0],active['queue'][0]
            load_state(active=active)
            press('classic')
            expect(page.locator('#o0')).to_have_attribute('data-priority','排队')
            expect(page.locator('#o1')).to_have_attribute('data-priority','先装')
            snap(page,'old-before')
            press('take-2-2')
            page.wait_for_timeout(430)
            expect(page.locator('#o1 strong')).to_have_text('2 / 3')
            assert page.locator('#o1 .packed.filled').count()==2 and page.locator('#o0 .packed.filled').count()==0
            assert vault()['active']['orders'][1]['have']==2
            snap(page,'old-after')
            report['restored']=vault()['active']['orders']
            print('PASS restored legacy collision, label priority and actual pack cells agree')
            press('pause')
            press('exit')
            extra=vault()['active']
            extra['level']=10
            extra['rows']=[[[1,1,1],[1,1,1]],[[0,0,0]],[[1,1,1]]]
            extra['locks']=[0]*3
            extra['orders']=[dict(id=6,type=1,have=1,need=3),dict(id=2,type=1,have=2,need=3)]
            extra['queue']=[dict(id=7,type=1,have=0,need=3),dict(id=8,type=0,have=0,need=3),dict(id=9,type=1,have=0,need=3)]
            extra.update(done=2,shipped=2,total=7,bag=[],tray=[None]*5,assists=0)
            load_state(level=10,cleared=9,active=extra)
            press('classic')
            page.evaluate('window.otterRewardedVideo=async()=>true')
            press('extra')
            page.wait_for_selector('#o2 .ticket')
            assert vault()['active']['orders'][2]['type']==0
            report['extra']=[o['id'] for o in vault()['active']['orders']]
            snap(page,'three')
            press('prop-1')
            press('use-1')
            assert vault()['active']['orders'][0]['have']==1
            assert vault()['active']['orders'][1] is None
            assert not page.locator('#orders [data-priority]').count()
            page.wait_for_timeout(650)
            snap(page,'dispatched')
            print('PASS third order skips duplicates, wand completes the oldest and releases FIFO')
            (dest/'orders.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
        if scenario in ('story','story-webkit','panels','tour','tour-webkit'):
            def saved(tab):
                return tab.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            def edit(tab,**kwargs):
                tab.evaluate("""fields=>{const k='bay.post.game.v1',v=JSON.parse(localStorage.getItem(k));localStorage.setItem(k,JSON.stringify({...v,...fields}))}""",kwargs)
                tab.reload(wait_until='domcontentloaded',timeout=40000)
                tab.evaluate('document.fonts.ready')
            def art_ready(tab):
                tab.wait_for_function("""()=>Array.from(document.querySelectorAll('#shades img, #app img')).every(i=>i.complete)""",timeout=16000)
                broken=tab.evaluate("""()=>Array.from(document.querySelectorAll('#shades img, #app img')).filter(i=>!i.naturalWidth).map(i=>i.src)""")
                assert not broken,broken
            def chapter(tab,idx,step):
                tab.wait_for_selector(f'.story-{idx}[data-page="{step}"]')
                art_ready(tab)
                assert tab.locator('#app').evaluate('e=>e.inert')
                assert tab.locator('.turnPage .forward').is_visible()
                assert tab.locator('.cinema p').inner_text()
                if idx>0:
                    assert tab.locator('.postHop').is_visible()
                    assert tab.locator('.episode span').evaluate('e=>e.getBoundingClientRect().width<document.querySelector("#screen").clientWidth-4')
                assert tab.evaluate("""()=>{
                  let r=e=>document.querySelector(e).getBoundingClientRect()
                  return r('.term').bottom < r('.lines p').top+1 &&
                     r('.lines p').bottom<r('.turnPage').top+2 &&
                     r('.turnPage').bottom<=r('#screen').bottom-2
                }"""),('caption',idx,step)
            def back_to_home(tab):
                click(tab,'pause')
                click(tab,'exit')
                tab.wait_for_selector('.home')
            def seed_arrival(tab,level):
                # Cross real station boundaries on the final, playable move.
                # The layout and progression cases test full unmodified levels separately.
                edit(tab,level=level-1,cleared=level-2,active=None,energy=5)
                click(tab,'classic')
                active=saved(tab)['active']
                assert active['level']==level-1
                active.update(done=active['total']-1,shipped=active['total']-1,seq=43,actions=43,rows=[[[0,None,None]],[],[]],
                    locks=[0,0,0],orders=[dict(id=active['total']-1,type=0,have=2,need=3),None],queue=[],bag=[],tray=[None]*5)
                edit(tab,active=active)
                click(tab,'classic')
                before=saved(tab)
                click(tab,'take-0-0')
                tab.wait_for_selector('[data-do=next]')
                after=saved(tab)
                assert after['level']==level and after['coins']==before['coins']+150
                assert after['inventory']==[v+1 for v in before['inventory']]
                return after
            def view_all(tab):
                for idx,level in enumerate([20,50,100,200],1):
                    progress=seed_arrival(tab,level)
                    assert progress['journey']['due']==idx
                    assert progress['stationRewards'].count(idx)==1
                    snap(tab,'gift-'+str(level))
                    if idx==2:
                        click(tab,'home')
                        tab.reload()
                        assert not tab.locator('.cinema').count()
                        click(tab,'classic')
                    else:click(tab,'next')
                    for j in range(3):
                        chapter(tab,idx,j)
                        snap(tab,f'chapter-{idx}-{j}')
                        if j==1 and idx==1:
                            tab.reload()
                            chapter(tab,idx,j)
                        if j==2 and idx==3:click(tab,'leaveStory')
                        else:click(tab,'read')
                    tab.wait_for_selector('.board.zone'+str(idx))
                    snap(tab,'arrive-'+str(level))
                    post=saved(tab)
                    assert post['active']['level']==level and post['journey']['due'] is None
                    assert post['coins']==progress['coins'] and post['record']==progress['record']
                    assert post['active']['elapsed']==0
                    back_to_home(tab)
                    click(tab,'classic')
                    assert not tab.locator('.cinema').count()
                    back_to_home(tab)
                print('PASS all four arrivals, reopen after results, rejoin halfway, skip, once-only reward')
            if scenario in ('story','story-webkit'):
                chapter(page,0,0)
                snap(page,'episode')
                assert saved(page)['active'] is None and not saved(page)['journey']['intro']
                click(page,'read')
                chapter(page,0,1)
                snap(page,'letter')
                page.reload()
                chapter(page,0,1)
                click(page,'previous')
                chapter(page,0,0)
                page.keyboard.press('ArrowRight')
                chapter(page,0,1)
                page.keyboard.press('ArrowRight')
                chapter(page,0,2)
                snap(page,'stars')
                click(page,'read')
                page.wait_for_selector('.board')
                assert saved(page)['journey']['intro']
                assert saved(page)['active']['elapsed']==0
                snap(page,'board')
                solve(page)
                snap(page,'first-furniture')
                click(page,'loft')
                art_ready(page)
                snap(page,'loft')
                assert page.locator('.tile').count()==12 and page.locator('.tile.mine').count()==1
                click(page,'pet')
                assert '阿浪' in page.locator('#pieceNote').inner_text()
                click(page,'furnish-0')
                assert saved(page)['journey']['placed']==[0]
                snap(page,'rug')
                click(page,'journal')
                snap(page,'locked')
                assert page.locator('.letterRow:not(:disabled)').count()==1
                before=saved(page)
                click(page,'watch-0')
                click(page,'leaveStory')
                page.wait_for_selector('.page-journal')
                assert before==saved(page)
                click(page,'back')
                click(page,'back')
                page.wait_for_selector('.page-results')
                click(page,'home')
                page.reload()
                assert not page.locator('.cinema').count()
                click(page,'loft')
                assert page.locator('.placed0').is_visible()
                click(page,'furnish-0')
                assert not page.locator('.placed0').is_visible()
                assert saved(page)['journey']['placed']==[]
                click(page,'back')
                click(page,'map')
                click(page,'journal')
                click(page,'back')
                click(page,'port-0')
                click(page,'watch-0')
                page.keyboard.press('Escape')
                page.wait_for_selector('.page-port')
                click(page,'back')
                click(page,'back')
                if scenario=='story':
                    view_all(page)
                else:
                    after=seed_arrival(page,20)
                    click(page,'next')
                    chapter(page,1,0)
                    snap(page,'school')
                    click(page,'leaveStory')
                    page.wait_for_selector('.board.zone1')
                    back_to_home(page)
                    edit(page,level=200,cleared=199,active=None)
                click(page,'loft')
                for i in range(12):
                    click(page,'furnish-'+str(i))
                assert page.locator('.tile[aria-pressed=true]').count()==12
                for _ in range(5):click(page,'pet')
                assert page.locator('.piece:visible').count()==12
                snap(page,'full')
                # Pick a visible point inside each object, including the rug
                # whose centre is intentionally under the otter.
                for i in range(12):
                    piece=page.locator('.piece.placed'+str(i))
                    spot=piece.evaluate("""el=>{
                       const r=el.getBoundingClientRect()
                       for(const y of [.5,.75,.28,.88])for(const x of [.5,.25,.75,.15,.85]){
                          const dx=r.left+r.width*x,dy=r.top+r.height*y
                          if(document.elementFromPoint(dx,dy)?.closest('button')===el)return [dx,dy]
                       }
                    }""")
                    assert spot,('covered',i)
                    before=page.locator('#pieceNote').inner_text()
                    page.touchscreen.tap(*spot)
                    page.wait_for_function("t=>document.querySelector('#pieceNote').textContent!==t",arg=before,timeout=2600)
                    assert page.locator('.piece:visible').count()==12
                    page.wait_for_timeout(310)
                assert not page.locator('.atNight').count()
                assert saved(page)['journey']['lampOff']
                page.reload()
                click(page,'loft')
                assert not page.locator('.atNight').count()
                assert page.locator('.piece:visible').count()==12
                snap(page,'morning')
                click(page,'touchpiece-11')
                assert page.locator('.atNight').count()==1
                assert not saved(page)['journey']['lampOff']
                print('PASS twelve interactive objects, room light and day-night saved independently')
                click(page,'furnish-11')
                assert page.locator('.tile[aria-pressed=true]').count()==11
                snap(page,'day')
                click(page,'journal')
                snap(page,'unlocked')
                before=saved(page)
                click(page,'watch-4')
                for j in range(3):
                    chapter(page,4,j)
                    click(page,'read')
                assert saved(page)==before
                click(page,'back')
                click(page,'back')
                page.reload()
                click(page,'loft')
                assert len(saved(page)['journey']['placed'])==11
                click(page,'back')
                print('PASS journal, earned furniture, placement, storage, full room and persistence')
                skip=new(320,568)
                chapter(skip,0,0)
                click(skip,'leaveStory')
                assert saved(skip)['journey']['intro']
                skip.reload()
                skip.wait_for_selector('[data-do=classic]')
                assert not skip.locator('.cinema').count()
                skip.goto(url+'?from=test#story')
                chapter(skip,0,0)
                click(skip,'leaveStory')
                assert not skip.locator('.cinema').count()
                skip.close()
                old=new(375,812)
                prior=saved(old)
                prior.pop('journey',None)
                prior.update(level=51,cleared=50,coins=411,inventory=[4,2,3,8],stationRewards=[1,2])
                old.evaluate("p=>localStorage.setItem('bay.post.game.v1',JSON.stringify(p))",prior)
                old.reload()
                old.wait_for_selector('[data-do=classic]')
                assert not old.locator('.cinema').count()
                now=saved(old)
                assert now['coins']==411 and now['stationRewards']==[1,2] and now['id']==prior['id']
                assert len(now['journey']['placed'])==9
                click(old,'classic')
                old.wait_for_selector('.board.zone2')
                # Capture a paused checkpoint for byte-for-byte legacy restore.
                # On an unpaused pagehide, only the elapsed time should advance.
                click(old,'pause')
                active=saved(old)
                assert active['active']['elapsed']>0
                active.pop('journey')
                old.evaluate("p=>localStorage.setItem('bay.post.game.v1',JSON.stringify(p))",active)
                old.reload()
                click(old,'classic')
                assert saved(old)['active']==active['active']
                old.wait_for_timeout(490)
                old.reload()
                old.wait_for_selector('[data-do=classic]')
                elapsed=saved(old)['active']['elapsed']
                assert elapsed>active['active']['elapsed']+200
                expected={**active['active'],'elapsed':elapsed}
                assert saved(old)['active']==expected
                for key in ('stars','coins','inventory','stationRewards','id'):
                    assert saved(old)[key]==active[key]
                click(old,'classic')
                assert saved(old)['active']==expected
                print('PASS exact paused restore and pagehide time-only update including coins, inventory and stars')
                old.close()
                for where,selector in [('#rescue','.page-training'),('#room=ABC456','.page-waiting'),('#friend=0123456789abcdef-9','.page-friends'),('#loft','.page-loft')]:
                    tab=new(390,844,url+where)
                    tab.wait_for_selector(selector)
                    assert not tab.locator('.cinema').count()
                    tab.close()
                print('PASS legacy, first skip, story entry and social links')
            if scenario=='panels':
                for width,height in [(320,568),(360,640),(375,667),(390,844),(430,932),(393,852),(412,915),(768,1024),(844,390),(1280,856)]:
                    tab=new(width,height)
                    if width==393:tab.evaluate("""()=>{const s=document.documentElement.style;s.setProperty('--safe-top','56px');s.setProperty('--safe-bottom','34px')}""")
                    for step in range(3):
                        snap(tab,f'opening-{width}-{step}')
                        chapter(tab,0,step)
                        click(tab,'read')
                    back_to_home(tab)
                    edit(tab,level=200,cleared=199,active=None,journey=dict(intro=True,checked=0,placed=list(range(12))))
                    snap(tab,f'home-{width}')
                    click(tab,'loft')
                    art_ready(tab)
                    snap(tab,f'loft-{width}')
                    print('ROOM LAYOUT',width,tab.locator('.inner').evaluate('e=>[e.scrollHeight,e.clientHeight,e.scrollWidth,e.clientWidth]'))
                    click(tab,'journal')
                    snap(tab,f'journal-{width}')
                    click(tab,'watch-3')
                    chapter(tab,3,0)
                    snap(tab,f'air-{width}')
                    tab.close()
                print('PASS story and loft on ten layouts')

        if scenario in ('cartons','cartons-webkit'):
            page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            snap(page,'before')
            click(page,'classic')
            def take_guide(tab):
                tab.locator('.cargo.guide').first.tap()
            def jump(tab,ms):
                tab.evaluate("""ms=>{const list=document.querySelectorAll('#fx .dispatch')
                    for(const box of list){
                        for(const a of box.getAnimations({subtree:true})){a.pause();a.currentTime=ms}
                    }
                }""",ms)
            def dockshot(tab,name,box=True):
                rect=tab.locator('#orders').bounding_box()
                rect['height']+=tab.locator('.belt').bounding_box()['height']
                tab.screenshot(path=dest/(name+'.png'), clip=rect if box else None)
            page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            snap(page,'empty')
            for j in range(3):
                if j==2:page.locator('#g10').tap()
                else:take_guide(page)
                page.wait_for_timeout(220)
                dockshot(page,'fill-'+str(j))
            assert page.locator('#o0 .packed.filled').count()==2
            take_guide(page)
            page.wait_for_selector('#fx .dispatch')
            assert page.locator('#fx .dispatch .packed.filled').count()==3
            assert page.locator('#o0 .ticket strong').inner_text()=='1 / 3'
            # Scrub the real shipment tracks without changing the order or score.
            for ms in (157,236,298,351,422,563,705,840,970):
                if ms==157:
                    page.evaluate("""()=>document.querySelectorAll('#fx .dispatch').forEach(el=>el.getAnimations({subtree:true}).forEach(a=>a.pause()))""")
                    page.wait_for_timeout(200)
                jump(page,ms)
                dockshot(page,'parcel-'+str(ms))
                if ms==422:dockshot(page,'stamp',False)
                if ms==705:
                    r=page.locator('#fx .dispatch').bounding_box()
                    band=page.locator('.belt').bounding_box()
                    assert band['y']<r['y']+r['height']<band['y']+band['height']+1
                    dockshot(page,'belt',False)
            page.evaluate("document.querySelectorAll('#fx .dispatch').forEach(el=>el.getAnimations({subtree:true}).forEach(a=>a.play()))")
            page.wait_for_selector('#fx .dispatch',state='detached',timeout=3000)
            assert page.locator('#fx .dispatch').count()==0
            assert page.locator('#o0 .carton').is_visible()
            for i in range(8):take_guide(page)
            page.wait_for_selector('[data-do=next]')
            snap(page,'fast-end')
            click(page,'home')
            click(page,'help')
            click(page,'practice')
            page.wait_for_timeout(330)
            take_guide(page)
            assert page.locator('#fx .dispatch').count()==2
            assert page.locator('#fx .gain').inner_text()=='+6 秒'
            page.wait_for_timeout(480)
            page.screenshot(path=dest/'double.png')
            page.wait_for_timeout(280)
            page.screenshot(path=dest/'double2.png')
            page.wait_for_selector('[data-do=tryRelay]')
            page.wait_for_selector('#fx .dispatch',state='detached',timeout=1400)
            assert page.locator('#fx .dispatch').count()==0
            print('PASS image pairing, filling, 13 folding poses, belt alignment, rapid taps and double rescue')
            # Adjacent deliveries only one tap apart, followed by an entire
            # third order from the bag. Exercise the actual picking path.
            click(page,'home')
            click(page,'classic')
            state=page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            current=state['active']
            current.update(rows=[[[0,2,0]],[[1,1,1]],[[0,0,0]]],tray=[2,2,None,None,None],bag=[3,3,3],
                orders=[dict(id=0,type=0,have=2,need=3),dict(id=1,type=1,have=0,need=3)],
                queue=[dict(id=2,type=2,have=0,need=3),dict(id=3,type=3,have=0,need=3),dict(id=4,type=0,have=0,need=3)],
                total=5,shipped=0,seq=0,done=0,locks=[0,0,0])
            page.evaluate("s=>localStorage.setItem('bay.post.game.v1',JSON.stringify(s))",state)
            page.reload()
            click(page,'classic')
            page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            # Issue three presses in one task, independent of runner speed.
            probe=page.evaluate("""()=>{
                const pick=id=>document.querySelector(id).dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,button:0,pointerId:11}))
                pick('#g00');pick('#g01');pick('#g02')
                const tracks=Array.from(document.querySelectorAll('#fx .dispatch')).map(e=>{
                  const clock=e.querySelector('.shine').getAnimations()[0]
                  return [e.getAnimations()[0].effect.getTiming().delay,clock.effect.getComputedTiming().endTime,clock.playbackRate]
                })
                return {b:JSON.parse(localStorage.getItem('bay.post.game.v1')).active,tracks}
            }""")
            print('RAPID',probe['tracks'])
            assert probe['b']['done']==3 and probe['b']['orders'][0]['have']==1
            tracks=probe['tracks']
            assert len(tracks)==3 and all(t[2]>1 for t in tracks)
            for a,b in zip(tracks,tracks[1:]):assert b[0]/b[2]>=a[1]/a[2]-4,tracks
            page.wait_for_selector('#fx .dispatch',state='detached',timeout=2700)
            assert not page.locator('#orders').get_attribute('class') or 'busy' not in page.locator('#orders').get_attribute('class')
            assert page.locator('#o0 .carton').is_visible()
            snap(page,'same-dock')
            print('PASS cross-tap compression, multiple bag orders, no hidden dock or lost pick')

            # The station patch must stay on the front panel from the empty
            # carton through the moving lid, including dense and low-motion docks.
            stamps=[]
            for zone,n in enumerate([1,20,50,100,200]):
                for minimal in (False,True):
                    state=page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
                    state.update(level=n,cleared=n-1,active=None,journey={'intro':True},energy=5)
                    state['settings']['motion']=not minimal
                    page.set_viewport_size({'width':320 if minimal else 390,'height':480 if minimal else 844})
                    page.evaluate("s=>localStorage.setItem('bay.post.game.v1',JSON.stringify(s))",state)
                    page.reload(wait_until='domcontentloaded',timeout=40000)
                    click(page,'classic')
                    active=page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1')).active")
                    types=[[0,1,2],[8,9,10],[12,13,14],[15,16,17],[19,20,21]][zone]
                    active.update(orders=[dict(id=i,type=t,have=2 if i==0 else 1,need=3) for i,t in enumerate(types[:3 if minimal else 2])],
                        queue=[],rows=[[[types[0],types[1],types[1]]],[[types[2],types[2],types[1]]],[]],locks=[0,0,0],tray=[None]*5,
                        done=0,seq=1,actions=1,total=3 if minimal else 2)
                    state['active']=active
                    page.evaluate("s=>localStorage.setItem('bay.post.game.v1',JSON.stringify(s))",state)
                    page.reload(wait_until='domcontentloaded',timeout=40000)
                    click(page,'classic')
                    page.wait_for_function("Array.from(document.images).every(i=>i.complete&&i.naturalWidth)")
                    page.wait_for_timeout(180)
                    seal=page.locator('#o0 .postalSeal')
                    assert seal.is_visible() and seal.get_attribute('src').endswith(f'postmark-{zone}.svg')
                    rect=page.evaluate("""()=>{
                      const box=s=>document.querySelector('#o0 '+s).getBoundingClientRect()
                      const mark=box('.postalSeal'),cargo=box('.inside'),carton=box('.carton')
                      return [mark.top-cargo.bottom,carton.right-mark.right,mark.height,mark.width,mark.bottom-carton.bottom]
                    }""")
                    assert min(rect[:4])>0 and rect[4]<1,rect
                    dockshot(page,f'patch-{zone}'+('-three' if minimal else ''))
                    click(page,'take-0-0')
                    if minimal:
                        assert not page.locator('.dispatch').count() and page.locator('#o0.posted .postalSeal').is_visible()
                        dockshot(page,f'patch-{zone}-reduced')
                    else:
                        page.wait_for_selector('.dispatch')
                        jump(page,422)
                        badge=page.locator('.dispatch .aircheck')
                        assert badge.get_attribute('src')==f'./art/postmark-{zone}.svg' and badge.is_visible()
                        dockshot(page,f'patch-{zone}-seal')
                    stamps.append([zone,minimal,rect])
            (dest/'postmarks.json').write_text(json.dumps(stamps))
            print('PASS five station postmarks, loading to sealed, three docks and reduced motion')
        if scenario in ('levels','levels-webkit'):
            sizes=[]
            def profile():
                return page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            def choose(n,stars,active=None,variant=0,energy=5,motion=True,ent=None):
                page.evaluate("""fields=>{
                   const key='bay.post.game.v1',saved=JSON.parse(localStorage.getItem(key))
                   saved.settings.motion=fields.motion
                   delete fields.motion
                   localStorage.setItem(key,JSON.stringify({...saved,...fields}))
                }""",dict(level=n,cleared=n-1,stars=stars,active=active,variant=variant,energy=energy,motion=motion))
                page.reload(wait_until='domcontentloaded',timeout=40000)
                page.evaluate('document.fonts.ready')
                fix_game_seed(page)
            def geometry(name):
                page.wait_for_function("Array.from(document.images).every(i=>i.complete&&i.naturalWidth)")
                page.wait_for_timeout(355)
                result=page.evaluate("""()=>{
                  const sel=s=>document.querySelector(s),box=e=>e.getBoundingClientRect()
                  const overlaps=(a,b)=>a.right>b.left+1&&a.left<b.right-1&&a.bottom>b.top+1&&a.top<b.bottom-1
                  const issue=[],btns=[...document.querySelectorAll('button:not([inert] *)')]
                  const menu=sel('.sheet .inner'),rail=menu?box(menu):null
                  for(const e of btns){
                    const r=box(e)
                    const id=e.dataset.do
                    if(!r.width||!r.height)continue
                    // Independently verify visible bounds of the close button,
                    // wallet counter and map button. Their hit areas and island
                    // backgrounds extend past their visual boxes by design.
                    if(e.matches('.counter,.close,.port')){
                      if(r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight)issue.push(['edge',id])
                      const title=e.querySelector('.signpost')
                      if(title&&title.scrollWidth>title.clientWidth+2)issue.push(['map text',id])
                    }else if(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+2)issue.push(['overflow',id,e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight])
                    if((!rail||r.top>=rail.top&&r.bottom<=rail.bottom)&&!e.disabled){
                      const t=document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.5)
                      if(!e.contains(t))issue.push(['blocked',id,t?.className])
                    }
                    if(e.matches('.gapLevel,.classicRow .launch,.archiveHead,.mapSelect,.levelShortcut')){
                      const cells=Array.from(e.children).map(c=>box(c))
                      for(const [i,a] of cells.entries()){
                        if(a.left<r.left-1||a.right>r.right+1||a.top<r.top-2||a.bottom>r.bottom+2)issue.push(['clipped child',id,i])
                        for(const b of cells.slice(i+1))if(overlaps(a,b))issue.push(['overlap',id,i])
                      }
                    }
                  }
                  if(!menu){
                    const r=s=>box(sel(s))
                    if(overlaps(r('.classicRow .levelShortcut'),r('.classicRow .launch'))||r('.classicRow').bottom>r('.choices .twins').top||r('.choices').bottom>r('nav').top+1) issue.push('home overlap')
                  }
                  const c=sel('.levelShortcut:not([inert] *)')
                  return {issue,stage:[innerWidth,innerHeight],scroll:menu?menu.scrollHeight-menu.clientHeight:0,shortcut:c?[c.offsetWidth,c.offsetHeight]:null}
                }""")
                result['name']=name
                print('LAYOUT',result)
                sizes.append(result)
                (dest/'levels.json').write_text(json.dumps(sizes,indent=2,ensure_ascii=False))
                snap(page,name)
                if result['issue']:errors.append([name,result['issue']])
            fresh=new(390,844,url+'#levels')
            fresh.wait_for_selector('.page-archives')
            assert fresh.locator('.level-grid button').count()==1 and fresh.locator('[data-do=play-1]').is_visible()
            assert '待补星' not in fresh.locator('.classicRow').inner_text()
            snap(fresh,'fresh')
            click(fresh,'play-1')
            fresh.wait_for_selector('.cinema')
            click(fresh,'leaveStory')
            fresh.wait_for_selector('.page-archives')
            click(fresh,'play-1')
            fresh.wait_for_selector('.cargo.guide')
            fresh.close()
            print('PASS direct link, only first available, unplayed story and guided start')
            choose(4,{1:3,2:2,3:1})
            before_browse=profile()
            geometry('home-pending')
            expect(page.locator('.levelShortcut')).to_contain_text('2 关待补星')
            click(page,'archives')
            geometry('two-pending')
            expect(page.locator('.gapLevel').first).to_have_attribute('data-do','play-2')
            expect(page.locator('.gapLevel').first).to_contain_text('达到 6 连单')
            expect(page.locator('.gapLevel').last).to_contain_text('差 2 星')
            assert page.locator('.gapLevel').count()==2
            click(page,'browse-all')
            assert page.locator('.level-grid button').count()==4
            assert profile()==before_browse
            click(page,'browse-missing')
            click(page,'play-2')
            assert profile()['active']['total']==18
            for key in proof2:click(page,'take-'+'-'.join(key))
            page.wait_for_selector('.fullStars')
            expect(page.locator('.page-results h2')).to_have_text('补回 1 颗星！')
            expect(page.locator('.classicActions [data-do=next]')).to_contain_text('继续第 4 关')
            assert profile()['level']==4 and profile()['stars']=={'1':3,'2':3,'3':1}
            geometry('recovered')
            click(page,'archives')
            assert page.locator('.gapLevel').count()==1
            expect(page.locator('.gapLevel')).to_have_attribute('data-do','play-3')
            snap(page,'one-left')
            click(page,'back')
            click(page,'poster')
            page.wait_for_selector('img.sharepic')
            click(page,'back')
            expect(page.locator('.page-results h2')).to_have_text('补回 1 颗星！')
            click(page,'next')
            assert profile()['active']['level']==4
            click(page,'pause')
            click(page,'exit')
            expect(page.locator('.levelShortcut')).to_contain_text('1 关待补星')
            print('PASS all 54 taps, 2 to 3 stars, pending count 2 to 1, poster, back and resume level 4')
            keep=profile()
            click(page,'archives')
            click(page,'browse-all')
            click(page,'play-2')
            page.wait_for_selector('.page-replace')
            snap(page,'confirm')
            click(page,'back')
            assert page.locator('.page-archives .level-grid button').count()==4
            assert profile()==keep
            click(page,'play-4')
            assert profile()['active']['seed']==keep['active']['seed']
            click(page,'pause')
            click(page,'exit')
            click(page,'archives')
            click(page,'play-3')
            click(page,'new-3')
            assert profile()['active']['level']==3
            print('PASS preserved active game, cancel keeps all filter, same board resumes, confirmed change')
            choose(2,{1:3})
            click(page,'classic')
            for key in proof2:
                click(page,'take-'+'-'.join(key))
                a=profile()['active']
                if a and a['combo']>=4:
                    page.evaluate("()=>{const t=performance.now.bind(performance);performance.now=()=>t()+13000}")
                    page.wait_for_timeout(100)
            page.wait_for_selector('.retryStar')
            geometry('missed')
            expect(page.locator('.page-results')).to_contain_text('回首页点「选关」')
            expect(page.locator('.retryStar')).to_contain_text('重试补星')
            expect(page.locator('.classicActions .levelShortcut')).to_contain_text('选关补星')
            click(page,'archives')
            geometry('single-pending')
            click(page,'play-2')
            assert profile()['active']['total']==20
            print('PASS two-star result to missing list and 60-item alternate replay')
            for n,stars,name in [(3,{1:3,2:3},'all-full'),(7,{},'old-save')]:
                choose(n,stars)
                geometry(name+'-home')
                click(page,'archives')
                geometry(name)
                assert page.locator('.level-grid button').count()==n
                assert page.locator('.legacy').count()==(0 if stars else n-2)
                assert profile()['stars']['1']==3
                click(page,'browse-missing')
                assert page.locator('.gapEmpty').count()==1
                click(page,'back')
            choose(9,{2:2},energy=0)
            click(page,'archives')
            click(page,'play-2')
            page.wait_for_selector('.page-energy')
            click(page,'back')
            assert page.locator('.gapLevel').count()==1 and not profile()['variant']
            print('PASS legacy, all full and no-energy return to selection')
            rows={i:3 for i in range(1,212)}
            rows.update({1:3,2:2,3:1,4:2,5:2,20:2,51:1,100:2,166:1,205:1,206:2,208:2})
            choose(212,rows)
            original=profile()
            for w,h in [(390,844),(320,480),(320,568),(360,640),(430,932),(1280,800)]:
                page.set_viewport_size({'width':w,'height':h})
                name=str(w)+'x'+str(h)
                geometry('home-'+name)
                click(page,'archives')
                geometry('missing-'+name)
                click(page,'sheet-next')
                assert page.locator('.gapLevel').count()==4
                click(page,'sheet-next')
                assert page.locator('.gapLevel').count()==3
                click(page,'sheet-prev')
                click(page,'station-1')
                assert page.locator('.gapLevel').count()==4
                if w==390:geometry('community')
                click(page,'station-2')
                assert page.locator('.gapLevel').count()==1
                click(page,'station-0')
                click(page,'browse-all')
                geometry('all-'+name)
                assert page.locator('.level-grid button').count()==20
                click(page,'station-5')
                assert page.locator('.level-grid button').count()==13
                click(page,'station-1')
                assert page.locator('.level-grid button').count()==19
                click(page,'back')
                click(page,'map')
                if w==390:geometry('map-select')
                click(page,'archives')
                click(page,'back')
                assert page.locator('.page-map').count()
                click(page,'back')
            assert original==profile()
            print('PASS all five stations, pagination, six viewport sizes and no save mutation')
            page.set_viewport_size({'width':320,'height':480})
            choose(12345,{12344:2,5555:1,2:2},motion=False)
            geometry('long-home')
            click(page,'archives')
            geometry('long-list')
            click(page,'browse-all')
            geometry('long-grid')
            click(page,'sheet-next')
            assert page.locator('[data-do=play-12325]').is_visible()
            print('PASS old saves, 5-digit level, animation off, pagination')
        if scenario in ('mission','mission-webkit'):
            def data():
                return page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            def load_game(n=2,active=None,motion=True):
                page.evaluate("""([n,b,motion])=>{
                  const k='bay.post.game.v1',s=JSON.parse(localStorage.getItem(k))
                  Object.assign(s,{level:n,cleared:n-1,active:b,energy:5,variant:0})
                  s.settings.motion=motion
                  localStorage.setItem(k,JSON.stringify(s))
                }""",[n,active,motion])
                page.reload(wait_until='domcontentloaded',timeout=40000)
                page.evaluate('document.fonts.ready')
                fix_game_seed(page)
                click(page,'classic')
                page.wait_for_selector('.goal')
                page.wait_for_function("Array.from(document.querySelectorAll('.board img')).every(i=>i.complete&&i.naturalWidth)")
            def phase(s):
                expect(page.locator('.goal')).to_have_attribute('data-phase',s)
            def advance_time(ms):
                # Speed up only the deliberate waits between completed orders.
                page.evaluate("""ms=>{
                  const now=performance.now.bind(performance)
                  performance.now=()=>now()+ms
                }""",ms)
                page.wait_for_timeout(110)
            sizes=[]
            def geometry(name):
                page.wait_for_timeout(260)
                result=page.evaluate("""()=>{
                  const el=x=>document.querySelector(x),r=x=>el(x).getBoundingClientRect()
                  const issue=[]
                  for(const id of ['.missionBadge strong','.missionCopy','#objective','#goalCount','.goal','#mission','.tray-info','#slots','#tools','#tray']){
                    const e=el(id)
                    if(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+3) issue.push([id,e.offsetWidth,e.scrollWidth,e.offsetHeight,e.scrollHeight])
                  }
                  for(const id of ['.goal','.prop','.cargo:enabled']){
                    for(const e of document.querySelectorAll(id)){
                      const q=e.getBoundingClientRect(),t=document.elementFromPoint(q.x+q.width*.5,q.y+q.height*.5)
                      if(!(t&&e.contains(t)))issue.push([id,e.id,t?.id,t?.className])
                    }
                  }
                  if(r('#objective').right>r('#goalCount').left||r('.missionBadge strong').right>r('#objective').left||
                     r('#goalCount').right>r('.goalHelp').left||r('.storage').bottom>r('.goal').top+1||
                     r('.goal').bottom>r('#tray').top||r('.tray-info').right>r('#tray').left||
                     r('#tray').bottom>r('#tools').top||r('#tools').bottom>innerHeight+1)issue.push('Overlap')
                  return {issue,stage:[innerWidth,innerHeight],height:r('.goal').height,font:parseFloat(getComputedStyle(el('#objective')).fontSize),
                    count:parseFloat(getComputedStyle(el('#goalCount')).fontSize),icon:r('.missionBadge img').height,
                    cargo:r('.cargo:enabled').height,rack:r('.rack').height,slots:document.querySelectorAll('.slot').length,
                    tools:document.querySelectorAll('.prop').length,goal:el('.goal').innerText,slotWidth:r('.slot').width}
                }""")
                result['name']=name
                print('GEOMETRY',result)
                sizes.append(result)
                (dest/'mission.json').write_text(json.dumps(sizes,indent=2,ensure_ascii=False))
                snap(page,name)
                assert result['tools']==4 and result['slots'] in (5,6,7,8)
                assert result['height']>=34 and result['font']>=11 and not result['issue'],result
            click(page,'classic')
            phase('active')
            expect(page.locator('#objective')).to_have_text('寄完订单')
            for i in range(4):page.locator('.cargo.guide').tap()
            phase('active')
            assert not page.locator('#tray img').count()
            expect(page.locator('#goalCount')).to_have_text('1 / 4 单')
            snap(page,'learned')
            click(page,'mission')
            expect(page.locator('.starStatus')).to_contain_text('首关通关')
            expect(page.locator('.starMail')).to_contain_text('寄完 4 单')
            snap(page,'learned-detail')
            click(page,'resume')
            for i in range(8):page.locator('.cargo.guide').tap()
            page.wait_for_selector('.fullStars')
            assert page.locator('.medals .lit').count()==3
            print('PASS straight tutorial, pause and earn three stars without storage')
            load_game()
            # Play the same 54 valid moves with deliberate breaks every four shipments.
            for i,key in enumerate(proof2):
                click(page,'take-'+'-'.join(key))
                a=data()['active']
                if a and a['combo']>=4:advance_time(13000)
            page.wait_for_selector('.retryStar')
            assert page.locator('.medals .lit').count()==2
            expect(page.locator('.retryStar')).to_contain_text('最高 4 连，还差 2 连')
            assert data()['stars']['2']==2
            expect(page.locator('.retryStar')).to_contain_text('补星')
            snap(page,'missed-two')
            click(page,'retry')
            expect(page.locator('#goalCount')).to_have_text('0 / 6 连')
            assert data()['active']['level']==2 and data()['stars']['2']==2
            print('PASS 54 taps with clock breaks, 2-star explanation and one-tap retry')
            load_game()
            expect(page.locator('#lead')).to_contain_text('6 连单')
            expect(page.locator('#goalCount')).to_have_text('0 / 6 连')
            geometry('current')
            for w,h in [(320,568),(320,480),(360,640),(375,667),(430,932),(1280,800),(390,844)]:
                page.set_viewport_size({'width':w,'height':h})
                geometry('star-'+str(w)+'x'+str(h))
            click(page,'mission')
            assert page.locator('.starStep').count()==3
            assert page.locator('.page-mission .inner').evaluate('e=>e.scrollHeight<=e.clientHeight+2')
            snap(page,'guide')
            page.keyboard.press('Escape')
            assert not page.locator('.page-mission').count()
            for i,key in enumerate(proof2):
                click(page,'take-'+'-'.join(key))
                a=data()['active']
                if a and a['high']==3:
                    if not page.locator('.goal.saw').count():
                        page.evaluate("document.querySelector('.goal').classList.add('saw')")
                        expect(page.locator('#goalCount')).to_have_text('3 / 6 连')
                        page.wait_for_timeout(1440)
                        page.locator('.goal').evaluate('e=>e.blur()')
                        snap(page,'half')
                        click(page,'mission')
                        snap(page,'half-guide')
                        page.reload()
                        click(page,'classic')
                        expect(page.locator('#goalCount')).to_have_text('3 / 6 连')
                        page.evaluate("document.querySelector('.goal').classList.add('saw')")
                        click(page,'pause')
                        click(page,'mission')
                        click(page,'back')
                        page.wait_for_selector('.page-pause')
                        snap(page,'mid-pause')
                        click(page,'resume')
                if a and a['high']==6 and not page.locator('.goal.observed').count():
                    page.evaluate("document.querySelector('.goal').classList.add('observed')")
                    phase('ready')
                    page.wait_for_timeout(1000)
                    snap(page,'earned')
                    click(page,'mission')
                    snap(page,'earned-guide')
                    click(page,'back')
            page.wait_for_selector('.fullStars')
            snap(page,'won')
            assert data()['stars']['2']==3
            print('PASS 54 taps, fixed highest chain across reload, achievement, pause navigation and 3-star receipt')
            # Revisit a previously cleared level at the last valid shipment.
            def finishing_move(n,continued=False):
                load_game(n)
                a=data()['active']
                a.update(done=a['total']-1,shipped=a['total']-1,seq=35,actions=35,rows=[[[0,None,None]],[],[]],
                    locks=[0,0,0],orders=[dict(id=a['total']-1,type=0,have=2,need=3),None],queue=[],bag=[],tray=[None]*5,
                    high=4,combo=0,revivals=int(continued))
                load_game(n,a)
                click(page,'take-0-0')
                page.wait_for_selector('.retryStar')
            finishing_move(2)
            assert data()['stars']['2']==3
            expect(page.locator('.retryStar')).to_contain_text('再挑战')
            expect(page.locator('.page-results')).to_contain_text('本关最佳 3 星')
            snap(page,'kept-best')
            finishing_move(2,True)
            assert page.locator('.medals .lit').count()==1 and data()['stars']['2']==3
            expect(page.locator('.retryStar')).to_contain_text('续关')
            snap(page,'one-star')
            print('PASS one- and two-star finishes do not lower a saved three-star best')
            load_game(3)
            phase('active')
            click(page,'mission')
            frozen=page.locator('#goalCount').inner_text()
            advance_time(12300)
            assert page.locator('#goalCount').inner_text()==frozen
            click(page,'resume')
            page.wait_for_timeout(135)
            t=lambda:int(page.locator('#goalCount').inner_text().split()[1])
            assert abs(t()-int(frozen.split()[1]))<=1
            advance_time((t()-6)*1000)
            assert page.locator('.goal.urgent').count()==1
            snap(page,'timed')
            advance_time(8000)
            phase('missed')
            expect(page.locator('#objective')).to_have_text('已超时')
            snap(page,'timeout')
            click(page,'pause')
            click(page,'exit')
            page.reload()
            click(page,'classic')
            phase('missed')
            click(page,'mission')
            expect(page.locator('.starMail>strong')).to_contain_text('超出')
            snap(page,'timeout-detail')
            print('PASS timer freezes during details and distinguishes a missed star from defeat')
            load_game(5)
            page.set_viewport_size({'width':320,'height':568})
            geometry('clean')
            click(page,'extra')
            page.wait_for_selector('.page-extra .starCaution')
            click(page,'back')
            phase('active')
            click(page,'prop-0')
            page.wait_for_selector('.page-prop .starCaution')
            snap(page,'caution')
            click(page,'use-0')
            phase('missed')
            expect(page.locator('#objective')).to_have_text('已使用道具')
            assert page.locator('.slot').count()==6
            snap(page,'clean-missed')
            load_game(5)
            page.evaluate("window.otterRewardedVideo=async()=>true")
            click(page,'extra')
            click(page,'extraConfirmed')
            phase('missed')
            expect(page.locator('#objective')).to_have_text('已加订单栏')
            assert page.locator('.order').count()==3
            snap(page,'extra-missed')
            print('PASS clean objective warns before assist, cancellation is free, extra dock and prop have distinct explanations')
            load_game(201)
            crowded=data()['active']
            crowded.update(done=23,seq=69,actions=69)
            load_game(201,crowded)
            geometry('clean-long')
            expect(page.locator('#goalCount')).to_have_text('23/24')
            load_game(27)
            geometry('speed-long')
            load_game(50)
            geometry('streak-long')
            load_game(6)
            geometry('burst')
            load_game(10)
            state=data()['active']
            state.update(tray=[0,1,2,3,0,1,None,None],bag=[0,1,2,3,4,5,2,4,5,6],backCount=2,actions=8,seq=8)
            load_game(10,state,False)
            assert not page.locator('.goal').evaluate("e=>e.getAnimations({subtree:true}).length")
            for w,h in [(320,480),(320,568),(390,844)]:
                page.set_viewport_size({'width':w,'height':h})
                geometry('dense-'+str(w)+'x'+str(h))
            expect(page.locator('#stored-count')).to_have_text('× 10')
            state.update(revivals=1)
            load_game(10,state,False)
            phase('revived')
            expect(page.locator('#goalCount')).to_have_text('通关得一星')
            snap(page,'revived')
            click(page,'mission')
            assert page.locator('.starStep.miss').count()==2
            snap(page,'revived-detail')
            print('PASS all 6 objective types, 8 slots, bag count, reduced motion and revived cap')
        if scenario=='fallback':
            # Force just the four voice cards to be unavailable on a fresh load.
            # The text, feedback timing and scoring must still work.
            page.route('**/art/cheer-*.webp',lambda route:route.abort())
            page.reload()
            click(page,'classic')
            for i in range(12):
                page.locator('.cargo.guide').first.tap()
                page.wait_for_timeout(310)
                if i in [6,11]:
                    word=page.locator('.quickWord')
                    assert word.is_visible()
                    assert word.inner_text()==('Good!' if i==6 else 'Great!')
                    assert word.evaluate('e=>e.getBoundingClientRect().right<innerWidth')
                    page.screenshot(path=dest/('offline-'+str(i)+'.png'))
            page.wait_for_selector('[data-do=next]')
            assert page.locator('.medals .lit').count()==3
            click(page,'home')
            click(page,'help')
            click(page,'practice')
            page.wait_for_timeout(530)
            page.locator('.cargo.guide').first.tap()
            page.wait_for_timeout(305)
            word=page.locator('.quickWord')
            assert word.is_visible() and word.inner_text()=='Unbelievable!'
            assert word.evaluate('e=>e.getBoundingClientRect().right<innerWidth')
            page.screenshot(path=dest/'offline-top.png')
            print('PASS all cheer artwork unavailable: instant labels, scoring and rescue')
        if scenario in ('wake','wake-webkit'):
            # Keep voices, UI sounds and effects enabled. Measure the BGM
            # branch immediately before the final summing node, excluding SFX.
            page.add_init_script("""(()=>{
                const key='bay.post.game.v1',save=JSON.parse(localStorage.getItem(key))
                const mode=sessionStorage.getItem('wake-mode')||'direct'
                if(mode==='story'){save.journey.intro=false;save.active=null}
                if(mode==='quiet')save.settings={...save.settings,sound:false,music:false}
                else save.settings={...save.settings,sound:true,music:true}
                localStorage.setItem(key,JSON.stringify(save))
                const a=window.testBed={mode,frames:[],starts:[],inputs:[],states:[],requests:[],samples:[],contexts:0}
                const fetchOrig=window.fetch.bind(window)
                window.fetch=(url,...args)=>{
                    if(String(url).includes('shortcuts-165.mp3')){
                        a.requests.push(performance.now())
                        // Keep the full network transfer out of all startup timings.
                        return new Promise(()=>{})
                    }
                    return fetchOrig(url,...args)
                }
                const connect=AudioNode.prototype.connect,start=AudioBufferSourceNode.prototype.start
                const clock=()=>performance.now()
                AudioNode.prototype.connect=function(to,...args){
                    if(to===this.context.destination){
                        a.ctx=this.context
                        a.contexts++
                        a.states.push([clock(),a.ctx.state,a.ctx.currentTime])
                        this.context.addEventListener('statechange',()=>{
                            a.states.push([clock(),this.context.state,this.context.currentTime])
                        })
                    }
                    if(this instanceof GainNode && to instanceof WaveShaperNode && a.an?.context!==this.context){
                        const an=a.an=this.context.createAnalyser()
                        // Retain up to 32k mixed frames, so a busy paint does not
                        // count as audio device latency. Stop polling after proof.
                        an.fftSize=32768
                        connect.call(this,an)
                        const buf=new Float32Array(an.fftSize)
                        const timer=setInterval(()=>{
                            if(!a.tap)return
                            an.getFloatTimeDomainData(buf)
                            const tick=[clock(),0,this.context.currentTime],sr=this.context.sampleRate
                            let sum=0
                            for(let i=buf.length-1024;i<buf.length;i++)sum+=buf[i]*buf[i]
                            tick[1]=Math.sqrt(sum/1024)
                            a.samples.push(tick)
                            if(tick[1]>.002){
                                a.first=tick
                                a.output=this.context.getOutputTimestamp?.()
                                const ix=buf.findIndex(x=>Math.abs(x)>.002)
                                const start=a.starts[0]
                                const onset=tick[2]-(buf.length-ix)/sr
                                a.history={rate:sr,firstIndex:ix,retainedMs:1000*buf.length/sr,
                                    // If the leading samples fell out of the window
                                    // do not claim a measured onset time.
                                    audioOnsetMs:ix<128||!start?null:+((onset-start[1])*1000).toFixed(1)}
                                clearInterval(timer)
                            }
                        },8)
                    }
                    return connect.call(this,to,...args)
                }
                AudioBufferSourceNode.prototype.start=function(...args){
                    if(this.loop)a.starts.push([clock(),this.context.currentTime,this.loopEnd-this.loopStart,args[1]-this.loopStart])
                    return start.apply(this,args)
                }
                a.audible=()=>{
                    if(!a.an||a.ctx.state!=='running')return false
                    const samples=new Float32Array(a.an.fftSize)
                    a.an.getFloatTimeDomainData(samples)
                    return samples.subarray(-1024).some(x=>Math.abs(x)>.002)
                }
                const draw=()=>{
                    a.frames.push([clock(),!!document.querySelector('.cargo')])
                    if(a.frames.length<1200)requestAnimationFrame(draw)
                }
                requestAnimationFrame(draw)
                for(const kind of ['pointerdown','pointerup','click','touchend','keydown']){
                    document.addEventListener(kind,e=>{
                        const action=e.target.closest('[data-do]')?.dataset.do
                        if(!action)return
                        const t=clock()
                        a.inputs.push([kind,action,t,navigator.userActivation?.isActive])
                        if(kind==='click'&&(action==='classic'||(action==='read'&&document.querySelector('.cinema')?.dataset.page==='2'))&&!a.tap){
                            a.tap=t
                            setTimeout(()=>a.timer=clock(),0)
                            requestAnimationFrame(()=>{a.raf=clock();requestAnimationFrame(()=>a.after=clock())})
                        }
                    },true)
                }
                a.report=()=>{
                    const t=a.tap,[wall,rms,ctx]=a.first||[]
                    const start=a.starts[0]
                    const duration=x=>x===undefined?null:+(x-t).toFixed(1)
                    return {version:new URL(document.querySelector('script[src*="app.js"]').src).searchParams.get('b'),
                        mode,contexts:a.contexts,inputs:a.inputs,states:a.states,starts:a.starts,tap:t,
                        scheduleMs:duration(start?.[0]),firstMeasuredMs:duration(wall),firstAudioTime:ctx,
                        history:a.history,audioElapsedMs:start?Math.round(1000*(ctx-start[1])):null,output:a.output,
                        nextTimerMs:duration(a.timer),firstFrameMs:duration(a.raf),nextFrameMs:duration(a.after),
                        firstBoardMs:duration(a.frames.find(e=>e[1])?.[0]),firstSamples:a.samples.filter(e=>e[0]>=t).slice(0,6),
                        baked:document.querySelectorAll('.cargo img.baked').length,
                        guides:!!document.querySelector('.board.withGuides'),requests:a.requests.length}
                }
            })()""")
            records=[]
            for name in ['direct','repeat1','repeat2','repeat3','repeat4','keyboard','story','quiet']:
                page.evaluate("mode=>sessionStorage.setItem('wake-mode',mode)",name)
                page.reload(wait_until='domcontentloaded',timeout=40000)
                if name=='story':
                    for i in range(2):click(page,'read')
                    assert page.evaluate('testBed.starts.length===0')
                    click(page,'read')
                elif name=='keyboard':
                    page.locator('[data-do=classic]').focus()
                    page.keyboard.press('Enter')
                else:click(page,'classic')
                page.wait_for_selector('.cargo.guide')
                if name!='quiet':
                    page.wait_for_function('testBed.first && testBed.after',timeout=8000)
                else:page.wait_for_timeout(550)
                row=page.evaluate('testBed.report()')
                print('probe',name,row)
                records.append(row)
                (dest/'wake.json').write_text(json.dumps(records,indent=2))
                if name!='quiet':
                    assert row['contexts']==1 and len(row['starts'])==1 and row['requests']==1
                    assert row['scheduleMs']>=0 and row['firstMeasuredMs']>=0
                else:
                    assert row['contexts']==0 and row['requests']==0 and len(row['starts'])==0
                    assert not row['firstSamples'] and row['firstMeasuredMs'] is None
            print('PASS isolated music from UI and cheer sounds with normal effects, keyboard and opening story')
            # Music and sound disabled on a cold load must not grab the output device.
            for k in ('pause','ingameSettings','toggle-music','toggle-sound','back','resume'):click(page,k)
            page.wait_for_function("testBed.contexts===1 && testBed.starts.length===1 && testBed.audible()")
            print('PASS double mute did not create audio, both toggles restore output')
            # Simulate a device that refuses to resume until the tap is released.
            page.evaluate("""async()=>{
                const a=testBed,ctx=a.ctx,resume=ctx.resume.bind(ctx)
                a.delivery=[];a.retries=[]
                for(const type of ['pointerdown','pointerup','touchend','click'])
                    window.addEventListener(type,e=>{a.current=e;a.delivery.push(type)},true)
                ctx.resume=()=>{
                    const step=a.current?.eventPhase?a.current.type:'timer'
                    a.retries.push([step,performance.now()])
                    if(step==='pointerup'||step==='touchend'){a.unlocked=step;return resume()}
                    return Promise.reject(new DOMException('Requires release','NotAllowedError'))
                }
                await ctx.suspend()
            }""")
            page.wait_for_function("testBed.ctx.state==='suspended' && testBed.retries.length")
            before=page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1')).active.seq")
            page.locator('.cargo.guide').first.tap()
            print('unlock path',page.evaluate("({state:testBed.ctx.state,inputs:testBed.delivery,attempts:testBed.retries,unlocked:testBed.unlocked})"))
            page.wait_for_function('testBed.audible() && testBed.unlocked',timeout=4500)
            page.wait_for_timeout(220)
            after=page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1')).active.seq")
            assert after==before+1
            recovery=page.evaluate('({events:testBed.delivery,attempts:testBed.retries,release:testBed.unlocked,loops:testBed.starts.length,contexts:testBed.contexts})')
            assert recovery['loops']==recovery['contexts']==1
            recovery['picks']=after-before
            print('PASS recovery at pointer or touch release with exactly one pick',recovery)
            page.evaluate("""async()=>{
                const a=testBed
                a.before=a.ctx.currentTime-a.starts[0][1]
                await a.ctx.close()
            }""")
            page.wait_for_function("testBed.contexts===2 && testBed.starts.length===2 && testBed.audible()",timeout=5500)
            closed=page.evaluate('({before:testBed.before,after:testBed.starts[1][3],requests:testBed.requests.length,loops:testBed.starts.length,contexts:testBed.contexts,states:testBed.states})')
            assert closed['requests']==1 and abs((closed['before']-closed['after']+240/165)%(2*240/165)-240/165)<.08,closed
            print('PASS recovery after a closed device, preserved position and no extra fetch',closed)
            # Keep a pending suspend() until after pageshow, like a fast app switch.
            page.evaluate("""async()=>{
                const a=testBed,c=a.ctx,save=c.suspend.bind(c)
                let done
                c.suspend=()=>new Promise(resolve=>{done=()=>save().then(resolve)})
                window.dispatchEvent(new Event('pagehide'))
                window.dispatchEvent(new Event('pageshow'))
                await done()
                c.suspend=save
            }""")
            page.wait_for_function("testBed.starts.length===3 && testBed.audible()",timeout=5000)
            page.wait_for_timeout(260)
            shown=page.evaluate("({contexts:testBed.contexts,loops:testBed.starts.length,requests:testBed.requests.length,state:testBed.ctx.state})")
            assert shown=={'contexts':2,'loops':3,'requests':1,'state':'running'}
            report={'version':records[0]['version'],'touch':recovery,'closed':closed,'pageReturn':shown}
            (dest/'recovery.json').write_text(json.dumps(report,indent=2))
            print('PASS recovery from pagehide and pageshow before delayed suspension',shown)
        if scenario in ('music-start','music-start-webkit'):
            # Measure actual music reaching the final mix, with every effect disabled.
            # Hold the full track in the page so no timing depends on CI's bandwidth.
            page.add_init_script("""(()=>{
                const key='bay.post.game.v1',save=JSON.parse(localStorage.getItem(key))
                const mode=sessionStorage.getItem('music-case')||'slow'
                save.settings.sound=false
                if(mode==='retry')Object.defineProperty(navigator,'connection',{value:{saveData:true}})
                if(mode==='muted')save.settings.music=false
                if(mode==='story'){save.journey.intro=false;save.active=null}
                if(mode==='cold-3'&&window.OfflineAudioContext)
                    OfflineAudioContext.prototype.decodeAudioData=()=>new Promise(()=>{})
                if(mode==='restart'){
                    Object.defineProperty(window,'OfflineAudioContext',{value:undefined})
                    Object.defineProperty(window,'webkitOfflineAudioContext',{value:undefined})
                }
                localStorage.setItem(key,JSON.stringify(save))
                const a=window.probe={requests:[],starts:[],levels:[],live:0,states:[],events:[]}
                const full=new Promise(complete=>a.release=()=>{a.released=performance.now();complete()})
                const original=window.fetch.bind(window)
                window.fetch=async(u,...opts)=>{
                    if(!String(u).includes('shortcuts-165.mp3'))return original(u,...opts)
                    a.requests.push(performance.now())
                    if(mode==='retry'&&a.requests.length===1)return new Response(null,{status:503})
                    if(mode==='outage'&&!a.backOnline)throw TypeError('no music connection')
                    await full
                    const res=await original(u,...opts),get=res.arrayBuffer.bind(res)
                    res.arrayBuffer=async()=>{const data=await get();a.delivered=performance.now();return data}
                    return res
                }
                document.addEventListener('click',e=>{
                    const action=e.target.closest('[data-do]')?.dataset.do
                    if(action)a.events.push([action,performance.now()])
                    if(!a.tap&&(action==='classic'||(action==='read'&&a.events.length===3))){
                        a.tap=performance.now()
                        if(mode==='slow')setTimeout(a.release,6000)
                    }
                },true)
                const connect=AudioNode.prototype.connect,start=AudioBufferSourceNode.prototype.start
                const decode=AudioContext.prototype.decodeAudioData
                AudioContext.prototype.decodeAudioData=function(data,yes,no){
                    return decode.call(this,data,b=>{if(b.duration>45)a.decodedFull=performance.now();yes(b)},no)
                }
                AudioNode.prototype.connect=function(to,...args){
                    if(to===this.context.destination&&!a.ctx){
                        const ctx=a.ctx=this.context,an=ctx.createAnalyser()
                        an.fftSize=1024
                        connect.call(this,an)
                        if(mode==='capture'){
                            const out=ctx.createMediaStreamDestination(),chunks=[]
                            connect.call(this,out)
                            const rec=new MediaRecorder(out.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:160000})
                            rec.ondataavailable=e=>chunks.push(e.data)
                            a.recording=()=>new Promise(done=>{
                                rec.onstop=()=>{
                                    const reader=new FileReader()
                                    reader.onload=()=>done(reader.result.split(',')[1])
                                    reader.readAsDataURL(new Blob(chunks))
                                }
                                rec.stop()
                            })
                            rec.start()
                        }
                        ctx.addEventListener('statechange',()=>a.states.push([ctx.state,performance.now()]))
                        const samples=new Float32Array(an.fftSize)
                        setInterval(()=>{
                            an.getFloatTimeDomainData(samples)
                            let e=0
                            for(const v of samples)e+=v*v
                            const rms=Math.sqrt(e/samples.length),t=performance.now()
                            a.levels.push([t,rms,ctx.currentTime])
                            if(a.tap&&!a.first&&rms>.002)a.first=t
                        },10)
                    }
                    return connect.call(this,to,...args)
                }
                AudioBufferSourceNode.prototype.start=function(when,offset,...args){
                    if(this.loop){
                        a.live++
                        const node={period:this.loopEnd-this.loopStart,offset:offset-this.loopStart,when,at:performance.now(),rate:this.playbackRate.value}
                        a.starts.push(node)
                        this.addEventListener('ended',()=>{node.end=performance.now();a.live--})
                    }
                    return start.call(this,when,offset,...args)
                }
                a.report=()=>({version:new URL(document.querySelector('script[src*="app.js"]').src).searchParams.get('b'),
                     tap:a.tap,released:a.released,delayMs:a.first-a.tap,starts:a.starts,live:a.live,states:a.states,
                     delivered:a.delivered,decodedFull:a.decodedFull,
                     requests:a.requests,events:a.events,first:a.first,peakRms:Math.max(...a.levels.map(v=>v[1]))})
            })()""")
            page.reload(wait_until='domcontentloaded')
            click(page,'classic')
            page.wait_for_selector('.cargo.guide')
            page.wait_for_function('probe.first && probe.starts.some(n=>n.period>45)',timeout=23000)
            page.wait_for_timeout(450)
            observed=page.evaluate('probe.report()')
            print('music output',observed)
            (dest/'music.json').write_text(json.dumps(observed,indent=2))
            assert 0 <= observed['delayMs'] < 1400 and observed['first'] < observed['released']
            assert observed['live']==1 and len(observed['starts'])==2
            small,full=observed['starts']
            assert abs(small['period']-2*240/165)<.0002 and abs(full['period']-32*240/165)<.0002
            assert abs((full['when']-small['when'])-full['offset'])<.002
            assert 'end' in small and 'end' not in full
            print('PASS music plays before full track and hands off on beat',observed['delayMs'])
            # Sampling at the final output also catches a stopped source or a
            # silent mixer even when start() has already been called.
            windows=page.evaluate("""()=>{const [small,full]=probe.starts,out=[]
                for(let t=small.when+small.period;t<full.when-.13;t+=small.period)out.push(t)
                out.push(full.when)
                return out.map(when=>{
                    const vals=probe.levels.filter(x=>Math.abs(x[2]-when)<.135).map(x=>x[1])
                    return {when,count:vals.length,minRms:Math.min(...vals),maxRms:Math.max(...vals)}
                })
            }""")
            print('transition windows',windows)
            assert len(windows)>=2 and all(w['count']>=3 and w['minRms']>.00005 for w in windows)
            observed['windows']=windows
            observed['more']={}
            def commit(case):
                v=page.evaluate('probe.report()')
                print('case',case,v)
                observed['more'][case]=v
                (dest/'music.json').write_text(json.dumps(observed,indent=2))
                assert v['version']==observed['version']
            def reset(case):
                page.evaluate("k=>sessionStorage.setItem('music-case',k)",case)
                page.reload(wait_until='domcontentloaded',timeout=40000)
            def heard():
                page.wait_for_function("probe.first && probe.live===1 && probe.ctx.state==='running' && probe.levels.at(-1)[1]>.002",timeout=6000)
            def silent():
                page.wait_for_timeout(450)
                assert page.evaluate("probe.live===0 && probe.levels.length>4 && probe.levels.slice(-4).every(x=>x[1]<.0001)")
            def toggle():
                for k in ('pause','ingameSettings','toggle-music','back','resume'):click(page,k)
            def release():
                page.evaluate('probe.release()')
                page.wait_for_function("probe.delivered",timeout=19000)
            def full():
                page.wait_for_function("probe.live===1 && probe.starts.at(-1)?.period>45",timeout=9000)
                heard()
            reset('retry')
            assert page.evaluate('navigator.connection.saveData && probe.requests.length===0')
            click(page,'classic')
            heard()
            page.wait_for_function('probe.requests.length===2')
            assert page.evaluate('probe.starts.length===1 && probe.starts[0].period<3')
            release()
            full()
            assert page.evaluate("probe.starts.length===2 && probe.requests.length===2")
            page.evaluate("probe.ctx.suspend()")
            page.wait_for_function("probe.states.some(x=>x[0]==='suspended') && probe.ctx.state==='running'",timeout=5500)
            heard()
            assert page.evaluate("probe.starts.length===2")
            commit('retry')
            print('PASS data saver, failed first fetch, automatic retry, suspended audio device')
            def muted_start():
                click(page,'classic')
                page.wait_for_timeout(450)
                assert page.evaluate("!probe.ctx && !probe.levels.length && !probe.live && !probe.starts.length && !probe.requests.length")
            reset('muted')
            muted_start()
            assert page.evaluate('probe.requests.length===0 && probe.starts.length===0')
            toggle()
            heard()
            toggle()
            silent()
            release()
            silent()
            assert page.evaluate("probe.starts.length===1 && !JSON.parse(localStorage.getItem('bay.post.game.v1')).settings.music")
            commit('muted')
            reset('persist')
            muted_start()
            assert page.evaluate('!probe.requests.length && !probe.starts.length')
            toggle()
            heard()
            release()
            full()
            assert page.evaluate("probe.requests.length===1 && JSON.parse(localStorage.getItem('bay.post.game.v1')).settings.music")
            commit('persist')
            print('PASS mute during delayed fetch, mute retained through reload, re-enable music')
            reset('background')
            click(page,'classic')
            heard()
            page.wait_for_timeout(560)
            page.evaluate("""()=>{Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))}""")
            page.wait_for_function("probe.ctx.state==='suspended'")
            release()
            page.evaluate("""()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}""")
            page.wait_for_function("probe.ctx.state==='running'")
            page.wait_for_selector('[data-do=resume]')
            silent()
            assert page.evaluate('probe.starts.length===1')
            click(page,'resume')
            full()
            assert page.evaluate('probe.starts.length===2 && probe.starts[1].offset>.35')
            commit('background')
            print('PASS download finished while hidden, no auto-play through the pause screen')
            reset('restart')
            click(page,'classic')
            heard()
            for i in range(2):
                click(page,'pause')
                click(page,'restart')
                page.wait_for_function('n=>probe.starts.length===n && probe.live===1 && probe.levels.at(-1)[1]>.002',arg=i+2)
            release()
            full()
            assert page.evaluate('probe.starts.length===4 && probe.requests.length===1 && probe.starts[3].offset>=16*240/165-.01')
            commit('restart')
            print('PASS fallback without offline decoder, two rapid restarts, single full loop')
            reset('story')
            for _ in range(2):click(page,'read')
            assert page.evaluate('probe.starts.length===0')
            click(page,'read')
            heard()
            assert page.evaluate('probe.first-probe.tap<1400')
            release()
            full()
            commit('story')
            print('PASS opening story stays quiet until third page starts a playable round')
            reset('ready')
            click(page,'settings')
            release()
            page.wait_for_function("probe.decodedFull",timeout=9500)
            click(page,'back')
            silent()
            click(page,'classic')
            full()
            assert page.evaluate("probe.starts.length===1 && probe.first-probe.tap<1400")
            commit('ready')
            print('PASS full music ready before launch uses one source and skips the short loop')
            # Repeat cold taps with the request still held, including a loaded
            # game where the platform's optional offline decoder never answers.
            trials=[]
            for attempt in range(4):
                reset('cold-'+str(attempt))
                click(page,'classic')
                heard()
                v=page.evaluate('probe.report()')
                assert v['live']==1 and len(v['starts'])==1 and v['starts'][0]['period']<3
                assert 0<=v['delayMs']<1400 and v.get('delivered') is None and v.get('decodedFull') is None,v
                trials.append(v)
            observed['coldTaps']=trials
            print('PASS repeated cold taps before transfer, ms',[r['delayMs'] for r in trials])
            if scenario=='music-start':
                import base64
                reset('capture')
                click(page,'classic')
                heard()
                page.wait_for_function('probe.ctx.currentTime-probe.starts[0].when>6.35')
                release()
                full()
                page.wait_for_timeout(1800)
                data=page.evaluate('probe.recording()')
                (dest/'music.webm').write_bytes(base64.b64decode(data))
                commit('capture')
                print('PASS recorded the live mix through two short loops and full music switch')
            reset('outage')
            click(page,'classic')
            heard()
            for i in range(12):
                assert page.evaluate('probe.live===1 && probe.starts.length===1 && probe.levels.at(-1)[1]>.0001')
                page.locator('.cargo.guide').first.tap()
                page.wait_for_timeout(345)
            page.wait_for_selector('[data-do=next]')
            silent()
            assert page.evaluate('probe.requests.length>=2 && !probe.decodedFull')
            click(page,'next')
            heard()
            assert page.evaluate('probe.starts.length===2 && probe.starts[1].period<3')
            page.evaluate("()=>{probe.backOnline=true;window.dispatchEvent(new Event('online'))}")
            release()
            full()
            assert page.evaluate('probe.starts.length===3 && probe.starts[2].offset>=8*240/165-.01')
            commit('outage')
            print('PASS no full music for the entire first board, victory silence, new round and reconnect')
        if scenario in ('audio','praise','tour','relay-film'):
            import base64
            page.add_init_script("""(()=>{
                const connect=AudioNode.prototype.connect, start=AudioBufferSourceNode.prototype.start
                const a=window.meter={starts:[],live:0,max:0,peak:0,measurements:[],chunks:[],calls:[],current:0,gains:[],clips:[]}
                const target=AudioParam.prototype.setTargetAtTime
                AudioParam.prototype.setTargetAtTime=function(val,t,tau){
                    a.gains.push([val,t,tau])
                    return target.call(this,val,t,tau)
                }
                const decode=AudioContext.prototype.decodeAudioData
                AudioContext.prototype.decodeAudioData=function(data,ok,err){
                    return decode.call(this,data,x=>{if(x.duration<3)a.clips.push(x.duration);ok(x)},err)
                }
                AudioNode.prototype.connect=function(to,...args){
                    if(to===this.context.destination && !a.ctx){
                        const ctx=a.ctx=this.context, analyser=ctx.createAnalyser()
                        analyser.fftSize=4096
                        connect.call(this,analyser)
                        const output=ctx.createMediaStreamDestination()
                        connect.call(this,output)
                        a.rec=new MediaRecorder(output.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:160000})
                        a.rec.ondataavailable=e=>a.chunks.push(e.data)
                        const buf=new Float32Array(analyser.fftSize)
                        a.sample=()=>{
                            analyser.getFloatTimeDomainData(buf)
                            let peak=0,energy=0
                            for(const v of buf){peak=Math.max(peak,Math.abs(v));energy+=v*v}
                            a.peak=Math.max(a.peak,peak)
                            return Math.sqrt(energy/buf.length)
                        }
                        setInterval(()=>a.measurements.push([ctx.currentTime,a.sample()]),32)
                    }
                    return connect.call(this,to,...args)
                }
                AudioBufferSourceNode.prototype.start=function(when,offset,...rest){
                    if(this.loop){
                        a.bgm=this
                        a.starts.push([when,offset-this.loopStart,this.loopEnd-this.loopStart,this.buffer.duration])
                        a.live++;a.max=Math.max(a.max,a.live)
                        this.addEventListener('ended',()=>a.live--)
                    }else if(a.clips.includes(this.buffer.duration)){
                        a.calls.push([when,this.buffer.duration,document.querySelector('#meter')?.textContent])
                        a.current++
                        this.addEventListener('ended',()=>a.current--)
                    }
                    return start.call(this,when,offset,...rest)
                }
                a.recording=()=>new Promise(done=>{
                    a.rec.onstop=()=>{
                        const reader=new FileReader()
                        reader.onload=()=>done(reader.result.split(',')[1])
                        reader.readAsDataURL(new Blob(a.chunks))
                    }
                    a.rec.stop()
                })
            })()""")
            page.reload()
            fix_game_seed(page)
        if scenario=='tour':
            # Record one continuous run. A page turn and back allow the browser
            # to unlock its audio context before the first captured gesture.
            chapter(page,0,0)
            click(page,'read')
            chapter(page,0,1)
            click(page,'previous')
            chapter(page,0,0)
            page.wait_for_function("meter.clips.length===4 && meter.ctx.state==='running'",timeout=20000)
            page.wait_for_timeout(1640)
            page.evaluate("""()=>{
                meter.rec.start()
                const start=meter.ctx.currentTime
                meter.log=[]
                function mark(e) {
                  const key=e.target.closest('[data-do]')?.dataset.do
                  if(!key || key.startsWith('take-')!==(e.type==='pointerdown'))return
                  meter.log.push([key,meter.ctx.currentTime-start])
                }
                window.addEventListener('click',mark,true)
                window.addEventListener('pointerdown',mark,true)
            }""")
            page.wait_for_timeout(2670)
            page.locator('.souvenir.bottle').tap()
            chapter(page,0,1)
            page.wait_for_timeout(3570)
            page.locator('.forward').tap()
            chapter(page,0,2)
            page.wait_for_timeout(2940)
            page.locator('.forward').tap()
            page.wait_for_selector('.board')
            page.wait_for_function("meter.live===1 && meter.sample()>.002",timeout=15000)
            art_ready(page)
            page.wait_for_timeout(720)
            page.screenshot(path=dest/'tour-board.png')
            page.wait_for_timeout(780)
            shipments=0
            for turn in range(12):
                page.locator('.cargo.guide').first.tap()
                progress=saved(page)
                done=progress['active']['done'] if progress['active'] else 4
                if done>shipments:
                    shipments=done
                    page.wait_for_timeout(1130 if done==1 else 940)
                else:
                    page.wait_for_timeout(680 if turn==2 else 446)
            page.wait_for_selector('.page-results')
            assert page.locator('.medals .lit').count()==3
            page.wait_for_timeout(2060)
            click(page,'loft')
            art_ready(page)
            page.wait_for_timeout(1260)
            click(page,'furnish-0')
            page.wait_for_timeout(1470)
            click(page,'pet')
            page.wait_for_timeout(1640)
            data=page.evaluate('meter.recording()')
            (dest/'combo.webm').write_bytes(base64.b64decode(data))
            info=page.evaluate('({log:meter.log,calls:meter.calls,peak:meter.peak,starts:meter.starts})')
            (dest/'tour.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
            print('TOUR',info)
            assert info['peak']<.94 and len(info['calls'])==2
            assert len(info['log'])==18 and info['log'][:3][2][0]=='read'
            assert saved(page)['journey']['placed']==[0] and saved(page)['cleared']==1
            print('PASS real opening, first 12 picks, 4 shipments, 3 stars, first furniture and pet')
        if scenario=='praise':
            page.wait_for_timeout(640)
            click(page,'settings')
            click(page,'back')
            page.wait_for_function('meter.clips.length===4',timeout=18000)
            page.evaluate("""()=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=2;p.cleared=1;p.active=null;p.variant=0;localStorage.setItem(k,JSON.stringify(p))}""")
            page.reload()
            fix_game_seed(page)
            click(page,'settings')
            page.wait_for_function('meter.clips.length===4',timeout=18000)
            click(page,'back')
            page.wait_for_function('document.fonts.status==="loaded"')
            page.wait_for_timeout(480)
            page.evaluate('meter.rec.start()')
            page.wait_for_timeout(1050)
            click(page,'classic')
            page.wait_for_function("meter.live===1 && meter.sample()>.002",timeout=20000)
            page.wait_for_timeout(650)
            milestones={6:'Good!',12:'Great!',21:'Amazing!',31:'Unbelievable!'}
            for i,key in enumerate(proof2,1):
                click(page,'take-'+'-'.join(key))
                if i in milestones:
                    page.wait_for_timeout(225)
                    name=milestones[i]
                    assert page.locator('#praise .shout').get_attribute('alt')==name
                    assert page.locator('#praise .shout').evaluate('el=>el.complete && el.naturalWidth>150')
                    assert not page.locator('#praise .quickWord').is_visible()
                    assert page.locator('#praise').evaluate("e=>e.getBoundingClientRect().bottom<document.querySelector('.storage').getBoundingClientRect().top")
                    page.screenshot(path=dest/('tier-'+name[:-1]+'.png'))
                    print('PASS',i,name,page.evaluate('meter.calls.at(-1)'))
                    page.wait_for_timeout(265 if i==31 else 124)
                else:page.wait_for_timeout(285)
            page.wait_for_selector('[data-do=next]')
            page.wait_for_timeout(1180)
            data=page.evaluate('meter.recording()')
            (dest/'combo.webm').write_bytes(base64.b64decode(data))
            a=page.evaluate("""()=>({calls:meter.calls,current:meter.current,peak:meter.peak,gains:meter.gains.filter(x=>x[0]===.42),resume:meter.gains.filter(x=>x[0]===1&&x[2]===.11)})""")
            print('Output',a)
            assert len(a['calls'])==5 and a['current']==0 and a['peak']<.94
            assert len(a['gains'])==5 and len(a['resume'])==5
            assert page.locator('.medals .lit').count()==3
            snap(page,'second-done')
            click(page,'home')
            click(page,'settings')
            click(page,'toggle-motion')
            click(page,'toggle-sound')
            click(page,'back')
            click(page,'help')
            click(page,'practice')
            page.wait_for_timeout(440)
            page.locator('.guide').first.tap()
            page.wait_for_timeout(280)
            assert page.locator('#praise .shout').get_attribute('alt')=='Unbelievable!'
            assert not page.locator('.shard,#fx>*').count()
            assert page.evaluate('meter.calls.length===5')
            page.screenshot(path=dest/'muted.png')
            page.wait_for_selector('[data-do=home]')
            click(page,'home')
            click(page,'settings')
            click(page,'toggle-motion')
            click(page,'toggle-sound')
            click(page,'back')
            click(page,'help')
            click(page,'practice')
            page.wait_for_timeout(1000)
            page.locator('.guide').first.tap()
            page.wait_for_timeout(345)
            assert page.evaluate('meter.calls.length===6')
            assert page.locator('#fx .gain').all_inner_texts()==['+6 秒']
            page.screenshot(path=dest/'rescue.png')
            page.wait_for_selector('[data-do=home]')
            click(page,'home')
            page.evaluate("""()=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=2;p.cleared=1;p.active=null;p.variant=0;localStorage.setItem(k,JSON.stringify(p))}""")
            page.reload()
            fix_game_seed(page)
            click(page,'classic')
            page.wait_for_function("meter.clips.length===4")
            for k in proof2[:6]:click(page,'take-'+'-'.join(k))
            page.wait_for_function('meter.current===1',timeout=1200)
            click(page,'pause')
            page.wait_for_timeout(150)
            assert page.evaluate('meter.current===0 && meter.live===0')
            print('PASS voice duck, toggle, low motion, rescue and pause')
        if scenario=='audio':
            def stats(label):
                a=page.evaluate("""()=>({starts:meter.starts,live:meter.live,max:meter.max,peak:meter.peak,rms:meter.sample(),state:meter.ctx.state})""")
                print(label,a)
                return a
            def quiet(label):
                page.wait_for_timeout(740)
                a=stats(label)
                assert a['live']==0 and a['rms']<.0001,a
            def music():
                page.wait_for_function("meter.live===1 && meter.ctx.state==='running' && meter.sample()>.002",timeout=23000)
            def option(key):
                for k in ('pause','ingameSettings','toggle-'+key,'back','resume'):click(page,k)
            click(page,'settings')
            assert page.locator('[data-do^=toggle]').count()==4 and '难度' not in page.locator('.sheet').inner_text()
            click(page,'back')
            quiet('lobby')
            click(page,'classic')
            music()
            page.wait_for_timeout(1200)
            a=stats('on')
            assert abs(a['starts'][0][2]-32*240/165)<.0001 and a['rms']>.001
            click(page,'pause')
            quiet('paused')
            click(page,'resume')
            music()
            assert stats('continued')['starts'][-1][1]>1
            option('music')
            quiet('music off')
            page.locator('.cargo.guide').first.tap()
            page.wait_for_function("meter.measurements.slice(-8).some(([t,r])=>r>.001)",timeout=1200)
            option('sound')
            quiet('both off')
            option('music')
            music()
            page.wait_for_timeout(600)
            a=stats('music only')
            assert a['rms']>.001
            option('sound')
            music()
            page.evaluate("""()=>{Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))}""")
            page.wait_for_function("meter.ctx.state==='suspended'")
            page.evaluate("""()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}""")
            quiet('visible but paused')
            click(page,'resume')
            music()
            page.evaluate('meter.rec.start()')
            page.wait_for_timeout(770)
            # After the opening star, store three bottles, then clear them all.
            for i,key in enumerate("10 21 01 02 01 11 12 20 22 00 02".split()):
                click(page,'take-'+'-'.join(key))
                page.wait_for_timeout(550 if i%3!=2 else 770)
                if i in (4,5):
                    assert page.locator('#tray .free').count()==(2 if i==4 else 5)
                    rate=page.evaluate('meter.bgm.playbackRate.value')
                    assert abs(rate-(1.035 if i==4 else 1))<.001,rate
                    print('PASS tray tempo',rate)
            page.wait_for_selector('[data-do=next]')
            quiet('won')
            click(page,'next')
            music()
            for key in proof2[:15]:
                click(page,'take-'+'-'.join(key))
                page.wait_for_timeout(355)
            data=page.evaluate('meter.recording()')
            (dest/'combo.webm').write_bytes(base64.b64decode(data))
            snap(page,'combo-audio')
            a=stats('combo')
            assert page.evaluate("meter.calls.length>=3")
            assert a['max']==1 and a['peak']<1 and a['live']==1
            page.wait_for_function("""()=>{let [start,offset,period]=meter.starts.at(-1);return meter.ctx.currentTime>start+period-offset+.55}""",timeout=51000)
            seam=page.evaluate("""()=>{let [start,offset,period]=meter.starts.at(-1);return meter.measurements.filter(([t])=>Math.abs(t-start-period+offset)<.45)}""")
            print('loop seam',seam)
            assert len(seam)>5 and min(v for t,v in seam)>.0005
            assert stats('looped')['live']==1
            click(page,'pause')
            click(page,'exit')
            quiet('exit')
            click(page,'help')
            click(page,'practice')
            music()
            page.wait_for_timeout(1480)
            assert abs(page.evaluate('meter.bgm.playbackRate.value')-1.06)<.001
            page.locator('.cargo.guide').first.tap()
            page.wait_for_selector('[data-do=tryRelay]')
            page.wait_for_timeout(850)
            assert stats('heartbeat and two shipments')['peak']<.94
            click(page,'home')
            click(page,'settings')
            click(page,'toggle-music')
            click(page,'back')
            click(page,'help')
            click(page,'practice')
            page.wait_for_timeout(1900)
            pulse=page.evaluate("""()=>meter.measurements.filter(([t])=>t>meter.ctx.currentTime-1.25).map(([t,v])=>v)""")
            assert max(pulse)>.04 and min(pulse)<.0005 and page.evaluate('meter.live===0')
            print('heartbeat only',max(pulse),min(pulse))
            print('PASS actual output, pause, resume, toggles, background, combo, loop, exit, heartbeat and rescue')
        if scenario in ('teacher','teacher-webkit'):
            def profile():
                return page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            def reset(fields):
                page.evaluate("""f=>{
                  const k='bay.post.game.v1',s=JSON.parse(localStorage.getItem(k))
                  localStorage.setItem(k,JSON.stringify({...s,active:null,...f}))
                }""",fields)
                page.reload(wait_until='domcontentloaded',timeout=40000)
                page.evaluate('document.fonts.ready')
                fix_game_seed(page)
            report={'version':page.evaluate("Array.from(document.scripts).find(i=>i.src.includes('app.js')).src.split('=').pop()"),'turns':[],'goods':{}}
            click(page,'classic')
            snap(page,'first')
            for n in range(12):
                assert page.locator('.cargo.guide .item').get_attribute('alt') in page.locator('.ticket img').evaluate_all("els=>els.map(e=>e.alt)")
                page.locator('.cargo.guide').tap()
                assert page.locator('#tray img').count()==0
                if n<11:
                    s=profile()['active']
                    assert s.get('backCount',0)==0 and s['actions']==n+1
            page.wait_for_selector('.fullStars')
            assert profile()['stars']=={'1':3}
            snap(page,'finished')
            print('PASS teacher 12 guided picks, zero backfills, three stars')
            s=profile()
            reset(dict(level=5,cleared=4,stars={1:2,2:2,3:3,4:2}))
            assert profile()['stars']=={'1':3,'2':2,'3':3,'4':2}
            for k in ('coins','energy','inventory','record','matches','journey'):
                assert s[k]==profile()[k],k
            click(page,'archives')
            assert page.locator('.gapLevel').count()==2
            expect(page.locator('[data-do=play-4]')).to_contain_text('回填 1 件暂存货')
            snap(page,'restored')
            for level in (9,10,12,15,19,20):
                reset(dict(level=level,cleared=level-1))
                click(page,'classic')
                page.wait_for_function("Array.from(document.querySelectorAll('.board img')).every(i=>i.complete&&i.naturalWidth)")
                b=profile()['active']
                goods=sorted(set(o['type'] for o in b['queue']+b['orders']))
                assert not 10<=level<20 or min(goods)>=3
                if level==10:assert {8,9,10}<=set(goods)
                if level==15:assert {12,14,15}<=set(goods)
                assert page.locator('.board').get_attribute('data-station')==('0' if level<20 else '1')
                report['goods'][level]=goods
                snap(page,'level-'+str(level))
                click(page,'pause')
                click(page,'exit')
            print('PASS first star migration, fourth level storage task, early shipments, station schedule',report['goods'])
            page.set_viewport_size({'width':320,'height':568})
            click(page,'rush')
            expect(page.locator('.page-rush')).to_contain_text('每单加 1 秒')
            snap(page,'rush-menu')
            click(page,'rushNow')
            assert page.locator('#tray .free').count()==6
            expect(page.locator('#lead')).to_contain_text('每单 +1 秒')
            snap(page,'rush-six')
            assert page.evaluate("""()=>{
              const a=[...document.querySelectorAll('#tray .slot')].map(e=>e.getBoundingClientRect())
              return a[0].left>=0&&a[5].right<=innerWidth&&a.every((r,i)=>r.width>36&&(!i||r.left>a[i-1].right))
            }""")
            click(page,'pause')
            click(page,'exit')
            for w,h,reduce in [(390,844,False),(320,480,True)]:
                page.set_viewport_size({'width':w,'height':h})
                reset(dict(settings={**profile()['settings'],'motion':not reduce}))
                click(page,'relay')
                click(page,'local')
                assert page.locator('#tray .slot').count()==5
                page.evaluate("""()=>{
                  const cover=document.querySelector('.turnCurtain')
                  window.rounds=[]
                  new MutationObserver(()=>{
                    if(!cover.hidden)rounds.push({start:performance.now(),text:cover.innerText,time:document.querySelector('#time').innerText})
                    else if(rounds.length&&rounds.at(-1).ms==null)Object.assign(rounds.at(-1),{ms:performance.now()-rounds.at(-1).start,clock:document.querySelector('#time').innerText})
                  }).observe(cover,{attributes:true,attributeFilter:['hidden']})
                }""")
                for n,cell in enumerate("02 10 01 00 12 22 21 20 11 00 02".split()):
                    page.locator('#g'+cell+':enabled').tap()
                    if n not in (4,9):continue
                    color='蓝方' if n==4 else '橙方'
                    expect(page.locator('.passTicket strong')).to_have_text('换'+color)
                    assert page.locator('.cargo:enabled').count()==0
                    assert page.locator('.pips .off').count()==0
                    if reduce:assert not page.locator('.passTicket').evaluate('e=>e.getAnimations({subtree:true}).length')
                    assert page.evaluate("""()=>{
                      const r=s=>document.querySelector(s).getBoundingClientRect()
                      return r('.passTicket').top>r('#orders').bottom&&r('.passTicket').bottom<r('#tray').top&&
                        r('.passTicket strong').right<r('.passTicket').right&&r('.passTicket .face').left>0
                    }""")
                    page.keyboard.press('3')
                    page.locator('.passTicket').tap()
                    page.wait_for_timeout(150)
                    page.screenshot(path=dest/('change-'+str(w)+'-'+str(n)+'.png'))
                    assert page.locator('.pips .off').count()==0
                    page.wait_for_selector('.cargo:enabled')
                    assert page.locator('.pips .off').count()==0
                    assert not page.locator('.passTicket').count()
                turns=page.evaluate('rounds')
                print('PASS same phone',w,turns)
                assert len(turns)==2 and all(950<=t['ms']<1250 and t['clock']==t['time'] for t in turns),turns
                report['turns']+=turns
                assert page.locator('.pips .off').count()==1
                # Dismiss and restart while the third handoff has the shelves locked.
                for cell in '01 22 00 10'.split():page.locator('#g'+cell+':enabled').tap()
                expect(page.locator('.passTicket strong')).to_have_text('换蓝方')
                click(page,'pause')
                click(page,'restart')
                page.wait_for_selector('.cargo:enabled')
                assert not page.locator('.passTicket').count()
                page.keyboard.press('3')
                expect(page.locator('.pips .off')).to_have_count(1)
                page.wait_for_timeout(1040)
                expect(page.locator('.pips .off')).to_have_count(1)
                click(page,'pause')
                click(page,'exit')
            (dest/'teacher.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
            print('PASS all four teacher adjustments')
        if scenario=='game':
            snap(page,'home')
            click(page,'classic')
            snap(page,'start')
            assert '亮圈' in page.locator('#bubble').inner_text()
            solve(page)
            snap(page,'done')
            assert page.locator('.medals .lit').count()==3
            click(page,'book')
            assert page.locator('.collectible').count()==12
            assert page.locator('.collectible.claimed').count()==1
            snap(page,'stamps')
            click(page,'back')
            receipt(page,'classic')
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
            # Use a repeatable six-slot overflow. A random run can still
            # be playing after 60 taps thanks to automatic backfills.
            fix_game_seed(page)
            click(page,'rushNow')
            snap(page,'rush')
            for rc in '01 10 11 00 02 00 01 02 02 20 00 01 12 10 11 12'.split():
                click(page,'take-'+'-'.join(rc))
            page.wait_for_selector('[data-do=poster]')
            assert page.locator('#tray .slot').count()==6 and not page.locator('#tray .free').count()
            assert page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1')).rushBest")==2
            print('PASS rush confirmed six occupied slots and two deliveries before receipt')
            receipt(page,'rush')
            for w,h in [(320,568),(430,932),(1280,856)]:
                tab=new(w,h)
                snap(tab,'home'+str(w))
                click(tab,'classic')
                snap(tab,'board'+str(w))
                tab.close()
        if scenario.startswith(('handoff','split-')) or scenario=='relay-film':
            import math
            # Two browser contexts, each with its own profile. Only the random
            # board seed is fixed. Measure input and observer times on a common
            # clock, independent of the runner's commands and screenshots.
            paths=[
                '02 10 01 00 12 22 21 20 11 00 02 01 22 00 10 20 01 02 21 21 22 20 11 12',
                '21 20 00 22 01 02 11 12 02 10 00 01 21 22 01 12 20 22 11 00 21 20 02 00 02 10 10 11 22 12 11 10 12 20 21 01',
                '02 21 00 22 10 12 11 20 01 22 12 20 01 00 11 10 12 02 02 21 11 01 00 10 10 12 20 11 02 01 00 21 02 22 01 21 22 12 00 00 02 20 21 22 20 10 11 01'
            ]
        if scenario=='relay-film':
            host=page
            click(host,'relay')
            click(host,'create')
            host.wait_for_function("document.querySelector('#network')?.textContent.includes('邀请')",timeout=24000)
            code=host.locator('#roomCode').inner_text()
            guest=new(390,844,url+'#room='+code)
            pair=[host,guest]
            for t in pair:t.wait_for_selector('[data-do=ready]',timeout=26000)
            host.wait_for_function("meter.clips.length===4 && meter.ctx.state==='running'",timeout=19000)
            for t in pair:click(t,'ready')
            for t in pair:t.wait_for_selector('#clockin')
            assert host.evaluate("meter.starts.length===0 && meter.live===0")
            start=host.evaluate("()=>{meter.rec.start();meter.zero=meter.ctx.currentTime;return performance.timeOrigin+performance.now()}")
            def marker():
                stamps=[]
                for t in pair:
                    stamps.append(t.evaluate("""()=>{
                        let flag=document.createElement('div')
                        flag.style.cssText='background:#fa05ef;position:fixed;top:0;left:0;width:40px;height:40px;z-index:4000'
                        document.body.append(flag)
                        setTimeout(()=>flag.remove(),330)
                        return performance.timeOrigin+performance.now()
                    }"""))
                return stamps
            flash=marker()
            host.wait_for_function("!document.getElementById('clockin') && meter.live===1 && meter.sample()>.002",timeout=16000)
            print('PASS relay film host has a silent BGM channel until play starts and a live mix after')
            for t in pair:
                t.wait_for_selector('#clockin',state='detached',timeout=16000)
                t.evaluate("""()=>{
                 let time=()=>performance.timeOrigin+performance.now()
                 window.sample={start:time(),inputs:[],changes:[]}
                 const bar=document.querySelector('.matchbar')
                 new MutationObserver(()=>{
                    const n=(Number(bar.querySelector('strong')?.textContent.match(/[0-9]+/)?.[0]||1)-1)*5+bar.querySelectorAll('.pips .off').length
                    if(!n||n<=sample.changes.length)return
                    while(n>sample.changes.length)sample.changes.push({at:time(),live:!!document.querySelector('.cargo:enabled')})
                 }).observe(bar,{childList:true,subtree:true,attributes:true,characterData:true})
                 document.addEventListener('pointerdown',e=>{
                  const target=e.target.closest('.cargo')
                  if(target&&!target.disabled)sample.inputs.push({at:time(),seq:sample.changes.length+1,x:e.clientX,y:e.clientY})
                 },true)
                }""")
            host.wait_for_function('meter.live===1 && meter.sample()>.002',timeout=20000)
            host.wait_for_timeout(600)
            for n,cell in enumerate(paths[0].split()):
                lead=(n//5)%2
                active=pair[lead]
                active.locator('#g'+cell+':enabled').tap()
                if n%5==4:
                    pair[1-lead].wait_for_selector('.cargo:enabled')
                    assert not active.locator('.cargo:enabled').count()
                active.wait_for_timeout(495 if n%5==4 else (334,303,388,378,310)[n%5])
            for t in pair:
                t.wait_for_selector('.page-results',timeout=20000)
                assert '一起下班' in t.locator('.page-results h2').inner_text()
            host.wait_for_timeout(2050)
            endmarker=marker()
            samples=[t.evaluate('sample') for t in pair]
            assert sum(len(s['inputs']) for s in samples)==24 and all(len(s['changes'])==24 for s in samples)
            for n in (5,10,15,20):
                assert not samples[(n//5)%2]['changes'][n-1]['live']
                next_touch=next(t for t in samples[(n//5)%2]['inputs'] if t['seq']==n+1)
                assert next_touch['at']-samples[(n//5)%2]['changes'][n-1]['at']>=990
                assert not samples[1-(n//5)%2]['changes'][n-1]['live']
            host.wait_for_timeout(600)
            track=host.evaluate('meter.recording()')
            (dest/'combo.webm').write_bytes(base64.b64decode(track))
            info=host.evaluate('({zero:meter.zero,calls:meter.calls,peak:meter.peak,starts:meter.starts})')
            assert info['peak']<.95
            (dest/'relay.json').write_text(json.dumps(dict(start=start,flash=flash,endmarker=endmarker,samples=samples,info=info),indent=2))
            guestvid=guest.video
            guest.context.close()
            guestvid.save_as(str(dest/'guest.webm'))
            guestvid.delete()
            print('PASS simultaneous screen recording, 24 real taps, 4 passes, 8 orders and actual host audio',info['peak'])
        if scenario.startswith('split-'):
            # Each role runs in a separate browser on a separate cloud runner.
            # The ephemeral test room is the only shared input. Never combine
            # their local timestamp readings into a one-way delay.
            side=0 if scenario.startswith('split-host') else 1
            code=os.environ['TAPS']
            alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
            assert len(code)==6 and all(c in alphabet for c in code)
            if not side:
                fix_game_seed(page)
                page.evaluate("""numbers=>{
                 const rand=crypto.getRandomValues.bind(crypto)
                 crypto.getRandomValues=x=>{if(x instanceof Uint8Array&&x.length===6){x.set(numbers);return x}
                  return rand(x)}
                }""",[alphabet.index(c) for c in code])
                click(page,'relay')
                click(page,'create')
                page.wait_for_selector('#roomCode')
                assert page.locator('#roomCode').inner_text()==code
            else:
                page=new(360,740,url+'#room='+code)
            page.wait_for_selector('[data-do=ready]',timeout=139000)
            items=[]
            for stage,route in enumerate(paths):
                click(page,'rematch' if stage else 'ready')
                page.wait_for_selector('.handoff',timeout=28000)
                page.wait_for_function("!document.getElementById('clockin') && !document.querySelector('#app').inert",timeout=16000)
                links=[]
                steps=route.split()
                for n in range(0,len(steps),5):
                    if (stage+n//5)%2!=side:continue
                    page.wait_for_function("""turn=>{
                      const label=document.querySelector('.handoff strong')
                      return label?.textContent.includes('第 '+turn+' 轮')&&!!document.querySelector('.cargo:enabled')&&label.textContent.includes('轮到你了')
                    }""",arg=n//5+1,timeout=23000)
                    links.append(page.locator('#route span').inner_text())
                    if n<10:snap(page,'my-turn-'+str(stage+1))
                    for cell in steps[n:n+5]:
                        page.locator('#g'+cell+':enabled').tap()
                        page.wait_for_timeout(99)
                    if n+5<len(steps):assert not page.locator('.cargo:enabled').count()
                page.wait_for_selector('[data-do=poster]',timeout=27000)
                assert '一起下班' in page.locator('.sheet h2').inner_text()
                assert page.evaluate("Object.values(JSON.parse(localStorage.getItem('bay.post.game.v1')).pairs)[0].best")==stage+1
                result=page.locator('.receipt>div').evaluate_all("els=>els.map(el=>[el.querySelector('strong').innerText,el.querySelector('small').innerText])")
                count=[int(r[0].split()[0]) for r in result]
                totals=[int(r[0].split()[3]) for r in result]
                assert sum(count)==len(steps) and sum(totals)==8+stage*4,(count,totals)
                print('PASS split round',side,stage+1,links,count,totals)
                snap(page,'two-computers-'+str(stage+1))
                items.append(dict(level=stage+1,links=links,results=result,picks=count,orders=totals))
            (dest/'split.json').write_text(json.dumps({'side':side,'stages':items},ensure_ascii=False,indent=2))
            page.wait_for_timeout(3000)
            print('PASS independent cloud peer',side)
        if scenario.startswith('handoff'):
            host=page
            friend=new(360,740)
            pair=[host,friend]
            blocked_assets=set()
            def reject_art(request):
                blocked_assets.add(request.request.url.split('/')[-1].split('?')[0])
                request.abort()
            for t in pair:
                if 'artloss' in scenario:
                    t.route('**/art/cargo-*.webp',reject_art)
                    t.route('**/art/slot-guides.webp',reject_art)
                    # Install before the solo warm-up as well as room creation.
                    t.reload(wait_until='domcontentloaded')
                    if t.locator('.cinema').count():click(t,'leaveStory')
                fix_game_seed(t)
                t.evaluate("""mode=>{
                 window.pipes=[]
                 window.directPackets=0
                 window.dropCount=0
                 window.muteUntil=0
                 window.timeLog=[]
                 window.receiveLog=[]
                 // Log only starts; polling during a pick would bias latency.
                 window.roundAudio={cues:[],music:[]}
                 const at=()=>({time:performance.now(),countdown:!!document.getElementById('clockin')})
                 // The scheduled oscillator frequency may not be visible in
                 // .value until the next audio rendering quantum.
                 const notes=new WeakMap(),setValue=AudioParam.prototype.setValueAtTime
                 AudioParam.prototype.setValueAtTime=function(value,when){
                   notes.set(this,value)
                   return setValue.call(this,value,when)
                 }
                 const buf=AudioBufferSourceNode.prototype.start,osc=OscillatorNode.prototype.start
                 AudioBufferSourceNode.prototype.start=function(...args){
                   if(this.loop)roundAudio.music.push({...at(),period:this.loopEnd-this.loopStart})
                   return buf.apply(this,args)
                 }
                 OscillatorNode.prototype.start=function(...args){
                   if(notes.get(this.frequency)===390)roundAudio.cues.push(at())
                   return osc.apply(this,args)
                 }
                 function watchData(channel){
                  channel.addEventListener('message',evt=>{
                   const p=JSON.parse(evt.data)
                   if(p.t==='data'&&p.log?.length)receiveLog.push([p.log.at(-1)[4]+1,performance.timeOrigin+performance.now()])
                  })
                  return channel
                 }
                 if(mode.includes('light')){
                  const style=document.createElement('style')
                  style.textContent='.board *,#fx *{filter:none!important} .board .belt{animation:none}body:before{display:none}'
                  document.head.append(style)
                 }
                 if(mode.includes('quiet')){
                  document.querySelector('[data-do=settings]').click()
                  document.querySelector('[data-do*="motion"]').click()
                  document.querySelector('.sheet .close').click()
                 }
                 const mute=()=>performance.now()<window.muteUntil
                 if(mode.includes('handoff-loss')||mode.includes('slow')){
                  const wsSend=WebSocket.prototype.send
                  WebSocket.prototype.send=function(...args){
                   if(mute()){dropCount++;return}
                   return wsSend.apply(this,args)
                  }
                 }
                 if(window.RTCDataChannel){
                  const send=RTCDataChannel.prototype.send
                  RTCDataChannel.prototype.send=function(...args){
                   if(mute()){dropCount++;return}
                   if(typeof args[0]==='string'){
                    const p=JSON.parse(args[0])
                    if(p.pause)timeLog.push(p.pause)
                   }
                   const value=send.apply(this,args)
                   if(typeof args[0]==='string'&&JSON.parse(args[0]).t==='data')window.directPackets++
                   return value
                  }
                 }
                 if(mode.includes('broker'))window.RTCPeerConnection=undefined
                 else if(window.RTCPeerConnection){
                  const RTC=RTCPeerConnection
                  window.RTCPeerConnection=class extends RTC {
                   constructor(...opts){super(...opts);pipes.push(this);this.addEventListener('datachannel',e=>watchData(e.channel))}
                   createDataChannel(...opts){return watchData(super.createDataChannel(...opts))}
                  }
                 }
                 const epoch=()=>performance.timeOrigin+performance.now()
                 window.watchTurns=()=>{
                  const bar=document.querySelector('.matchbar')
                  const sheet=document.querySelector('.storage')
                  timeLog.length=receiveLog.length=0
                  const record=window.traceTurns={inputs:[],changes:[],replacements:0,gaps:[]}
                  let prior,request
                  const frame=now=>{
                   if(prior)record.gaps.push(now-prior)
                   prior=now
                   request=requestAnimationFrame(frame)
                  }
                  request=requestAnimationFrame(frame)
                  const localSignal=document.querySelector('#route')
                  const route=document.querySelector('.location')
                  if(localSignal)record.overlap=localSignal.getBoundingClientRect().right>route.getBoundingClientRect().left+1
                  const see=()=>{
                   const step=Number(bar.querySelector('strong').innerText.match(/[0-9]+/)[0])
                   const n=(step-1)*5+bar.querySelectorAll('.pips .off').length
                   if(!n)return
                   const live=!!sheet.querySelector('.cargo:enabled')&&!sheet.closest('[inert]')
                   const when=epoch()
                   const shield=!!document.querySelector('.turnCurtain:not([hidden]) .passTicket')
                   if(n===record.changes.length&&live&&!record.changes[n-1].live)record.changes[n-1].unlock??=when
                   while(n>record.changes.length)record.changes.push({when,live,shield,batched:n>record.changes.length+1})
                  }
                  const a=new MutationObserver(see)
                  a.observe(bar,{subtree:true,childList:true,characterData:true,attributes:true})
                  const b=new MutationObserver(ch=>{record.replacements+=ch.reduce((s,m)=>s+Array.from(m.removedNodes).filter(el=>el.matches?.('.rack')).length,0)})
                  b.observe(sheet,{childList:true})
                  const down=e=>{
                   const target=e.target.closest('.cargo')
                   if(target&&!target.disabled&&!target.closest('[inert]')){
                    if(mode.includes('handoff-loss')&&record.changes.length%5===4)window.muteUntil=performance.now()+50
                    if(mode.includes('slow')&&record.changes.length%5===4)window.muteUntil=performance.now()+315
                    record.inputs.push({at:epoch(),id:target.id,seq:record.changes.length+1,direct:localSignal?.dataset.link==='direct'})
                   }
                  }
                  document.addEventListener('pointerdown',down,true)
                  window.stopTurns=()=>{a.disconnect();b.disconnect();document.removeEventListener('pointerdown',down,true);cancelAnimationFrame(request);return {...record,timeLog,receiveLog}}
                 }
                }""",scenario)
            click(host,'relay')
            click(host,'create')
            host.wait_for_function("document.querySelector('#network')?.textContent.includes('邀请')",timeout=23000)
            code=host.locator('#roomCode').inner_text()
            click(friend,'relay')
            click(friend,'join')
            friend.locator('input.code').fill(code)
            click(friend,'enter')
            for t in pair:t.wait_for_selector('[data-do=ready]',timeout=24000)
            play=[]
            def pct(vals):
                return [round(sorted(vals)[max(0,math.ceil(p*len(vals))-1)],2) for p in (.5,.95,1)] if vals else []
            def stats(samples):
                return {x:pct([m[x] for m in samples if x in m]) for x in ['local','peer','handoff']}
            swaps=0
            rAF=[]
            paused=[]
            for stage,route in enumerate(paths):
                for t in pair:click(t,'rematch' if stage else 'ready')
                for t in pair:
                    t.wait_for_selector('.handoff',timeout=20000)
                    t.wait_for_function("!document.getElementById('clockin') && !document.querySelector('#app').inert",timeout=16000)
                    t.evaluate('watchTurns()')
                print('Route',stage,[t.evaluate("""()=>[document.querySelector('#route')?.innerText,pipes.map(p=>[p.iceConnectionState,p.connectionState,p.signalingState]),directPackets]""") for t in pair])
                if not stage:
                    snap(host,'start-relay')
                    for t in pair:
                        broken=t.evaluate("Array.from(document.querySelectorAll('.board img')).filter(i=>!i.naturalWidth).map(i=>i.src)")
                        assert not broken,broken
                    if 'artloss' in scenario:
                        assert len(blocked_assets)==7,blocked_assets
                        for t in pair:
                            assert not t.locator('.cargo .baked,.board.withGuides').count()
                            assert t.locator('.cargo img[src*=".svg"]').count()==9
                        print('PASS all seven optional rasters unavailable; both peers display nine original vector icons')
                    elif scenario=='handoff':
                        assert host.locator('.cargo .baked').count()==9
                        assert host.locator('.withGuides').count()==1
                assert not pair[1-stage%2].locator('.cargo:enabled').count()
                for n,cell in enumerate(route.split()):
                    i=(stage+n//5)%2
                    t=pair[i]
                    tile=t.locator('#g'+cell+':enabled')
                    tile.tap(timeout=7500)
                    if n==3 and not stage:
                        waiting=pair[1-i]
                        waiting.wait_for_selector('.matchbar.incoming')
                        assert not waiting.locator('.cargo:enabled').count()
                        assert '准备接棒' in waiting.locator('.handoff strong').inner_text()
                        snap(waiting,'waiting-relay')
                    if n==4 and not stage:
                        pair[1-i].wait_for_selector('.cargo:enabled')
                        assert not t.locator('.cargo:enabled').count()
                        snap(friend,'received-relay')
                        snap(host,'sent-relay')
                        if 'slow' in scenario:
                            click(host,'pause')
                            host.wait_for_function("document.querySelector('.page-pause')?.innerText.includes('本局交棒已停表')")
                            snap(host,'wait-accounted')
                            click(host,'resume')
                    if scenario.startswith('handoff-cut') and n==12 and not stage:
                        print('Closing path mid-turn',host.evaluate("pipes.map(x=>x.connectionState)"))
                        host.evaluate('pipes.forEach(x=>x.close())')
                    if n%5!=4:t.wait_for_timeout(110)
                for t in pair:t.wait_for_selector('[data-do="poster"]',timeout=20000)
                entries=[t.evaluate('stopTurns()') for t in pair]
                assert sum(len(x['inputs']) for x in entries)==len(route.split()),entries
                assert all(len(x['changes'])==len(route.split()) for x in entries),entries
                pauses=[0]+[z[1] for z in sorted(set(tuple(z) for d in entries for z in d['timeLog']))]
                paused.extend([v-u for u,v in zip(pauses,pauses[1:])])
                for i,data in enumerate(entries):
                    rAF.extend(data['gaps'])
                    assert not data.get('overlap',False)
                    for touch in data['inputs']:
                        n=touch['seq']
                        a=data['changes'][n-1]
                        z=entries[1-i]['changes'][n-1]
                        assert touch['id']=='g'+route.split()[n-1]
                        sample=dict(level=stage+1,seq=n,local=round(a['when']-touch['at'],3),peer=round(z['when']-touch['at'],3),direct=touch['direct'],batched=z['batched'])
                        when=next((at for seq,at in entries[1-i]['receiveLog'] if seq==n),None)
                        if when:
                            sample['toDirectEvent']=round(when-touch['at'],3)
                            sample['peerUpdate']=round(z['when']-when,3)
                        if n%5==0 and n<len(route.split()):
                            assert not z['live'] and not a['live'] and z['shield'] and a['shield'],(sample,z,a)
                            assert 'unlock' in z and 'unlock' not in a,(sample,z,a)
                            sample['hold']=round(z['unlock']-z['when'],3)
                            assert 950<=sample['hold']<1800,(sample,z)
                            sample['handoff']=sample['peer']
                        play.append(sample)
                    swaps+=data['replacements']
                both=[t.locator('.sheet h2').inner_text() for t in pair]
                assert both[0]==both[1] and '爆仓' not in both[0],both
                for t in pair:
                    assert t.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1')).pairs && Object.values(JSON.parse(localStorage.getItem('bay.post.game.v1')).pairs)[0].best")==stage+1
                print('PASS relay stage',stage+1,both[0],stats([s for s in play if s['level']==stage+1]),'direct',sum(x['direct'] for x in play))
            report={'measure':'pointerdown to DOM change in ms, median/p95/max','all':stats(play),'direct':stats([s for s in play if s['direct']]),'broker':stats([s for s in play if not s['direct']]),'samples':len(play),'passes':sum('handoff' in x for x in play),'removedRacks':swaps,'batched':sum(x['batched'] for x in play),'directPicks':sum(x['direct'] for x in play)}
            report['directMessages']=sum(t.evaluate('directPackets') for t in pair)
            report['drops']=sum(t.evaluate('dropCount') for t in pair)
            report['blockedArt']=sorted(blocked_assets)
            clocks=[t.evaluate('roundAudio') for t in pair]
            for clock in clocks:
                assert len(clock['cues'])==3 and not any(x['countdown'] for x in clock['music']+clock['cues']),clock
                starts=[x['time'] for x in clock['cues']]+[float('inf')]
                assert all(any(a<=m['time']<b for m in clock['music']) for a,b in zip(starts,starts[1:])),clock
            (dest/'round-audio.json').write_text(json.dumps(clocks,indent=2))
            print('PASS one go cue and BGM per round after countdown on both peers across three relay stages')
            report['directArrival']=pct([e['toDirectEvent'] for e in play if 'toDirectEvent' in e])
            report['frameIntervals']=pct(rAF)
            report['holdMS']=pct([e['hold'] for e in play if 'hold' in e])
            report['freezeCount']=len(paused)
            report['freezeMS']=pct(paused)
            print('Measured time',report['directArrival'],report['frameIntervals'],len(paused),report['freezeMS'])
            print('PASS relay timing',report)
            print('Path counters',report['directPicks'],report['directMessages'])
            (dest/'timing.json').write_text(json.dumps({**report,'events':play},indent=2))
            assert report['samples']==108 and report['passes']==20
            assert min(x['peer'] for x in play)>=-2
            if 'handoff-loss' in scenario:assert report['drops']>=20
            if 'artloss' in scenario:assert report['drops']==0 and len(blocked_assets)==7
            if 'slow' in scenario:assert report['drops']>=20 and len(paused)==20 and min(paused)>1265,paused
            if scenario=='handoff':assert len(paused)==20 and min(paused)>=1000,paused
            if 'broker' in scenario:assert report['directPicks']==report['directMessages']==0
            if 'cut' in scenario:assert 0<report['directPicks']<75 and report['directMessages']>0
            if scenario=='handoff':assert report['directPicks']>=72 and report['directMessages']>0
            assert report['removedRacks']<=180
            snap(friend,'both-finished')
            friend.close()
        if scenario=='social-entry':
            for mode in ('relay','duel'):
                t=new(375,667,url+'#'+mode)
                t.wait_for_selector('[data-do=create]')
                assert not t.locator('.cinema').count()
                assert ('双人接力' if mode=='relay' else '好友对决') in t.locator('.sheet h2').inner_text()
                assert t.locator('[data-do=join]').is_visible()
                assert t.locator('[data-do=match]').is_visible()
                assert not t.evaluate('location.hash')
                snap(t,'enter-'+mode)
                t.close()
            print('PASS direct launch of both online modes before intro')
        if scenario in ('live','duel','relay'):
            def paired(mode,codejoin=False):
                global page
                host=page
                click(host,mode)
                click(host,'create')
                host.wait_for_selector('#roomCode')
                code=host.locator('#roomCode').inner_text()
                host.wait_for_function("document.querySelector('#network')?.textContent.includes('邀请')",timeout=20000)
                snap(host,'lobby-'+mode)
                friend=new(360,740,url+('#room='+code if not codejoin else ''))
                if codejoin:
                    click(friend,mode)
                    click(friend,'join')
                    friend.locator('input.code').fill(code.lower())
                    click(friend,'enter')
                try:
                    for t in [host,friend]:t.wait_for_selector('[data-do="ready"]',timeout=18000)
                    snap(friend,'ready-'+mode)
                    for t in [host,friend]:click(t,'ready')
                    for t in [host,friend]:
                        t.wait_for_selector('.cargo')
                        t.wait_for_function("!document.getElementById('clockin')",timeout=12000)
                    snap(host,'host-'+mode)
                    snap(friend,'friend-'+mode)
                    if mode=='relay':
                        assert not friend.locator('.cargo:enabled').count()
                        for i in range(5):
                            host.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];(list.find(e=>want.includes(e.querySelector('img').alt))||list[0]).click()}""")
                            host.wait_for_timeout(110)
                        friend.wait_for_selector('.cargo:enabled')
                        assert not host.locator('.cargo:enabled').count()
                        snap(friend,'myturn')
                        assert host.locator('.storage').inner_text()==friend.locator('.storage').inner_text()
                        assert host.locator('#orders').inner_text()==friend.locator('#orders').inner_text()
                        click(friend,friend.locator('.cargo:enabled').first.get_attribute('data-do'))
                    for i in range(40):
                        if host.locator('[data-do="poster"]').count():break
                        t=friend if mode=='relay' and not host.locator('.cargo:enabled').count() else host
                        t.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];(list.find(e=>!want.includes(e.querySelector('img').alt))||list[0])?.click()}""")
                        t.wait_for_timeout(190)
                    for t in [host,friend]:t.wait_for_selector('[data-do="poster"]',timeout=16000)
                    a=host.locator('.sheet h2').inner_text()
                    z=friend.locator('.sheet h2').inner_text()
                    print('MATCH',mode,a,z)
                    assert a==z
                    snap(host,'receipt-'+mode)
                    snap(friend,'receipt-guest-'+mode)
                    receipt(host,mode)
                    receipt(friend,mode+'-guest')
                    click(host,'rematch')
                    friend.wait_for_function("document.querySelector('[data-do=rematch]')?.textContent.includes('接受')")
                    click(friend,'rematch')
                    for t in [host,friend]:t.wait_for_selector('#clockin')
                    for t in [host,friend]:
                        t.wait_for_selector('#clockin',state='detached')
                        assert len(t.locator('.cargo').all())==9
                    if mode=='relay':assert not host.locator('.cargo:enabled').count()
                    snap(host,'rematch-'+mode)
                    print('PASS '+mode)
                finally:
                    snap(host,'host-final-'+mode)
                    snap(friend,'guest-final-'+mode)
                    friend.close()
            if scenario!='relay':paired('duel')
            if scenario=='live':page=new()
            if scenario!='duel':paired('relay',True)
        if scenario=='rewards':
            click(page,'classic')
            for i in range(12):
                if i==2:page.locator('#g10').tap()
                else:page.locator('.cargo.guide').first.tap()
                if i==2:
                    snap(page,'stored')
                    assert page.locator('#tray img').count()==1
                if i==3:
                    snap(page,'autofill')
                    assert page.locator('#tray img').count()==0
            page.wait_for_selector('[data-do=bonus]')
            click(page,'bonus')
            page.wait_for_timeout(900)
            snap(page,'playing')
            page.wait_for_selector('[data-do=next]',timeout=11000)
            assert page.locator('[data-do=bonus]').count()==0
            click(page,'next')
            click(page,'extra')
            page.wait_for_timeout(600)
            click(page,'back')
            assert page.locator('.order').count()==2
            click(page,'extra')
            page.wait_for_selector('#orders.three',timeout=12000)
            snap(page,'three')
            click(page,'pause')
            click(page,'exit')
            click(page,'classic')
            assert page.locator('.order').count()==3
            click(page,'pause')
            click(page,'exit')
            print('PASS bonus, extra, persistence')
            page.evaluate("""()=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=10;p.cleared=9;p.active=null;p.energy=0;localStorage.setItem(k,JSON.stringify(p))}""")
            page.reload()
            click(page,'classic')
            click(page,'refill')
            page.wait_for_selector('[data-do=classic]:not([inert])',timeout=12000)
            page.wait_for_function("document.querySelector('#energy')?.textContent==='5/5'",timeout=12000)
            click(page,'classic')
            snap(page,'tools')
            click(page,'prop-0')
            click(page,'use-0')
            assert page.locator('#tray .slot').count()==6
            click(page,'prop-0')
            click(page,'get-0')
            page.wait_for_function("document.querySelectorAll('#tray .slot').length===7",timeout=11000)
            click(page,'prop-1')
            click(page,'use-1')
            click(page,'prop-2')
            click(page,'use-2')
            def wrong():
                page.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];(list.find(e=>!want.includes(e.querySelector('img').alt))||list[0])?.click()}""")
            for i in range(20):
                wrong()
                if page.locator('#tray img').count(): break
            stored=page.locator('#tray img').count()
            assert stored>0
            click(page,'prop-3')
            click(page,'use-3')
            assert page.locator('#tray img').count()==0
            expect(page.locator('#stored-count')).to_be_visible()
            expect(page.locator('#stored-count')).to_have_text('× '+str(stored))
            snap(page,'bag')
            def fixture(done,revivals):
                page.evaluate("""([done,revivals])=>{
                    const k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k)),b=p.active
                    const order=(type,id)=>({type,id,have:0,need:3})
                    Object.assign(b,{done,shipped:done,revivals,total:16,actions:done*3+4,seq:done*3+4,bag:[],tray:[2,2,2,4,null],orders:[order(0,done),order(1,done+1)],queue:[2,3,4].map((t,i)=>order(t,done+i+2)),rows:[[[3,0,0],[0,3,3]],[[1,1,1]],[[4,4,null]]],locks:[0,0,0]})
                    while(b.queue.length<14-done){
                        let t=b.queue.length%5
                        b.queue.push(order(t,done+2+b.queue.length))
                        b.rows[1].push([t,t,t])
                    }
                    p.active=b
                    localStorage.setItem(k,JSON.stringify(p))
                }""",[done,revivals])
                page.reload()
                click(page,'classic')
                click(page,'take-0-0')
            fixture(2,0)
            page.wait_for_selector('[data-do=resumeFree]')
            snap(page,'resumeFree')
            click(page,'resumeFree')
            assert page.locator('#tray img').count()==0
            expect(page.locator('#stored-count')).to_have_text('× 5')
            snap(page,'recovered')
            fixture(11,1)
            page.wait_for_selector('[data-do=resumeVideo]')
            snap(page,'resumeVideo')
            click(page,'resumeVideo')
            page.wait_for_selector('#tray .free',timeout=12000)
            assert page.locator('#tray img').count()==0
            fixture(3,1)
            page.wait_for_selector('[data-do=retry]')
            assert not page.locator('[data-do=resumeVideo]').count()
            snap(page,'earlyLoss')
            print('PASS props, energy, free first, video only near end')
        if scenario=='balance':
            fix_game_seed(page)
            def saved(tab):
                return tab.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            click(page,'settings')
            assert page.locator('[data-do^=toggle]').count()==4
            assert '难度' not in page.locator('.sheet').inner_text()
            snap(page,'settings')
            click(page,'back')
            click(page,'relay')
            assert not page.locator('[data-do^=difficulty]').count()
            assert '8 单' in page.locator('[data-do=local]').inner_text()
            snap(page,'auto-relay')
            click(page,'back')
            click(page,'classic')
            for i in range(12):
                page.locator('.cargo.guide').first.tap()
                if i==3:
                    assert not page.locator('#tray img').count()
                if i<11:assert saved(page)['active']['actions']==i+1
            page.wait_for_selector('[data-do=next]')
            click(page,'next')
            assert len(saved(page)['active']['queue'])==16
            page.wait_for_selector('.cargo.hint',timeout=8000)
            snap(page,'help2')
            page.locator('.cargo.hint').first.tap()
            assert saved(page)['active']['actions']==1
            click(page,'pause')
            click(page,'restart')
            assert len(saved(page)['active']['queue'])==18
            for i in range(22):
                good=page.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];return (list.find(x=>want.includes(x.querySelector('img').alt))||list[0]).dataset.do}""")
                click(page,good)
                assert saved(page)['active']['actions']==i+1
            snap(page,'combo')
            click(page,'pause')
            click(page,'exit')
            page.evaluate("""()=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=9;p.cleared=8;p.active=null;localStorage.setItem(k,JSON.stringify(p))}""")
            page.reload()
            click(page,'classic')
            snap(page,'peak9')
            assert '高难' in page.locator('.location').inner_text()
            for attempt in range(2):
                for i in range(65):
                    page.evaluate("""()=>{const want=[...document.querySelectorAll('.ticket img')].map(i=>i.alt);const list=[...document.querySelectorAll('.cargo:not(:disabled)')];(list.find(e=>!want.includes(e.querySelector('img').alt))||list[0])?.click()}""")
                    if saved(page)['active'] is None:break
                page.wait_for_selector('[data-do=resumeFree]')
                assert not page.locator('[data-do=resumeVideo]').count()
                click(page,'giveup')
                click(page,'retry')
                assert saved(page)['active']['losses']==attempt+1
                assert saved(page)['active']['total']==20
                snap(page,'retry'+str(attempt+1))
            print('PASS settings, handoff menu, rapid taps, both second maps, hint and retries')
        if scenario=='coverage':
            snap(page,'home')
            test=new(375,812,url+'#rescue')
            test.wait_for_selector('.page-training')
            snap(test,'rescue-link')
            click(test,'practice')
            test.locator('.cargo.guide').first.tap()
            test.wait_for_selector('[data-do=tryRelay]')
            assert test.locator('.sheet h2').inner_text()=='极限救场！'
            test.close()
            click(page,'help')
            click(page,'practice')
            snap(page,'rescue-before')
            page.wait_for_timeout(510)
            page.locator('.cargo.guide').first.tap()
            page.wait_for_selector('[data-do=tryRelay]')
            assert page.locator('.sheet h2').inner_text()=='极限救场！'
            snap(page,'rescue-done')
            click(page,'home')
            click(page,'map')
            snap(page,'map')
            assert page.locator('.port').count()==5
            click(page,'port-4')
            snap(page,'locked-port')
            assert not page.locator('.level-grid button').count()
            click(page,'map')
            click(page,'port-0')
            snap(page,'first-port')
            assert page.locator('.level-grid button').count()==1
            click(page,'map')
            click(page,'back')
            click(page,'history')
            assert '第一箱' in page.locator('.inner').inner_text()
            click(page,'book')
            assert page.locator('.collectible.claimed').count()==0
            click(page,'back')
            click(page,'back')
            for level in [20,50,100,200]:
                page.evaluate("""level=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=level;p.cleared=level-1;p.active=null;localStorage.setItem(k,JSON.stringify(p))}""",level)
                page.reload()
                click(page,'classic')
                snap(page,'zone'+str(level))
                assert page.locator('.jacket img').is_visible()
            print('PASS rescue and stations')
            tab=new(320,568)
            snap(tab,'home320')
            click(tab,'map')
            snap(tab,'map320')
            click(tab,'back')
            click(tab,'relay')
            click(tab,'local')
            snap(tab,'smallrelay')
            click(tab,'pause')
            before=tab.locator('#time').inner_text()
            tab.wait_for_timeout(1100)
            assert before==tab.locator('#time').inner_text()
            click(tab,'resume')
            tab.wait_for_selector('[data-do=rematch]',timeout=34000)
            assert tab.locator('#time').inner_text()=='00:00'
            snap(tab,'timeout')
            print('PASS timer')
        if scenario=='routes':
            for w,h in [(320,568),(360,640),(390,844),(430,932),(375,812),(412,915),(393,852),(375,667),(768,1024),(844,390)]:
                tab=new(w,h)
                if w==393:tab.evaluate("""()=>{const s=document.documentElement.style;s.setProperty('--safe-top','56px');s.setProperty('--safe-bottom','34px')}""")
                assert tab.evaluate("""()=>{const box=s=>document.querySelector(s).getBoundingClientRect()
                    return box('.tag').bottom<box('.rider.first .head').top+2 && box('.mast').top>=box('.wallet').bottom-1}"""),(w,h,'mascot or wallet covered')
                snap(tab,'home-'+str(w)+'-'+str(h))
                click(tab,'classic')
                snap(tab,'first-'+str(w)+'-'+str(h))
                tab.evaluate("""()=>{let k='bay.post.game.v1',p=JSON.parse(localStorage.getItem(k));p.level=202;p.cleared=201;p.active=null;p.coins=15850;p.stars={1:3,2:3,3:3,4:2,9:2,10:1};localStorage.setItem(k,JSON.stringify(p))}""")
                tab.reload()
                snap(tab,'late-'+str(w)+'-'+str(h))
                click(tab,'map')
                snap(tab,'chart-'+str(w)+'-'+str(h))
                click(tab,'archives')
                assert tab.locator('.gapLevel').count()==3
                click(tab,'browse-all')
                assert tab.locator('.level-grid button').count()==20
                assert tab.locator('[data-do=play-202]').is_visible()
                assert '1 / 11' in tab.locator('.starPager').inner_text()
                snap(tab,'stars-'+str(w)+'-'+str(h))
                click(tab,'back')
                click(tab,'port-4')
                click(tab,'play-201')
                assert '高难' in tab.locator('.location').inner_text()
                assert tab.evaluate("""()=>{const box=s=>document.querySelector(s).getBoundingClientRect()
                    const badge=box('.location em'),title=box('.location strong')
                    return badge.height<title.height*1.12 && box('.location').right<box('.meter img').left}"""),(w,h,'split header or collision')
                snap(tab,'201-'+str(w)+'-'+str(h))
                tab.close()
            print('PASS route jump, archive and safe areas')
        if scenario=='receipt-loop':
            page.on('requestfailed',lambda r:print('Request failed',r.url,r.failure))
            page.on('response',lambda r:print('HTTP',r.url,r.status) if r.status>=400 else None)
            page.evaluate("""()=>{
               window.trace=[]
               for(const kind of ['pointerdown','click'])document.addEventListener(kind,e=>trace.push([kind,e.target.closest('button')?.dataset.do,e.target.tagName]),true)
               new MutationObserver(()=>trace.push(['sheet',document.querySelector('.sheet')?.className,document.querySelector('#toast').textContent])).observe(document.querySelector('#shades'),{childList:true})
            }""")
            click(page,'classic')
            solve(page)
            failures=[]
            for k in range(32):
                click(page,'book')
                page.wait_for_selector('.page-book')
                if k==0:snap(page,'stamp-book')
                click(page,'back')
                page.wait_for_selector('.page-results')
                if k%4:page.wait_for_timeout([0,35,125,275][k%4])
                page.evaluate('window.trace.length=0')
                click(page,'poster')
                try:page.wait_for_selector('.sharepic',timeout=4500)
                except Exception as e:
                    print('Receipt attempt',k,'failed',page.evaluate('window.trace'))
                    failures.append(k)
                    snap(page,'miss-'+str(k))
                    if page.locator('.page-results').count():continue
                    raise
                if k in (0,15,31):snap(page,'receipt-'+str(k))
                click(page,'back')
                page.wait_for_selector('.page-results')
            print('Receipt attempts missed',failures)
            assert not failures,failures
            print('PASS 32 quick returns through the stamp book and sharing dialog')
        if scenario in ('webkit','marathon'):
            print('Engine',browser.browser_type.name,browser.version)
            page.set_default_timeout(12000)
            page.wait_for_selector('[data-do=classic]')
            page.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            snap(page,'first-visit')
            click(page,'settings')
            assert page.locator('.switch').count()==4
            assert '难度' not in page.locator('.inner').inner_text()
            click(page,'back')
            click(page,'classic')
            def local_state():
                return page.evaluate("JSON.parse(localStorage.getItem('bay.post.game.v1'))")
            snap(page,'first-board')
            for i in range(4):
                page.locator('.cargo.guide').first.tap()
                assert local_state()['active']['actions']==i+1
                if i==2:assert page.locator('#tray img').count()==0 and local_state()['active']['done']==1
            assert not page.locator('#tray img').count()
            click(page,'pause')
            click(page,'exit')
            page.reload()
            click(page,'classic')
            assert local_state()['active']['actions']==4
            for i in range(8):page.locator('.cargo.guide').first.tap()
            page.wait_for_selector('[data-do=next]')
            assert page.locator('.medals .lit').count()==3
            snap(page,'complete')
            receipt(page,'classic')
            click(page,'home')
            print('PASS single touch, save, reload, stars and receipt')
            def take(keys):
                for key in keys.split():
                    click(page,'take-'+'-'.join(key))
                    page.wait_for_timeout(65)
            fix_game_seed(page)
            click(page,'relay')
            click(page,'local')
            take('02 10 01 00 12')
            assert '蓝方' in page.locator('.handoff').inner_text()
            snap(page,'handoff')
            take('22 21 20 11 00 02 01 22 00 10 20 01 02 21 21 22 20 11 12')
            page.wait_for_selector('[data-do=rematch]')
            assert local_state()['pairs']['local']['best']==1
            snap(page,'together')
            click(page,'rematch')
            assert '蓝方' in page.locator('.handoff').inner_text()
            assert '12' in page.locator('#tools').inner_text()
            click(page,'pause')
            click(page,'exit')
            print('PASS relay victory and 12-order shift with new starter')
            click(page,'rush')
            click(page,'rushNow')
            for wave,keys in enumerate(['20 02 00 01 10 11 21 22 12 22 20 00 21 02 10 01 11 20 01 12 10 12 11 00 21 22 02 10 12 11','21 11 20 22 12 10 00 01 22 02 02 21 00 01 20 02 22 20 00 01 00 02 01 10 21 12 11 10 12 11 10 12 11'],2):
                take(keys)
                page.wait_for_timeout(580)
                assert '第 '+str(wave)+' 批' in page.locator('.location small').inner_text()
                assert str([10,21][wave-2])+' 单' in page.locator('#tools').inner_text()
                assert not page.locator('.hits').count()
                assert int(page.locator('.strip div').nth(1).inner_text().split()[0]) >= [1000,2100][wave-2]
                snap(page,'wave-'+str(wave))
                click(page,'pause')
                page.wait_for_selector('.page-pause')
                clock=page.locator('#time').inner_text()
                page.wait_for_timeout(1170)
                frozen=page.locator('#time').inner_text()
                print('PAUSE',wave,clock,frozen)
                assert frozen==clock,(wave,clock,frozen)
                click(page,'resume')
            assert '校园' in page.locator('.location small').inner_text()
            assert page.locator('#tray .slot').count()==6
            print('PASS 63 rush taps, preserved totals, reset combo, transition to school and pause')
            click(page,'pause')
            click(page,'exit')
            before=local_state()['record']
            click(page,'help')
            click(page,'practice')
            page.locator('.cargo.guide').first.tap()
            page.wait_for_selector('[data-do=tryRelay]')
            assert local_state()['record']==before
            assert '极限救场' in page.locator('.sheet h2').inner_text()
            snap(page,'rescue-complete')
            print('PASS practice record isolation')
        if errors:raise Exception(errors)
    finally:
        snap(page,'last')
        print(errors)
        if scenario in ('praise','tour','relay-film'):
            ctx=page.context
            vid=page.video
            ctx.close()
            vid.save_as(str(dest/'session.webm'))
            vid.delete()
        browser.close()
