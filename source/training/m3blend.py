from m3t import *;import pickle,chess
from blend_fit import *
W5=json.load(open('style5.json'))
def sqi(u,w):
    f,t=chess.parse_square(u[:2]),chess.parse_square(u[2:4]);
    if not w:f,t=f^56,t^56
    return 4096+((f&7)*8+(t&7))*4+'qrbn'.index(u[4]) if len(u)>4 else f*64+t
def probs(m,D,elo,hist='own'):
    out=[]
    with torch.no_grad():
        for k in range(0,len(D),256):
            d=D[k:k+256];s=np.array([Fst[x['g']] for x in d]);i=s+np.array([x['p'] for x in d]);e=torch.full((len(d),),elo)
            with torch.autocast('cpu',dtype=torch.bfloat16):o=m(tok(FS,s,i,hist),e,e)[0]
            out.append((o.float()+lmask(FS,FM,i,s)).softmax(1).numpy())
    return np.concatenate(out)
def feats(D,Pn):
    o=[]
    for d,P in zip(D,Pn):
        k=len(d['l']);w=d['p']%2==0;st=np.array([sum(W5[a]*b for a,b in fs if 8<=a) for fs in d['f']]);L=np.array([dict(map(tuple,fs)).get(0,0) for fs in d['f']]);dp=np.zeros(k);rk=np.zeros(k);rk[0]=1
        if d['deep']>=0:dp[d['deep']]=1
        q=np.array([P[sqi(u,w)] for u in d['u']]);top=int(P.argmax())
        o.append((np.column_stack([st,dp,L,np.sqrt(L),rk,np.log(q+.003)]),np.array(d['l'],float),d['y'],d['deep'],d['hit'],d['b'],top==sqi(d['dm'],w),top%4352==sqi(d['real'],w) or (top>=4096 and False)))
    return o
if __name__=='__main__':
    TR=[json.loads(l) for l in open('t5tr.jsonl')];TE=[json.loads(l) for l in open('t5te.jsonl')]
    for n,f in(('maia3-5m','m3/m5.pt'),('maia3-23m','m3/m23.pt'),('maia3-79m','m3/m79.pt')):
        m=loadm(n,f);a,b=feats(TR,probs(m,TR,2750)),feats(TE,probs(m,TE,2750));w=fit6(a)
        print(n,'alone te %.3f'%np.mean([x[7] for x in b]),'agrees %.3f then right %.3f'%(np.mean([x[6] for x in b]),np.mean([x[7] for x in b if x[6]])),np.round(w,2))
        for c in(30,50,100):print('  cap',c,'train',ev6(a,w,c),'| TEST',ev6(b,w,c),flush=True)
