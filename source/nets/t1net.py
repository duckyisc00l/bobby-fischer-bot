# Leela T1-256x10 (transformer) in PyTorch; outputs use the same move numbering as Maia-3
import gzip,sys,math,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
sys.path.append('/home/claude/maia');import net_pb2
def arr(l):a=np.frombuffer(l.params,dtype='<u2').astype(np.float64);return torch.tensor((a/65535*(l.max_val-l.min_val)+l.min_val).astype(np.float32))
class LN(nn.Module):
    def __init__(s,d,eps):super().__init__();s.g=nn.Parameter(torch.ones(d));s.b=nn.Parameter(torch.zeros(d));s.eps=eps
    def forward(s,x):return F.layer_norm(x.float(),x.shape[-1:],s.g,s.b,s.eps)
class Enc(nn.Module):
    def __init__(s,d,h,ff,comp,hid,gen):
        super().__init__();s.h=h;s.gen=gen;s.al=20**-.25;L=nn.Linear;s.qkv=L(d,3*d);s.out=L(d,d);s.c=L(d,comp,bias=False);s.d1=L(64*comp,hid);s.l1=LN(hid,1e-3);s.d2=L(hid,h*gen);s.l2=LN(h*gen,1e-3);s.f1=L(d,ff);s.f2=L(ff,d);s.n1=LN(d,1e-6);s.n2=LN(d,1e-6)
    def forward(s,x,W):
        B,T,D=x.shape;y=s.l1(F.silu(s.d1(s.c(x).flatten(1))));y=s.l2(F.silu(s.d2(y))).view(B,s.h,s.gen);bias=F.linear(y,W).view(B,s.h,64,64)
        q,k,v=s.qkv(x).view(B,T,3,s.h,D//s.h).permute(2,0,3,1,4)
        a=((q@k.transpose(2,3)).float()/math.sqrt(D//s.h)+bias.float()).softmax(-1).to(v.dtype)
        x=s.n1(x+s.al*s.out((a@v).transpose(1,2).reshape(B,T,D)));return s.n2(x+s.al*s.f2(F.relu(s.f1(x))**2))
class T1(nn.Module):
    def __init__(s,d=256,h=8,ff=1024,n=10,comp=32,hid=256,gen=256):
        super().__init__();s.register_buffer('pos',torch.tensor(np.fromfile('/home/claude/lc/pos.bin','<f4').reshape(64,64)));s.emb=nn.Linear(176,d);s.mg=nn.Parameter(torch.ones(64,d));s.ag=nn.Parameter(torch.zeros(64,d));s.W=nn.Parameter(torch.zeros(4096,gen))
        s.enc=nn.ModuleList([Enc(d,h,ff,comp,hid,gen) for _ in range(n)]);s.p=nn.Linear(d,d);s.pq=nn.Linear(d,d);s.pk=nn.Linear(d,d);s.pp=nn.Linear(d,4,bias=False)
    def body(s,x):
        B=x.shape[0];t=torch.cat([x.flatten(2).transpose(1,2),s.pos.expand(B,64,64)],2);t=F.mish(s.emb(t))*s.mg+s.ag
        for e in s.enc:t=e(t,s.W)
        return t
    def forward(s,x):
        B=x.shape[0];t=F.mish(s.p(s.body(x)));q,k=s.pq(t),s.pk(t);a=(q@k.transpose(1,2)).float()/math.sqrt(q.shape[-1]);pr=s.pp(k[:,56:]).float();base=a[:,48:56,56:];P=torch.stack([base+pr[:,None,:,i]+pr[:,None,:,3] for i in range(3)]+[base],3)
        a=a.flatten(1);king=x[:,5,0,4]>0;a=a.clone();a[king,4*64+6]=a[king,4*64+7];a[king,4*64+2]=a[king,4*64+0]
        return torch.cat([a,P.reshape(B,256)],1)
def load_t1(path='/home/claude/lc/t1_256.pb.gz'):
    n=net_pb2.Net();n.ParseFromString(gzip.open(path).read());w=n.weights;m=T1()
    def L(l,W,b=None):
        l.weight.data=arr(W).view(l.weight.shape).contiguous()
        if b is not None:l.bias.data=arr(b)
    def N(l,g,b):l.g.data=arr(g);l.b.data=arr(b)
    L(m.emb,w.ip_emb_w,w.ip_emb_b);m.mg.data=arr(w.ip_mult_gate).view(256,64).t().contiguous();m.ag.data=arr(w.ip_add_gate).view(256,64).t().contiguous();m.W.data=arr(w.smolgen_w).view(4096,256).contiguous()
    for e,o in zip(m.enc,w.encoder):
        h=o.mha;e.qkv.weight.data=torch.cat([arr(z).view(256,256) for z in(h.q_w,h.k_w,h.v_w)]);e.qkv.bias.data=torch.cat([arr(z) for z in(h.q_b,h.k_b,h.v_b)]);L(e.out,h.dense_w,h.dense_b);g=h.smolgen;L(e.c,g.compress);L(e.d1,g.dense1_w,g.dense1_b);N(e.l1,g.ln1_gammas,g.ln1_betas);L(e.d2,g.dense2_w,g.dense2_b);N(e.l2,g.ln2_gammas,g.ln2_betas);L(e.f1,o.ffn.dense1_w,o.ffn.dense1_b);L(e.f2,o.ffn.dense2_w,o.ffn.dense2_b);N(e.n1,o.ln1_gammas,o.ln1_betas);N(e.n2,o.ln2_gammas,o.ln2_betas)
    L(m.p,w.ip_pol_w,w.ip_pol_b);L(m.pq,w.ip2_pol_w,w.ip2_pol_b);L(m.pk,w.ip3_pol_w,w.ip3_pol_b);L(m.pp,w.ip4_pol_w);return m.eval()
