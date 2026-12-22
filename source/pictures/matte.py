import numpy as np,cv2
from scipy import ndimage as nd
A=np.load('all5.npy',mmap_mode='r');F=np.load('first.npy',mmap_mode='r');x0,Sx,y0,Sy=np.load('grid.npy');g0=F[:22].astype(np.float32).mean(0);N=360
def square(f,r):
    """average of every frame in which this square looks as it did at the start, resampled to N x N"""
    X=int(np.floor(x0+f*Sx)),int(np.ceil(x0+(f+1)*Sx));Y=int(np.floor(y0+(8-r)*Sy)),int(np.ceil(y0+(9-r)*Sy));a,b=max(X[0]-3,0),min(X[1]+3,720);c,d=max(Y[0]-3,0),min(Y[1]+3,926)
    ref=g0[c:d,a:b];s=ref*22;n=22
    for k in range(5,A.shape[0]):
        q=A[k,c:d,a:b].astype(np.float32);e=np.abs(q-ref)
        if e.mean()<2.2 and np.percentile(e,99.5)<26:s=s+q;n+=1
    im=s/n;u=x0+(f+(np.arange(N)+.5)/N)*Sx-.5-a;v=y0+(8-r+(np.arange(N)+.5)/N)*Sy-.5-c;mx,my=np.meshgrid(u.astype(np.float32),v.astype(np.float32))
    return cv2.remap(im,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),n
light=lambda f,r:(f+r)%2==0   # a8 (0,8) is light
back={'r':[0,7],'n':[1,6],'b':[2,5],'q':[3],'k':[4]};I={}
for c,rk,pr in(('b',8,7),('w',1,2)):
    for t,fs in back.items():I[c+t]=[(f,rk) for f in fs]
    I[c+'p']=[(f,pr) for f in range(8)]
E=[(f,r) for f in range(8) for r in(6,5,4,3)];bgL=np.mean([square(*e)[0] for e in E if light(*e)][:8],0);bgD=np.mean([square(*e)[0] for e in E if not light(*e)][:8],0)
BL=np.median(bgL[60:300,60:300].reshape(-1,3),0);BD=np.median(bgD[60:300,60:300].reshape(-1,3),0);print('light',BL,'dark',BD)
O={'BL':BL,'BD':BD}
for k,L in I.items():
    P=[(light(*e),*square(*e)) for e in L];l=[p[1] for p in P if p[0]];d=[p[1] for p in P if not p[0]];print(k,'light',len(l),'dark',len(d),'frames',[p[2] for p in P])
    if l:O[k+'_L']=np.array(l)
    if d:O[k+'_D']=np.array(d)
np.savez_compressed('sq.npz',**O)
rows=[]
for s in('L','D'):rows.append(np.hstack([cv2.resize(np.mean(O[k+'_'+s],0) if k+'_'+s in O else np.zeros((N,N,3),np.float32),(180,180)) for k in I]))
cv2.imwrite('sq.png',np.clip(np.vstack(rows),0,255).astype(np.uint8))
