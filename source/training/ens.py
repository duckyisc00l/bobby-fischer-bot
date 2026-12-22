import sys;sys.argv=['x','gm64d'];from blend import *
A=nets;fA=full
sd=torch.load('ft/gm64.pt');B=[tune(sd,[g for g in trs if fold[g]!=k],2,5e-5) for k in range(4)];fB=tune(sd,trs,2,5e-5);print('B te',acc(fB,te)[:2])
sd=torch.load('ft/gm64d.pt')
def data3(f):
    o=[]
    for l in open(f):
        d=json.loads(l);g=d['g'];na,nb=(A[fold[g]],B[fold[g]]) if g in fold else (fA,fB);Ha=logp(na,g,d['p'],0);Hb=logp(nb,g,d['p'],0);k=len(d['l'])
        st=np.array([sum(W5[a]*b for a,b in fs if 8<=a) for fs in d['f']]);L=np.array([dict(map(tuple,fs)).get(0,0) for fs in d['f']]);dp=np.zeros(k);rk=np.zeros(k);rk[0]=1
        if d['deep']>=0:dp[d['deep']]=1
        a=np.array([np.log(Ha.get(u,0)+.003) for u in d['u']]);b=np.array([np.log(Hb.get(u,0)+.003) for u in d['u']]);m=np.array([np.log((Ha.get(u,0)+Hb.get(u,0))/2+.003) for u in d['u']])
        mx=max(Ha,key=lambda u:Ha[u]+Hb.get(u,0));o.append((np.column_stack([st,dp,L,np.sqrt(L),rk]),a,b,m,np.array(d['l'],float),d['y'],d['deep'],d['hit'],d['b'],mx[:4]==d['real']))
    return o
TR,TE=data3('t5tr.jsonl'),data3('t5te.jsonl');print('ens alone te',np.mean([x[9] for x in TE]))
import pickle;pickle.dump((TR,TE),open('ens.pkl','wb'))
for nm,j in(('new net',1),('first net',2),('both',3)):
    f=lambda S:[(np.column_stack([x[0],x[j]]),)+x[4:9] for x in S];a,b=f(TR),f(TE);w=fit6(a);print(nm,np.round(w,2),'train',ev6(a,w,30),'| TEST',ev6(b,w,30),'| cap50',ev6(b,w,50))
