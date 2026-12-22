import subprocess,numpy as np,cv2
from scipy.optimize import least_squares
x0,Sx,y0,Sy=np.load('grid.npy');W,H=720,926
p=subprocess.Popen(['ffmpeg','-v','error','-i','../v2/in.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);R={}
# every square where a badge shows up; the badge sits on the square's top right corner
sq={'bad':[(4,4),(5,3),(2,3),(6,3)],'good':[(4,5),(2,6),(5,6)]};hold={k:[[] for _ in v] for k,v in sq.items()};n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3);n+=1
    for k,L in sq.items():
        for i,(c,r) in enumerate(L):
            cx,cy=x0+(c+.967)*Sx,y0+(8-r+.048)*Sy;a=f[int(cy)-32:int(cy)+33,int(cx)-32:int(cx)+33].astype(np.int16)
            q=a[32-15:32+16,32-15:32+16];re=(q[...,2]-q[...,1]).mean();gr=(q[...,1]-q[...,2]).mean()
            if (k=='bad' and re>38) or (k=='good' and gr>45):hold[k][i].append(a.astype(np.float32))
for k,L in hold.items():
    for i,h in enumerate(L):
        if not h:continue
        h=np.array(h);m=np.median(h,0);ok=np.abs(h-m).mean((1,2,3))<3;a=h[ok].mean(0);print(k,sq[k][i],'frames',len(h),'steady',ok.sum())
        c,r=sq[k][i];cx,cy=x0+(c+.967)*Sx,y0+(8-r+.048)*Sy;R.setdefault(k,[]).append((a,cx-int(cx)+32,cy-int(cy)+32,ok.sum()))
# line every copy up on the first with sub-pixel precision, then enlarge
Z=6
def big(a):return cv2.resize(a,None,fx=Z,fy=Z,interpolation=cv2.INTER_LANCZOS4)
O={}
for k,L in R.items():
    L.sort(key=lambda t:-t[3]);b0=big(L[0][0]);acc=b0*L[0][3];w=L[0][3];g0=b0.mean(2)
    for a,_,_,m in L[1:]:
        b=big(a);(dx,dy),q=cv2.phaseCorrelate(np.float32(g0[90:-90,90:-90]),np.float32(b.mean(2)[90:-90,90:-90]));print(k,'shift %.1f %.1f %.2f'%(dx/Z,dy/Z,q))
        if abs(dx)<8 and abs(dy)<8 and q>.3:acc=acc+cv2.warpAffine(b,np.float32([[1,0,dx],[0,1,dy]]),b.shape[1::-1],flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)*m;w+=m
    O[k]=acc/w;cv2.imwrite(f'b_{k}.png',np.clip(O[k],0,255).astype(np.uint8))
np.savez('badges.npz',**O)
