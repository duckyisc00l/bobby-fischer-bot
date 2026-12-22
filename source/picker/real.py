from allp import *
LM=legal();R=[]
for k,(g,p) in enumerate(KEYS):
    y=int(target(FM,FS,np.array([Fst[g]+p]),np.array([Fst[g]]))[0]);c=[u for u in LM[k] if sqi(u,p%2==0)==y];assert len(c)==1,(g,p,y,c,LM[k]);R.append(c[0])
json.dump(R,open('ft/real.json','w'));print('real moves',len(R))
