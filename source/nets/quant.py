# how far can the big network be squashed before it plays differently?
from btrun import *
import copy
def lloyd(bits,seed=0):   # best 2^bits levels for bell-shaped numbers, symmetric
    x=np.sort(np.abs(np.random.RandomState(seed).standard_normal(400000)));n=2**bits//2;q=np.quantile(x,(np.arange(n)+.5)/n)
    for _ in range(200):
        i=np.searchsorted((q[1:]+q[:-1])/2,x);q=np.array([x[i==k].mean() for k in range(n)])
    return torch.tensor(np.concatenate([-q[::-1],q]),dtype=torch.float32)
LV={b:lloyd(b) for b in(2,3,4,5,6)}
def fakeq(W,bits,G=64,it=6):
    # W: outputs x inputs. each run of G inputs of a row has its own scale (8 bits, relative to the row's largest)
    O,K=W.shape;p=(-K)%G;X=F.pad(W,(0,p)).view(O,-1,G);L=LV[bits] if bits<7 else None;s=X.pow(2).mean(2,keepdim=True).sqrt()+1e-12
    if L is None:
        m=X.abs().amax(2,keepdim=True)/127+1e-12;return ((X/m).round()*m).view(O,-1)[:,:K]
    mid=(L[1:]+L[:-1])/2
    def rnd(s):
        r=s.amax(1,keepdim=True);return (s/r*255).round().clamp(min=1)/255*r
    s=rnd(s);q=L[torch.bucketize(X/s,mid)]
    for _ in range(it):s=rnd(((X*q).sum(2,keepdim=True)/(q*q).sum(2,keepdim=True).clamp(min=1e-9)).clamp(min=1e-12));q=L[torch.bucketize(X/s,mid)]
    return (q*s).view(O,-1)[:,:K]
def parts(m):
    P={'pre':[m.pre.weight],'emb':[m.emb.weight,m.f1.weight,m.f2.weight],'W':[m.W],'head':[m.p.weight,m.pq.weight,m.pk.weight,m.pp.weight],'qkv':[],'out':[],'f1':[],'f2':[],'c':[],'d1':[],'d2':[]}
    for e in m.enc:
        for k,w in(('qkv',e.qkv.weight),('out',e.out.weight),('f1',e.f1.weight),('f2',e.f2.weight),('c',e.c.weight),('d1',e.d1.weight),('d2',e.d2.weight)):P[k].append(w)
    return P
def setup(n=768):
    LM=legal();real=json.load(open('ft/real.json'));B=pickle.load(open('ft/p_bt.pkl','rb'));ks=[k for k in B if KEYS[k][0] not in te and KEYS[k][1]>=12][:n];return LM,real,B,ks
def judge(m,name,LM,real,B,ks,mb=None):
    t=time.time();o=run(m,ks,LM);kl=np.mean([float((B[k]*np.log((B[k]+1e-9)/(q+1e-9))).sum()) for k,q in zip(ks,o)]);ag=np.mean([B[k].argmax()==q.argmax() for k,q in zip(ks,o)]);print('%-34s'%name,'difference %.5f'%kl,'same favourite %.4f'%ag,'his move',score(o,ks,LM,real)[:2],'%s MB'%('%.0f'%mb if mb else '-'),'%.0fs'%(time.time()-t),flush=True);return kl
if __name__=='__main__':
    LM,real,B,ks=setup();m=load_bt();P=parts(m);keep={k:[w.data.clone() for w in v] for k,v in P.items()};cnt={k:sum(w.numel() for w in v) for k,v in P.items()};print({k:'%.1fM'%(v/1e6) for k,v in cnt.items()});print('original',score([B[k] for k in ks],ks,LM,real))
    def setq(plan,G=64):
        mb=0
        for k,v in P.items():
            b=plan.get(k,plan.get('*'))
            for w,o in zip(v,keep[k]):w.data=o.clone() if b is None else fakeq(o,b,G)
            mb+=cnt[k]*((b or 32)+(8/G if b and b<7 else 0))/8/1e6
        return mb
    for plan,G in(({'*':8},1024),({'*':4},64),({'*':4},32),({'*':5},64),({'*':4,'head':8,'emb':8,'W':8,'c':8},64),({'*':3},32)):mb=setq(plan,G);judge(m,str(plan)+' G%d'%G,LM,real,B,ks,mb)
