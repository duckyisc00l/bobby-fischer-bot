# Whole-game score with 3-second engine thinking. Every game is scored by a chooser fitted without it.
from cvb import *;import torch,sys,collections
torch.set_num_threads(1)
import warnings;warnings.filterwarnings('ignore')
from m3blend import probs,loadm,sqi
from evf import FS,FM,Fst,Fn,Fsd,te,rows
W5=json.load(open('style5.json'));meta=[x.split('|') for x in json.load(open('games2.json'))]
def wt(g):r,y=meta[g][2],int(meta[g][1]);return (2 if r=='1' else 1 if r=='0' else .35)*(3 if 1970<=y<=1972 else 1.5 if y>=1962 else 1)
pos=collections.defaultdict(list)
for g in range(len(Fn)):
    for r in range(Fsd[g],Fn[g],2):j=Fst[g]+r;pos[(FS[j].tobytes(),int(FM[j,1])&15,r&1)].append((g,int(FM[j,0])))
def fav(g,p):
    j=Fst[g]+p;L=[(q,m) for q,m in pos[(FS[j].tobytes(),int(FM[j,1])&15,p&1)] if q!=g]
    if not L:return None
    C=collections.Counter();W=collections.Counter()
    for q,m in L:C[m]+=1;W[m]+=wt(q)
    return float(max(C,key=lambda m:(C[m],W[m]))==int(FM[j,0]))
def m23(keys_D,f):
    if not os.path.exists(f):np.save(f,probs(loadm('maia3-23m','m3/m23.pt'),keys_D,2750).astype(np.float32))
    return np.load(f)
def build(S,M,ex,L,cap=250,top=3):
    X=[];Y=[]
    for t,(d,k) in enumerate(zip(S.D,S.k)):
        w=k[1]%2==0;l=dict(zip(d['u'],d['l']));C=list(d['u'])
        for n in ex:C+=sorted(L[n][k][0],key=L[n][k][0].get,reverse=True)[:top]
        C=list(dict.fromkeys(C));fe=dict(zip(d['u'],d['f']));R=[]
        for u in C:
            a=min(l.get(u,cap),cap);r=[a/100,(a/100)**.5,u==d['dm'],u not in l,sum(W5[x]*y for x,y in fe[u] if 8<=x) if u in fe else 0,np.log(M[t][sqi(u,w)]+.002)]
            for n in ex:q=L[n][k][0];r+=[np.log(q.get(u,0)+.002),u==max(q,key=q.get)]
            R.append(r)
        X.append(np.array(R,float));Y.append(next((i for i,u in enumerate(C) if u[:4]==d['real']),-1))
    return X,Y
def cv2(Xe,Ye,g,Xt,Yt,K=8,lam=3.,seeds=2):
    ug=np.unique(g);H=np.zeros(len(Xe))
    for s in range(seeds):
        r=np.random.RandomState(s);q=ug.copy();r.shuffle(q);fd={x:i%K for i,x in enumerate(q)};fo=np.array([fd[x] for x in g])
        for k in range(K):
            tr=np.where(fo!=k)[0];w=fitw(Xt+[Xe[i] for i in tr],Yt+[Ye[i] for i in tr],lam)
            for i in np.where(fo==k)[0]:H[i]+=(int(np.argmax(Xe[i]@w))==Ye[i])/seeds
    return H
OPEN=.8162;F6=.151   # first six moves: measured once on the same 165 games (990 positions), and their share of all his moves
def whole(S,H):
    a=np.array([x if (r:=fav(*k)) is None else r for x,k in zip(H,S.k)]);return a,F6*OPEN+(1-F6)*a.mean()
if __name__=='__main__':
    E=Set(['tAte.jsonl']);T=Set(['t5tr.jsonl']);ME=m23(E.D,'ft/m23_A.npy');MT=m23(T.D,'ft/m23_T.npy');L={}
    for a in sys.argv[1:]:n,p=a.split('=');L[n]=pickle.load(open(p,'rb'))
    ref=None;keep=[i for i,k in enumerate(E.k) if all(k in L[n] for n in L)];E.D=[E.D[i] for i in keep];E.k=[E.k[i] for i in keep];E.g=E.g[keep];ME=ME[keep];print('positions',len(keep))
    for ex in ([],*[[n] for n in L],list(L)):
        X,Y=build(E,ME,ex,L);XT,YT=build(T,MT,ex,L);H=cv2(X,Y,E.g,XT,YT);a,w=whole(E,H)
        if ref is None:ref=H
        print('site engines +',ex,'| choice only %.4f (%+.4f se %.4f) | with memory %.4f | WHOLE GAME %.4f'%(H.mean(),(H-ref).mean(),(H-ref).std()/len(H)**.5,a.mean(),w),flush=True)
