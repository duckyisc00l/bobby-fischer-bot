# the grandmaster network's probabilities for Fischer's positions
from allp import *;from btnet import load_bt
def run(m,ks,LM,me=2780,opp=2620,bs=32,log=0):
    out=[];t0=time.time()
    with torch.no_grad():
        for a in range(0,len(ks),bs):
            K=[KEYS[k] for k in ks[a:a+bs]];s=np.array([Fst[g] for g,_ in K]);i=s+np.array([p for _,p in K])
            with torch.autocast('cpu',dtype=torch.bfloat16):o=m(planes(FS,FM,s,i),me,opp)
            o=o.float().numpy()
            for q,(g,p) in enumerate(K):v=np.array([o[q][sqi(u,p%2==0)] for u in LM[ks[a+q]]]);v=np.exp(v-v.max());out.append((v/v.sum()).astype(np.float32))
            if log and (a//bs)%log==log-1:print(len(out),'%.1f positions/s'%(len(out)/(time.time()-t0)),flush=True)
    return out
def score(out,ks,LM,real):
    h=[LM[k][int(o.argmax())]==real[k] for k,o in zip(ks,out)];n=[-np.log(o[LM[k].index(real[k])]+1e-9) for k,o in zip(ks,out)];return round(float(np.mean(h)),4),round(float(np.mean(n)),4),len(h)
if __name__=='__main__':
    LM=legal();real=json.load(open('ft/real.json'));m=load_bt();ks=[k for k,(g,p) in enumerate(KEYS) if g in dv and 12<=p<110];r=np.random.RandomState(3);ks=sorted(r.choice(ks,640,replace=False));T=pickle.load(open('ft/p_t1.pkl','rb'));M=pickle.load(open('ft/p_maia.pkl','rb'))
    print('same 640 practice positions: Maia-3',score([M[k] for k in ks],ks,LM,real),'my trained T1',score([T[k] for k in ks],ks,LM,real),flush=True)
    for a,b in((2780,2620),(2578,2578),(2850,2500),(2700,2450)):print('BT4 grandmaster version, ratings',a,b,score(run(m,ks,LM,a,b,log=5 if a==2780 else 0),ks,LM,real),flush=True)
