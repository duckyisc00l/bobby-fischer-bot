import json;src=open('whole.py').read();exec(src[:src.index("def rec(")]);import prep,chess
exec(open('abl.py').read().split("def build(")[0].split("torch.set_num_threads")[0] if False else "")
A64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
NEW=[x.split('|') for x in json.load(open('new.json'))];extra=collections.defaultdict(list)
for n,x in enumerate(NEW):
    b=chess.Board();ms=[]
    for a in range(0,len(x[4]),2):
        f,t=A64.index(x[4][a]),A64.index(x[4][a+1]);mv=chess.Move(f,t)
        if b.piece_type_at(f)==1 and t>>3 in(0,7):mv=chess.Move(f,t,5)
        if mv not in b.legal_moves:break
        ms.append(mv);b.push(mv)
    S_,M_=prep.game(ms);sd=0 if x[3]=='w' else 1
    for r in range(sd,len(ms),2):extra[(S_[r].tobytes(),int(M_[r,1])&15,r&1)].append((-1-n,int(M_[r,0])))
def fav(g,p,more):
    j=Fst[g]+p;k=(FS[j].tobytes(),int(FM[j,1])&15,p&1);L=[(q,m,wt(q)) for q,m in pos[k] if q!=g]+([(q,m,.4) for q,m in extra.get(k,[])] if more else [])
    if not L:return None
    C=collections.Counter();W=collections.Counter()
    for q,m,w in L:C[m]+=1 if q>=0 else .5;W[m]+=w
    return float(max(C,key=lambda m:(C[m],W[m]))==int(FM[j,0]))
m=loadm('maia3-23m','m3/m23.pt');P=lambda D:probs(m,D,2750);rdk=lambda f:{(d['g'],d['p']):d for d in rd(f)}
L19,L10=rdk('t7te.jsonl'),rdk('t8te.jsonl');K=[k for k in L19 if k in L10];D=[L19[k] for k in K];PP=P(D);w=np.array(json.load(open('mix3.json')))
def one():
    h=[]
    for X,l,y,dp,hit,best,*_ in feats(D,PP):
        if dp<0 or abs(best)>500:h.append(hit);continue
        q=np.where(l-l[dp]<=30,X@w,-1e9);j=int(q.argmax());h.append(hit if j==dp else j==y)
    return np.array(h,float)
mx=json.load(open('mix2e.json'));cw=dict(zip(mx['cols'],mx['w']))
def two():
    h=[]
    for t,k in enumerate(K):
        d,c=L19[k],L10[k];w_=k[1]%2==0;l9=dict(zip(d['u'],d['l']));l0=dict(zip(c['u'],c['l']));fe=dict(zip(d['u'],d['f']));bs=-1e9;bu=d['dm'];top=int(PP[t].argmax())
        if abs(d['b'])<=500 and d['dm'] in l9:
            for u in d['u']:
                if l9[u]>30:continue
                a,b=min(l9[u],400),min(l0.get(u,400),400);st=sum(W5[x]*y for x,y in fe[u] if 8<=x);i=sqi(u,w_);v=[a,b,a**.5,b**.5,u==d['dm'],u==c['dm'],a==0,b==0,st];s=sum(cw.get(z,0)*q for z,q in enumerate(v))+cw[12]*np.log(PP[t][i]+.002)+cw[13]*(i==top)
                if s>bs:bs=s;bu=u
        h.append(bu[:4]==d['real'])
    return np.array(h,float)
i,s=rows(te,0);kk=i-s;c=kk<12;i,s,kk=i[c],s[c],kk[c]
with torch.no_grad():e=torch.full((len(i),),2750);nh=((m(tok(FS,s,i,'own'),e,e)[0].float()+lmask(FS,FM,i,s)).argmax(1)==target(FM,FS,i,s)).numpy().astype(float)
G=np.searchsorted(Fst,s);f=.151
for nm,h,more in(('site now',one(),0),('+126 games',one(),1),('+second engine',two(),0),('+both',two(),1)):
    a=np.array([x if (r:=fav(k[0],k[1],more)) is None else r for x,k in zip(h,K)]);o=np.array([x if (r:=fav(int(g),int(p),more)) is None else r for x,g,p in zip(nh,G,kk)])
    print(nm,'openings %.3f later %.3f WHOLE %.4f (give or take %.3f)'%(o.mean(),a.mean(),f*o.mean()+(1-f)*a.mean(),2*(((1-f)**2*a.var()/len(a)+f*f*o.var()/len(o))**.5)))
