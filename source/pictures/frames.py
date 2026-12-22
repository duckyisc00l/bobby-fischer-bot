import subprocess,numpy as np,cv2
W,H=720,926
p=subprocess.Popen(['ffmpeg','-v','error','-i','../v2/in.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);A=[];n=0;first=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    if n<45:first.append(f.copy())
    if n%5==0:A.append(f.copy())
    n+=1
A=np.array(A);F=np.array(first);print('frames',n,A.shape)
d=np.abs(F[1:].astype(np.int16)-F[0].astype(np.int16)).mean((1,2,3));print('change from first frame',np.round(d[::4],2))
np.save('all5.npy',A);np.save('first.npy',F)
