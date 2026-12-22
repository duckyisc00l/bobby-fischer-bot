# reads a squashed file back into the PyTorch network (checks the file itself, not my memory of it)
from btnet import *;import numpy as np,json
def load_packed(path,G=64):
    d=np.fromfile(path,np.uint8);h=d[:16].view('<i4');nm=int(h[2]);bits=d[16:16+4*nm].view('<i4');o=16+4*((nm+3)//4*4);f=d[o:o+4*int(h[0])].view('<f4');q=d[o+4*int(h[0]):];LV={int(k):np.array(v,np.float32) for k,v in json.load(open(path+'.levels.json')).items()};P=dict(f=0,q=0,b=0);m=BT()
    def V(n):r=f[P['f']:P['f']+n];P['f']+=n;return torch.from_numpy(r.copy())
    def M(w,bias=None):
        o_,k=w.shape;O=(o_+7)//8*8;b=int(bits[P['b']]);P['b']+=1;g=(k+G-1)//G;a=P['q'];gs=q[a:a+O*g].reshape(O//8,g,8);a+=O*g;c=q[a:a+O*k*b//8].reshape(O//8,-1);P['q']=a+O*k*b//8
        if b==8:v=c.reshape(O//8,k,8).view(np.int8).astype(np.float32)
        else:
            n=c[:,:4*k].reshape(O//8,k,4);z=np.empty((O//8,k,8),np.uint8);z[:,:,0::2]=n&15;z[:,:,1::2]=n>>4
            for e in range(4,b):x=c[:,4*k+(e-4)*k:4*k+(e-3)*k].reshape(O//8,k,1);z|=((x>>np.arange(8,dtype=np.uint8))&1)<<e
            v=LV[b][z]
        s=V(O).numpy().reshape(O//8,1,8);v=v*np.repeat(gs,G,1)[:,:k].astype(np.float32)*s;w.data=torch.from_numpy(v.transpose(0,2,1).reshape(O,k)[:o_].copy())
        if bias is not None:bias.data=V(O)[:o_]
    l=lambda x:M(x.weight,x.bias);n=lambda x:(setattr(x.g,'data',V(len(x.g))),setattr(x.b,'data',V(len(x.b))))
    l(m.pre);l(m.emb);n(m.e0);m.mg.data=V(m.mg.numel()).view_as(m.mg);m.ag.data=V(m.ag.numel()).view_as(m.ag);l(m.f1);l(m.f2);n(m.e1);M(m.W)
    for e in m.enc:M(e.c.weight);l(e.d1);n(e.l1);l(e.d2);n(e.l2);l(e.qkv);l(e.out);l(e.f1);l(e.f2);n(e.n1);n(e.n2)
    l(m.p);l(m.pq);l(m.pk);M(m.pp.weight);assert P['f']==len(f) and P['q']==len(q);m.r2.weight.data.zero_();m.r2.bias.data.zero_();return m.eval()
if __name__=='__main__':
    import sys;from quant import *;LM=legal();real=json.load(open('ft/real.json'));B=pickle.load(open('ft/p_bt.pkl','rb'));N=int(sys.argv[1]);ks=[k for k in B if KEYS[k][0] in te and KEYS[k][1]>=12][-N:];print('original on these',score([B[k] for k in ks],ks,LM,real))
    for p in sys.argv[2:]:judge(load_packed(p),p,LM,real,B,ks,os.path.getsize(p)/1e6)
