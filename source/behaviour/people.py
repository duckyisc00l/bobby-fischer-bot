# everyone who played Fischer in the game records: how often they beat him, lost, drew, and when
import re,json,collections
def load():
    t=open('/home/claude/pgn/z/Fischer.pgn',encoding='latin-1').read();out=[]
    for blk in re.split(r'\n\s*\n(?=\[Event )','\n\n'+t.strip()):
        h=dict(re.findall(r'\[(\w+) "([^"]*)"\]',blk))
        if not h:continue
        s='w' if 'Fischer' in h['White'] else 'b';opp=(h['Black'] if s=='w' else h['White']).strip();r={'1-0':1,'0-1':-1,'1/2-1/2':0}[h['Result']]*(1 if s=='w' else -1)
        mv=re.sub(r'\{[^}]*\}|\d+\.+','',blk[blk.rindex(']')+1:]).split();out.append(dict(opp=opp,year=h['Date'][:4],res=r,side=s,event=h.get('Event',''),site=h.get('Site',''),date=h['Date'],round=h.get('Round',''),n=len(mv)-1,mv=' '.join(mv[:8])))
    return out
if __name__=='__main__':
    P=load();print(len(P));G=[x.split('|') for x in json.load(open('games2.json'))]
    print('shortest games:');[print('  ',p) for p in sorted(P,key=lambda p:p['n'])[:8]]
    for w in('Kalme','NN','Goldhamer','Kral','Pascual','Greenwald','Greenblatt','Sillars','Bennett','Rivera','Garcia','Sandrin','Beach','Hill','Green,','Smith','Cardoso'):
        for p in P:
            if p['opp'].startswith(w):print('  ',p['opp'],'|',p['date'],p['event'],p['site'],'round',p['round'],'|',{1:'Fischer won',0:'draw',-1:'Fischer lost'}[p['res']],p['side'],p['n'],'half moves')
    print(collections.Counter(p['event'] for p in P if p['year'] in('1970','1971')).most_common(20));print('bad years',[p for p in P if not p['year'].isdigit()])
