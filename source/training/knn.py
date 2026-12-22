from m3blend import *;import sys,time
torch.set_num_threads(2);rd=lambda f:[json.loads(l) for l in open(f)]
m=loadm('maia3-23m','m3/m23.pt');cap={};m.transformer.norm.register_forward_hook(lambda a,b,o:cap.__setitem__('x',o.detach()))
# every decision Fischer made from move 4 on: position fingerprint + fingerprint of the move he chose
i,s=rows(range(len(Fn)),6);gid=np.searchsorted(Fst,s);PE=[];ME=[];y=target(FM,FS,i,s).numpy();MV=[];t0=time.time()
def enc(i,s):
    e=torch.full((len(i),),2750)
    with torch.no_grad(),torch.autocast('cpu',dtype=torch.bfloat16):o=m(tok(FS,s,i,'own'),e,e)[0]
    return cap['x'].float(),o.float()
nz=lambda v:v/(v.norm(dim=-1,keepdim=True)+1e-6)
for k in range(0,len(i),256):
    x,_=enc(i[k:k+256],s[k:k+256]);PE.append(nz(x.mean(1)));t=torch.from_numpy(y[k:k+256]);f=torch.where(t<4096,t//64,48+(t-4096)//32);d=torch.where(t<4096,t%64,56+((t-4096)//4)%8);r=torch.arange(len(t));ME.append(nz(torch.cat([x[r,f],x[r,d]],1)));MV.append(torch.stack([f,d],1))
PE,ME,MV=torch.cat(PE),torch.cat(ME),torch.cat(MV);mu=PE.mean(0);PE=nz(PE-mu);mm=ME.mean(0);ME=nz(ME-mm);print('memory',len(PE),'%.0fs'%(time.time()-t0),flush=True);GT=torch.from_numpy(gid)
pc=torch.from_numpy(((FS[i].astype(np.int64)-1)%6)) # piece kinds
own_piece=torch.tensor([int((FS[a,(f if (a-b)%2==0 else f^56)]-1)%6) for a,b,f in zip(i,s,MV[:,0].tolist())])
def extra(D):
    out=[]
    for d in D:
        a=np.array([Fst[d['g']]+d['p']]);b=np.array([Fst[d['g']]]);x,_=enc(a,b);x=x[0];q=nz(nz(x.mean(0))-mu);w=d['p']%2==0
        sim=PE@q;sim[GT==d['g']]=-9;R=[];T=[(sqi(u,w)) for u in d['u']]
        ft=[(t//64,t%64) if t<4096 else (48+(t-4096)//32,56+((t-4096)//4)%8) for t in T]
        K=sim.topk(64);W=torch.softmax(K.values*25,0);nb=K.indices
        for f,z in ft:
            p=int((FS[a[0],f if w else f^56]-1)%6);e=nz(nz(torch.cat([x[f],x[z]]))-mm)
            same=(MV[nb,0]==f)&(MV[nb,1]==z);sp=(own_piece[nb]==p)&(MV[nb,1]==z);ms=(ME[nb]@e)
            av=ME@e;av[GT==d['g']]=-9;R.append([float((W*same).sum()),float((W*sp).sum()),float((W*(own_piece[nb]==p)).sum()),float((W*ms).sum()),float(av.topk(20).values.mean())])
        out.append((np.array(R),float(K.values[0])))
    return out
TR,TE=rd('t5tr.jsonl'),rd('t5te.jsonl');P0,P1=probs(m,TR,2750),probs(m,TE,2750);a,b=feats(TR,P0),feats(TE,P1);ea=extra(TR);eb=extra(TE);print('features done %.0fs'%(time.time()-t0),flush=True)
import pickle;pickle.dump((a,b,ea,eb,[(d['g'],d['p'],d['real'],d['u'],d['dm']) for d in TE],[(d['g'],d['p'],d['real'],d['u'],d['dm']) for d in TR]),open('ft/knn.pkl','wb'))
def cl(S,E,use):
    use=np.array(use);return [np.column_stack([z[0],e[0],e[0][:,0:2]*max(0,e[1])])[:,use] for z,e in zip(S,E)]
def fitn(X,S,lam=1.):
    sd=np.vstack(X).std(0)+1e-6
    def f(w):
        v=0;g=np.zeros(len(sd))
        for x,z in zip(X,S):
            y=z[2]
            if y<0:continue
            q=x/sd;s=q@w;s=s-s.max();p=np.exp(s);p/=p.sum();v-=np.log(p[y]+1e-12);t=p.copy();t[y]-=1;g+=q.T@t
        return v+.5*lam*w@w,g+lam*w
    return minimize(f,np.zeros(len(sd)),jac=True,method='L-BFGS-B').x/sd
def hitv(X,S,w,cap=30):
    h=[]
    for x,z in zip(X,S):
        _,l,y,dp,hit,best=z[:6]
        if dp<0 or abs(best)>500:h.append(hit);continue
        q=np.where(l-l[dp]<=cap,x@w,-1e9);j=int(q.argmax());h.append(hit if j==dp else j==y)
    return np.array(h,float)
g=np.array([d['g'] for d in TE]);ug=np.unique(g);np.random.RandomState(0).shuffle(ug);fold={x:k%5 for k,x in enumerate(ug)};fo=np.array([fold[x] for x in g]);ref=None
for nm,u in(('no memory',range(6)),('+same move nearby',[*range(6),6,7]),('+all memory',range(13)),('+move style only',[*range(6),9,10])):
    XA,XB=cl(a,ea,u),cl(b,eb,u);h=np.zeros(len(TE))
    for k in range(5):
        tr_=[j for j in range(len(TE)) if fo[j]!=k];w=fitn(XA+[XB[j] for j in tr_],a+[b[j] for j in tr_]);v=np.where(fo==k)[0];h[v]=hitv([XB[j] for j in v],[b[j] for j in v],w)
    if ref is None:ref=h
    d=h-ref;print(nm,'unseen %.3f'%h.mean(),'change %+.4f se %.4f'%(d.mean(),d.std()/len(d)**.5),flush=True)
