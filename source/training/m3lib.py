import sys;sys.path.insert(0,'/home/claude/m3/repo');from evf import *
from maia3.models import MAIA3Model
import maia3.model_registry as R,types
def tok(S,start,idx,hist,H=8):
    """hist: 'rep' repeat current; 'own' each past board from its own mover's side; 'cur' all from current mover's side. oldest first"""
    B=len(idx);h=np.maximum(idx[:,None]-np.arange(H-1,-1,-1),start[:,None])
    if hist=='rep':h=np.repeat(idx[:,None],H,1)
    c=torch.from_numpy(S[h].astype(np.int64));p=torch.from_numpy((h-start[:,None])&1==1) if hist!='cur' else torch.from_numpy(((idx-start)&1==1)[:,None].repeat(H,1))
    f=c.view(B,H,8,8).flip(2).view(B,H,64);c=torch.where(p[...,None],f,c);c=torch.where(p[...,None],torch.where(c>6,c-6,torch.where(c>0,c+6,c)),c)
    return F.one_hot(c,13)[...,1:].float().permute(0,2,1,3).reshape(B,64,12*H)
# target in Maia-3 numbering from our policy number
import prep
def mk():
    T=np.full(80*64,-1);
    for p in range(73):
        for s in range(64):
            f,r=s&7,s>>3
            if p<56:dx,dy=[(a*(p%7+1)) for a in prep.Q[p//7]]
            elif p<64:dx,dy=prep.N[p-56]
            else:dx,dy=(p-64)//3-1,1
            x,y=f+dx,r+dy
            if 0<=x<8 and 0<=y<8:T[p*64+s]=(4096+(f*8+x)*4+{0:1,1:2,2:0}[(p-64)%3] if r==6 else -1) if p>=64 else s*64+y*8+x
    return T
PT=mk()
def target(M,S,idx,start):
    y=M[idx,0].astype(np.int64);t=PT[y].copy();ply=idx-start
    # castling is coded king-takes-rook in ours, king two squares in Maia-3
    for k in range(len(idx)):
        a=y[k]
        if a%64==4 and a//64 in(16,45):   # e1 east 3 / west 4
            c=S[idx[k],4 if ply[k]%2==0 else 60]
            if c in(6,12):t[k]=4*64+(6 if a//64==16 else 2)
    return torch.from_numpy(t)
