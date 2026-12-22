# empties the speech bubble in the header picture, so that the page can put his words there (hdr2.jpg -> hdr3.jpg)
import cv2,numpy as np
i=cv2.imread('hdr2.jpg');g=i[:,:,1].astype(int);m=np.zeros(g.shape,np.uint8);r=(slice(58,168),slice(204,690));m[r]=(g[r]<232).astype(np.uint8);k=cv2.dilate(m,np.ones((13,13),np.uint8))
o=cv2.inpaint(i,k,7,cv2.INPAINT_TELEA);b=cv2.GaussianBlur(o,(0,0),9);f=cv2.GaussianBlur(k.astype(np.float32),(0,0),2.5)[:,:,None].clip(0,1);n=np.random.RandomState(0).normal(0,.7,i.shape);cv2.imwrite('hdr3.jpg',(o*(1-f)+(b+n)*f).clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
