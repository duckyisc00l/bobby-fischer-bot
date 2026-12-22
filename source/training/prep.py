import zipfile,glob,re,io,chess,chess.pgn,numpy as np,json,multiprocessing as mp,time
Q=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)];N=[(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1),(-1,2)]
sg=lambda x:(x>0)-(x<0)
def pol(m,b):
    f,t=m.from_square,m.to_square;w=b.turn
    dx=(t&7)-(f&7);dy=((t>>3)-(f>>3))*(1 if w else -1);s=f if w else f^56
    if m.promotion and m.promotion!=chess.KNIGHT:p=64+(dx+1)*3+{chess.ROOK:0,chess.BISHOP:1,chess.QUEEN:2}[m.promotion]
    elif (dx,dy) in N:p=56+N.index((dx,dy))
    else:
        p=Q.index((sg(dx),sg(dy)))*7+max(abs(dx),abs(dy))-1
        if b.is_castling(m):p+=1 if dx>0 else 2
    return p*64+s
# piece code: 1-6 white pnbrqk, 7-12 black   (maia plane order p n b r q k)
def game(moves,b=None):
    b=chess.Board();S=np.zeros((len(moves),64),np.uint8);M=np.zeros((len(moves),3),np.int16);seen={}
    for i,m in enumerate(moves):
        for sq,p in b.piece_map().items():S[i,sq]=p.piece_type+(0 if p.color else 6)
        k=(b.board_fen(),b.turn);r=seen.get(k,0);seen[k]=r+1
        c=b.has_queenside_castling_rights(1)|b.has_kingside_castling_rights(1)<<1|b.has_queenside_castling_rights(0)<<2|b.has_kingside_castling_rights(0)<<3
        M[i]=(pol(m,b),c|(16 if r else 0),min(b.halfmove_clock,255));b.push(m)
    return S,M
def work(t):
    g=chess.pgn.read_game(io.StringIO(t))
    if g is None or g.errors or 'FEN' in g.headers:return None
    mv=list(g.mainline_moves())
    if len(mv)<20:return None
    return game(mv[:160])
if __name__=='__main__':
    T={};
    for z in sorted(glob.glob('pgn/opp/*.zip')):
        try:t=zipfile.ZipFile(z);t=t.read(t.namelist()[0]).decode('latin-1')
        except Exception:continue
        for g in re.split(r'\r?\n(?=\[Event )',t):
            if '"Fischer' in g:continue
            y=re.search(r'\[Date "(\d{4})',g)
            if not y or not 1940<=int(y[1])<=1999:continue
            k=re.sub(r'\s+','',re.sub(r'\[.*?\]\s*','',g))[:160]
            T.setdefault(k,g)
    L=list(T.values());print('unique games',len(L),flush=True);t0=time.time();S=[];M=[];n=[]
    with mp.Pool(2) as p:
        for i,r in enumerate(p.imap(work,L,64)):
            if r is None:continue
            S.append(r[0]);M.append(r[1]);n.append(len(r[1]))
            if i%10000==0:print(i,int(time.time()-t0),flush=True)
    np.save('ft/S.npy',np.concatenate(S));np.save('ft/M.npy',np.concatenate(M));np.save('ft/n.npy',np.array(n));print('positions',sum(n),'games',len(n),int(time.time()-t0))
    A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';S=[];M=[];n=[];sd=[];gid=[]
    for gi,g in enumerate(json.load(open('games2.json'))):
        mv=g.split('|')[4];b=chess.Board();ms=[]
        for i in range(0,len(mv),2):
            f,t=A.index(mv[i]),A.index(mv[i+1]);m=chess.Move(f,t)
            if b.piece_type_at(f)==1 and t>>3 in(0,7):m=chess.Move(f,t,5)
            if m not in b.legal_moves:break
            ms.append(m);b.push(m)
        s,m=game(ms);S.append(s);M.append(m);n.append(len(ms));sd.append(0 if g.split('|')[3]=='w' else 1);gid.append(gi)
    np.savez('ft/fischer.npz',S=np.concatenate(S),M=np.concatenate(M),n=np.array(n),sd=np.array(sd));print('fischer',sum(n))
