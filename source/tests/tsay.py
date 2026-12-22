import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch();errs=[]
    for w in(320,393,560,1000):
      cx=await br.new_context(viewport={'width':w,'height':852},device_scale_factor=2);pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)[:200]));await pg.goto('http://127.0.0.1:8123/');await pg.wait_for_function("document.getElementById('lo').hidden",timeout=60000)
      r=await pg.evaluate("""()=>{const {LINES,say}=fischer.lab(),sy=document.getElementById('sy'),b=document.getElementById('say'),hd=document.getElementById('hd').clientWidth,bad=[],small=[];let n=0;for(const k in LINES)for(const l of LINES[k]){const K=LINES[k];LINES[k]=[l];say(k,99,{opp:'Letelier Martner',yr:1960});LINES[k]=K;n++;const z=parseFloat(sy.style.fontSize)/hd,h=Math.round(sy.offsetHeight/parseFloat(getComputedStyle(sy).lineHeight));if(sy.offsetHeight>b.clientHeight||sy.scrollWidth>b.clientWidth)bad.push(sy.textContent);if(z<.049)small.push([sy.textContent,z.toFixed(3),h+' lines'])}return {n,bad,small}}""");print(w,'lines',r['n'],'do not fit',r['bad'],'smaller letters',r['small'])
      if w==393:
        for i,(k,l) in enumerate((('e4',0),('check',0),('general',0),('book',0))):
          await pg.evaluate("([k,i])=>{const {LINES,say}=fischer.lab(),K=LINES[k];LINES[k]=[K[i]];say(k,99,{opp:'Matulovic',yr:1970});LINES[k]=K}",[k,l]);await pg.wait_for_timeout(400);await pg.locator('#hd').screenshot(path='say%d.png'%i)
      await cx.close()
    print('errors',errs);await br.close()
asyncio.run(main())
