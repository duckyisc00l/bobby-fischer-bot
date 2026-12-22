# My own PyTorch version of Leela's BT4 shape (1024 wide, 15 layers), same style and move numbering as t1net.py. Reads only the numbers in the weights file.
import math,torch,torch.nn as nn,torch.nn.functional as F
from t1net import LN,Enc
from safetensors.torch import load_file
class EncB(Enc):
    def __init__(s,d,h,ff,comp,hid,gen,al):
        super().__init__(d,h,ff,comp,hid,gen);s.al=al;s.n1.eps=s.n2.eps=1e-3
    def forward(s,x,W):
        B,T,D=x.shape;y=s.l1(F.silu(s.d1(s.c(x).flatten(1))));y=s.l2(F.silu(s.d2(y))).view(B,s.h,s.gen);bias=F.linear(y,W).view(B,s.h,64,64)
        q,k,v=s.qkv(x).view(B,T,3,s.h,D//s.h).permute(2,0,3,1,4);a=((q@k.transpose(2,3)).float()/math.sqrt(D//s.h)+bias.float()).softmax(-1).to(v.dtype)
        x=s.n1(x+s.al*s.out((a@v).transpose(1,2).reshape(B,T,D)));return s.n2(x+s.al*s.f2(F.mish(s.f1(x))))
class BT(nn.Module):
    def __init__(s,d=1024,h=32,ff=1536,n=15,pd=512):
        super().__init__();s.al=(2*n)**-.25;L=nn.Linear;s.pre=L(768,64*pd);s.emb=L(112+pd,d);s.e0=LN(d,1e-3);s.mg=nn.Parameter(torch.ones(64,d));s.ag=nn.Parameter(torch.zeros(64,d));s.f1=L(d,ff);s.f2=L(ff,d);s.e1=LN(d,1e-3);s.W=nn.Parameter(torch.zeros(4096,256))
        s.enc=nn.ModuleList([EncB(d,h,ff,32,256,256,s.al) for _ in range(n)]);s.r1=L(4,128);s.r2=L(128,d);s.p=L(d,d);s.pq=L(d,d);s.pk=L(d,d);s.pp=L(d,4,bias=False)
    def forward(s,x,me=2780.,opp=2620.):
        B=x.shape[0];t=x.reshape(B,112,64).transpose(1,2);g=s.pre(t[:,:,:12].reshape(B,768)).view(B,64,-1).to(t.dtype);t=s.e0(F.mish(s.emb(torch.cat([t,g],2))))*s.mg+s.ag;t=s.e1(t+s.al*s.f2(F.mish(s.f1(t))))
        for e in s.enc:t=e(t,s.W)
        r=torch.tensor([[(me-2500)/400,(opp-2500)/400,0,0]]);t=F.mish(s.p(t+s.r2(F.mish(s.r1(r)))[:,None]))
        q,k=s.pq(t),s.pk(t);a=(q@k.transpose(1,2)).float()/math.sqrt(q.shape[-1]);pr=s.pp(k[:,56:]).float();base=a[:,48:56,56:];P=torch.stack([base+pr[:,None,:,i]+pr[:,None,:,3] for i in range(3)]+[base],3)
        a=a.flatten(1).clone();king=x.reshape(B,112,64)[:,5,4]>0;a[king,4*64+6]=a[king,4*64+7];a[king,4*64+2]=a[king,4*64+0];return torch.cat([a,P.reshape(B,256)],1)
def load_bt(path='/home/claude/cds/bt4ft.safetensors'):
    w=load_file(path);m=BT();g=lambda n:w[n].clone();used=set()
    def L(l,n):
        l.weight.data=g(n+'.weight');used.add(n+'.weight')
        if l.bias is not None:l.bias.data=g(n+'.bias');used.add(n+'.bias')
    def N(l,n):l.g.data=g(n+'.weight');l.b.data=g(n+'.bias');used.update((n+'.weight',n+'.bias'))
    E='embedding.';L(m.pre,E+'preproc');L(m.emb,E+'dense');N(m.e0,E+'ln');m.mg.data=g(E+'mul_gate');m.ag.data=g(E+'add_gate');used.update((E+'mul_gate',E+'add_gate'));L(m.f1,E+'ffn1');L(m.f2,E+'ffn2');N(m.e1,E+'ln2');m.W.data=g('smolgen_gen.weight');used.add('smolgen_gen.weight')
    for i,e in enumerate(m.enc):
        l='layers.%d.'%i;e.qkv.weight.data=torch.cat([g(l+c+'.weight') for c in 'qkv']);e.qkv.bias.data=torch.cat([g(l+c+'.bias') for c in 'qkv']);used.update(l+c+x for c in 'qkv' for x in('.weight','.bias'));L(e.out,l+'out');z=l+'smolgen.';L(e.c,z+'compress');L(e.d1,z+'dense1');N(e.l1,z+'ln1');L(e.d2,z+'dense2');N(e.l2,z+'ln2');L(e.f1,l+'ffn1');L(e.f2,l+'ffn2');N(e.n1,l+'ln1');N(e.n2,l+'ln2')
    L(m.r1,'rating.inp');L(m.r2,'rating.out');L(m.p,'head.embed');L(m.pq,'head.q');L(m.pk,'head.k');L(m.pp,'head.promo');left=[k for k in w if k not in used];assert left==['head.mapping'],left;return m.eval()
