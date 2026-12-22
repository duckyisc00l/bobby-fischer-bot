# app icons from the header picture: Bobby's face, without the corner of the speech bubble
import cv2,numpy as np
i=cv2.imread('hdr2.jpg');c=i[0:158,11:169].copy();m=np.zeros(c.shape[:2],np.uint8);m[84:136,138:]=(c[84:136,138:].max(2)>70).astype(np.uint8);m=cv2.dilate(m,np.ones((7,7),np.uint8));c=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA)
for n in(180,192,512):
    o=cv2.resize(c,(n,n),interpolation=cv2.INTER_LANCZOS4)
    if n>200:o=cv2.bilateralFilter(o,9,22,6)
    b=cv2.GaussianBlur(o,(0,0),max(1,n/170));cv2.imwrite('icon/icon-%d.png'%n,np.clip(o.astype(np.float32)*1.5-b.astype(np.float32)*.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
