import sys;from ffine import *
from scipy.optimize import minimize
name=sys.argv[1];LR=float(sys.argv[2]) if len(sys.argv)>2 else 5e-5
sd=torch.load('ft/'+name+'.pt')
import prep,chess
trs=sorted(tr+list(dv));fold={g:k%4 for k,g in enumerate(trs)}
nets=[tune(sd,[g for g in trs if fold[g]!=k],2,LR) for k in range(4)];full=tune(sd,trs,2,LR);torch.save(full.state_dict(),f'ft/{name}_f.pt')
print('te tuned',acc(full,te))
def logp(net,gi,p,ucis):
    i=np.array([Fst[gi]+p]);x=planes(FS,FM,np.array([Fst[gi]]),i);net.eval()
    with torch.no_grad():o=net(x)[0].numpy()
    b=chess.Board(None);b.turn=p%2==0
    for s in range(64):
        c=FS[i[0],s]
        if c:b.set_piece_at(s,chess.Piece(int(c-1)%6+1,bool(c<=6)))
    f=FM[i[0],1];b.castling_rights=(chess.BB_A1 if f&1 else 0)|(chess.BB_H1 if f&2 else 0)|(chess.BB_A8 if f&4 else 0)|(chess.BB_H8 if f&8 else 0)
    if p:
        d=FS[i[0]].astype(int);q=FS[i[0]-1].astype(int)   # en passant from last double push
        for fl in range(8):
            a,m,z=((6,5,4) if p%2==0 else (1,2,3));pc=7 if p%2==0 else 1
            if q[a*8+fl]==pc and d[z*8+fl]==pc and q[z*8+fl]==0 and d[a*8+fl]==0:b.ep_square=m*8+fl
    L=[m for m in b.legal_moves];v=np.array([o[prep.pol(m,b)] for m in L],float);v-=v.max();e=np.exp(v);e/=e.sum();D={m.uci():z for m,z in zip(L,e)}
    return D
def data(f):
    o=[]
    for l in open(f):
        d=json.loads(l);n=nets[fold[d['g']]] if d['g'] in fold else full;H=logp(n,d['g'],d['p'],d['u']);k=len(d['l'])
        w0=W5;st=np.array([sum(w0[a]*b for a,b in fs if 8<=a) for fs in d['f']]);L=np.array([dict(map(tuple,fs)).get(0,0) for fs in d['f']]);dp=np.zeros(k);rk=np.zeros(k);rk[0]=1
        if d['deep']>=0:dp[d['deep']]=1
        lp=np.array([np.log(H.get(u,0)+.003) for u in d['u']]);tp=max(H,key=H.get)
        o.append((np.column_stack([st,dp,L,np.sqrt(L),rk,lp]),np.array(d['l'],float),d['y'],d['deep'],d['hit'],d['b'],tp==d['dm'],tp[:4]==d['real']))
    return o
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
W5=json.load(open('style5.json'))
if __name__=='__main__':
    TR,TE=data(sys.argv[3]),data(sys.argv[4])
    print('net alone te',np.mean([x[7] for x in TE]),'agree',np.mean([x[6] for x in TE]),'right when agree',np.mean([x[7] for x in TE if x[6]]))
    for nm,u in(('all',range(6)),('no style',range(1,6))):
        w=fit6(TR,u);print(nm,np.round(w,2))
        for c in(30,50,80):print('  cap',c,'train',ev6(TR,w,c),'| TEST',ev6(TE,w,c))
    w=fit6(TR);json.dump([round(float(x),4) for x in w],open(f'mix_{name}.json','w'))
