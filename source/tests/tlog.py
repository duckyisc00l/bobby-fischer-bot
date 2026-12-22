import asyncio,sys
from playwright.async_api import async_playwright
NEXT=open('tsite3.py').read().split('NEXT="')[1].split('"\nasync')[0].replace('\\\\','\\')
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();pg=await br.new_page(viewport={'width':393,'height':852});errs=[];await pg.add_init_script('window.fischerSide=0');pg.on('pageerror',lambda e:errs.append(str(e)[:300]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000);b=await pg.locator('#sq').bounding_box();c=b['width']/8;xy=lambda s:(b['x']+c*(ord(s[0])-97)+c/2,b['y']+c*(8-int(s[1]))+c/2);last='';out=[]
    for i in range(int(sys.argv[1])):
        m=await pg.evaluate(NEXT.replace('THINK',sys.argv[2]))
        if not m:break
        await pg.mouse.click(*xy(m[:2]));await pg.mouse.click(*xy(m[2:4]))
        if len(m)>4:await pg.click('#pr button[data-k="q"]')
        await pg.wait_for_timeout(120);x=await pg.inner_text('#sy')
        if x!=last:out.append('%d. you: %s'%(i+1,x));last=x
        await pg.wait_for_function("!document.getElementById('st').textContent.includes('thinking')");await pg.wait_for_timeout(80);x=await pg.inner_text('#sy')
        if x!=last:out.append('%d. he: %s'%(i+1,x));last=x
        if 'move.' not in await pg.inner_text('#st'):break
    print('\n'.join(out));print(await pg.inner_text('#mv'),'|',await pg.inner_text('#st'),errs);await br.close()
asyncio.run(main())
