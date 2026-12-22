import base64,json,os,shutil,hashlib,re,sys
sys.path.insert(0,'port');from cut import build
NETS=[dict(name='maia',file='w/maia3.bin',wasm=['w/nets.wasm']),dict(name='big',file='w/big5c.bin',wasm=['w/big-r.wasm','w/big.wasm'])]
h=open('page.html').read()
def rep(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:70]);h=h.replace(a,b)
a=h.index("function botMove(){");m="setTimeout(()=>{if(!(bg&&bg.ready))try{local()}catch(e){}},1800);";z=h.index(m)+len(m)
h=h[:a]+open('think3.js').read().rstrip()+h[z:]
rep("function newGame(){","function newGame(){losing=0;lastEval=null;if(bg)bg.cancel();")
rep("if(over){clearTimeout(endT);","if(over){if(bg)bg.cancel();clearTimeout(endT);")
rep(' <div id="nt"></div>',' <div id="nt"></div>\n <div id="ld" role="status"></div>')
# the board stays shut while his brain is loading
rep("#go.on{display:flex}","#go.on{display:flex}\n#lo{position:absolute;inset:0;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;z-index:450;touch-action:manipulation}#lo[hidden]{display:none}\n#lo>div{width:min(80%,320px);background:#1b1b1b;border-radius:16px;padding:22px 20px;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.45)}\n#lt{display:block;font-size:22px;line-height:1.2;font-weight:700}#lb{height:10px;border-radius:5px;background:#3a3a3a;overflow:hidden;margin:16px 0 12px}#lb i{display:block;height:100%;width:0;border-radius:5px;background:#6fd0c0;transition:width .3s}\n#lm{font-size:17px;min-height:1.4em;font-variant-numeric:tabular-nums}#ls{font-size:14px;color:#b9b9b9;min-height:1.4em}")
rep(' <div id="go" role="dialog"',' <div id="lo"><div><b id="lt" role="status">Waking Fischer up</b><div id="lb" role="progressbar" aria-label="Loading" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div><div id="lm"></div><div id="ls"></div></div></div>\n <div id="go" role="dialog"')
rep("#mv b{","#ld{font-size:14px;color:#a9a9a9}#ld:empty{display:none}\n#mv b{")
# in a remembered position, play his favourite: the move he chose most often there (his better results break ties)
rep("let t=Math.random()*l.reduce((a,x)=>a+x[1].w,0);for(const x of l){t-=x[1].w;if(t<=0)return x}return l[0]}","l.sort((a,b)=>b[1].n-a[1].n||b[1].w-a[1].w);return l[0]}")
rep("Engine: Stockfish 10 (<a href=\"https://github.com/niklasf/stockfish.js\">github.com/niklasf/stockfish.js</a>) and Maia 1900 (<a href=\"https://github.com/CSSLab/maia-chess\">github.com/CSSLab/maia-chess</a>), both free software under the GPL v3.",
 "Built with Stockfish 19 and 10, <a href=\"https://huggingface.co/ChessDS/BT4_FT_ChessDS_Dec_26\">Leela BT4 fine-tuned on grandmaster games by ChessDS</a>, <a href=\"https://github.com/CSSLab/maia3\">Maia-3</a> and <a href=\"https://github.com/CSSLab/maia-chess\">Maia 1900</a>. Free software: <a href=\"https://github.com/duckyisc00l/bobby-fischer-bot\">source and licences</a>.")
h=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="description" content="Play chess against a bot that plays the moves Bobby Fischer chose in his real games.">',h,count=1)
open('sitepage.html','w').write(h)
b=lambda f:base64.b64encode(open(f,'rb').read()).decode();R=lambda f:open(f).read()
os.makedirs('site/net',exist_ok=True)
for f in('net.bin','net.js','net.wasm'):
    if os.path.exists('site/net/'+f):os.remove('site/net/'+f)
NETV=build('site/net',NETS)
sub={'__STYLE__':R('style5.json'),'__MIXW__':R('mixtmp.json').strip(),'__BIGPICK__':R('big.json'),'__SMALLPICK__':R('small.json'),'__NETV__':NETV,'__MB_SMALL__':'%.1f'%(os.path.getsize(NETS[0]['file'])/1e6),'__MB_BIG__':'%.1f'%(os.path.getsize(NETS[1]['file'])/1e6),'__FEAT__':R('feat.js')+R('choose10.js')+R('maia.js')+'\n'+R('feat4.js')+R('port/trees.js')+R('port/planes.js')+R('port/page.js'),'__MW__':b('ft/q8.bin'),'__MH__':b('ft/q32.bin'),
'__HDR__':'data:image/jpeg;base64,'+b('hdr3.jpg'),'__FONT__':b('font/pkg/package/files/oswald-latin-500-normal.woff2'),'__MIX__':'data:audio/mpeg;base64,'+b('mix2.mp3'),'__ENG__':R('eng.js'),'__SPR__':json.dumps(json.load(open('sprites3.json')),separators=(',',':')),'__GAMES__':R('games.json').replace('<','\\u003c'),
'__SF__':R('sf.js')+R('sf19page.js')+R('start19.js')+'const WASM19="'+b('sf19/package/bin/stockfish-19-lite-single.wasm')+'";'}
for k,v in sub.items():
    assert h.count(k)==1,(k,h.count(k));h=h.replace(k,v)
os.makedirs('site/net',exist_ok=True);open('site/index.html','w').write(h)
for n in(180,192,512):shutil.copy('icon/icon-%d.png'%n,'site/')
json.dump(dict(name='Bobby Fischer bot',short_name='Bobby Fischer',description='Play chess against a bot that plays the moves Bobby Fischer chose in his real games.',start_url='./',scope='./',display='standalone',background_color='#1b1b1b',theme_color='#1b1b1b',icons=[dict(src='icon-192.png',sizes='192x192',type='image/png'),dict(src='icon-512.png',sizes='512x512',type='image/png'),dict(src='icon-512.png',sizes='512x512',type='image/png',purpose='maskable')]),open('site/manifest.webmanifest','w'),indent=1)
print('page %.2f MB'%(len(h)/1e6),'networks %.1f MB in %d files'%(sum(os.path.getsize('site/net/'+f) for f in os.listdir('site/net'))/1e6,len(os.listdir('site/net'))),'version',NETV)
