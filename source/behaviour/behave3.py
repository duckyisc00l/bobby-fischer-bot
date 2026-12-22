from behave2 import *
print('=========== draws');A=[d for d in R if d['end']=='open']
last=np.array([d['ev'][-1][1] for d in A]);print('eval when a draw was agreed: within 20: %.0f%%, within 50: %.0f%%, within 100: %.0f%% | he stood better by 60+: %.0f%%, worse by 60+: %.0f%%'%(100*(abs(last)<=20).mean(),100*(abs(last)<=50).mean(),100*(abs(last)<=100).mean(),100*(last>=60).mean(),100*(last<=-60).mean()))
# chance that a game ends in an agreed draw at a turn of his, when the position is about level (weights as before; turns seen only every other one before the last 30 moves count double)
def table(lo,hi,emax=30):
    out=[]
    for a,b in((10,20),(20,25),(25,30),(30,35),(35,41),(41,45),(45,60),(60,999)):
        t=r=0
        for d in D:
            if not lo<=int(d['y'])<=hi:continue
            w=3 if d['r']==1 else 1
            for j,(p,e) in enumerate(d['ev']):
                if a<=p/2<b and abs(e)<=emax:
                    t+=w*(1 if d['n']-p<=60 else 2)
                    if d in A_ and j==len(d['ev'])-1:r+=1
        out.append((a,b,t,r))
    return out
A_=A
for lo,hi in((1956,1962),(1963,1972),(1956,1992)):print(lo,hi,'level within 30:',' '.join('%d-%d: %.1f%% (%d of %d)'%(a,b-1,100*r/max(t,1),r,t) for a,b,t,r in table(lo,hi)))
print(1956,1992,'30 to 80 either way:',end=' ')
for a,b in((10,20),(20,30),(30,41),(41,60),(60,999)):
    t=r=0
    for d in D:
        w=3 if d['r']==1 else 1
        for j,(p,e) in enumerate(d['ev']):
            if a<=p/2<b and 30<abs(e)<=80:
                t+=w*(1 if d['n']-p<=60 else 2)
                if d in A_ and j==len(d['ev'])-1:r+=1
    print('%d-%d: %.1f%% (%d of %d)'%(a,b-1,100*r/max(t,1),r,t),end=' ')
print()
e63=[(d['opp'],d['y'],d['n']//2,d['ev'][-1][1]) for d in A if int(d['y'])>=1963];print('shortest agreed draws from 1963 on',sorted(e63,key=lambda x:x[2])[:12]);print('in level positions at his last turn of draws from 1963: how long had it been level?')
n=[]
for d in A:
    if int(d['y'])<1963:continue
    k=0
    for p,e in reversed(d['ev']):
        if abs(e)<=40:k+=1
        else:break
    n.append(k)
print('   median',np.median(n),'turns, quarter',np.percentile(n,25))
