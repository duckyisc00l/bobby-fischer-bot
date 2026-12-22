"""Shared scoring kit of the Fischer swarm. Needs only this file and the folder data/ (KIT_DATA overrides the folder).

from kit import *;K=Kit()
K.n                      number of lessons (decisions the picker has to make), each with a list of candidate moves
K.g[i],K.p[i]            game number and half-move number (0 = White's first move) of lesson i;  K.k[i] = its number in decisions.json / p_*.pkl
K.c[i]                   its candidate moves (uci);  K.y[i] = index of the move Fischer really played (-1: not among the candidates)
K.st[i]:K.st[i+1]        its rows in the big table K.X (one row per candidate; columns K.names)
K.games[g]               {'opp','year','result' (1 Fischer won, 0 draw, -1 lost),'colour' ('w'/'b')}.  NEVER use result, or anything after the move, as a clue
K.moves(g)               all moves of game g (uci, both sides);  K.board(g,p) = python-chess board before half-move p (with its move stack)
K.prob(P,floor)          turns a pickled list/dict of per-legal-move probabilities (order = K.legal[k]) into one number per row of K.X
K.evaluate({'name':col}) cross-validated accuracy with extra columns (each col = one number per row of K.X) against the site's picker
"""
import json,os,pickle,gzip,time,collections,warnings;import numpy as np;warnings.filterwarnings('ignore')
import lightgbm as lgb;from scipy.optimize import minimize
DATA=os.environ.get('KIT_DATA') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
TH=int(os.environ.get('KIT_THREADS','0')) or os.cpu_count()
LIN=['loss','lossw','deepbest','margin','gloss','led','bl','bd','bm','ml','md','style','steer','recap','trend']
A64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def fitw(X,Y,lam=3.):
    sd=np.vstack(X).std(0)+1e-6;ok=[i for i,y in enumerate(Y) if y>=0];Z=np.vstack([X[i]/sd for i in ok]);n=np.array([len(X[i]) for i in ok]);st=np.concatenate([[0],np.cumsum(n)[:-1]]);yi=st+np.array([Y[i] for i in ok])
    def f(w):
        s=Z@w;mx=np.repeat(np.maximum.reduceat(s,st),n);e=np.exp(s-mx);z=np.add.reduceat(e,st);P=e/np.repeat(z,n);t=np.zeros(len(P));t[yi]=1
        return -np.log(P[yi]+1e-12).sum()+.5*lam*w@w,Z.T@(P-t)+lam*w
    return minimize(f,np.zeros(len(sd)),jac=True,method='L-BFGS-B',options={'maxiter':300}).x/sd
def softmax_obj(gid,w=None):
    st=np.concatenate([[0],np.nonzero(np.diff(gid))[0]+1]);ln=np.diff(np.append(st,len(gid)));W=1. if w is None else np.repeat(w,ln)
    def f(s,d):
        y=d.get_label();e=np.exp(s-np.repeat(np.maximum.reduceat(s,st),ln));p=e/np.repeat(np.add.reduceat(e,st),ln);return (p-y)*W,np.maximum(p*(1-p),1e-4)*W
    return f
def trees(X,y,gid,seeds=(0,),rounds=250,lr=.04,leaves=24,mdl=150,ff=.4,l2=20,w=None):
    return [lgb.train(dict(objective=softmax_obj(gid,w),learning_rate=lr,num_leaves=leaves,min_data_in_leaf=mdl,min_sum_hessian_in_leaf=1,feature_fraction=ff,bagging_fraction=1.,lambda_l2=l2,verbose=-1,num_threads=TH,seed=s,max_bin=127),lgb.Dataset(X,y),rounds) for s in seeds]
