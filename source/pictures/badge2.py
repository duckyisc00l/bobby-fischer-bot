import numpy as np,cv2
from scipy.optimize import least_squares
from scipy import ndimage as nd
B=np.load('badges.npz');S={}
for k in('bad','good'):
    im=B[k].astype(np.float32);h=im.shape[0];q=(im[...,2]-im[...,1]) if k=='bad' else (im[...,1]-im[...,2]);q=cv2.GaussianBlur(q,(0,0),2);c0=np.array([h/2-(6 if k=='bad' else 3),h/2+3.]);P=[]
    for t in np.linspace(0,2*np.pi,360,endpoint=False):
        r=np.arange(105,165,.5);x,y=c0[0]+r*np.cos(t),c0[1]+r*np.sin(t);v=nd.map_coordinates(q,[y,x],order=1);inn=np.median(v[:20]);o=np.median(v[-25:]);w=np.where((v[:-1]-(inn+o)/2)*(v[1:]-(inn+o)/2)<0)[0]
        if len(w) and inn-o>40:P.append((x[w[0]],y[w[0]]))
    P=np.array(P);f=lambda p:np.hypot((P[:,0]-p[0])/p[2],(P[:,1]-p[1])/p[3])-1;s=least_squares(f,[*c0,135,137],loss='soft_l1',f_scale=.01).x;print(k,'centre',s[:2].round(1),'radii',s[2:].round(1),'edge points',len(P),'rms px %.2f'%(np.std(f(s))*s[2]/6))
    y,x=np.mgrid[:h,:h].astype(np.float32);d=(1-np.hypot((x-s[0])/s[2],(y-s[1])/s[3]))*s[2];al=np.clip(d/3+.5,0,1);good=d>7;i=nd.distance_transform_edt(~good,return_distances=False,return_indices=True);c=im[i[0],i[1]];c=np.where(good[...,None],im,cv2.GaussianBlur(c,(0,0),2));c=np.clip(c+.7*(c-cv2.GaussianBlur(c,(0,0),4)),0,255);S[k]=(c,al,s)
np.savez('badges2.npz',**{k+t:v[i] for k,v in S.items() for i,t in enumerate(('_c','_a','_s'))})
R=[np.hstack([S[k][0]*S[k][1][...,None]+np.float32(bg)*(1-S[k][1][...,None]) for k in S for bg in((101,139,123),(220,237,235))])];cv2.imwrite('bb2.png',np.vstack(R).astype(np.uint8))
