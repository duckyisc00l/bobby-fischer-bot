import base64,json,sys
mix,w8,h32=sys.argv[1:4]
h=open('page11.html').read()
def rep(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:70]);h=h.replace(a,b)
a=h.index("function botMove(){");m="setTimeout(()=>{if(!(bg&&bg.ready))try{local()}catch(e){}},1800);";z=h.index(m)+len(m)
h=h[:a]+open('think.js').read().rstrip()+h[z:]
rep("function newGame(){","function newGame(){if(bg)bg.cancel();")
rep("if(over){clearTimeout(endT);","if(over){if(bg)bg.cancel();clearTimeout(endT);")
rep("Engine: Stockfish 10 (<a href=\"https://github.com/niklasf/stockfish.js\">github.com/niklasf/stockfish.js</a>) and Maia 1900 (<a href=\"https://github.com/CSSLab/maia-chess\">github.com/CSSLab/maia-chess</a>), both free software under the GPL v3.",
 "Built with Stockfish 19 (<a href=\"https://github.com/nmrugg/stockfish.js\">stockfish.js</a>), Stockfish 10 (<a href=\"https://github.com/niklasf/stockfish.js\">older version</a>) and <a href=\"https://github.com/CSSLab/maia-chess\">Maia 1900</a>, retrained on grandmaster games. All free software under the GPL v3.")
open('page19.html','w').write(h)
b=lambda f:base64.b64encode(open(f,'rb').read()).decode();R=lambda f:open(f).read()
sub={'__STYLE__':R('style5.json'),'__MIXW__':R(mix),'__FEAT__':R('feat.js')+R('choose9.js')+R('maia.js'),'__MW__':b(w8),'__MH__':b(h32),
'__HDR__':'data:image/jpeg;base64,'+b('hdr2.jpg'),'__MIX__':'data:audio/mpeg;base64,'+b('mix.mp3'),'__ENG__':R('eng.js'),'__SPR__':json.dumps(json.load(open('sprites2.json')),separators=(',',':')),'__GAMES__':R('games.json').replace('<','\\u003c'),
'__SF__':R('sf.js')+R('sf19page.js')+R('start19.js')+'const WASM19="'+b('sf19/package/bin/stockfish-19-lite-single.wasm')+'";'}
for k,v in sub.items():
    assert h.count(k)==1,(k,h.count(k));h=h.replace(k,v)
open('new.html','w').write(h);print(len(h))
