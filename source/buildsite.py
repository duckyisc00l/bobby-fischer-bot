import base64,json,os,shutil,hashlib,re
MIX3=open('mix3.json').read() if os.path.exists('mix3.json') else '[1.24,0.42,-1.25,-0.85,-0.11,0.59]'
h=open('page11.html').read()
def rep(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:70]);h=h.replace(a,b)
a=h.index("function botMove(){");m="setTimeout(()=>{if(!(bg&&bg.ready))try{local()}catch(e){}},1800);";z=h.index(m)+len(m)
h=h[:a]+open('think2.js').read().rstrip()+h[z:]
rep("function newGame(){","function newGame(){losing=0;if(bg)bg.cancel();")
rep("if(over){clearTimeout(endT);","if(over){if(bg)bg.cancel();clearTimeout(endT);")
rep(' <div id="nt"></div>',' <div id="nt"></div>\n <div id="ld" role="status"></div>')
rep("#mv b{","#ld{font-size:14px;color:#a9a9a9}#ld:empty{display:none}\n#mv b{")
# prefer remembered lines that lead to more of his games
rep("let t=Math.random()*l.reduce((a,x)=>a+x[1].w,0);for(const x of l){t-=x[1].w;if(t<=0)return x}return l[0]}","for(const x of l)x[2]=x[1].w*(1+Math.log(1+steer(E.fromUci(x[0]))));\n let t=Math.random()*l.reduce((a,x)=>a+x[2],0);for(const x of l){t-=x[2];if(t<=0)return x}return l[0]}")
rep("Engine: Stockfish 10 (<a href=\"https://github.com/niklasf/stockfish.js\">github.com/niklasf/stockfish.js</a>) and Maia 1900 (<a href=\"https://github.com/CSSLab/maia-chess\">github.com/CSSLab/maia-chess</a>), both free software under the GPL v3.",
 "Built with Stockfish 19 and 10, <a href=\"https://github.com/CSSLab/maia3\">Maia-3</a> and <a href=\"https://github.com/CSSLab/maia-chess\">Maia 1900</a>. Free software: <a href=\"https://github.com/duckyisc00l/bobby-fischer-bot\">source and licences</a>.")
h=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="description" content="Play chess against a bot that plays the moves Bobby Fischer chose in his real games.">',h,count=1)
open('sitepage.html','w').write(h)
b=lambda f:base64.b64encode(open(f,'rb').read()).decode();R=lambda f:open(f).read()
sub={'__STYLE__':R('style5.json'),'__MIXW__':R('mixtmp.json').strip(),'__MIX3__':MIX3,'__FEAT__':R('feat.js')+R('choose10.js')+R('maia.js'),'__MW__':b('ft/q8.bin'),'__MH__':b('ft/q32.bin'),
'__HDR__':'data:image/jpeg;base64,'+b('hdr2.jpg'),'__MIX__':'data:audio/mpeg;base64,'+b('mix.mp3'),'__ENG__':R('eng.js'),'__SPR__':json.dumps(json.load(open('sprites2.json')),separators=(',',':')),'__GAMES__':R('games.json').replace('<','\\u003c'),
'__SF__':R('sf.js')+R('sf19page.js')+R('start19.js')+'const WASM19="'+b('sf19/package/bin/stockfish-19-lite-single.wasm')+'";'}
for k,v in sub.items():
    assert h.count(k)==1,(k,h.count(k));h=h.replace(k,v)
os.makedirs('site/net',exist_ok=True);open('site/index.html','w').write(h)
bin=open('w/net.bin','rb').read();v=hashlib.sha256(bin+open('w/net.wasm','rb').read()).hexdigest()[:10]
shutil.copy('w/net.bin','site/net/net.bin');shutil.copy('w/net.wasm','site/net/net.wasm');shutil.copy('w/net.js','site/net/net.js')
open('site/net/worker.js','w').write(R('sitenet/worker.js').replace('__VER__',v).replace('__SIZE__',str(len(bin))));print(len(h),v,len(bin))
