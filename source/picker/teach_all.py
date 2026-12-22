# the pickers that go on the website: big.json (both networks) and small.json (until the big network has arrived)
import sys;sys.path.insert(0,'port');from final import *;from export_trees import pack
import subprocess
def out(src,path,seeds):
    D=Data(src);ix=np.arange(D.n);P=teach(D,ix,seeds);J=dict(w=[float('%.6g'%x) for x in P['w']],li=D.li,a=float(P['a']),b=float(P['b']),trees=pack([t.model_to_string() for t in P['T']]));s=json.dumps(J,separators=(',',':'));open(path,'w').write(s);sc=choose(P,D,ix);print(path,'%.0f KB'%(len(s)/1e3),'lessons',D.n);return D,sc
if __name__=='__main__':
    D=Data('ft/less');tr=np.where(~D.te)[0];tt=np.where(D.te)[0];P=teach(D,tr,(0,));R,_=whole(D,tt,choose(P,D,tt),te);report('before the big network has arrived',R)
    out('ft/less','small.json',(0,));D,sc=out('ft/les','big.json',(0,1));a=0;C=[]
    for i in range(D.n):n=D.m[i,2];C.append([int(D.m[i,0]),int(D.m[i,1]),D.c[i][int(np.argmax(sc[a:a+n]))],float(sc[a:a+n].max())]);a+=n
    json.dump(C[::40],open('pick_check.json','w'));print({k:round(w,3) for k,w in zip(LIN,json.load(open('big.json'))['w'])})
