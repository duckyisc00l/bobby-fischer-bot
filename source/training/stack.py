from m3blend import *;import lightgbm as lgb
torch.set_num_threads(2);rd=lambda f:{(d['g'],d['p']):d for d in map(json.loads,open(f))}
A,B=rd('t5tr.jsonl'),rd('t5te.jsonl');A1,B1=rd('t4tr.jsonl'),rd('t4te.jsonl');KA=[k for k in A if k in A1];KB=[k for k in B if k in B1]
DA=[A[k] for k in KA];DB=[B[k] for k in KB];PA=[];PB=[]
for n,f,s in(('maia3-5m','m3/m5.pt',None),('maia3-23m','m3/m23.pt',None),('maia3-79m','m3/m79.pt',None)):
    m=loadm(n,f)
    for e in((2750,) if n!='maia3-23m' else (2400,2750)):PA.append(probs(m,DA,e));PB.append(probs(m,DB,e))
print('nets done',flush=True)
def build(keys,D19,D10,Ps):
    X=[];Y=[];G=[];base=[];first=[]
    for t,k in enumerate(keys):
        d,c=D19[k],D10[k];w=k[1]%2==0;l19=dict(zip(d['u'],d['l']));l10=dict(zip(c['u'],c['l']));f19=dict(zip(d['u'],d['f']))
        tops=[int(P[t].argmax()) for P in Ps];C=list(dict.fromkeys(d['u']+c['u']))
        for q in range(4352):pass
        n=len(C);ix=[sqi(u,w) for u in C];R=[]
        fe=dict(zip(c['u'],c['f']));fe.update(f19)
        for u,i in zip(C,ix):
            a=l19.get(u,400);b=l10.get(u,400);st=sum(W5[x]*y for x,y in fe[u] if 8<=x);raw=np.zeros(100)
            for x,y in fe[u]:
                if x<100:raw[x]=y
            ps=[float(P[t][i]) for P in Ps]
            R.append([min(a,400),min(b,400),np.sqrt(min(a,400)),np.sqrt(min(b,400)),u==d['dm'],u==c['dm'],a==0,b==0,st,d['b'],abs(d['b']),k[1]]+[np.log(p+.002) for p in ps]+[i==z for z in tops]+[np.mean(np.log(np.array(ps)+.002))]+list(raw[8:]))
        R=np.array(R,float);X.append(np.column_stack([R,R[:,12+2*len(Ps)]-R[:,12+2*len(Ps)].max(),np.full(n,n)]));y=np.array([u[:4]==d['real'] for u in C],float)
        if y.sum()>1:j=int(np.argmax(y));y[:]=0;y[j]=1
        Y.append(y);G.append(n);base.append(d['hit'])
    return X,Y,np.array(G),np.array(base,float)
XA,YA,GA,bA=build(KA,A,A1,PA);XB,YB,GB,bB=build(KB,B,B1,PB);print('candidates contain his move',np.mean([y.sum()>0 for y in YB]),'test n',len(YB))
hit=lambda S,Y:np.array([y[int(np.argmax(s))] for s,y in zip(S,Y)])
def split(v,G):return np.split(v,np.cumsum(G)[:-1])
# linear stack on core features
nc=XA[0].shape[1];core=list(range(9))+list(range(12,12+2*len(PA)+1));mu=np.vstack(XA).mean(0);sd=np.vstack(XA).std(0)+1e-6
def linfit(X,Y,cols,lam):
    Z=[((x-mu)/sd)[:,cols] for x in X]
    def f(w):
        v=0;g=np.zeros(len(cols))
        for z,y in zip(Z,Y):
            if y.sum()==0:continue
            s=z@w;s=s-s.max();p=np.exp(s);p/=p.sum();j=int(y.argmax());v-=np.log(p[j]+1e-12);t=p.copy();t[j]-=1;g+=z.T@t
        return v+.5*lam*w@w,g+lam*w
    return minimize(f,np.zeros(len(cols)),jac=True,method='L-BFGS-B',options={'maxiter':200}).x
lin=lambda X,w,cols:[((x-mu)/sd)[:,cols]@w for x in X]
for nm,cols in(('core',core),('core+position',[i for i in range(nc)])):
    for lam in(10,60):
        w=linfit(XA,YA,cols,lam);print('linear',nm,lam,'train %.3f TEST %.3f'%(hit(lin(XA,w,cols),YA).mean(),hit(lin(XB,w,cols),YB).mean()),flush=True)
        if nm=='core' and lam==10:wl=w
r=[];
for seed in range(3):
    g=lgb.train(dict(objective='lambdarank',lambdarank_truncation_level=8,learning_rate=.03,num_leaves=8,min_data_in_leaf=40,feature_fraction=.4,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=2,seed=seed),lgb.Dataset(np.vstack(XA),np.concatenate(YA),group=GA),220);r.append(g.predict(np.vstack(XB)))
s=np.mean(r,0);print('trees TEST %.3f'%hit(split(s,GB),YB).mean())
sl=np.concatenate(lin(XB,wl,core));h=hit(split((s-s.mean())/s.std()+(sl-sl.mean())/sl.std(),GB),YB);print('trees+linear TEST %.3f se %.3f'%(h.mean(),h.std()/len(h)**.5),'| Stockfish 19 alone %.3f'%bB.mean())
al=[ (np.array([sqi(d['dm'],k[1]%2==0)==P[t].argmax() for P in PB]).all()) for t,(k,d) in enumerate(zip(KB,DB))];print('when everything agrees: share %.3f, right %.3f'%(np.mean(al),bB[np.array(al)].mean()),'| otherwise right %.3f'%h[~np.array(al)].mean())
