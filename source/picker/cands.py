# his real moves, both networks' favourites, and the list of positions for the engine to study
from allp import *;import collections
LM=legal();T=pickle.load(open('ft/p_t1.pkl','rb'));Mm=pickle.load(open('ft/p_maia.pkl','rb'));real=json.load(open('ft/real.json'))
mem=collections.defaultdict(set)
for k,(g,p) in enumerate(KEYS):j=Fst[g]+p;mem[(FS[j].tobytes(),int(FM[j,1])&15,p&1)].add(g)
J=[];cov=0;sz=[]
for k,(g,p) in enumerate(KEYS):
    j=Fst[g]+p
    if p<12 and len(mem[(FS[j].tobytes(),int(FM[j,1])&15,p&1)])>1:continue
    a,b=T[k],Mm[k];c=[i for i in np.argsort(-a)[:5] if a[i]>=.01]+[i for i in np.argsort(-b)[:3] if b[i]>=.04];c=list(dict.fromkeys(c));J.append([g,p,real[k],[LM[k][i] for i in c]]);cov+=real[k] in J[-1][3];sz.append(len(c))
np.random.RandomState(5).shuffle(J);json.dump(J,open('lab_positions.json','w'),separators=(',',':'));print('to study',len(J),'his move is among the networks\' favourites %.4f'%(cov/len(J)),'favourites each %.2f'%np.mean(sz),'file MB %.1f'%(os.path.getsize('lab_positions.json')/1e6))
