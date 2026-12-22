# fair scoring: every game is scored by a chooser that was fitted without it
import pickle,json,numpy as np,os
from scipy.optimize import minimize
rd=lambda f:[json.loads(l) for l in open(f)]
class Set:
    def __init__(s,files):
        s.D=[d for f in files for d in rd(f)];s.k=[(d['g'],d['p']) for d in s.D];s.g=np.array([d['g'] for d in s.D])
def fitw(X,Y,lam=3.):
    sd=np.vstack(X).std(0)+1e-6;ok=[i for i,y in enumerate(Y) if y>=0];Z=np.vstack([X[i]/sd for i in ok]);n=np.array([len(X[i]) for i in ok]);st=np.concatenate([[0],np.cumsum(n)[:-1]]);yi=st+np.array([Y[i] for i in ok])
    def f(w):
        s=Z@w;mx=np.repeat(np.maximum.reduceat(s,st),n);e=np.exp(s-mx);z=np.add.reduceat(e,st);P=e/np.repeat(z,n);t=np.zeros(len(P));t[yi]=1
        return -np.log(P[yi]+1e-12).sum()+.5*lam*w@w,Z.T@(P-t)+lam*w
    return minimize(f,np.zeros(len(sd)),jac=True,method='L-BFGS-B',options={'maxiter':300}).x/sd
def cv(X,Y,g,K=8,lam=3.,seeds=2):
    ug=np.unique(g);H=np.zeros(len(X))
    for s in range(seeds):
        r=np.random.RandomState(s);q=ug.copy();r.shuffle(q);fd={x:i%K for i,x in enumerate(q)};fo=np.array([fd[x] for x in g])
        for k in range(K):
            tr=np.where(fo!=k)[0];w=fitw([X[i] for i in tr],[Y[i] for i in tr],lam)
            for i in np.where(fo==k)[0]:H[i]+=(int(np.argmax(X[i]@w))==Y[i])/seeds
    return H
