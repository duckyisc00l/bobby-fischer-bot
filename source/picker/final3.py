# the honest score with mixed openings: he is told the year of the game; his first two moves count with the chance that he draws the right one
from final import *;from era2 import P2,key,Y,B
def rem(L,g,nets,h):
    """chances of the moves he may choose from: L = (game, move) of the other games with this position"""
    mv=sorted({u for _,u in L});w=np.bincount([mv.index(u) for _,u in L],np.exp(-np.abs(Y[[q for q,_ in L]]-Y[g])/2.5),len(mv))
    return (mv,w/w.sum()) if h<2 else (mv,np.eye(len(mv))[int(np.argmax(w+np.array([nets.get(u,0) for u in mv])))])
def run(pick,nets,games):
    out=[];why=collections.Counter()
    for k,(g,p) in enumerate(KEYS):
        if g not in games:continue
        L=[(q,u) for q,u in P2[key(g,p)] if q!=g]
        if L:mv,c=rem(L,g,dict(zip(LM[k],nets[k])),p//2);r=float(c[mv.index(real[k])]) if real[k] in mv else 0.;why['drawn' if p//2<2 else 'remembered']+=1
        elif len(LM[k])==1:r=1.
        else:r=pick.get((g,p),0.);why['picker']+=1
        out.append((g,p,r))
    return np.array(out),why
def compare(A,old):
    o={(int(a),int(b)):r for a,b,r in old};d=np.array([r-o[(int(g),int(p))] for g,p,r in A]);gs=A[:,0].astype(int);s=np.bincount(gs,d,825);c=np.bincount(gs,minlength=825);rb=np.random.RandomState(1);bt=[s[j].sum()/c[j].sum() for j in rb.randint(0,825,(2000,825)) if c[j].sum()];print('   before %.4f now %.4f | change %+.4f, 95%% range %+.4f to %+.4f'%(np.mean([o[(int(g),int(p))] for g,p,_ in A]),A[:,2].mean(),d.mean(),*np.percentile(bt,[2.5,97.5])))
if __name__=='__main__':
    old=np.load('ft/final_all.npy');R={(int(g),int(p)):r for g,p,r in old};A,w=run(R,B,set(range(825)));report('all 825 games, each unseen',A);np.save('ft/final3_all.npy',A);print('  ',dict(w));compare(A,old)
    for c,n in((0,'as White'),(1,'as Black')):report('  '+n,A[A[:,1]%2==c]);compare(A[A[:,1]%2==c],old)
    ot=np.load('ft/final_te.npy');R={(int(g),int(p)):r for g,p,r in ot};nq=pickle.load(open('ft/p_q5c.pkl','rb'));nq=dict(nq) if isinstance(nq,dict) else nq;K,_=run(R,nq,te);report('165 test games, phone network',K);compare(K,ot)
