# teaches the final chooser and scores it honestly. Every score is on games the chooser never saw.
from allp import *;import lightgbm as lgb,collections,warnings;warnings.filterwarnings('ignore')
from cvb import fitw
def load(p):
    J=json.load(open(p+'.json'));X=np.fromfile(p+'.x','<f4').reshape(-1,len(J['names']));m=np.array(J['meta']);st=np.concatenate([[0],np.cumsum(m[:,2])]);return J['names'],X,m,st,[c.split(' ') for c in J['cands']]
def softmax_obj(gid,n):
    st=np.concatenate([[0],np.nonzero(np.diff(gid))[0]+1]);ln=np.diff(np.append(st,len(gid)))
    def f(s,d):
        y=d.get_label();e=np.exp(s-np.repeat(np.maximum.reduceat(s,st),ln));p=e/np.repeat(np.add.reduceat(e,st),ln);return p-y,np.maximum(p*(1-p),1e-4)
    return f
def trees(X,y,gid,n,seeds=(0,),rounds=400,lr=.03,leaves=15,mdl=80,ff=.4,l2=20,threads=2,w=None):
    out=[]
    for s in seeds:out.append(lgb.train(dict(objective=softmax_obj(gid,n),learning_rate=lr,num_leaves=leaves,min_data_in_leaf=mdl,min_sum_hessian_in_leaf=1,feature_fraction=ff,bagging_fraction=1.,lambda_l2=l2,verbose=-1,num_threads=threads,seed=s,max_bin=127),lgb.Dataset(X,y),rounds))
    return out
LIN=['loss','lossw','deepbest','margin','gloss','led','bl','bd','bm','ml','md','style','steer','recap','trend']
class Data:
    def __init__(s,p):
        s.names,s.X,s.m,s.st,s.c=load(p);s.n=len(s.m);s.g=s.m[:,0];s.te=np.isin(s.g,list(te));s.gid=np.repeat(np.arange(s.n),s.m[:,2]);s.y=np.zeros(len(s.X));ok=s.m[:,3]>=0;s.y[(s.st[:-1]+s.m[:,3])[ok]]=1;s.ok=ok;s.li=[s.names.index(a) for a in LIN]
    def rowsof(s,ix):return np.concatenate([np.arange(s.st[i],s.st[i+1]) for i in ix]) if len(ix) else np.zeros(0,int)
    def top(s,sc,ix):   # is the best-scored candidate his move?
        r=[];a=0
        for i in ix:k=s.m[i,2];r.append(int(np.argmax(sc[a:a+k]))==s.m[i,3]);a+=k
        return np.array(r,float)
def fit_lin(D,tr,lam=3.):
    t=[i for i in tr if D.ok[i]];return fitw([D.X[D.st[i]:D.st[i+1]][:,D.li].astype(float) for i in t],[D.m[i,3] for i in t],lam)
def fit_tree(D,tr,**k):
    t=np.array([i for i in tr if D.ok[i]]);r=D.rowsof(t);g=np.repeat(np.arange(len(t)),D.m[t,2]);return trees(D.X[r],D.y[r],g,len(t),**k)
def score_lin(D,w,ix):return D.X[D.rowsof(ix)][:,D.li]@w
def score_tree(M,D,ix):x=D.X[D.rowsof(ix)];return np.mean([m.predict(x,num_threads=2) for m in M],0)
def folds(D,ix,K=5,seed=0):
    u=np.unique(D.g[ix]);np.random.RandomState(seed).shuffle(u);f={g:i%K for i,g in enumerate(u)};return np.array([f[g] for g in D.g[ix]])
