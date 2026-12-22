# legal-move lists (Maia-3 numbering, mover's side) for stored positions
import numpy as np,chess
def board(S,M,i,ply,prev=True):
    b=chess.Board(None);b.turn=bool(ply%2==0);d=S[i]
    for s in np.nonzero(d)[0]:c=int(d[s]);b.set_piece_at(int(s),chess.Piece((c-1)%6+1,c<=6))
    f=int(M[i,1]);b.castling_rights=(chess.BB_A1 if f&1 else 0)|(chess.BB_H1 if f&2 else 0)|(chess.BB_A8 if f&4 else 0)|(chess.BB_H8 if f&8 else 0)
    if ply:
        q=S[i-1];a,m,z,pc=(6,5,4,7) if b.turn else (1,2,3,1)
        for fl in range(8):
            if q[a*8+fl]==pc and d[z*8+fl]==pc and q[z*8+fl]==0 and d[a*8+fl]==0:b.ep_square=m*8+fl
    return b
def idx(m,w):
    f,t=(m.from_square,m.to_square) if w else (m.from_square^56,m.to_square^56)
    if m.promotion:return 4096+((f&7)*8+(t&7))*4+{5:0,4:1,3:2,2:3}[m.promotion]
    return f*64+t
def legal(S,M,i,ply):b=board(S,M,i,ply);return [idx(m,b.turn) for m in b.legal_moves]
