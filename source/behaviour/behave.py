# how the positions stood when the real Fischer resigned, agreed draws, or played on: every turn of his from move 8 on, judged by Stockfish
import chess,chess.pgn,chess.engine,json,sys,io,re,multiprocessing as mp
def games():
    t=open('/home/claude/pgn/z/Fischer.pgn',encoding='latin-1');i=0
    while True:
        g=chess.pgn.read_game(t)
        if g is None:return
        w='Fischer' in g.headers['White'];r={'1-0':1,'0-1':-1,'1/2-1/2':0}[g.headers['Result']]*(1 if w else -1);yield i,g.headers['Date'][:4],w,r,g.headers['Black' if w else 'White'],[m.uci() for m in g.mainline_moves()];i+=1
def work(x):
    i,y,w,r,opp,mv=x;e=work.e;b=chess.Board();out=[];n=len(mv)
    # every turn of his for the last 30 moves of the game, and every second one before
    for k in range(n+1):
        if (b.turn==chess.WHITE)==w and k>=14 and (n-k<=60 or k%4<2) and not b.is_game_over():
            inf=e.analyse(b,chess.engine.Limit(nodes=60000));s=inf['score'].pov(chess.WHITE if w else chess.BLACK).score(mate_score=10000);out.append((k,s))
        elif k==n and k>=14 and not b.is_game_over():         # the game ended on the other's turn
            inf=e.analyse(b,chess.engine.Limit(nodes=60000));s=inf['score'].pov(chess.WHITE if w else chess.BLACK).score(mate_score=10000);out.append((k,s))
        if k<n:b.push_uci(mv[k])
    end='mate' if b.is_checkmate() else 'stalemate' if b.is_stalemate() else 'bare' if b.is_insufficient_material() else 'repeat' if b.is_repetition(3) or b.can_claim_threefold_repetition() else 'open'
    return dict(i=i,y=y,w=w,r=r,opp=opp,n=n,end=end,his=(b.turn==chess.WHITE)==w,ev=out)
def init():work.e=chess.engine.SimpleEngine.popen_uci('/home/claude/native/s/src/stockfish');work.e.configure({'Hash':64,'Threads':1})
if __name__=='__main__':
    G=[g for g in games() if g[3]<=0 or g[0]%3==0]         # all losses and draws, and a third of the wins for comparison
    with mp.Pool(2,init) as p:
        with open('behave.jsonl','w') as f:
            for k,o in enumerate(p.imap_unordered(work,G)):f.write(json.dumps(o)+'\n');f.flush()
    print('games',len(G))
