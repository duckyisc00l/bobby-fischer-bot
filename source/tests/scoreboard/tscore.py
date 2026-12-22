# counting people: numbers without gaps, a game sent twice, cheats, floods, many at once, and what the page's role may touch
import psycopg2,uuid,json,threading,random,chess
def con(role=None,ip='1.2.3.4'):
    d=psycopg2.connect(host='127.0.0.1',port=5544,user='postgres',dbname='postgres');d.autocommit=True;c=d.cursor()
    if ip:c.execute("select set_config('request.headers',%s,false)",(json.dumps({'cf-connecting-ip':ip}),))
    if role:c.execute('set role '+role)
    return c
S=con();S.execute('truncate score.players,score.games,score.calls;update score.totals set people=0,won=0,lost=0,drew=0,games=0')
def fin(c,k,side,how,mv,g=None):c.execute('select public.finish_game(%s,%s,%s,%s,%s)',(k,g or str(uuid.uuid4()),side,how,mv));return c.fetchone()[0]
def board(c,k=None,l='lost',a=None,n=5):c.execute('select public.scoreboard(%s,%s,%s,%s)',(k,l,a,n));return c.fetchone()[0]
FM='f2f3 e7e5 g2g4 d8h4';SCH='e2e4 e7e5 f1c4 b8c6 d1h5 g8f6 h5f7'
def long(n,seed=1):
    r=random.Random(seed);b=chess.Board();U=[]
    while len(U)<n:
        m=r.choice([m for m in b.legal_moves if not b.gives_check(m)] or list(b.legal_moves));b.push(m);U.append(m.uci())
        if b.is_game_over() or b.is_repetition(3):return long(n,seed+1000)
    return ' '.join(U)
old=lambda:S.execute("update score.games set at=at-interval '1 minute'")
a,b=str(uuid.uuid4()),str(uuid.uuid4());c=con('anon');ok=[]
def t(name,got,want):ok.append(got==want);print('ok  ' if got==want else 'BAD ',name,got if got!=want else '')
t('empty board',{k:board(c)[k] for k in('people','won','lost','drew','games','me','rows','more')},dict(people=0,won=0,lost=0,drew=0,games=0,me=None,rows=[],more=False))
t('White is mated: a loss',fin(c,a,'w','mate',FM),{'ok':True,'no':1});old()
t('Black mates: a win for the visitor with Black',fin(c,b,'b','mate',FM),{'ok':True,'no':2});old()
g=str(uuid.uuid4());t('White mates: a win',fin(c,a,'w','mate',SCH,g),{'ok':True,'no':1});t('the same game again counts once',fin(c,a,'w','mate',SCH,g),{'ok':True,'no':1});t("somebody else's game id",fin(c,b,'w','mate',SCH,g),{'ok':False,'why':'odd'});old()
t('gave up after 6 half moves',fin(c,a,'b','quit',long(6)),{'ok':True,'no':1});old();t('gave up after 5: too short',fin(c,a,'b','quit',long(5)),{'ok':False,'why':'end'})
t('Fischer resigns, his turn',fin(c,b,'b','resign',long(24)),{'ok':True,'no':2});old();t('resigns on my turn',fin(c,b,'w','resign',long(24)),{'ok':False,'why':'end'});t('resigns too early',fin(c,b,'b','resign',long(22)),{'ok':False,'why':'end'})
for n,x in(('mate that is none',('w','mate','e2e4 e7e5')),('draw that is none',('w','draw','e2e4 e7e5')),('illegal move',('w','mate','e2e5')),('gave up after the mate',('w','quit',SCH+' ')),('nonsense',('w','mate',"'; drop table score.players; --")),('empty',('w','mate','')),('wrong colour',('x','mate',FM)),('wrong word',('w','won',FM)),('no moves',('w','mate',None)),('very long',('w','quit','e2e4 '*2000))):r=fin(c,a,*x);t('refused: '+n,r['ok'],False)
t('a draw agreed too early',fin(c,b,'w','agreed',long(18)),{'ok':False,'why':'end'});t('a draw agreed after the mate',fin(c,b,'w','agreed',FM),{'ok':False,'why':'end'})
rep='g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8 g1f3 g8f6';t('draw by repetition',fin(c,b,'w','draw',rep),{'ok':True,'no':2});t('next game a second later',fin(c,b,'w','mate',FM),{'ok':False,'why':'busy'});old();k9=str(uuid.uuid4());t('a draw agreed after 20 half moves',fin(con('anon','7.7.7.7'),k9,'b','agreed',long(20)),{'ok':True,'no':3});S.execute('select result,how,moves is not null from score.games order by at desc limit 1');t('  written down as a draw, with its moves',S.fetchone(),(0,'agreed',True));S.execute("delete from score.games where player=3;delete from score.players where no=3;delete from score.calls;update score.totals set people=2,drew=1,games=6")
x=board(c,a);print('    ',json.dumps(x)[:420]);t('totals',[x[k] for k in('people','won','lost','drew','games')],[2,2,1,1,6]);t('me',x['me'],{'no':1,'won':1,'lost':2,'drew':0});t('list of losers',[(r['no'],r['times'],r['moves'],r['you']) for r in x['rows']],[(1,2,3,True)]);y=board(c,b,'won');t('list of winners, latest first',[(r['no'],r['times'],r['moves'],r['you']) for r in y['rows']],[(2,2,2,True),(1,1,4,False)])
for ip,n in(('2001:db8:1:2:aaaa::1',1),('2001:db8:1:2:bbbb:cccc::9',2),('2001:db8:1:3::1',1),('10.1.2.3',1),('10.1.2.4',1)):
    d=con('anon',ip);fin(d,str(uuid.uuid4()),'w','mate',FM);S.execute('select count(*) from score.calls group by who order by max(at) desc limit 1');t('address '+ip,S.fetchone()[0],n)
