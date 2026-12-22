import numpy as np
from scipy.optimize import minimize
def fit6(S,use=range(6)):
    use=np.array(list(use))
    def nll(w):
        v=0;g=np.zeros(len(use))
        for X,l,y,*_ in S:
            if y<0:continue
            X=X[:,use];s=X@w;s=s-s.max();P=np.exp(s);P/=P.sum();v-=np.log(P[y]+1e-12);t=P.copy();t[y]-=1;g+=X.T@t
        return v+.5*w@w,g+w
    w=np.zeros(6);w[use]=minimize(nll,np.zeros(len(use)),jac=True,method='L-BFGS-B').x;return w
def ev6(S,w,cap):
    h=[];b=[];ls=[]
    for X,l,y,dp,hit,best,*_ in S:
        b.append(hit)
        if dp<0 or abs(best)>500:h.append(hit);ls.append(0);continue
        s=np.where(l-l[dp]<=cap,X@w,-1e9);j=int(s.argmax());h.append(hit if j==dp else j==y);ls.append(max(0,l[j]-l[dp]))
    h=np.array(h,float);b=np.array(b,float);d=h-b;return '%.3f (gain %+.3f se %.3f, gives up %.1fcp)'%(h.mean(),d.mean(),d.std()/len(d)**.5,np.mean(ls))
