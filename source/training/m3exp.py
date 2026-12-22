from m3t import *;import sys
def export3(m,out):
    q=[];f=[]
    def V(t):f.append(t.detach().numpy().ravel().astype('<f4'))
    def L(w,b=None):
        W=w.detach().numpy().reshape(w.shape[0],-1);s=np.abs(W).max(1)/127;s[s==0]=1;q.append(np.round(W/s[:,None]).astype(np.int8).ravel());f.append(s.astype('<f4'));b is not None and V(b)
    V(m.elo_embedding_low.weight);V(m.elo_embedding_high.weight);L(m.gab_shared_weight);L(m.token_projection.weight,m.token_projection.bias)
    for b in m.transformer.layers:
        a=b.self_attn;L(a.mha.in_proj_weight);L(a.mha.out_proj.weight)
        if a.sm1 is not None:L(a.sm1.weight,a.sm1.bias)
        L(a.sm2.weight,a.sm2.bias);V(a.ln1.weight);V(a.ln1.bias);L(a.sm3.weight,a.sm3.bias);V(a.ln2.weight);V(a.ln2.bias);L(b.linear1.weight,b.linear1.bias);L(b.linear2.weight,b.linear2.bias);V(b.norm1.weight);V(b.norm2.weight)
    V(m.transformer.norm.weight);V(m.transformer.norm.bias);L(m.proj_sq_from.weight);L(m.proj_sq_to.weight);L(m.promo_bias_proj.weight)
    F_=np.concatenate(f);Q=np.concatenate(q);open(out,'wb').write(np.array([len(F_)],'<i4').tobytes()+F_.tobytes()+Q.tobytes());print(out,len(F_),len(Q))
if __name__=='__main__':
    m=loadm('maia3-23m','m3/m23.pt')
    if len(sys.argv)>2:m.load_state_dict(torch.load(sys.argv[2]))
    export3(m,sys.argv[1]);i,s=rows(te,12);i,s=i[::60][:80],s[::60][:80];t=tok(FS,s,i,'own');e=torch.full((len(i),),2750)
    with torch.no_grad():o=m(t,e,e)[0]
    t.numpy().astype(np.uint8).tofile('w/t.bin');o.numpy().astype('<f4').tofile('w/o.bin')
