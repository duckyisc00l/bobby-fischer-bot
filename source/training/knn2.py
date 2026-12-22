import pickle;exec(open('knn.py').read().split("def cl(S,E,use)")[0].split("# every decision")[0].replace("m=loadm","#m=loadm").replace("m.transformer","#m.transformer").replace(";cap={}",""))
a,b,ea,eb,kB,kA=pickle.load(open('ft/knn.pkl','rb'));exec("def cl(S,E,use)"+open('knn.py').read().split("def cl(S,E,use)")[1].split("g=np.array([d['g'] for d in TE])")[0])
# what the site already does: if Fischer had this exact position in ANOTHER game, play what he chose there
import collections
pos=collections.defaultdict(list)
for g in range(len(Fn)):
    for r in range(Fsd[g],Fn[g],2):
        j=Fst[g]+r;pos[(FS[j].tobytes(),int(FM[j,1])&15,r&1)].append((g,int(FM[j,0])))
import chess,prep,legal as LG
def recall(d):
    g,p,real,u,dm=d;j=Fst[g]+p;L=[m for q,m in pos[(FS[j].tobytes(),int(FM[j,1])&15,p&1)] if q!=g]
    if not L:return None
    return float(np.mean([m==int(FM[j,0]) for m in L]))   # chance a remembered choice matches
rB=[recall(d) for d in kB];ex=np.array([r is not None for r in rB]);print('exact repeats in test %.3f'%ex.mean(),'recall right %.3f'%np.mean([r for r in rB if r is not None]))
g=np.array([d[0] for d in kB]);ug=np.unique(g);near=np.array([e[1] for e in eb])
def cv(u,seed,cap=30,lam=1.):
    r=np.random.RandomState(seed);q=ug.copy();r.shuffle(q);fo=np.array([{x:k%5 for k,x in enumerate(q)}[x] for x in g]) if False else None
    fd={x:k%5 for k,x in enumerate(q)};fo=np.array([fd[x] for x in g]);XA,XB=cl(a,ea,u),cl(b,eb,u);h=np.zeros(len(b))
    for k in range(5):
        t=[j for j in range(len(b)) if fo[j]!=k];w=fitn(XA+[XB[j] for j in t],a+[b[j] for j in t],lam);v=np.where(fo==k)[0];h[v]=hitv([XB[j] for j in v],[b[j] for j in v],w,cap)
    return h
base=np.mean([cv(range(6),s) for s in range(3)],0)
for nm,u in(('same move nearby',[*range(6),6,7]),('+ move style',[*range(6),6,7,9,10])):
    h=np.mean([cv(u,s) for s in range(3)],0);d=h-base
    print(nm,'all %+.4f'%d.mean(),'| not exact repeats: %.3f -> %.3f (%+.4f se %.4f)'%(base[~ex].mean(),h[~ex].mean(),d[~ex].mean(),d[~ex].std()/(~ex).sum()**.5),'| exact: %.3f -> %.3f'%(base[ex].mean(),h[ex].mean()))
site=base.copy();site[ex]=[r for r in rB if r is not None];new=h.copy();new[ex]=site[ex];print('whole bot at 0.65s: site %.3f -> new %.3f'%(site.mean(),new.mean()))
