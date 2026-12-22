# the database's own rules of chess against python-chess: real games, random games to the bitter end, and games with one move changed
import chess,random,time,json,psycopg2,collections,sys
sys.path.insert(0,'/home/claude')
db=psycopg2.connect(host='127.0.0.1',port=5544,user='postgres',dbname='postgres');cur=db.cursor();rs=random.Random(5)
def key(b):return b.board_fen()+str(b.turn)
def truth(mv):
    b=chess.Board();seen=[key(b)]
    for u in mv:
        try:m=chess.Move.from_uci(u)
        except Exception:return None
        if m not in b.legal_moves or b.color_at(m.to_square)==b.turn:return None      # python-chess also reads e8h8 as castling
        z=b.is_zeroing(m);b.push(m)
        if z:seen=[]
        seen.append(key(b))
    if b.is_checkmate():s='mate'
    elif b.is_stalemate():s='stalemate'
    elif b.halfmove_clock>=100:s='fifty'
    elif seen.count(key(b))>=3:s='repeat'
    else:
        pm=[p.piece_type for p in b.piece_map().values() if p.piece_type!=6];s='bare' if len(pm)<=1 and all(p in(2,3) for p in pm) else 'open'
    return s,1 if b.turn else -1
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def fischer():
    for x in json.load(open('/home/claude/games2.json')):
        s=x.split('|')[4];b=chess.Board();U=[]
        for i in range(0,len(s),2):
            f,t=A.index(s[i]),A.index(s[i+1]);m=chess.Move(f,t,5 if b.piece_type_at(f)==1 and t>>3 in(0,7) else None)
            if m not in b.legal_moves:break
            U.append(m.uci());b.push(m)
        yield U
def rnd(k):
    b=chess.Board();U=[]
    while len(U)<k and any(True for _ in b.legal_moves):
        L=list(b.legal_moves);C=[m for m in L if b.is_capture(m) or m.promotion];m=rs.choice(C if C and rs.random()<.35 else L);U.append(m.uci());b.push(m)
        if len(b.piece_map())<=3:break
    return U
T=[('real',U) for U in fischer()]+[('random',rnd(rs.choice([20,60,150,400]))) for _ in range(2500)]
def spoil(U):
    U=list(U);i=rs.randrange(len(U));w=rs.random();b=chess.Board()
    for u in U[:i]:b.push_uci(u)
    if w<.45:                                   # a move that is right for the piece but perhaps not in this position
        P=list(b.pseudo_legal_moves);U[i]=rs.choice(P).uci()
    elif w<.8:U[i]=U[i][:2]+chess.square_name(rs.randrange(64))+(U[i][4:] if rs.random()<.8 else 'q')
    else:U[i]=chess.square_name(rs.randrange(64))+chess.square_name(rs.randrange(64))
    return U[:i+1] if rs.random()<.7 else U
for _ in range(300):        # knights and rooks going back and forth, the way a draw by repetition comes about
    U=rnd(rs.choice([0,6,14]));b=chess.Board()
    for u in U:b.push_uci(u)
    for _ in range(rs.randrange(3,14)):
        L=[m for m in b.legal_moves if b.piece_type_at(m.from_square) in(2,4,6) and not b.is_capture(m)] or list(b.legal_moves)
        if not L:break
        w=[m for m in L if b.move_stack and len(b.move_stack)>1 and m.to_square==b.move_stack[-2].from_square and m.from_square==b.move_stack[-2].to_square];m=rs.choice(w if w and rs.random()<.9 else L);b.push(m)
    T.append(('to and fro',[m.uci() for m in b.move_stack]))
T+=[('changed',spoil(U)) for k,U in T if U for _ in range(3)]
C=collections.Counter();bad=[];t0=time.time();worst=0
for k,U in T:
    if not U:continue
    want=truth(U);t=time.time();cur.execute('select state,turn from score.replay(%s)',(U,));g=cur.fetchone();worst=max(worst,time.time()-t);got=None if g[0] is None else tuple(g);C[(k,want and want[0])]+=1
    if got!=want:bad.append((k,want,got,' '.join(U)[-60:]))
print('games',sum(C.values()),'| wrong',len(bad),bad[:5]);print(dict(C));print('per game %.1f ms, slowest %.0f ms'%((time.time()-t0)/len(T)*1000,worst*1000))
