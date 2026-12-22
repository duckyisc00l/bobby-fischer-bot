import chess,chess.pgn,json,glob
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
f=open(glob.glob('/home/claude/pgn/z/*.pgn')[0],encoding='latin-1');out=[]
while (g:=chess.pgn.read_game(f)):
    h=g.headers;w=h['White'].startswith('Fischer, R');assert w or h['Black'].startswith('Fischer, R'),h
    opp=(h['Black'] if w else h['White']).split(',')[0].strip()
    r={'1-0':1,'0-1':-1}.get(h['Result'],0)*(1 if w else -1)
    m=''.join(A[x.from_square]+A[x.to_square]+({chess.QUEEN:'!',chess.ROOK:'r',chess.BISHOP:'b',chess.KNIGHT:'n'}[x.promotion] if 0 else '') for x in g.mainline_moves())
    if len(m)<4 or h.get('FEN'): continue
    out.append('|'.join([opp.replace('|',''),h['Date'][:4],str(r),'w' if w else 'b',m]))
json.dump(out,open('games.json','w'),ensure_ascii=True);print(len(out),sum(map(len,out)))