class Kit:
    def __init__(s,data=DATA):
        d=s.dec=json.load(open(data+'/decisions.json'));s.dir=data;s.keys=list(zip(d['g'],d['p']));s.real=d['real'];s.status=np.array(d['status']);s.value=np.array(d['value']);s.games=d['games'];s.test=set(d['test_games']);at={x:i for i,x in enumerate(s.keys)};s.k_of=at
        J=json.load(open(data+'/les.json'));s.names=J['names'];s.X=np.fromfile(data+'/les.x','<f4').reshape(-1,len(s.names));m=np.array(J['meta']);s.g,s.p,s.y=m[:,0],m[:,1],m[:,3];s.st=np.concatenate([[0],np.cumsum(m[:,2])]);s.c=[x.split(' ') for x in J['cands']];s.n=len(m);s.k=np.array([at[(int(a),int(b))] for a,b in m[:,:2]])
        s.i_of={(int(a),int(b)):i for i,(a,b) in enumerate(m[:,:2])};s.istest=np.isin(s.g,list(s.test));s.gid=np.repeat(np.arange(s.n),np.diff(s.st));s.lab=np.zeros(len(s.X));ok=s.y>=0;s.lab[(s.st[:-1]+s.y)[ok]]=1;s._L=None;s._G=None;s._base={}
    @property
    def legal(s):
        if s._L is None:s._L=pickle.load(open(s.dir+'/legal.pkl','rb'))
        return s._L
    def moves(s,g):
        import chess
        if s._G is None:s._G=[x.split('|')[4] for x in json.load(open(s.dir+'/games2.json'))];s._M={}
        if g not in s._M:
            b=chess.Board();r=[]
            for a,z in zip(s._G[g][::2],s._G[g][1::2]):
                f,t=A64.index(a),A64.index(z);m=chess.Move(f,t)
                if b.piece_type_at(f)==1 and t>>3 in(0,7):m=chess.Move(f,t,5)
                if m not in b.legal_moves:break
                r.append(m.uci());b.push(m)
            s._M[g]=r
        return s._M[g]
    def board(s,g,p):
        import chess;b=chess.Board()
        for u in s.moves(g)[:p]:b.push_uci(u)
        return b
    def prob(s,P,floor=None):
        """one probability per row of K.X; P[k] = probabilities over K.legal[k]. With floor: log(p+floor)"""
        o=np.zeros(len(s.X),np.float32)
        for i in range(s.n):
            k=s.k[i];ix={u:j for j,u in enumerate(s.legal[k])};q=P[k];o[s.st[i]:s.st[i+1]]=[q[ix[u]] for u in s.c[i]]
        return o if floor is None else np.log(o+floor)
    def rows(s,ix):return np.concatenate([np.arange(s.st[i],s.st[i+1]) for i in ix]) if len(ix) else np.zeros(0,int)
    def folds(s,ix,K=5,seed=0):u=np.unique(s.g[ix]);np.random.RandomState(seed).shuffle(u);f={g:i%K for i,g in enumerate(u)};return np.array([f[g] for g in s.g[ix]])
    def fit(s,ix,Xt,Xl,seeds=(0,),w=None,**kw):
        """teach the site's kind of picker (formula + trees) on lessons ix; Xt / Xl = columns for trees / formula"""
        ix=np.array(ix);wl=fitw([Xl[s.st[i]:s.st[i+1]].astype(float) for i in ix],[s.y[i] for i in ix]);t=ix[s.y[ix]>=0];r=s.rows(t);T=trees(Xt[r],s.lab[r],np.repeat(np.arange(len(t)),np.diff(s.st)[t]),seeds,w=None if w is None else w[t],**kw);r=s.rows(ix);return dict(w=wl,T=T,a=1/(Xl[r]@wl).std(),b=1/np.mean([m.predict(Xt[r],num_threads=TH) for m in T],0).std())
    def score(s,P,ix,Xt,Xl):r=s.rows(ix);return P['a']*(Xl[r]@P['w'])+P['b']*np.mean([m.predict(Xt[r],num_threads=TH) for m in P['T']],0)
    def hits(s,sc,ix):
        r=np.zeros(len(ix));a=0
        for j,i in enumerate(ix):n=s.st[i+1]-s.st[i];r[j]=int(np.argmax(sc[a:a+n]))==s.y[i];a+=n
        return r
    def cv(s,extra=None,lin=(),drop=(),seeds=(0,),fseed=0,w=None,full=False,**kw):
        """cross-validated scores on the 660 practice games: (lessons, scores per row, right or wrong)"""
        extra=extra or {};dev=np.where(~s.istest)[0];keep=[j for j,n in enumerate(s.names) if n not in drop];E=[np.asarray(extra[n],np.float32).reshape(len(s.X),-1) for n in extra];Xt=np.hstack([s.X[:,keep]]+E) if E or drop else s.X;Xl=np.hstack([s.X[:,[s.names.index(a) for a in LIN if a not in drop]]]+[np.asarray(extra[n],np.float32).reshape(len(s.X),-1) for n in lin]);f=s.folds(dev,5,fseed);out=np.zeros(s.st[-1])
        for k in range(5):
            v=dev[f==k];P=s.fit(dev[f!=k],Xt,Xl,seeds,w,**kw);out[s.rows(v)]=s.score(P,v,Xt,Xl)
        sc=out[s.rows(dev)];return dev,sc,s.hits(sc,dev)
    def base(s,seeds=(0,),fseed=0):
        q=(tuple(seeds),fseed);f=s.dir+'/base_%s_%d.npy'%('-'.join(map(str,q[0])),fseed)
        if q not in s._base:
            if not os.path.exists(f):t=f+'.%d.npy'%os.getpid();np.save(t,s.cv(seeds=seeds,fseed=fseed)[2]);os.replace(t,f)
            s._base[q]=np.load(f)
        return s._base[q]
    def report(s,name,h,b,dev=None):
        dev=np.where(~s.istest)[0] if dev is None else dev;u,inv=np.unique(s.g[dev],return_inverse=True);d=np.bincount(inv,h-b);c=np.bincount(inv);r=np.random.RandomState(0);J=r.randint(0,len(u),(4000,len(u)));z=d[J].sum(1)/c[J].sum(1);late=s.p[dev]>=12
        N=sum(1 for (g,_) in s.keys if g not in s.test);rest=sum(v for (g,_),v,t in zip(s.keys,s.value,s.status) if g not in s.test and t!='picker');use=s.status[s.k[dev]]=='picker'
        print('%-46s picker %.4f (site %.4f) change %+.4f, 95%% range %+.4f to %+.4f | WHOLE GAMES %.4f (site %.4f)'%(name,h.mean(),b.mean(),(h-b).mean(),*np.percentile(z,[2.5,97.5]),(rest+h[use].sum())/N,(rest+b[use].sum())/N),flush=True);return (h-b).mean()
    def evaluate(s,extra=None,name='',lin=(),drop=(),seeds=(0,),fseeds=(0,1,2),w=None,**kw):
        """the number that counts. Same folds, same tree seeds as the site's picker; mean over three ways to cut the games into folds"""
        t=time.time();H=[];B=[]
        for q in fseeds:H.append(s.cv(extra,lin,drop,seeds,q,w,**kw)[2]);B.append(s.base(seeds,q))
        h,b=np.mean(H,0),np.mean(B,0);s.report(name or '+'.join(extra or ['same']),h,b);print('   (%.0fs)'%(time.time()-t),flush=True);return h
if __name__=='__main__':
    K=Kit();print('lessons',K.n,'practice',int((~K.istest).sum()),'his move is a candidate %.4f'%(K.y[~K.istest]>=0).mean());K.evaluate(name='the site\'s picker')