S.execute('delete from score.games where player>2;delete from score.players where no>2;delete from score.calls;update score.totals set people=2,lost=1,games=6')
t('no keys in the answer',a in json.dumps(x) or b in json.dumps(x),False)
# many at once
err=[]
def many(i):
    try:
        d=con('anon','10.0.%d.%d'%(i%7,i%30))
        for _ in range(6):r=fin(d,str(uuid.uuid4()),'w','mate',FM);assert r['ok'],r
    except Exception as e:err.append(repr(e)[:200])
T=[threading.Thread(target=many,args=(i,)) for i in range(24)];[q.start() for q in T];[q.join() for q in T];S.execute('select count(*),min(no),max(no) from score.players');t('144 people at once: numbers without gaps',(S.fetchone(),err),((146,1,146),[]));x=board(c);t('totals still right',[x[k] for k in('people','won','lost','games')],[146,2,145,150])
# every page of the list, nobody twice, nobody missing
seen=[];q=None
while True:
    x=board(c,None,'lost',q,20);seen+=[r['no'] for r in x['rows']]
    if not x['more']:break
    q=x['rows'][-1]['at']
t('paging through all losers',(len(seen),len(set(seen))),(145,145))
# floods
d=con('anon','9.9.9.9');R=[fin(d,str(uuid.uuid4()),'w','mate',FM) for _ in range(104)];t('one address, 104 games in a row',sum(r['ok'] for r in R),100)
d=con('anon','8.8.8.8');R=[fin(d,str(uuid.uuid4()),'b','mate',FM) for _ in range(13)];t('one address, 13 winners in a row',sum(r['ok'] for r in R),10)
for sql in('select * from score.players','select * from score.salt','insert into score.totals default values','select score.replay(array[\'e2e4\'])','select * from score.calls','truncate score.games'):
    try:c.execute(sql);t('anon must not: '+sql,'allowed','refused')
    except psycopg2.Error as e:t('anon must not: '+sql,'refused','refused')
S.execute('select who from score.calls limit 1');print('     address as kept:',S.fetchone()[0]);S.execute("select count(*),count(moves) from score.games");print('     games, and those with their moves kept:',S.fetchone())
print('ALL OK' if all(ok) else 'PROBLEMS',len(ok))
