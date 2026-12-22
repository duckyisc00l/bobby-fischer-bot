import sys;from evf import *;import copy
torch.set_num_threads(2)
def tune(sd,gs,ep,lr,l2=0.,seed=0,both=False,cb=None):
    net=Net();net.load_state_dict(sd);net=net.to(memory_format=torch.channels_last);ref=[p.detach().clone() for p in net.parameters()]
    i,s=rows(gs,6);R=np.random.RandomState(seed);opt=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=0);T=ep*(len(i)//256);k=0
    for e in range(ep):
        o=R.permutation(len(i))
        for a in range(0,len(i)-255,256):
            q=np.sort(o[a:a+256])
            for g in opt.param_groups:g['lr']=lr*min(1,(k+1)/20)*(1-k/T)
            x=planes(FS,FM,s[q],i[q]).to(memory_format=torch.channels_last);y=torch.from_numpy(FM[i[q],0].astype(np.int64))
            with torch.autocast('cpu',dtype=torch.bfloat16):out=net(x)
            l=F.cross_entropy(out.float(),y)
            opt.zero_grad();l.backward()
            if l2:
                for p,r in zip(net.parameters(),ref):p.grad.add_(p.detach()-r,alpha=l2)
            opt.step();k+=1
        if cb:cb(e,net)
    return net
if __name__=='__main__':
    sd=torch.load('ft/'+sys.argv[1]+'.pt');n=Net();n.load_state_dict(sd);print('base',acc(n,dv))
    for ep,lr in((2,5e-5),(2,1.5e-4),(4,1.5e-4),(3,4e-4)):
        n=tune(sd,tr,ep,lr);print(ep,lr,'dv %.4f %.4f'%acc(n,dv)[:2],flush=True)
