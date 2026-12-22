import numpy as np,cv2
from scipy.optimize import least_squares
F=np.load('first.npy',mmap_mode='r');g=F[:22].astype(np.float64).mean(0)
# sub-pixel square borders, from the empty rows (ranks 6 to 3)
def cross(p):
    # positions where a light/dark step crosses its middle
    out=[];lo,hi=np.percentile(p,10),np.percentile(p,90);m=(lo+hi)/2
    for i in range(len(p)-1):
        if (p[i]-m)*(p[i+1]-m)<0:out.append(i+(m-p[i])/(p[i+1]-p[i]))
    return np.array(out)
xs=[];ys=[]
for r in range(4):
    y=int(195+90.7*(r+2)+20);p=g[y:y+50].mean((0,2));c=cross(p);xs.append(c);print('row',r,np.round(c,2))
for f in range(8):
    x=int(-2.6+90.6*f+20);p=g[380:735,x:x+45].mean((1,2));c=cross(p)+380;ys.append(c);print('col',f,np.round(c,2))
x=np.mean([c for c in xs if len(c)==7],0);y=np.mean([c for c in ys if len(c)==3],0)
A=np.vstack([np.ones(7),np.arange(1,8)]).T;s=np.linalg.lstsq(A,x+.5,rcond=None);print('x0,S',s[0],'residual',np.round(x+.5-A@s[0],2))
A=np.vstack([np.ones(3),np.arange(3,6)]).T;t=np.linalg.lstsq(A,y+.5,rcond=None);print('y0,S',t[0],'residual',np.round(y+.5-A@t[0],2))
np.save('grid.npy',np.array([s[0][0],s[0][1],t[0][0],t[0][1]]))
