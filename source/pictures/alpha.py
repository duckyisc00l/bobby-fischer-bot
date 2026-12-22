import numpy as np,cv2
from scipy import ndimage as nd
Z=np.load('sq.npz');BL,BD=Z['BL'].astype(np.float32),Z['BD'].astype(np.float32);N=360;dB=BL-BD
def reg(a,b):
    """sub-pixel shift of b onto a"""
    ga=cv2.GaussianBlur(cv2.Canny(np.clip(a,0,255).astype(np.uint8),40,90),(0,0),2).astype(np.float32);gb=cv2.GaussianBlur(cv2.Canny(np.clip(b,0,255).astype(np.uint8),40,90),(0,0),2).astype(np.float32);(dx,dy),q=cv2.phaseCorrelate(ga[12:-12,12:-12],gb[12:-12,12:-12]);return dx,dy,q
def shift(im,dx,dy):return cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(N,N),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
out={}
for k in('br','bn','bb','bp','wr','wn','wb','wp'):
    L=[x for x in Z[k+'_L']];D=[x for x in Z[k+'_D']];r=L[0];sh=[]
    for S in(L,D):
        for i in range(len(S)):
            if S[i] is r:continue
            dx,dy,q=reg(r,S[i]);sh.append((round(dx,2),round(dy,2)));
            if abs(dx)<6 and abs(dy)<6:S[i]=shift(S[i],dx,dy)
    CL,CD=np.mean(L,0),np.mean(D,0);a=1-((CL-CD)*dB).sum(2)/(dB*dB).sum();fg=((CL-(1-a[...,None])*BL)+(CD-(1-a[...,None])*BD))/2
    out[k]=(a,fg,CL,CD);print(k,'shifts',sh,'alpha range %.2f %.2f'%(a.min(),a.max()),'inside mean %.3f'%np.median(a[a>.6]),'outside mean %.3f'%np.median(a[a<.4]))
np.savez_compressed('al.npz',**{k+s:v[i] for k,v in out.items() for i,s in enumerate(('_a','_f'))})
cv2.imwrite('al.png',np.clip(np.vstack([np.hstack([cv2.cvtColor((np.clip(v[0],0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR) for v in out.values()]),np.hstack([np.clip(v[1]/np.maximum(np.clip(v[0],0,1),.05)[...,None]*(v[0]>.5)[...,None],0,255).astype(np.uint8) for v in out.values()])]),0,255)[::2,::2])
