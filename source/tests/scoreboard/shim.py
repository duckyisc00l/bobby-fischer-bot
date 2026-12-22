# a stand-in for Supabase on this machine: same address scheme, but it calls the private test database
import json,psycopg2,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
L=threading.local()
class H(BaseHTTPRequestHandler):
    def head(s,c):s.send_response(c);s.send_header('Access-Control-Allow-Origin','*');s.send_header('Access-Control-Allow-Headers','apikey,content-type');s.send_header('Content-Type','application/json');s.end_headers()
    def do_OPTIONS(s):s.head(200)
    def do_POST(s):
        d=json.loads(s.rfile.read(int(s.headers['Content-Length'])));f=s.path.split('/')[-1];con=psycopg2.connect(host='127.0.0.1',port=5544,user='postgres',dbname='postgres');con.autocommit=True;c=con.cursor()
        try:
            assert s.headers['apikey'].startswith('sb_publishable_');assert f in('finish_game','scoreboard') and set(d)<=({'p_key','p_game','p_side','p_how','p_moves'} if f=='finish_game' else {'p_key','p_list','p_after','p_many'}),d
            c.execute("select set_config('request.headers',%s,false)",(json.dumps({'cf-connecting-ip':s.headers.get('X-Test-IP','127.0.0.1')}),));c.execute('set role anon');c.execute('select public.%s(%s)'%(f,','.join(k+'=>%s' for k in d)),list(d.values()));r=json.dumps(c.fetchone()[0]);s.head(200);s.wfile.write(r.encode());print(f,{k:v for k,v in d.items() if k!='p_key'} if f=='finish_game' else '','->',r[:90] if f=='finish_game' else '',flush=True)
        except Exception as e:s.head(404);s.wfile.write(b'{}');print('ERROR',repr(e)[:200],flush=True)
        finally:con.close()
    def log_message(s,*a):pass
ThreadingHTTPServer(('127.0.0.1',8125),H).serve_forever()
