import asyncio,http.server,threading,functools,time,sys
from playwright.async_api import async_playwright
class C:rate=20e6;down=False;sent=0;cut=None
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path.startswith('/net') and C.down:s.connection.close();return
        try:super().do_GET()
        except Exception:pass
    def copyfile(s,a,b):
        net=s.path.startswith('/net')
        while True:
            if net and C.down:s.connection.close();return
            d=a.read(65536)
            if not d:break
            b.write(d)
            if net:
                C.sent+=len(d);time.sleep(len(d)/C.rate)
                if C.cut and C.sent>C.cut:C.cut=None;C.down=True;threading.Timer(9,lambda:setattr(C,'down',False)).start()
s=http.server.ThreadingHTTPServer(('127.0.0.1',8131),functools.partial(S,directory='/home/claude/site'));threading.Thread(target=s.serve_forever,daemon=True).start();U='http://127.0.0.1:8131/'
TX="[document.getElementById('lo').hidden?'OPEN':'shut',document.getElementById('lt').textContent,document.getElementById('lm').textContent,document.getElementById('ls').textContent,document.getElementById('lb').getAttribute('aria-valuenow')+'%',document.getElementById('st').textContent,document.getElementById('ld').textContent].join(' | ')"
async def visit(cx,name,shot=None,tap=True,limit=60):
    pg=await cx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));t=time.time();await pg.goto(U);last=None;print('---',name)
    box=await pg.locator('#sq').bounding_box();c=box['width']/8;tp=lambda s:pg.touchscreen.tap(box['x']+c*(ord(s[0])-97)+c/2,box['y']+c*(8-int(s[1]))+c/2);tapped=False;opened=None
    while time.time()-t<limit:
        x=await pg.evaluate(TX);k=x.split(' | ')
        if last is None or k[:2]!=last[:2] or k[3]!=last[3]:print('  %.1fs'%(time.time()-t),x)
        last=k
        if k[0]=='shut' and not tapped and time.time()-t>1.2:
            tapped=True;await tp('e2');await tp('e4');print('  tried to move while shut, moves made:',repr(await pg.inner_text('#mv')))
            if shot:await pg.screenshot(path=shot)
        if k[0]=='OPEN':opened=time.time()-t;break
        await asyncio.sleep(.1)
    print('  board opened after',opened and '%.1fs'%opened,'| ready:',await pg.evaluate('fischer.ready'))
    if opened:
        await tp('e2');await tp('e4');await pg.wait_for_function("!document.getElementById('st').textContent.includes('thinking')&&document.getElementById('mv').textContent.length>6",timeout=20000);print('  moves:',await pg.inner_text('#mv'),'|',await pg.inner_text('#st'))
    if errs:print('  ERRORS',errs)
    await pg.close()
async def side0(br):
    cx=await br.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True);await cx.add_init_script('window.fischerSide=0');return cx
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();new=lambda:side0(br)
    cx=await new();await visit(cx,'first visit','gate1.png');C.rate=1e9;await visit(cx,'second visit');await cx.close()
    C.rate=20e6;C.sent=0;C.cut=60e6;cx=await new();await visit(cx,'connection breaks for 9 seconds at 60 MB');await cx.close()
    C.rate=1e9;cx=await new();await cx.add_init_script("localStorage.setItem('fischer-net-died','2 '+Date.now())");await visit(cx,'the browser gave up twice before');await cx.close();await br.close()
asyncio.run(main())
