import sys;from evf import *
def export(name,out):
    n=Net();n.load_state_dict(torch.load(name));q=[];h=[];
    for l in n.layers():
        W=l.weight.detach().numpy().reshape(l.weight.shape[0],-1);sc=np.abs(W).max(1)/127;sc[sc==0]=1;I=np.round(W/sc[:,None]).astype(np.int8);q.append(I.ravel());h+=[sc,l.bias.detach().numpy()];l.weight.data=torch.tensor(I*sc[:,None],dtype=torch.float32).view(l.weight.shape)
    np.concatenate(q).tofile(out+'8.bin');np.concatenate(h).astype('<f4').tofile(out+'32.bin');return n
if __name__=='__main__':print('8-bit version te',acc(export(sys.argv[1],sys.argv[2]),te))
