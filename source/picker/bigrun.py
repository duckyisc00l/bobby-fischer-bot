# What would a grandmaster play? The big network (Leela BT4, grandmaster fine-tune by ChessDS, GPL-3) looks at Fischer's positions.
# python lab/bigrun.py PART PARTS SECONDS    writes out/PART.npz
import sys,math,time,os,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
from safetensors.torch import load_file
part,parts,limit=map(int,sys.argv[1:4]);torch.set_grad_enabled(False);cpu=open('/proc/cpuinfo').read();BF='amx_bf16' in cpu or 'avx512_bf16' in cpu;torch.set_num_threads(os.cpu_count())
class LN(nn.Module):
    def __init__(s,d):super().__init__();s.g=nn.Parameter(torch.ones(d));s.b=nn.Parameter(torch.zeros(d))
    def forward(s,x):return F.layer_norm(x.float(),x.shape[-1:],s.g,s.b,1e-3)
class Enc(nn.Module):
    def __init__(s,al,d=1024,h=32,ff=1536):
        super().__init__();s.h=h;s.al=al;L=nn.Linear;s.qkv=L(d,3*d);s.out=L(d,d);s.c=L(d,32,bias=False);s.d1=L(2048,256);s.l1=LN(256);s.d2=L(256,h*256);s.l2=LN(h*256);s.f1=L(d,ff);s.f2=L(ff,d);s.n1=LN(d);s.n2=LN(d)
    def forward(s,x,W):
        B,T,D=x.shape;y=s.l1(F.silu(s.d1(s.c(x).flatten(1))));y=s.l2(F.silu(s.d2(y))).view(B,s.h,256);bias=F.linear(y,W).view(B,s.h,64,64)
        q,k,v=s.qkv(x).view(B,T,3,s.h,D//s.h).permute(2,0,3,1,4);a=((q@k.transpose(2,3)).float()/math.sqrt(D//s.h)+bias.float()).softmax(-1).to(v.dtype)
        x=s.n1(x+s.al*s.out((a@v).transpose(1,2).reshape(B,T,D)));return s.n2(x+s.al*s.f2(F.mish(s.f1(x))))
class BT(nn.Module):
    def __init__(s,d=1024,ff=1536,n=15):
        super().__init__();s.al=(2*n)**-.25;L=nn.Linear;s.pre=L(768,64*512);s.emb=L(624,d);s.e0=LN(d);s.mg=nn.Parameter(torch.ones(64,d));s.ag=nn.Parameter(torch.zeros(64,d));s.f1=L(d,ff);s.f2=L(ff,d);s.e1=LN(d);s.W=nn.Parameter(torch.zeros(4096,256));s.enc=nn.ModuleList([Enc(s.al) for _ in range(n)]);s.r1=L(4,128);s.r2=L(128,d);s.p=L(d,d);s.pq=L(d,d);s.pk=L(d,d);s.pp=L(d,4,bias=False)
    def forward(s,x,me=2780.,opp=2620.):
        B=x.shape[0];t=x.reshape(B,112,64).transpose(1,2);g=s.pre(t[:,:,:12].reshape(B,768)).view(B,64,-1).to(t.dtype);t=s.e0(F.mish(s.emb(torch.cat([t,g],2))))*s.mg+s.ag;t=s.e1(t+s.al*s.f2(F.mish(s.f1(t))))
        for e in s.enc:t=e(t,s.W)
        r=torch.tensor([[(me-2500)/400,(opp-2500)/400,0,0]]);t=F.mish(s.p(t+s.r2(F.mish(s.r1(r)))[:,None]));q,k=s.pq(t),s.pk(t);a=(q@k.transpose(1,2)).float()/math.sqrt(q.shape[-1]);pr=s.pp(k[:,56:]).float();base=a[:,48:56,56:];P=torch.stack([base+pr[:,None,:,i]+pr[:,None,:,3] for i in range(3)]+[base],3)
        a=a.flatten(1).clone();king=x.reshape(B,112,64)[:,5,4]>0;a[king,262]=a[king,263];a[king,258]=a[king,256];return torch.cat([a,P.reshape(B,256)],1)
def load(path):
    w=load_file(path);m=BT();g=lambda n:w[n].clone()
    def L(l,n):
        l.weight.data=g(n+'.weight')
        if l.bias is not None:l.bias.data=g(n+'.bias')
    def N(l,n):l.g.data=g(n+'.weight');l.b.data=g(n+'.bias')
    E='embedding.';L(m.pre,E+'preproc');L(m.emb,E+'dense');N(m.e0,E+'ln');m.mg.data=g(E+'mul_gate');m.ag.data=g(E+'add_gate');L(m.f1,E+'ffn1');L(m.f2,E+'ffn2');N(m.e1,E+'ln2');m.W.data=g('smolgen_gen.weight')
    for i,e in enumerate(m.enc):
        l='layers.%d.'%i;z=l+'smolgen.';e.qkv.weight.data=torch.cat([g(l+c+'.weight') for c in 'qkv']);e.qkv.bias.data=torch.cat([g(l+c+'.bias') for c in 'qkv']);L(e.out,l+'out');L(e.c,z+'compress');L(e.d1,z+'dense1');N(e.l1,z+'ln1');L(e.d2,z+'dense2');N(e.l2,z+'ln2');L(e.f1,l+'ffn1');L(e.f2,l+'ffn2');N(e.n1,l+'ln1');N(e.n2,l+'ln2')
    L(m.r1,'rating.inp');L(m.r2,'rating.out');L(m.p,'head.embed');L(m.pq,'head.q');L(m.pk,'head.k');L(m.pp,'head.promo');return m.eval()
def planes(S,M,start,idx):
    B=len(idx);h=idx[:,None]-np.arange(8);ok=h>=start[:,None];h=np.maximum(h,0);c=torch.from_numpy(S[h].astype(np.int64))*torch.from_numpy(ok)[...,None];b=torch.from_numpy(((idx-start)&1)==1);c=torch.where(b[:,None,None],c.view(B,8,8,8).flip(2).view(B,8,64),c)
    own=torch.where(b[:,None,None],torch.where(c>6,c-6,torch.where(c>0,c+6,c)),c);oh=F.one_hot(own,13)[...,1:].permute(0,1,3,2).float();rep=torch.from_numpy(((M[h,1]&16)>0)&ok).float()[:,:,None,None].expand(B,8,1,64);x=torch.cat([oh,rep],2).reshape(B,104,64);f=torch.from_numpy(M[idx,1].astype(np.int64));bit=lambda k:((f>>k)&1).float()
    a=[torch.where(b,bit(2),bit(0)),torch.where(b,bit(3),bit(1)),torch.where(b,bit(0),bit(2)),torch.where(b,bit(1),bit(3)),b.float(),torch.from_numpy(M[idx,2].astype(np.float32)),torch.zeros(B),torch.ones(B)];return torch.cat([x,torch.stack(a,1)[:,:,None].expand(B,8,64)],1)
z=np.load('lab/positions.npz');S,M,start,idx,job,mirror,off,leg=[z[k] for k in('S','M','start','idx','job','mirror','off','leg')]
mine=np.arange(len(job))[part::parts];m=load('big.safetensors');t0=time.time();P=[];done=[]
for a in range(0,len(mine),16):
    if time.time()-t0>limit:break
    J=mine[a:a+16];k=job[J];x=planes(S,M,start[k],idx[k]);fl=torch.from_numpy(mirror[J]);x=torch.where(fl[:,None,None],x.view(-1,112,8,8).flip(3).reshape(-1,112,64),x)
    with torch.autocast('cpu',dtype=torch.bfloat16,enabled=BF):o=m(x)
    o=o.float().numpy()
    for q,(kk,mi) in enumerate(zip(k,mirror[J])):
        L=leg[off[kk]:off[kk+1]].astype(int)
        if mi:pr=L>=4096;u=L-4096;L=np.where(pr,4096+((7-(u>>5))*8+(7-((u>>2)&7)))*4+(u&3),((L>>6)^7)*64+((L&63)^7))
        v=o[q][L];v=np.exp(v-v.max());P.append((v/v.sum()).astype(np.float32))
    done.append(J)
os.makedirs('out',exist_ok=True);done=np.concatenate(done);np.savez('out/big-%02d.npz'%part,job=done,p=np.concatenate(P));print('part',part,'did',len(done),'of',len(mine),'%.1f/s'%(len(done)/(time.time()-t0)),'bf16',BF)
