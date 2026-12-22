import numpy as np,cv2,json,base64
Z=np.load('done.npz');B=np.load('badges2.npz');x0,Sx,y0,Sy=np.load('grid.npy');N=360;OUT=224;S={};tot=0
def enc(c,a,w,h):
    P=np.dstack([c*a[...,None],a*255]).astype(np.float32);P=cv2.resize(P,(w,h),interpolation=cv2.INTER_AREA);al=P[...,3:]/255;c=np.where(al>.004,P[...,:3]/np.maximum(al,.004),cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA));im=np.dstack([np.clip(c,0,255),np.clip(P[...,3],0,255)]).round().astype(np.uint8);return cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,95])[1].tobytes()
lum=lambda c:(c@np.array([.114,.587,.299]))[...,None]
mean={t:np.mean([np.median(Z[t+q+'_c'][Z[t+q+'_a']>.99],0) for q in 'rnbqkp'],0) for t in 'wb'}
for k in[t+q for t in 'wb' for q in 'rnbqkp']:
    c,a=Z[k+'_c'].astype(np.float32),Z[k+'_a'].astype(np.float32);l=lum(c);tint=(mean[k[0]]-lum(mean[k[0]]))*.5;c=np.clip(l+(c-l)*.12+tint,0,255) # same tone for every piece
    m=np.median(l[a>.99]);t=np.mean([np.median(lum(Z[k[0]+q+'_c'])[Z[k[0]+q+'_a']>.99]) for q in 'rnbqkp']);c=np.clip(c+(t-m)*(.8 if k[0]=='b' else 0),0,255)
    ys,xs=np.where(a>.01);x,X,y,Y=max(xs.min()-2,0),min(xs.max()+3,N),max(ys.min()-2,0),min(ys.max()+3,N);w,h=round((X-x)*OUT/N),round((Y-y)*OUT/N);d=enc(c[y:Y,x:X],a[y:Y,x:X],w,h);tot+=len(d);S[k]=dict(x=round(x/N,4),y=round(y/N,4),w=round((X-x)/N,4),h=round((Y-y)/N,4),src='data:image/webp;base64,'+base64.b64encode(d).decode())
for k,(rx,ry,cy) in{'bad':(.2467,.251,.0605),'good':(.247,.2523,.0653)}.items():
    c,a,s=B[k+'_c'],B[k+'_a'].astype(np.float32),B[k+'_s'];p=3;x,X,y,Y=[int(round(v)) for v in(s[0]-s[2]-p,s[0]+s[2]+p,s[1]-s[3]-p,s[1]+s[3]+p)];w=round((X-x)/6/Sx*OUT);h=round((Y-y)/6/Sy*OUT);d=enc(c[y:Y,x:X].astype(np.float32),a[y:Y,x:X],w,h);tot+=len(d);W,H=(X-x)/6/Sx,(Y-y)/6/Sy;S[k]=dict(x=round(.9585-W/2,4),y=round(cy-H/2,4),w=round(W,4),h=round(H,4),src='data:image/webp;base64,'+base64.b64encode(d).decode())
json.dump(S,open('/home/claude/sprites3.json','w'));print('total KB',tot//1024,{k:[S[k][q] for q in 'xywh'] for k in('wk','bq','bad','good')})
