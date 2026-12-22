import glob;from btrun import *
z=np.load('labrepo/lab/positions.npz');B=pickle.load(open('ft/p_bt.pkl','rb'));O=dict(B);MI={};chk=[]
for f in sorted(glob.glob('studybig/big-*.npz')):
    r=np.load(f);o=0
    for j in r['job']:
        k=int(z['job'][j]);n=int(z['off'][k+1]-z['off'][k]);p=r['p'][o:o+n].copy();o+=n
        if z['mirror'][j]:MI[k]=p
        else:
            if k in O:chk.append(float(np.abs(p-O[k]).max()))
            B.setdefault(k,p)
print('decisions',len(B),'of',len(KEYS),'mirrored',len(MI),'check: typical gap to my own run %.4f, worst %.3f'%(np.median(chk),max(chk)));pickle.dump(B,open('ft/p_btall.pkl','wb'));pickle.dump(MI,open('ft/p_btmir.pkl','wb'))
LM=legal();real=json.load(open('ft/real.json'));n=lambda f:[k for k,(g,p) in enumerate(KEYS) if f(g,p) and k in B]
for nm,f in(('test, whole games',lambda g,p:g in te),('test, after move six',lambda g,p:g in te and p>=12),('the other games, after move six',lambda g,p:g not in te and p>=12)):ks=n(f);print('%-34s'%nm,'big network alone',score([B[k] for k in ks],ks,LM,real))
for nm,f in(('other games, no castling left',lambda g,p:g not in te and p>=12),):
    ks=[k for k in n(f) if k in MI];print(nm,'plain',score([B[k] for k in ks],ks,LM,real),'mirror',score([MI[k] for k in ks],ks,LM,real),'both',score([(B[k]*MI[k])**.5/((B[k]*MI[k])**.5).sum() for k in ks],ks,LM,real))
