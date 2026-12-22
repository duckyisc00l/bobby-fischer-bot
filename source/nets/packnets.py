# writes both networks in the layout nets.c reads directly: floats first, then 8-bit weights in panels of 8 outputs
import sys;from t1t import *
class Out:
    def __init__(s):s.q=[];s.f=[]
    def V(s,t):s.f.append(t.detach().numpy().ravel().astype('<f4'))
    def L(s,w,b=None):
        W=w.detach().numpy().reshape(w.shape[0],-1);o,k=W.shape;O=(o+7)//8*8;sc=np.abs(W).max(1)/127;sc[sc==0]=1;I=np.zeros((O,k),np.int8);I[:o]=np.round(W/sc[:,None]);S=np.ones(O,'<f4');S[:o]=sc;s.q.append(I.reshape(O//8,8,k).transpose(0,2,1).ravel());s.f.append(S)
        if b is not None:B=np.zeros(O,'<f4');B[:o]=b.detach().numpy();s.f.append(B)
    def save(s,path):F_=np.concatenate(s.f);Q=np.concatenate(s.q);open(path,'wb').write(np.array([len(F_),0,0,0],'<i4').tobytes()+F_.tobytes()+Q.tobytes());print(path,'floats',len(F_),'8-bit',len(Q),'MB %.1f'%((16+4*len(F_)+len(Q))/1e6))
def maia(m,path):
    o=Out();o.V(m.elo_embedding_low.weight);o.V(m.elo_embedding_high.weight);o.L(m.gab_shared_weight);o.L(m.token_projection.weight,m.token_projection.bias)
    for b in m.transformer.layers:
        a=b.self_attn;o.L(a.mha.in_proj_weight);o.L(a.mha.out_proj.weight);o.L(a.sm1.weight,a.sm1.bias);o.L(a.sm2.weight,a.sm2.bias);o.V(a.ln1.weight);o.V(a.ln1.bias);o.L(a.sm3.weight,a.sm3.bias);o.V(a.ln2.weight);o.V(a.ln2.bias);o.L(b.linear1.weight,b.linear1.bias);o.L(b.linear2.weight,b.linear2.bias);o.V(b.norm1.weight);o.V(b.norm2.weight)
    o.V(m.transformer.norm.weight);o.V(m.transformer.norm.bias);o.L(m.proj_sq_from.weight);o.L(m.proj_sq_to.weight);o.L(m.promo_bias_proj.weight);o.save(path)
def leela(m,path):
    o=Out();o.V(m.pos);o.V(m.mg);o.V(m.ag);o.L(m.emb.weight,m.emb.bias);o.L(m.W);l=lambda x:o.L(x.weight,x.bias)
    for e in m.enc:o.L(e.c.weight);l(e.d1);o.V(e.l1.g);o.V(e.l1.b);l(e.d2);o.V(e.l2.g);o.V(e.l2.b);l(e.qkv);l(e.out);l(e.f1);l(e.f2);o.V(e.n1.g);o.V(e.n1.b);o.V(e.n2.g);o.V(e.n2.b)
    l(m.p);l(m.pq);l(m.pk);o.L(m.pp.weight);o.save(path)
if __name__=='__main__':
    torch.set_num_threads(1);i,s=rows(te,12);i,s=i[::60][:80],s[::60][:80]
    if 'maia' in sys.argv:
        m=loadm('maia3-23m','m3/m23.pt');maia(m,'w/maia3.bin');t=tok(FS,s,i,'own');e=torch.full((len(i),),2750)
        with torch.no_grad():o=m(t,e,e)[0]
        t.numpy().astype(np.uint8).tofile('w/t.bin');o.numpy().astype('<f4').tofile('w/o.bin')
    if 'leela' in sys.argv:
        m=load_t1();f=sys.argv[sys.argv.index('leela')+1:]
        if f:m.load_state_dict(torch.load(f[0]))
        leela(m,'w/leela.bin');x=planes(FS,FM,s,i)
        with torch.no_grad():o=m(x)
        x.flatten(1).numpy().astype(np.uint8).tofile('w/lt.bin');o.numpy().astype('<f4').tofile('w/lo.bin')
