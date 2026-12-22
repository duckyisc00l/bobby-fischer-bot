import asyncio,time,random,sys
from playwright.async_api import async_playwright
random.seed(int(sys.argv[2]))
CHK="""()=>{const L=fischer.lab(),E=L.E,o=[];const dom={};document.querySelectorAll('#pc .p').forEach(e=>{const s=+e.dataset.s;dom[s]=e.querySelector('.pi').src});const eng={};for(let r=0;r<8;r++)for(let f=0;f<8;f++){const c=E.pieceAt(f,r);if(c)eng[E.sqOf(f,r)]=c}
 if(!L.pre.length){const a=Object.keys(dom).sort().join(),b=Object.keys(eng).sort().join();if(a!==b)o.push('board differs '+a+' / '+b);const m={};for(const s in eng){if(m[eng[s]]===undefined)m[eng[s]]=dom[s];else if(m[eng[s]]!==dom[s])o.push('wrong piece on '+s)}}
 const mine=E.side===L.me;if(!L.over&&!mine&&!L.busy)o.push('stuck: his turn but not thinking');if(!L.over&&mine&&L.busy)o.push('stuck: busy on your turn');if(L.over&&(L.pre.length||L.preT))o.push('pre-moves left after the end');
 return {o,n:document.getElementById('mv').textContent.replace(/\\d+\\./g,' ').trim().split(/\\s+/).filter(Boolean).length,over:L.over,pre:L.pre.length,say:document.getElementById('sy').textContent,st:document.getElementById('st').textContent,card:document.getElementById('go').classList.contains('on'),me:L.me,saved:(JSON.parse(localStorage.getItem('fischer-game'))||{moves:[]}).moves.length,moves:L.moves.length}}"""
LEG="()=>{const E=fischer.lab().E;return E.side===fischer.lab().me&&!fischer.lab().busy?E.legal().map(m=>E.uci(m)):[]}"
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();pg=await br.new_page(viewport={'width':393,'height':852});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);sq=lambda:random.choice('abcdefgh')+random.choice('12345678')
    t=time.time();acts=0;bad=[];says=[];games=1;maxp=0;prem=0;half=0;ln=0;reloads=0;quits=0;sides=set()
    while time.time()-t<float(sys.argv[1]):
        r=random.random();acts+=1
        if r<.35:
            L=await pg.evaluate(LEG)
            u=random.choice(L) if L else sq()+sq();a,d=u[:2],u[2:4]
        else:a,d=(random.choice('abcdefgh')+random.choice('1122234'),sq())
        if random.random()<.5:await pg.mouse.click(*xy(a));await pg.wait_for_timeout(random.choice([0,20,120]));await pg.mouse.click(*xy(d))
        else:
            await pg.mouse.move(*xy(a));await pg.mouse.down();await pg.mouse.move(*xy(sq()),steps=2);await pg.wait_for_timeout(random.choice([0,0,60,700,2500]) if random.random()<.3 else 0);await pg.mouse.move(*xy(d),steps=2);await pg.mouse.up()
        if await pg.evaluate("document.getElementById('pr').classList.contains('on')"):await pg.click('#pr button[data-k="%s"]'%random.choice('qrbn'))
        await pg.wait_for_timeout(random.choice([0,30,200,600]))
        if random.random()<.02:
            m0=await pg.evaluate("({m:fischer.lab().moves.join(),me:fischer.lab().me,over:fischer.lab().over})");await pg.reload();await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);m1=await pg.evaluate("({m:fischer.lab().moves.join(),me:fischer.lab().me})");reloads+=1
            if not m0['over'] and m0['m'] and (not m1['m'].startswith(m0['m']) or m0['me']!=m1['me']):bad.append(('reload lost the game',m0,m1))
        elif random.random()<.015:
            await pg.click('#hd');await pg.wait_for_timeout(100)
            if await pg.evaluate("document.getElementById('gt').textContent==='Had enough?'&&document.getElementById('go').classList.contains('on')"):
                k=random.random();quits+=k<.3;await pg.click('#gb' if k<.3 else '#gd' if k<.7 else '#gl')
        if random.random()<.03:await pg.evaluate("()=>{const L=fischer.lab();if(!L.over&&!L.busy&&!L.preT&&L.moves.length>5&&L.E.side===L.me)L.offered=true}")
        if random.random()<.2 and await pg.is_visible('#ad'):await pg.click('#ad')
        x=await pg.evaluate(CHK);sides.add(x['me']);maxp=max(maxp,x['pre']);prem+=x['pre']>0
        if x['saved']!=(0 if x['over'] else x['moves']):x['o'].append('saved %d of %d'%(x['saved'],x['moves']))
        if x['o']:
            await pg.wait_for_timeout(500);y=await pg.evaluate(CHK)
            if y['o'] or y['saved']!=(0 if y['over'] else y['moves']):bad.append((acts,y))
        if x['n']<ln:half+=ln
        ln=x['n']
        if not says or says[-1][1]!=x['say']:says.append((x['n'],x['say']))
        if x['card']:await pg.click('#gb');games+=1;await pg.wait_for_timeout(200)
    print('actions',acts,'moves made',half+ln,'games',games,'most pre-moves at once',maxp,'checks with pre-moves waiting',prem,'refreshes',reloads,'resigned',quits,'sides played',sides,'| problems',bad[:4],'| errors',errs);print(' / '.join('%d: %s'%s for s in says[-46:]));await br.close()
asyncio.run(main())
