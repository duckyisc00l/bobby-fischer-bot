import json,collections,chess,random
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
old=json.load(open('games2.json'));N=json.load(open('bc/games.json'))['games']
enc=lambda u:A[chess.parse_square(u[:2])]+A[chess.parse_square(u[2:4])]
def same(a,b):
    n=0
    while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
    m=min(len(a),len(b));return n>=m-8 or n>=64 or (len(a)>60 and len(b)>60 and (a[-40:]in b or b[-40:] in a or a[30:70] in b))
O=[g.split('|') for g in old];nw=[];dup=0;kept=[]
for g in N:
    mv=''.join(enc(u) for _,u in g['moves'])
    if len(mv)<20:continue
    if any(same(mv,o[4]) for o in O) or any(same(mv,k[4]) for k in nw):dup+=1;continue
    w=g['fischerColor']=='white';opp=(g['black'] if w else g['white'])
    r={'1-0':1,'0-1':-1}.get(g.get('result',''),0)*(1 if w else -1);nw.append([opp.split()[-1] if ',' not in opp else opp.split(',')[0],g['date'][:4],str(r),'w' if w else 'b',mv,g['event']])
print('duplicates',dup,'new',len(nw));print(collections.Counter(x[1] for x in nw).most_common(12));print(collections.Counter(x[5] for x in nw).most_common(14));print([x[:4] for x in nw[:6]],N[0].get('result'))
json.dump(['|'.join(x[:5]) for x in nw],open('new.json','w'))
