import json,numpy as np,collections
D=[json.loads(l) for l in open('behave.jsonl')];L=[d for d in D if d['r']==-1 and d['ev']];R=[d for d in D if d['r']==0 and d['ev']];W=[d for d in D if d['r']==1 and d['ev']];print(len(L),len(R),len(W),'ends of lost games',collections.Counter((d['end'],d['his']) for d in L),'of draws',collections.Counter(d['end'] for d in R))
last=np.array([d['ev'][-1][1] for d in L if d['end']=='open']);print('eval when he resigned: median %d, quarter to three quarters %d to %d, better than -300: %d of %d'%(np.median(last),*np.percentile(last,[75,25]),(last>-300).sum(),len(last)));print('   the odd ones',[(d['opp'],d['y'],d['n'],d['ev'][-1][1]) for d in L if d['end']=='open' and d['ev'][-1][1]>-250])
# how long did he go on after it was lost?
for T in(300,500,700,1000):
    n=[]
    for d in L:
        k=[p for p,e in d['ev'] if e<=-T]
        if k and d['end']=='open':
            s=[p for p,e in d['ev']];first=None
            for p,e in d['ev']:
                if e<=-T:first=p if first is None else first
                elif e>-T+100:first=None
            if first is not None:n.append((d['n']-first)/2)
    print('went on for a median of %.1f moves after the position reached -%d for good (%d games), a quarter stopped within %.1f, a quarter after more than %.1f'%(np.median(n),T,len(n),*np.percentile(n,[25,75])))
# chance of resigning at a turn, by how bad it is (all games: he also went on in games he later drew or won; wins are a third of all, so weigh them 3)
B=[(-200,-300),(-300,-400),(-400,-500),(-500,-600),(-600,-800),(-800,-1100),(-1100,-1500),(-1500,-99999)]
print('chance that he resigns at a turn:')
for hi,lo in B:
    t=r=0
    for d in D:
        w=3 if d['r']==1 else 1
        for j,(p,e) in enumerate(d['ev']):
            if lo<e<=hi:
                t+=w
                if d['r']==-1 and d['end']=='open' and j==len(d['ev'])-1:r+=1
    print('  %6d to %6d: %4d turns, resigned %2d, %.1f%%'%(hi,max(lo,-9999),t,r,100*r/max(t,1)))
