# squashes the big network into the layout w/big.c reads: python3 packbig.py OUT '{"*":4}'
import sys,json;from btnet import *;import numpy as np
from quant import lloyd
G=64
class Pack:
    def __init__(s,plan,fit=6):s.plan=plan;s.fit=fit;s.f=[];s.q=[];s.bits=[];s.L={};s.err={}
    def V(s,t):s.f.append(t.detach().numpy().ravel().astype('<f4'))
    def lev(s,b):
        if b not in s.L:
            L=lloyd(b);I=(L/L[-1]*127).round();s.L[b]=(I,I*(L[-1]/127),float(L[-1]/127))
        return s.L[b]
    def quant(s,W,b,H=None):   # -> codes (outputs x inputs), group scales u8 (outputs x groups), row scale; W has rows padded to 8
        O,K=W.shape;g=(K+G-1)//G;X=F.pad(W,(0,g*G-K)).view(O,g,G)
        if b==8:
            m=X.abs().amax(2)/127;r=m.amax(1).clamp(min=1e-12);u=(m/r[:,None]*255).ceil().clamp(1,255);S=u*r[:,None]/255;c=(X/S[:,:,None]).round().clamp(-127,127);return c.view(O,-1)[:,:K].to(torch.int8),u.to(torch.uint8),r/255,(c*S[:,:,None]).view(O,-1)[:,:K]
        I,L,nz=s.lev(b);mid=(L[1:]+L[:-1])/2;S=X.pow(2).mean(2).sqrt()+1e-12
        def rnd(S):
            r=S.amax(1);u=(S/r[:,None]*255).round().clamp(1,255);return u,r
        u,r=rnd(S)
        for it in range(s.fit+1):
            S=u*r[:,None]/255;c=torch.bucketize(X/S[:,:,None],mid)
            if it==s.fit:break
            q=L[c];u,r=rnd(((X*q).sum(2)/(q*q).sum(2).clamp(min=1e-9)).clamp(min=1e-12))
        return c.view(O,-1)[:,:K].to(torch.uint8),u.to(torch.uint8),r/255*nz,(L[c]*S[:,:,None]).view(O,-1)[:,:K]
    def M(s,name,w,b=None):
        w=w.detach().float();O=(w.shape[0]+7)//8*8;W=F.pad(w,(0,0,0,O-w.shape[0]));K=W.shape[1];bits=s.plan.get(name,s.plan['*']);c,u,r,back=s.quant(W,bits);s.err.setdefault(name,[]).append(float((back-W).pow(2).sum()/W.pow(2).sum()))
        c=c.numpy().reshape(O//8,8,K).transpose(0,2,1);g=u.shape[1];s.q.append(u.numpy().reshape(O//8,8,g).transpose(0,2,1).tobytes())
        if bits==8:s.q.append(c.astype(np.int8).tobytes())
        else:
            lo=c&15;nib=(lo[:,:,0::2]|(lo[:,:,1::2]<<4)).astype(np.uint8);P=[nib.reshape(O//8,-1)]
            for e in range(4,bits):P.append(((((c>>e)&1)<<np.arange(8,dtype=np.uint8)).sum(2)).astype(np.uint8).reshape(O//8,-1))
            s.q.append(np.concatenate(P,1).tobytes())
        s.bits.append(bits);s.f.append(r.numpy().astype('<f4'))
        if b is not None:s.f.append(F.pad(b.detach().float(),(0,O-len(b))).numpy().astype('<f4'))
        return back[:w.shape[0]]
def pack(m,plan,path,me=2780,opp=2620):
    s=Pack(plan);n=lambda x:(s.V(x.g),s.V(x.b));l=lambda k,x:s.M(k,x.weight,x.bias);pre=m.pre.weight.data.clone()
    for sq in list(range(8))+list(range(56,64)):pre[:,sq*12]=0;pre[:,sq*12+6]=0
    s.M('pre',pre,m.pre.bias);l('emb',m.emb);n(m.e0);s.V(m.mg);s.V(m.ag);l('emb',m.f1);l('emb',m.f2);n(m.e1);s.M('W',m.W)
    for e in m.enc:s.M('c',e.c.weight);l('d1',e.d1);n(e.l1);l('d2',e.d2);n(e.l2);l('qkv',e.qkv);l('out',e.out);l('f1',e.f1);l('f2',e.f2);n(e.n1);n(e.n2)
    with torch.no_grad():rv=m.r2(F.mish(m.r1(torch.tensor([[(me-2500)/400,(opp-2500)/400,0,0]]))))[0];pb=m.p.bias+m.p.weight@rv
    s.M('head',m.p.weight,pb);l('head',m.pq);l('head',m.pk);s.M('head',m.pp.weight)
    f=np.concatenate(s.f);q=b''.join(s.q);h=np.array([len(f),len(q),len(s.bits),0]+s.bits+[0]*(-len(s.bits)%4),'<i4');open(path,'wb').write(h.tobytes()+f.tobytes()+q)
    json.dump({b:[int(x) for x in v[0]] for b,v in s.L.items()},open(path+'.levels.json','w'));print(path,'%.1f MB'%((h.nbytes+f.nbytes+len(q))/1e6),{k:'%.1f dB'%(-10*np.log10(np.mean(v)+1e-12)) for k,v in s.err.items()},flush=True)
if __name__=='__main__':torch.set_num_threads(int(__import__('os').environ.get('TH','2')));pack(load_bt(),json.loads(sys.argv[2]),sys.argv[1])
