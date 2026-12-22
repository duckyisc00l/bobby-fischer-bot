# hands both networks' views to the lesson builder: python3 probs.py OUT.jsonl [small]   (small: the page before the big network has arrived)
from allp import *
LM=legal();B=pickle.load(open(os.environ.get('BIG','ft/p_bt.pkl'),'rb'));M=pickle.load(open('ft/p_maia.pkl','rb'));sm=len(sys.argv)>2;f=open(sys.argv[1],'w');n=0
for k,(g,p) in enumerate(KEYS):
    if not sm and k not in B:continue
    b=M[k] if sm else B[k];r=lambda v:{u:float('%.4g'%x) for u,x in zip(LM[k],v)};f.write(json.dumps([g,p,r(b),r(M[k])],separators=(',',':'))+'\n');n+=1
print('positions',n)
