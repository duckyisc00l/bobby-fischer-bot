# careful squashing: rounds each weight so that the errors cancel out on real grandmaster positions (GPTQ), layer after layer
# python3 gptq.py OUT.bin '{"*":4,...}' POSITIONS
import time;from packbig import *;from t1t import planes,FS,FM,Fst,te
from allp import KEYS
def mids(L):return (L[1:]+L[:-1])/2
class GP(Pack):
    def solve(s,W,b,H):
        O,K=W.shape;c0,u,rs,back=s.quant(W,b);g=torch.arange(K)//G
        if b==8:S=(u.float()*rs[:,None])[:,g]
        else:S=(u.float()*(rs/s.lev(b)[2])[:,None])[:,g];L=s.lev(b)[1];mid=mids(L)
        d=torch.diagonal(H).clone();H=H.clone()+torch.eye(K)*s.damp*d.mean();W=W.clone()
        p=torch.argsort(torch.diagonal(H),descending=True);ip=torch.argsort(p);W=W[:,p];S=S[:,p];H=H[p][:,p]
        U=torch.linalg.cholesky(torch.cholesky_inverse(torch.linalg.cholesky(H.double())),upper=True).float();C=torch.empty(O,K,dtype=torch.int8 if b==8 else torch.uint8)
        for a in range(0,K,64):
            z=min(a+64,K);W1=W[:,a:z].clone();U1=U[a:z,a:z];E=torch.empty(O,z-a)
            for i in range(z-a):
                w=W1[:,i];sc=S[:,a+i]
                if b==8:c=(w/sc).round().clamp(-127,127);q=c*sc
                else:c=torch.bucketize(w/sc,mid);q=L[c]*sc
                C[:,a+i]=c.to(C.dtype);e=(w-q)/U1[i,i];E[:,i]=e;W1[:,i:]-=e[:,None]*U1[i,i:][None]
            if z<K:W[:,z:]-=E@U[a:z,z:]
        C=C[:,ip];back=(C.float()*S[:,ip]) if b==8 else L[C.long()]*S[:,ip];return C,u,rs,back
    damp=.01
    def G(s,name,mod,X,H=None):   # squash one layer given its real inputs X (positions x ... x inputs)
        w=mod.weight.data.float();O=(w.shape[0]+7)//8*8;K=w.shape[1];W=F.pad(w,(0,0,0,O-w.shape[0]));bits=s.plan.get(name,s.plan['*']);n=len(X)//5;A=X[n:].reshape(-1,K).float();V=X[:n].reshape(-1,K).float();mu=torch.cat([A,V]).mean(0) if mod.bias is not None else torch.zeros(K);A=A-mu;V=V-mu;E=lambda D,Y:float((V@(D[:len(w)]).T).pow(2).sum()/Y)
        Y=(V@w.T).pow(2).sum();pc,pu,pr,pb=s.quant(W,bits);ep=E(W-pb,Y);best=(ep,pc,pu,pr,pb,'plain')
        if H is None and len(A)>=2*K:H=A.T@A/len(A)
        if H is not None:
            c,u,r,back=s.solve(W,bits,H);eg=E(W-back,Y)
            if eg<ep:best=(eg,c,u,r,back,'careful')
        e,c,u,r,back,how=best;s.err.setdefault(name,[]).append(e);s.pl.setdefault(name,[]).append(ep);s.how=getattr(s,'how',{});s.how.setdefault(name,[]).append(how=='careful');dW=(W-back)[:len(w)];mod.weight.data=back[:len(w)].contiguous()
        if mod.bias is not None:mod.bias.data=mod.bias.data+dW@mu
        s.put(c,u,r,bits,mod.bias.data if mod.bias is not None else None)
    def put(s,c,u,r,bits,b):
        O,K=c.shape;c=c.numpy().reshape(O//8,8,K).transpose(0,2,1);g=u.shape[1];s.q.append(u.numpy().reshape(O//8,8,g).transpose(0,2,1).tobytes())
        if bits==8:s.q.append(c.astype(np.int8).tobytes())
        else:
            lo=c&15;P=[(lo[:,:,0::2]|(lo[:,:,1::2]<<4)).astype(np.uint8).reshape(O//8,-1)]
            for e in range(4,bits):P.append(((((c>>e)&1)<<np.arange(8,dtype=np.uint8)).sum(2)).astype(np.uint8).reshape(O//8,-1))
            s.q.append(np.concatenate(P,1).tobytes())
        s.bits.append(bits);s.f.append(r.numpy().astype('<f4'))
        if b is not None:s.f.append(F.pad(b.float(),(0,O-len(b))).numpy().astype('<f4'))
def calib(N):   # half his own practice/training games, half other top players
    a=[k for k,(g,p) in enumerate(KEYS) if g not in te and p>=6];r=np.random.RandomState(4);a=r.choice(a,N//2,replace=False);s=np.array([Fst[KEYS[k][0]] for k in a]);i=s+np.array([KEYS[k][1] for k in a]);x=[planes(FS,FM,s,i).reshape(-1,112,64)]
    S=np.load('ft/S.npy',mmap_mode='r');M=np.load('ft/M.npy');n=np.load('ft/n.npy').astype(np.int64);meta=np.load('ft/meta.npy');st=np.concatenate([[0],np.cumsum(n)[:-1]]);ok=np.where((n>30)&(meta[:,2]|meta[:,3]).astype(bool))[0];gi=r.choice(ok,N-N//2,replace=len(ok)<N);i=np.sort(st[gi]+np.array([r.randint(6,n[g]) for g in gi]));gs=np.searchsorted(st,i,'right')-1;x.append(planes(S,M,st[gs],i).reshape(-1,112,64));return torch.cat(x).float()
def chunks(f,*x,b=64):
    with torch.no_grad(),torch.autocast('cpu',dtype=torch.bfloat16):return torch.cat([f(*[y[i:i+b] for y in x]).float() for i in range(0,len(x[0]),b)])
def pack2(m,plan,path,N,me=2780,opp=2620,log=True):
    s=GP(plan);s.pl={};t0=time.time();x=calib(N);B=len(x);n=lambda z:(s.V(z.g),s.V(z.b));t=x.transpose(1,2);al=m.al
    for sq in list(range(8))+list(range(56,64)):m.pre.weight.data[:,sq*12]=0;m.pre.weight.data[:,sq*12+6]=0
    xx=calib(24000)[:,:12].transpose(1,2).reshape(-1,768);s.G('pre',m.pre,xx,torch.cov(xx.T));del xx;g=chunks(m.pre,t[:,:,:12].reshape(B,768)).view(B,64,-1);c=torch.cat([t,g],2);s.G('emb',m.emb,c);h=chunks(lambda c:m.e0(F.mish(m.emb(c)))*m.mg+m.ag,c);n(m.e0);s.V(m.mg);s.V(m.ag);s.G('emb',m.f1,h);y=chunks(lambda h:F.mish(m.f1(h)),h);s.G('emb',m.f2,y);h=chunks(lambda h,y:m.e1(h+al*m.f2(y)),h,y);n(m.e1);m.W.data=s.M('W',m.W).contiguous()
    for li,e in enumerate(m.enc):
        s.G('c',e.c,h);z=chunks(lambda h:e.c(h).flatten(1),h);s.G('d1',e.d1,z);z=chunks(lambda z:e.l1(F.silu(e.d1(z))),z);n(e.l1);s.G('d2',e.d2,z);z=chunks(lambda z:e.l2(F.silu(e.d2(z))),z);n(e.l2);s.G('qkv',e.qkv,h)
        def att(h,z):
            b=len(h);bias=F.linear(z.view(b,e.h,e.gen),m.W).view(b,e.h,64,64);q,k,v=e.qkv(h).view(b,64,3,e.h,-1).permute(2,0,3,1,4);a=((q@k.transpose(2,3)).float()/math.sqrt(q.shape[-1])+bias.float()).softmax(-1).to(v.dtype);return (a@v).transpose(1,2).reshape(b,64,-1)
        o=chunks(att,h,z);s.G('out',e.out,o);h=chunks(lambda h,o:e.n1(h+al*e.out(o)),h,o);s.G('f1',e.f1,h);y=chunks(lambda h:F.mish(e.f1(h)),h);s.G('f2',e.f2,y);h=chunks(lambda h,y:e.n2(h+al*e.f2(y)),h,y);n(e.n1);n(e.n2)
        if log:print('layer',li+1,'%.0fs'%(time.time()-t0),flush=True)
    with torch.no_grad():rv=m.r2(F.mish(m.r1(torch.tensor([[(me-2500)/400,(opp-2500)/400,0,0]]))))[0]
    m.p.bias.data=m.p.bias.data+m.p.weight.data@rv;m.r2.weight.data.zero_();m.r2.bias.data.zero_()   # the ratings are fixed, so they go into the bias
    s.G('head',m.p,h);y=chunks(lambda h:F.mish(m.p(h)),h);s.G('head',m.pq,y);s.G('head',m.pk,y);k=chunks(m.pk,y);s.G('head',m.pp,k[:,56:])
    f=np.concatenate(s.f);q=b''.join(s.q);hd=np.array([len(f),len(q),len(s.bits),0]+s.bits+[0]*(-len(s.bits)%4),'<i4');open(path,'wb').write(hd.tobytes()+f.tobytes()+q);json.dump({b:[int(v) for v in w[0]] for b,w in s.L.items()},open(path+'.levels.json','w'))
    dB=lambda D:{k:round(float(-10*np.log10(np.mean(v)+1e-12)),1) for k,v in D.items()};print(path,'%.1f MB'%((hd.nbytes+f.nbytes+len(q))/1e6),'clean signal on unseen positions, dB:',dB(s.err),'plain rounding:',dB(s.pl),'careful used:',{k:'%d/%d'%(sum(v),len(v)) for k,v in s.how.items()},'%.0fs'%(time.time()-t0),flush=True);torch.save(m.state_dict(),path+'.pt') if len(sys.argv)>4 else None;return m
if __name__=='__main__':
    torch.set_num_threads(int(__import__('os').environ.get('TH','2')));torch.set_grad_enabled(False);pack2(load_bt(),json.loads(sys.argv[2]),sys.argv[1],int(sys.argv[3]))
