import numpy as np,cv2,json,base64
from scipy import ndimage as nd
Z=np.load('sq.npz');A=np.load('al.npz');BL,BD=Z['BL'].astype(np.float32),Z['BD'].astype(np.float32);N=360;OUT=192
lum=lambda c:c@np.array([.114,.587,.299],np.float32)
def near(img,good):
    """spread the colours of trusted pixels outwards, so no old background shows at the edge"""
    i=nd.distance_transform_edt(~good,return_distances=False,return_indices=True);return img[i[0],i[1]]
def clean(a,small=140):
    m=a>.5;l,n=nd.label(m);s=nd.sum(m,l,range(1,n+1));m=l==1+int(np.argmax(s));h,k=nd.label(~m);b=set(np.unique(np.r_[h[0],h[-1],h[:,0],h[:,-1]]))
    for i in range(1,k+1):
        if i not in b and (h==i).sum()<small:m|=h==i
    return m
def finish(a,col,name):
    a=np.clip(a,0,1);m=clean(a);core=nd.binary_erosion(m,iterations=5);out=~nd.binary_dilation(m,iterations=5);a=np.where(core,1,np.where(out,0,a)).astype(np.float32)
    m2=m.astype(np.float32)
    for _ in range(3):m2=(cv2.GaussianBlur(m2,(0,0),2.6)>.5).astype(np.float32)
    s=.55*cv2.GaussianBlur(a,(0,0),2.0)+.45*cv2.GaussianBlur(m2,(0,0),1.6);al=np.clip((s-.5)*3.4+.5,0,1);al=al*al*(3-2*al)
    good=nd.binary_erosion(s>.5,iterations=3);c=near(col,good).astype(np.float32);c=np.where(good[...,None],col,cv2.GaussianBlur(c,(0,0),1.2));c=c+.55*(c-cv2.GaussianBlur(c,(0,0),2.2));c=np.clip(c,0,255)
    if name[0]=='w':
        di=nd.distance_transform_edt(s>.5);ring=(di>0)&(di<6);w=np.exp(-((di-2.6)/2.3)**2)*(di>0);rl=np.percentile(lum(c)[ring],30);k=np.clip((rl-58)/max(rl,1),0,.75);c=c*(1-k*w)[...,None];print(name,'outline brightness %.0f'%rl)
    return c,al
S={}
for k in('br','bn','bb','bp','wr','wn','wb','wp'):
    a=cv2.GaussianBlur(A[k+'_a'].astype(np.float32),(0,0),1.0);L,D=np.mean(Z[k+'_L'],0),np.mean(Z[k+'_D'],0);S[k]=finish(a,(L+D)/2,k)
# one square colour only: black pieces, by distance from the square's colour
for k,s,B in(('bq','D',BD),('bk','L',BL)):
    C=Z[f'{k}_{s}'][0].astype(np.float32);F0=np.median(S['br'][0][S['br'][1]>.99],0);d=np.linalg.norm(C-B,axis=2)/np.linalg.norm(F0-B);core=nd.binary_erosion(d>.8,iterations=4);Fl=cv2.GaussianBlur(near(C,core).astype(np.float32),(0,0),2);v=Fl-B;a=((C-B)*v).sum(2)/(v*v).sum(2)
    if k=='bq':m=nd.binary_closing(a>.5,structure=np.ones((25,1)));m[:int(N*.66)]=False;a=np.where(m,np.maximum(a,1),a)
    S[k]=finish(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0),C,k)
# white pieces: everything inside the dark outline belongs to the piece, except real holes showing the square
for k,s,B in(('wq','L',BL),('wk','D',BD)):
    C=Z[f'{k}_{s}'][0].astype(np.float32);d=np.linalg.norm(C-B,axis=2);lb=lum(B);dark=np.clip((lb-lum(C))/(lb-62),0,1);like=(dark<.42) if k=='wq' else (d<26)&(dark<.5)&(lum(C)<lb+14);l,n=nd.label(like);edge=set(np.unique(np.r_[l[2],l[-3],l[:,2],l[:,-3]]))-{0};o=np.zeros_like(like)
    for i in range(1,n+1):
        z=l==i
        if i in edge or (k=='wk' and z.sum()>500):o|=z;print(k,'outside or hole',i,int(z.sum()),i in edge)
    ring=nd.binary_dilation(o,iterations=5);a=np.where(o,dark,np.where(ring,np.maximum(dark,0),1)).astype(np.float32);S[k]=finish(a,C,k)
np.savez_compressed('done.npz',**{k+t:v[i] for k,v in S.items() for i,t in enumerate(('_c','_a'))})
order=['wn','wk','wq','wb','wr','wp','bn','bk','bq','bb','br','bp'];rows=[]
for bg in((101,139,123),(220,237,235),(66,202,185)):
    rows.append(np.hstack([S[k][0]*S[k][1][...,None]+np.float32(bg)*(1-S[k][1][...,None]) for k in order]))
im=np.vstack(rows);cv2.imwrite('new_zoom.png',cv2.resize(np.clip(im,0,255).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
