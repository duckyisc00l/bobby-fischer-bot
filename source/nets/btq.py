# the squashed network on every decision of the 165 test games
from unpack import *;from btrun import *
LM=legal();real=json.load(open('ft/real.json'));B=pickle.load(open('ft/p_btall.pkl','rb'));m=load_packed(sys.argv[1]);ks=[k for k,(g,p) in enumerate(KEYS) if g in te];o=run(m,ks,LM);Q=dict(zip(ks,o));pickle.dump(Q,open(sys.argv[2],'wb'))
print('all test decisions: original',score([B[k] for k in ks],ks,LM,real),'squashed',score(o,ks,LM,real),flush=True)
