from m3blend import *;import collections
torch.set_num_threads(2);rd=lambda f:[json.loads(l) for l in open(f)]
GJ=json.load(open('games2.json'));meta=[x.split('|') for x in GJ]
def wt(g):r,y=meta[g][2],int(meta[g][1]);return (2 if r=='1' else 1 if r=='0' else .35)*(3 if 1970<=y<=1972 else 1.5 if y>=1962 else 1)
pos=collections.defaultdict(list)
for g in range(len(Fn)):
    for r in range(Fsd[g],Fn[g],2):j=Fst[g]+r;pos[(FS[j].tobytes(),int(FM[j,1])&15,r&1)].append((g,int(FM[j,0])))
def rec(g,p):
    j=Fst[g]+p;L=[(q,m) for q,m in pos[(FS[j].tobytes(),int(FM[j,1])&15,p&1)] if q!=g]
    if not L:return None
    real=int(FM[j,0]);W=collections.Counter();C=collections.Counter()
    for q,m in L:W[m]+=wt(q);C[m]+=1
    fav=max(C,key=lambda m:(C[m],W[m]));return W[real]/sum(W.values()),float(fav==real)
m=loadm('maia3-23m','m3/m23.pt');w=np.array(json.load(open('mix3.json')));D=rd('t7te.jsonl');F=feats(D,probs(m,D,2750));h=[]
for X,l,y,dp,hit,best,*_ in F:
    if dp<0 or abs(best)>500:h.append(hit);continue
    q=np.where(l-l[dp]<=30,X@w,-1e9);j=int(q.argmax());h.append(hit if j==dp else j==y)
h=np.array(h,float);R=[rec(d['g'],d['p']) for d in D];a=np.array([x if r is None else r[0] for x,r in zip(h,R)]);b=np.array([x if r is None else r[1] for x,r in zip(h,R)]);se=lambda v:v.std()/len(v)**.5
print('after move 6, n',len(h),'engine part only %.3f | with memory, random pick %.3f | with memory, favourite %.3f (se %.3f)'%(h.mean(),a.mean(),b.mean(),se(b)))
# first six moves of every held-out game
o=[];nr=0;tot=0
i,s=rows(te,0);k=i-s;sel=k<12;i,s,k=i[sel],s[sel],k[sel]
with torch.no_grad():
    e=torch.full((len(i),),2750);P=(m(tok(FS,s,i,'own'),e,e)[0].float()+lmask(FS,FM,i,s)).argmax(1)==target(FM,FS,i,s)
G=np.searchsorted(Fst,s);r0=[];r1=[]
for g,p,mm in zip(G,k,P.tolist()):
    r=rec(int(g),int(p));tot+=1
    if r is None:nr+=1;r0.append(mm);r1.append(mm)
    else:r0.append(r[0]);r1.append(r[1])
r0,r1=np.array(r0,float),np.array(r1,float);print('first six moves, n',tot,'not remembered %.3f'%(nr/tot),'random pick %.3f favourite %.3f'%(r0.mean(),r1.mean()))
n6=len(i);nr_=sum(min((Fn[g]-Fsd[g]+1)//2,99) for g in te)-n6;f=n6/(n6+nr_);print('opening share of all his moves %.3f'%f)
print('WHOLE GAMES: random pick %.3f | favourite %.3f'%(f*r0.mean()+(1-f)*a.mean(),f*r1.mean()+(1-f)*b.mean()))
