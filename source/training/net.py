import torch,numpy as np,torch.nn as nn,torch.nn.functional as F
class Net(nn.Module):
    def __init__(s,bl=6,ch=64):
        super().__init__();c=lambda i,o:nn.Conv2d(i,o,3,padding=1);s.inp=c(112,ch);s.B=nn.ModuleList([nn.ModuleList([c(ch,ch),c(ch,ch),nn.Linear(ch,8),nn.Linear(8,2*ch)]) for _ in range(bl)]);s.p1=c(ch,ch);s.p2=c(ch,80)
    def forward(s,x):
        x=F.relu(s.inp(x))
        for a,b,c,d in s.B:
            y=b(F.relu(a(x)));g,t=d(F.relu(c(y.mean((2,3))))).chunk(2,1);x=F.relu(x+y*torch.sigmoid(g)[:,:,None,None]+t[:,:,None,None])
        return s.p2(F.relu(s.p1(x))).flatten(1)
    def layers(s):return [s.inp]+[l for b in s.B for l in b]+[s.p1,s.p2]
def load(s,f='maia/w32.bin'):
    a=np.fromfile(f,'<f4');i=0
    for l in s.layers():
        for p in(l.weight,l.bias):n=p.numel();p.data=torch.tensor(a[i:i+n]).view(p.shape).contiguous();i+=n
    assert i==len(a);return s
def planes(S,M,start,idx):
    """S pos x 64 codes, M (policy,flags,r50), start: first row of that game, idx rows"""
    B=len(idx);h=idx[:,None]-np.arange(8);ok=h>=start[:,None];h=np.maximum(h,0)
    c=torch.from_numpy(S[h].astype(np.int64))*torch.from_numpy(ok)[...,None]
    ply=(idx-start);bl=torch.from_numpy((ply&1)==1)
    fl=c.view(B,8,8,8).flip(2).view(B,8,64);c=torch.where(bl[:,None,None],fl,c)
    # own pieces first
    own=torch.where(bl[:,None,None],torch.where(c>6,c-6,torch.where(c>0,c+6,c)),c)
    oh=F.one_hot(own,13)[...,1:].permute(0,1,3,2).float()
    rep=torch.from_numpy(((M[h,1]&16)>0)&ok).float()[:,:,None,None].expand(B,8,1,64)
    x=torch.cat([oh,rep],2).reshape(B,104,64);f=torch.from_numpy(M[idx,1].astype(np.int64));b=bl
    bit=lambda k:((f>>k)&1).float()
    a=[torch.where(b,bit(2),bit(0)),torch.where(b,bit(3),bit(1)),torch.where(b,bit(0),bit(2)),torch.where(b,bit(1),bit(3)),b.float(),torch.from_numpy(M[idx,2].astype(np.float32)),torch.zeros(B),torch.ones(B)]
    return torch.cat([x,torch.stack(a,1)[:,:,None].expand(B,8,64)],1).view(B,112,8,8)
