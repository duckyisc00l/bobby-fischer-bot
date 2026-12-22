# The honest score. Every game is scored by a picker that was taught without it, and with that game taken out of the bot's memory.
import sys;from pick import *;import full
LM=legal();real=json.load(open('ft/real.json'));at={k:i for i,k in enumerate(KEYS)}
def teach(D,ix,seeds=(0,1,2)):
    w=fit_lin(D,ix);sl=score_lin(D,w,ix);T=fit_tree(D,ix,seeds=seeds,leaves=24,rounds=250,lr=.04,mdl=150);st=score_tree(T,D,ix);return dict(w=w,T=T,a=1/sl.std(),b=1/st.std())
def choose(P,D,ix):return P['a']*score_lin(D,P['w'],ix)+P['b']*score_tree(P['T'],D,ix)
def whole(D,ix,sc,games):
    """right or wrong for every decision of these games, first move to last"""
    pick={};a=0
    for i in ix:n=D.m[i,2];g,p=int(D.m[i,0]),int(D.m[i,1]);pick[(g,p)]=D.c[i][int(np.argmax(sc[a:a+n]))];a+=n
    R=[];why=collections.Counter()
    for k,(g,p) in enumerate(KEYS):
        if g not in games:continue
        f=full.fav(g,p)
        if f is not None:r=f;why['memory']+=1
        elif len(LM[k])==1:r=1.;why['forced']+=1
        elif (g,p) in pick:r=float(pick[(g,p)]==real[k]);why['picker']+=1
        else:r=0.;why['missing']+=1
        R.append((g,p,r))
    return np.array(R),why
def report(n,R):
    g=R[:,0];u,inv=np.unique(g,return_inverse=True);s=np.bincount(inv,R[:,2]);c=np.bincount(inv);r=np.random.RandomState(0);b=[]
    for _ in range(2000):j=r.randint(0,len(u),len(u));b.append(s[j].sum()/c[j].sum())
    q=R[:,1]>=12;print('%-44s WHOLE GAMES %.4f (95%% range %.4f to %.4f) | first six moves %.4f | after move six %.4f | decisions %d in %d games'%(n,R[:,2].mean(),*np.percentile(b,[2.5,97.5]),R[~q,2].mean(),R[q,2].mean(),len(R),len(u)),flush=True)
if __name__=='__main__':
    D=Data('ft/les');tr=np.where(~D.te)[0];tt=np.where(D.te)[0];P=teach(D,tr);R,w=whole(D,tt,choose(P,D,tt),te);report('165 test games, original network',R);print(dict(w))
    if len(sys.argv)>1:
        Q=Data(sys.argv[1]);tq=np.where(Q.te)[0];R,w=whole(Q,tq,choose(P,Q,tq),te);report('165 test games, squashed phone network',R);np.save('ft/final_te.npy',R)
    f=np.random.RandomState(1).permutation(825)%5;A=[]
    for k in range(5):
        v=np.where(f[D.g]==k)[0];P=teach(D,np.where(f[D.g]!=k)[0],seeds=(0,));R,_=whole(D,v,choose(P,D,v),set(np.where(f==k)[0]));A.append(R);print('part',k+1,'of 5: %.4f'%R[:,2].mean(),flush=True)
    A=np.concatenate(A);report('all 825 games, each one unseen',A);np.save('ft/final_all.npy',A)
    for c,n in((0,'as White'),(1,'as Black')):report('  '+n,A[A[:,1]%2==c])
