# probabilities of both networks for every Fischer decision -> npz with legal moves; argument: name, T1 weights (or 'maia')
import os,json,time
import sys;from t1t import *;import pickle,chess
from m3blend import sqi
torch.set_num_threads(int(os.environ.get('TH','2')))
KEYS=[(g,int(p)) for g in range(len(Fn)) for p in range(Fsd[g],Fn[g],2)]
def legal():
    f='ft/legal.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    L=[]
    for g in range(len(Fn)):
        for p in range(Fsd[g],Fn[g],2):b=LG.board(FS,FM,Fst[g]+p,p);L.append([u.uci() for u in b.legal_moves])
    pickle.dump(L,open(f,'wb'));return L
def run(kind,w=None,keys=None,LM=None):
    keys=keys if keys is not None else range(len(KEYS));LM=LM or legal();s=np.array([Fst[KEYS[k][0]] for k in keys]);i=s+np.array([KEYS[k][1] for k in keys]);out=[None]*len(keys)
    if kind=='maia':
        from m3blend import loadm;m=loadm('maia3-23m','m3/m23.pt');e=torch.full((256,),2750)
    else:
        m=load_t1()
        if w:m.load_state_dict(torch.load(w))
        m.eval()
    with torch.no_grad():
        for a in range(0,len(keys),256):
            I,S_=i[a:a+256],s[a:a+256]
            with torch.autocast('cpu',dtype=torch.bfloat16):o=m(tok(FS,S_,I,'own'),e[:len(I)],e[:len(I)])[0] if kind=='maia' else m(planes(FS,FM,S_,I))
            o=o.float().numpy()
            for q in range(len(I)):
                g,p=KEYS[keys[a+q]];L=LM[keys[a+q]];v=np.array([o[q][sqi(u,p%2==0)] for u in L]);v=np.exp(v-v.max());out[a+q]=(v/v.sum()).astype(np.float32)
    return out
if __name__=='__main__':
    t=time.time();LM=legal();print('decisions',len(KEYS),'legal %.0fs'%(time.time()-t),flush=True);O=run('maia' if sys.argv[2]=='maia' else 't1',sys.argv[2]);pickle.dump(O,open(sys.argv[1],'wb'))
    r=np.array([LM[k][int(O[k].argmax())]==sqm for k,sqm in enumerate(json.load(open('ft/real.json')))]) if os.path.exists('ft/real.json') else np.zeros(1);print(sys.argv[1],'top move is his: %.4f'%r.mean(),'%.0fs'%(time.time()-t),flush=True)
