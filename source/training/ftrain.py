import sys,time;from evf import *
torch.set_num_threads(2)
def run(name,init,epochs,bs,lr,maxmin):
    S=np.load('ft/S.npy',mmap_mode=None);M=np.load('ft/M.npy');n=np.load('ft/n.npy');st=np.concatenate([[0],np.cumsum(n)[:-1]]);G=np.repeat(st,n);ply=np.arange(len(G))-G
    ok=np.where(ply>=8)[0];R=np.random.RandomState(0);R.shuffle(ok);val=ok[:8000];ok=ok[8000:]
    net=init.to(memory_format=torch.channels_last);opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=1e-4);T=int(len(ok)*epochs/bs);t0=time.time();r=0.;tot=T
    for k in range(T):
        el=(time.time()-t0)/60;fr=max(k/T,el/maxmin)
        if fr>=1:break
        for g in opt.param_groups:g['lr']=lr*min(1,(k+1)/200)*(.03+.97*.5*(1+np.cos(np.pi*fr)))
        i=ok[(k*bs)%(len(ok)-bs):][:bs];x=planes(S,M,G[i],i).to(memory_format=torch.channels_last);y=torch.from_numpy(M[i,0].astype(np.int64))
        net.train()
        with torch.autocast('cpu',dtype=torch.bfloat16):o=net(x)
        l=F.cross_entropy(o.float(),y);opt.zero_grad();l.backward();nn.utils.clip_grad_norm_(net.parameters(),1.);opt.step();r=.99*r+.01*l.item() if k else l.item()
        if k%200==0:print(k,T,'loss %.3f'%r,'min %.1f'%el,flush=True)
        if k%2000==0 and k:print('   fischer dv %.4f %.4f'%acc(net,dv)[:2],flush=True);torch.save(net.state_dict(),f'ft/{name}.pt')
    torch.save(net.state_dict(),f'ft/{name}.pt');print('DONE',k,'dv',acc(net,dv)[:2],'te',acc(net,te)[:2],flush=True)
if __name__=='__main__':run('gm64',load(Net()),4,512,6e-4,float(sys.argv[1]))
