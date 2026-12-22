from final import *;import chess
A=np.load('ft/final_all.npy');R={(int(g),int(p)):r for g,p,r in A};Y=np.array([int(x[1]) for x in full.meta]);B=pickle.load(open('ft/p_btall.pkl','rb'));P2=collections.defaultdict(list)
key=lambda g,p:(FS[Fst[g]+p].tobytes(),int(FM[Fst[g]+p,1])&15,p&1)
for k,(g,p) in enumerate(KEYS):P2[key(g,p)].append((g,real[k]))
rest=0.;M=[]
for k,(g,p) in enumerate(KEYS):
    L=[(q,u) for q,u in P2[key(g,p)] if q!=g]
    if not L:rest+=R[(g,p)];continue
    mv=sorted({u for _,u in L});ix={u:i for i,u in enumerate(mv)};pb=dict(zip(LM[k],B[k]));M.append((g,p,Y[g],np.array([q for q,_ in L]),np.array([ix[u] for _,u in L]),np.array([Y[q] for q,_ in L]),len(mv),ix.get(real[k],-1),np.array([pb[u] for u in mv]),np.array([sum(full.wt(q) for q,uu in L if uu==u) for u in mv])))
N=len(KEYS);tst=np.array([m[0] in te for m in M]);cnt=lambda m,tau,fl=0.:np.bincount(m[4],np.exp(-np.abs(m[5]-m[2])/tau)+fl if tau else None,m[6])
acc=lambda f:np.array([float(f(m)==m[7]) for m in M])
def show(n,h):print('%-58s remembered %.4f | whole games %.4f | (other games %.4f, test games %.4f)'%(n,h.mean(),(rest+h.sum())/N,h[~tst].mean(),h[tst].mean()),flush=True)
if __name__=='__main__':
    print('remembered',len(M));show('today: his all-time favourite',acc(lambda m:np.lexsort((m[9],cnt(m,0)))[-1]))
    for kp in(.5,1,2,4):show('all-time + big network x%.1f'%kp,acc(lambda m:np.argmax(cnt(m,0)+kp*m[8])))
    for tau,fl in((2,0),(2,.1),(3,0),(3,.1),(5,0),(5,.1),(8,.1)):
        for kp in(0,.25,.5,1,2):show('by year %d/%.1f + big network x%.2f'%(tau,fl,kp),acc(lambda m:np.argmax(cnt(m,tau,fl)+kp*m[8]+1e-6*m[9])))
