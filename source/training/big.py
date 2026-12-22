import json,subprocess,sys,threading,time,os,chess
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';G=json.load(open('games2.json'))
src,out,T1,T2,LIM=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
def ucis(gi,p):
    mv=G[gi].split('|')[4];b=chess.Board();r=[]
    for i in range(0,p*2,2):
        f,t=A.index(mv[i]),A.index(mv[i+1]);m=chess.Move(f,t)
        if b.piece_type_at(f)==1 and t>>3 in(0,7):m=chess.Move(f,t,5)
        r.append(m.uci());b.push(m)
    return r
J=[json.loads(l) for l in open(src)];done=set()
if os.path.exists(out):done={tuple(json.loads(l)[:2]) for l in open(out)}
it=iter([d for d in J if (d[0],d[1]) not in done]);L=threading.Lock();t0=time.time();o=open(out,'a')
def run():
    p=subprocess.Popen(['native/sf_19/src/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1);c=lambda x:p.stdin.write(x+'\n');c('setoption name Hash value 128')
    def go(ms):
        c(f'go movetime {ms}');pv={}
        while True:
            l=p.stdout.readline().split()
            if l and l[0]=='bestmove':return l[1],list(pv.values())
            if 'multipv' in l and 'lowerbound' not in l and 'upperbound' not in l:
                i=l.index('score');v=int(l[i+2]);v=v if l[i+1]=='cp' else(3000 if v>0 else -3000);pv[l[l.index('multipv')+1]]=[l[l.index('pv')+1],v,int(l[l.index('depth')+1])]
    while time.time()-t0<LIM:
        with L:d=next(it,None)
        if d is None:break
        c('ucinewgame');c('position startpos moves '+' '.join(ucis(d[0],d[1])));c('setoption name MultiPV value 1');a,_=go(T1);c('setoption name MultiPV value 4');_,pv=go(T2)
        with L:o.write(json.dumps([d[0],d[1],d[2],pv,a])+'\n');o.flush()
    c('quit')
T=[threading.Thread(target=run) for _ in range(2)];[x.start() for x in T];[x.join() for x in T]
R=[json.loads(l) for l in open(out)];S={(d[0],d[1]):d for d in map(json.loads,open('s19L.jsonl'))};K=[d for d in R if (d[0],d[1]) in S]
print(len(R),'full strength match %.3f'%(sum(d[4][:4]==d[2] for d in K)/len(K)),'site engine same %.3f'%(sum(S[d[0],d[1]][4][:4]==d[2] for d in K)/len(K)),'depth',sum(d[3][0][2] for d in R if d[3])/len(R))
