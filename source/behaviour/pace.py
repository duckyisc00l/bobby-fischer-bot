# where did the real Fischer think long? his clock in games 3, 4 and 5 of 1972 against what the bot knows about each decision
from allp import *;import numpy as np,json,chess,pickle
G3={1:9,8:24,9:24,10:31,11:40,12:40,13:41,14:48,15:63,16:63,17:64,18:67,19:71,20:71,22:76,23:84,24:85,25:85,26:90,27:93,28:95,29:105,30:107,31:108,32:109,33:111,34:111,35:111,36:117,37:120,38:130,39:130,40:131,41:140}
G4={1:7,2:7,3:7,4:7,5:7,6:8,7:8,8:16,9:16,10:18,11:18,12:25,13:25,14:33,15:33,16:41,17:44,18:44,19:54,20:59,21:59,22:62,23:66,24:75,25:83,26:88,27:97,28:108,29:108,30:109,31:109,32:111,33:111,34:116,35:119,36:122,37:125,38:125,39:126,40:126,41:128,42:134,43:135,44:136,45:138}
G5={5:7,6:7,7:7,8:7,9:9,10:16,11:27,12:28,13:28,14:30,15:30,16:34,17:37,18:41,19:42,20:51,21:58,22:60,23:73,24:74,25:74,26:77,27:78}
import full
sp=[i for i,x in enumerate(full.meta) if x[0].startswith('Spassky') and x[1]=='1972'];print('1972 games',[(i,full.meta[i][3],full.meta[i][2],len(full.meta[i][4])//2) for i in sp][:6])
B=pickle.load(open('ft/p_btall.pkl','rb'));at={k:i for i,k in enumerate(KEYS)};real=json.load(open('ft/real.json'));LM=pickle.load(open('ft/legal.pkl','rb'))
R=[]
for clock,g in((G3,sp[1]),(G4,sp[2]),(G5,sp[3])):          # game 2 was forfeited, so it is not in the list
    w=full.meta[g][3]=='w';ks=sorted(clock)
    for a,b in zip(ks,ks[1:]):
        if b-a!=1:continue
        p=2*(b-1)+(0 if w else 1);k=at.get((g,p))
        if k is None:continue
        q=np.array(B[k]);pr=dict(zip(LM[k],B[k]));s=np.sort(q)[::-1];R.append((clock[b]-clock[a],b,p,pr.get(real[k],0),s[0],-(q*np.log(q+1e-9)).sum(),len(q),g,k,real[k]))
print('decisions with a clock',len(R));X=np.array([r[:7] for r in R],float);y=np.log1p(X[:,0])
for n,c in(('move number',1),('how likely his move was',3),('how sure the network is',4),('how open the choice is (entropy)',5),('legal moves',6)):print('%-34s correlation with his time %+.2f'%(n,np.corrcoef(y,X[:,c])[0,1]))
from scipy.stats import spearmanr
print('rank correlation entropy',spearmanr(X[:,0],X[:,5]).correlation)
o=np.argsort(X[:,5]);n=len(o)
for a in range(3):
    i=o[a*n//3:(a+1)*n//3];print('third %d: entropy %.2f to %.2f | mean %.1f min, within a minute %.0f%%, five or more %.0f%%, ten or more %.0f%%'%(a+1,X[i,5].min(),X[i,5].max(),X[i,0].mean(),100*(X[i,0]<=1).mean(),100*(X[i,0]>=5).mean(),100*(X[i,0]>=10).mean()))
json.dump([[r[0],r[1],round(float(r[5]),3),round(float(r[4]),3)] for r in R],open('pace.json','w'))
