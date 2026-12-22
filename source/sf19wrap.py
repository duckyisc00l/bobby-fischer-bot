s=open('sf19/package/bin/stockfish-19-lite-single.js').read()
lic=s[:s.index('*/')+2];b=s[s.index('!function(){')+len('!function(){'):]
i=b.index('"undefined"!=typeof globalThis&&"string"==typeof globalThis.name&&0===globalThis.name.indexOf("em-pthread")')
open('sf19page.js','w').write(lic+'\nconst SF19=(()=>{'+b[:i].rstrip()+'\nreturn e()})();\n');print(b[i-60:i][-60:], '</script' in b)
