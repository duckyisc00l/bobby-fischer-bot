import warnings;warnings.filterwarnings('ignore');from m3lib import *;import time
torch.set_num_threads(2)
def loadm(name,path):
    sp=[s for s in R.MODEL_SPECS if s.name==name][0];m=MAIA3Model(types.SimpleNamespace(**sp.config));c=torch.load(path,map_location='cpu',weights_only=False)
    if isinstance(c,dict):
        for k in('model_state_dict','state_dict','model'):
            if k in c:c=c[k];break
    c={k.replace('module.','').replace('_orig_mod.','').replace('smolgen','gab'):v for k,v in c.items()};print(name,m.load_state_dict(c,strict=False),sum(p.numel() for p in m.parameters()));return m.eval()
import legal as LG;LC={}
def lmask(S,M,a,b,cache=True):
    X=torch.full((len(a),4352),-1e9)
    for j,(p,q) in enumerate(zip(a,b)):
        l=LC.get(p) if cache else None
        if l is None:
            l=LG.legal(S,M,p,p-q)
            if cache:LC[p]=l
        X[j,l]=0
    return X
def acc3(m,gs,hist,elo,opp=None,lo=12,cap=None):
    i,s=rows(gs,lo)
    if cap:i,s=i[:cap],s[:cap]
    h=l=0.;t0=time.time()
    with torch.no_grad():
        for k in range(0,len(i),256):
            a,b=i[k:k+256],s[k:k+256];e=torch.full((len(a),),elo)
            with torch.autocast('cpu',dtype=torch.bfloat16):o=m(tok(FS,b,a,hist),e,torch.full((len(a),),opp or elo))[0]
            o=o.float()+lmask(FS,FM,a,b);y=target(FM,FS,a,b);h+=(o.argmax(1)==y).sum().item();l+=F.cross_entropy(o,y,reduction='none').clamp(max=12).sum().item()
    return round(h/len(i),4),round(l/len(i),4),len(i),'%.0fs'%(time.time()-t0)
if __name__=='__main__':
    m=loadm('maia3-5m','m3/m5.pt')
    r={h:acc3(m,dv,h,2600) for h in('rep','own','cur')};print(r,flush=True);h=min(r,key=lambda k:r[k][1])
    for e in(2000,2300,2900,3200):print(h,e,acc3(m,dv,h,e),flush=True)
    for n,f in(('maia3-23m','m3/m23.pt'),('maia3-79m','m3/m79.pt')):
        q=loadm(n,f);print(n,acc3(q,dv,h,2600),flush=True)
