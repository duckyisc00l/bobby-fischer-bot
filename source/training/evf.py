from net import *;import json
z=np.load('ft/fischer.npz');FS,FM,Fn,Fsd=z['S'],z['M'],z['n'],z['sd'];Fst=np.concatenate([[0],np.cumsum(Fn)[:-1]])
def split():
    D=[json.loads(l) for l in open('feats.jsonl')];games=sorted({d['g'] for d in D});rng=np.random.RandomState(7);rng.shuffle(games);te=set(games[:len(games)//5]);return te
te=split();rest=[g for g in range(len(Fn)) if g not in te];rng=np.random.RandomState(1);rng.shuffle(rest);dv=set(rest[:80]);tr=[g for g in rest if g not in dv]
def rows(gs,lo=0):
    i=[];s=[]
    for g in gs:
        r=np.arange(Fsd[g],Fn[g],2);r=r[r>=lo];i.append(Fst[g]+r);s.append(np.full(len(r),Fst[g]))
    return np.concatenate(i),np.concatenate(s)
def acc(net,gs,lo=12):
    net.eval();i,s=rows(gs,lo);h=0;l=0.
    with torch.no_grad():
        for k in range(0,len(i),1024):
            o=net(planes(FS,FM,s[k:k+1024],i[k:k+1024]));y=torch.from_numpy(FM[i[k:k+1024],0].astype(np.int64));h+=(o.argmax(1)==y).sum().item();l+=F.cross_entropy(o,y,reduction='sum').item()
    return h/len(i),l/len(i),len(i)
if __name__=='__main__':
    torch.set_num_threads(2);print('dv',acc(load(Net()),dv),'te',acc(load(Net()),te))
