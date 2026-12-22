# Tests worker.js, nets.js, page.js and cut.py in a real browser (Chromium), with a web server of its own on 127.0.0.1:8141
# that can cut off, stall or lose files. usage: test_worker.py [names of tests]    first: node test_node.js (writes the right answers)
# Most tests use the small T1 network (leela.bin, 20 MB) as the "big" one, to be quick; "real" uses the real one (big4.bin, 98 MB).
import sys, os, re, time, json, threading, shutil, http.server, urllib.parse
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE); T = HERE + 'tmp/'; W = '/home/claude/w/'
from cut import build; from playwright.sync_api import sync_playwright
U = 'http://127.0.0.1:8141/'; LOG = []; FAULT = {}; SPEED = {}; AUTO = {}   # FAULT: file -> what goes wrong with its next requests; SPEED: file -> bytes per second

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, *a): pass
    def do_GET(s):
        path, _, query = s.path.partition('?'); name = path.rsplit('/', 1)[1]
        if path in ('/auto', '/done'):   # for test_memory.py: a page that starts by itself, and its report
            if path == '/done': AUTO['done'] = json.loads(urllib.parse.unquote(query))
            b = open(HERE + 'test.html', 'rb').read() + AUTO['page'] if path == '/auto' else b''; s.send_response(200); s.send_header('Content-Type', 'text/html'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b); return
        file = HERE + (name or 'test.html') if path in ('/', '/page.js') else T + 'net/' + name if path.startswith('/net/') else (W if name in ('t.bin', 'lt.bin', 'bt.bin') else T) + name if path.startswith('/ref/') else ''
        name = re.sub(r'-[0-9a-f]{10}(?=[-.])', '', name)   # without the hash, for FAULT, SPEED and LOG
        wrong = FAULT[name].pop(0) if path.startswith('/net/') and FAULT.get(name) else ''; e = dict(name=name, at=time.time(), sent=0, whole=False, fresh='no-cache' in s.headers.get('Cache-Control', ''))
        if path.startswith('/net/'): LOG.append(e)
        if wrong == '404' or not os.path.isfile(file): s.send_response(404); s.send_header('Content-Length', '0'); s.end_headers(); return
        b = open(file, 'rb').read()
        if name == 'worker.js': b = b.replace(b"importScripts(", CHANGE.get(query, b'') + b"importScripts(", 1); b = b.replace(b'STALL = 30000', b'STALL = 1500') if query == 'stall' else b.replace(b'l = big(p)', b'l = (' + b', '.join([b'big(p)'] * 8) + b')') if query == 'slowbig' else b.replace(b'l = big(p)', b'l = null.x') if query == 'trap' else re.sub(rb'("leela".*?"sizes":\[)', rb'\g<1>5000000000,', b) if query == 'huge' else b
        if name == 'big-r.wasm' and 'plain' in FAULT: b = b[:-1000] + b'\xff' * 1000   # a kernel this browser can't compile
        s.send_response(200); s.send_header('Content-Type', {'html': 'text/html', 'js': 'text/javascript', 'wasm': 'application/wasm'}.get(file.rsplit('.', 1)[1], 'application/octet-stream')); s.send_header('Content-Length', str(len(b))); s.send_header('Cache-Control', 'no-store'); s.end_headers()
        end = int(wrong.split()[1]) if wrong else len(b); v = SPEED.get(name)
        try:
            for i in range(0, end, 65536):
                s.wfile.write(b[i:min(i + 65536, end)]); e['sent'] = min(i + 65536, end)
                if v: time.sleep(65536 / v)
            if wrong.startswith('hang'): time.sleep(8)
            if wrong: s.close_connection = True; s.connection.close()
            e['whole'] = not wrong
        except OSError: s.close_connection = True
CHANGE = {   # put in front of worker.js: browsers without storage, or with storage that never answers
    'nostorage': b"Object.defineProperty(self, 'caches', { get() { throw new DOMException('no', 'SecurityError') } });\n",
    'silent': b"CacheStorage.prototype.open = CacheStorage.prototype.keys = () => new Promise(() => {});\n"}
class Server(http.server.ThreadingHTTPServer): daemon_threads = True; request_queue_size = 64

MAIA = dict(name='maia', file=W + 'maia3.bin', wasm=[W + 'nets.wasm']); QUICK = [MAIA, dict(name='leela', file=W + 'leela.bin', wasm=[W + 'nets.wasm'])]
REAL = [MAIA, dict(name='big', file=W + 'big4.bin', wasm=[W + 'big-r.wasm', W + 'big.wasm'])]
TESTS = {}; bad = 0
def test(f): TESTS[f.__name__] = f; return f
def check(what, ok, more=''):
    global bad; bad += not ok; print('  ', 'ok  ' if ok else 'FAIL', what, more, flush=True)
def visit(cx, query=None, wait='over()', clear=True, timeout=60):
    if clear: LOG.clear()
    p = cx.new_page(); p.set_default_timeout(timeout * 1000); p.goto(U)
    if query is not None: p.evaluate(f'raw({json.dumps(query)})'); p.wait_for_function(wait)
    return p
def got(ext='.bin'): return [e['name'] for e in list(LOG) if e['name'].endswith(ext)]
M = [f'maia-{i}.bin' for i in range(5)]; B = [f'leela-{i}.bin' for i in range(5)]
ONE, BOTH = {'ready': 1, 'only': 'maia'}, {'ready': 1}
stores = "(async()=>{const r={};for(const k of await caches.keys())r[k.replace(/-[0-9a-f]{10}$/,'')]=(await(await caches.open(k)).keys()).map(q=>q.url.replace(/.*[/]|-[0-9a-f]{10}(?=-)/g,'')).sort();return r})()"

@test
def first_visit(cx):
    for f in B: SPEED[f] = 9e6
    p = visit(cx, '?v=1', 'one()'); early = p.evaluate('compare(3, 7)'); loading = p.evaluate("[both(), percent('leela').slice(-1)[0]]"); check('answers with Maia alone while the big one is loading', early['m'] == 3 == early['m with l null'] and not loading[0], f'{early} big one at {loading[1]}%')
    p.wait_for_function('over()'); check('messages', p.evaluate('news()') == [ONE, BOTH], p.evaluate('news()')); q = [p.evaluate(f"percent('{n}')") for n in ('maia', 'leela')]
    check('progress goes up from 0 to 99, for each', all(x == sorted(set(x)) and x[0] == 0 and x[-1] == 99 for x in q), [f'{x[0]}..{x[-1]} in {len(x)} steps' for x in q]); check('every part fetched once, in order', got() == M + B)
    r = p.evaluate(f'compare({COUNT}, {80 // COUNT})'); check('both networks give exactly what Node gives', r['m'] == r['l'] == r['m first, then l'] == r['sent'], r)
    check('everything is stored', p.evaluate(stores) == {'fischer-net-maia': M, 'fischer-net-leela': B}); p.close(); SPEED.clear()
    p = visit(cx, '?v=1'); r = p.evaluate('compare(3, 11)'); check('second visit: no request for weights', got() == [], [e['name'] for e in LOG]); check('... and the same answers, progress only from the device', r['m'] == r['l'] == 3 and p.evaluate('news()') == [ONE, BOTH] and p.evaluate("L.every(d => !('p' in d) || d.stored)"), r)
@test
def real(cx):   # the real big network, with parts of the normal size
    size = os.path.getsize(W + 'big4.bin'); mb = size / 1e6; N = [f'big-{i}.bin' for i in range(-(-size // 12_000_000))]; Q = ['maia-0.bin', 'maia-1.bin']
    use = lambda p, k: p.evaluate(f"void (SET = ['bt.bin', '{k}.out'])"); SPEED.update({f: 4e7 for f in N}); p = visit(cx, '?v=1', 'one()'); use(p, 'big-r'); a = p.evaluate('compare(2, 1)'); check('Maia alone answers while the big one is loading', a['m'] == a['m with l null'] == 2, a)
    p.wait_for_function('over()'); check(f'{len(N)} parts, {mb:.1f} MB; both ready', p.evaluate('news()') == [{'ready': 1, 'only': 'maia'}, BOTH] and got() == Q + N, p.evaluate('news()')); check('the relaxed SIMD kernel is used', 'big-r.wasm' in got('.wasm') and 'big.wasm' not in got('.wasm'), got('.wasm'))
    r = p.evaluate('compare(6, 1)'); check('both networks give exactly what Node gives', r['m'] == r['l'] == r['m first, then l'] == 6, r); p.close(); SPEED.clear()
    p = visit(cx, '?v=1'); use(p, 'big-r'); r = p.evaluate('compare(2, 3)'); check('second visit: no request for weights', got() == [], 'both ready after %.1f s, requests: %s' % (p.evaluate('L.find(d => d.ready && !d.only).at / 1000'), [e['name'] for e in LOG])); check('... and the same answers', r['m'] == r['l'] == 2, r); p.close()
    p = visit(cx); p.evaluate(f"(async () => {{ for (const k of await caches.keys()) if (k.includes('-big-')) {{ const c = await caches.open(k); for (const q of await c.keys()) if (/-[{len(N) - 2}{len(N) - 1}].bin$/.test(q.url)) await c.delete(q) }} }})()"); p.close()
    FAULT['plain'] = 1; p = visit(cx, '?v=1'); use(p, 'big'); r = p.evaluate('compare(2, 2)'); check('without relaxed SIMD: the plain kernel; two missing parts: only those fetched', got('.wasm') == ['nets.wasm', 'big-r.wasm', 'big.wasm'] and got() == N[-2:], got('')[2:]); check('... and exactly the plain answers', r['m'] == r['l'] == 2, r)
@test
def broken_connection(cx):
    FAULT.update({'leela-1.bin': ['cut 1000000'], 'maia-2.bin': ['cut 70000', 'cut 0']}); p = visit(cx, '?v=1'); r = p.evaluate('compare(3, 5)')
    check('parts that break off are fetched again', p.evaluate('news()') == [ONE, BOTH] and got() == M[:2] + [M[2]] * 3 + M[3:] + B[:1] + [B[1]] * 2 + B[2:], got()); check('answers', r['m'] == r['l'] == 3); check('progress never goes back', all(x == sorted(set(x)) for x in (p.evaluate(f"percent('{n}')") for n in ('maia', 'leela'))))
@test
def visit_broken_off(cx):
    SPEED['leela-2.bin'] = 5e5; p = visit(cx, '?v=1', "L.some(d => d.name === 'leela' && d.p > 49)"); before = p.evaluate(stores); p.close(); SPEED.clear(); half = [e for e in LOG if e['name'] == B[2]][0]
    check('page closed in the middle of the third part', B[1] in before['fischer-net-leela'] and B[2] not in before['fischer-net-leela'], f"{half['sent']} bytes of it sent")
    p = visit(cx, '?v=1'); r = p.evaluate('compare(3, 5)'); check('the next visit fetches only what is missing', got() == B[2:], got()); check('answers', r['m'] == r['l'] == 3); n = p.evaluate("L.filter(d => d.name === 'leela' && 'p' in d && !d.stored)[0].p"); check('downloading goes on where it was', n >= 48, n)
@test
def big_part_missing(cx):
    FAULT['leela-2.bin'] = ['404'] * 3; p = visit(cx, '?v=1'); n = p.evaluate('news()'); check('gives up on the big network only', n[0] == ONE and n[1].get('lost') == 'leela' and n[1]['only'] == 'maia' and len(n) == 2, n)
    t = [e['at'] for e in LOG if e['name'] == B[2]]; check('after three tries', len(t) == 3 and got() == M + B[:2] + [B[2]] * 3, 'waits %.1f s, %.1f s' % (t[1] - t[0], t[2] - t[1])); r = p.evaluate('compare(3, 5)'); check('Maia alone answers', r['m'] == r['m with l null'] == 3); p.close()
    p = visit(cx, '?v=1'); check('next visit, with the file back: only the rest is fetched, both answer', got() == B[2:] and p.evaluate('news()') == [ONE, BOTH], got())
@test
def all_missing(cx):
    for f in M + B: FAULT[f] = ['404'] * 3
    p = visit(cx, '?v=1'); n = p.evaluate('news()'); check('weights missing: bad, and nothing else', len(n) == 1 and n[0].get('bad') == 1, n); check('the big one was not even tried', got() == [M[0]] * 3); p.close(); FAULT.clear()
    FAULT['nets.wasm'] = ['404'] * 3; p = visit(cx, '?v=1'); n = p.evaluate('news()'); check('kernel missing: bad before any weights are fetched', len(n) == 1 and n[0].get('bad') == 1 and got() == [], n); p.close()
    FAULT['nets.js'] = ['404']; p = visit(cx); p.evaluate("window.S = []; window.brain = startNets('net/worker.js?v=1', b => S.push(b.ready))"); p.wait_for_function('S.length > 0'); check('nets.js missing: the page side notices', p.evaluate("(async () => [brain.ready, await brain.ask(null, null)])()") == [False, {'m': None, 'l': None}])
@test
def new_version(cx):   # somebody is downloading while a new version is published
    SPEED['leela-2.bin'] = 1e6; p = visit(cx, '?v=1', "L.some(d => d.name === 'leela' && d.p > 49)"); before = [f for f in os.listdir(T + 'net') if f.startswith('leela-')]; other = dict(name='leela', file=T + 'other.bin', wasm=[W + 'nets.wasm']); b = bytearray(open(W + 'leela.bin', 'rb').read()); b[-1] ^= 1; open(T + 'other.bin', 'wb').write(b)
    build(T + 'net', [MAIA, other], 5_000_000); os.remove(T + 'other.bin'); after = [f for f in os.listdir(T + 'net') if f.startswith('leela-')]; check('the old parts are gone from the folder, the new ones have other names', len(after) == 5 and not set(before) & set(after)); SPEED.clear()
    p.wait_for_function('over()'); n = p.evaluate('news()'); check('the old visitor stays with Maia, no mixture', n[-1].get('lost') == 'leela' and p.evaluate('compare(1, 1)')['m'] == 1, n[-1]); p.close()
    p = visit(cx, '?v=2'); check('the next visit gets the new version, Maia from storage', p.evaluate('news()') == [ONE, BOTH] and got() == B and len(p.evaluate('caches.keys()')) == 2, got())
@test
def no_storage(cx):
    for q in ('?nostorage', '?silent'):
        for k in (1, 2): p = visit(cx, q); r = p.evaluate('compare(2, 5)'); check(f'{q[1:]}, visit {k}: works, everything is downloaded', p.evaluate('news()') == [ONE, BOTH] and got() == M + B and r['m'] == r['l'] == 2, 'both ready after %.1f s' % p.evaluate('L.find(d => d.ready && !d.only).at / 1000')); p.close()
@test
def storage_full(cx):
    p = cx.new_page(); p.goto(U); c = cx.new_cdp_session(p); c.send('Storage.overrideQuotaForOrigin', {'origin': U[:-1], 'quotaSize': 12_000_000}); p.close()
    p = cx.new_page(); p.goto(U); c = cx.new_cdp_session(p); c.send('Storage.overrideQuotaForOrigin', {'origin': U[:-1], 'quotaSize': 12_000_000}); LOG.clear(); p.evaluate("raw('?v=1')"); p.wait_for_function('over()')
    r = p.evaluate('compare(2, 5)'); s = p.evaluate(stores); check('works without the space', p.evaluate('news()') == [ONE, BOTH] and got() == M + B and r['m'] == r['l'] == 2, s); f = [e['fresh'] for e in LOG if e['name'].endswith('.bin')]
    check('one refused part, then no more attempts', f == sorted(f, reverse=True) and 0 < sum(f) < 6 and len(s['fischer-net-maia']) == sum(f) - 2, f"{sum(f)} parts fetched for storing")
@test
def no_memory(cx):
    p = visit(cx, '?huge'); n = p.evaluate('news()'); check('5 GB refused: Maia alone, nothing of the big one fetched', n[0] == ONE and n[1].get('lost') == 'leela' and got() == M, n); r = p.evaluate('compare(2, 5)'); check('Maia alone answers', r['m'] == r['m with l null'] == 2)
@test
def old_and_damaged(cx):
    p = visit(cx); v = [n['v'] for n in json.loads(re.search(r'NETS = (\[.*\]);', open(T + 'net/worker.js').read())[1])]
    p.evaluate("(async v => { await caches.open('fischer-net-7323b4190a'); await caches.open('fischer-net-leela-0000000000'); await caches.open('something-else'); const c = await caches.open('fischer-net-leela-' + v[1]); await c.put(`/net/leela-${v[1]}-0.bin`, new Response(new Uint8Array(1234))); await c.put(`/net/leela-${v[1]}-1.bin`, new Response(new Uint8Array(6e6))) })(%s)" % json.dumps(v))
    p.evaluate("raw('?v=1')"); p.wait_for_function('over()'); r = p.evaluate('compare(2, 5)'); check('old stores deleted, others left alone', sorted(p.evaluate('caches.keys()')) == sorted(['something-else', 'fischer-net-maia-' + v[0], 'fischer-net-leela-' + v[1]]))
    check('stored parts of the wrong length are fetched again', got() == M + B and r['l'] == 2); p.close(); p = visit(cx, '?v=1'); check('... and replaced', got() == [] and p.evaluate('compare(1, 1)')['l'] == 1)
@test
def stall(cx):
    FAULT['leela-1.bin'] = ['hang 800000']; p = visit(cx, '?stall'); t = [e['at'] for e in LOG if e['name'] == B[1]]; check('a silent server is given up and asked again', p.evaluate('news()') == [ONE, BOTH] and len(t) == 2, 'after %.1f s (limit set to 1.5 s for the test, plus 1 s pause)' % (t[1] - t[0]))
@test
def breakdown(cx):
    p = visit(cx, '?trap'); r = p.evaluate('compare(1, 1)'); check('the big one breaks down while computing: its answer is null', r['m'] == 1 and r['l'] == 0 and p.evaluate('news()') == [ONE, BOTH], r); r = p.evaluate('compare(2, 3)'); check('... and Maia goes on alone', r['m'] == r['m with l null'] == 2, r)
@test
def page_side(cx):
    start = "window.S = []; window.brain = startNets('net/worker.js?v=1', b => S.push([b.ready, b.loading && b.loading.name + b.loading.p]))"; ask = "(async (i, ms) => { const [t, p] = await input(i), from = performance.now(), a = await brain.ask(t, p, ms); return [same(a.m, R.m, i), same(a.l, R.l, i), Math.round(performance.now() - from)] })"
    for f in B: SPEED[f] = 3e6
    p = visit(cx); p.evaluate('input(0)'); a = p.evaluate('{' + start + ';' + ask + '(0, 1500)}'); check('asked before anything is there: answers at once with nothing', a[:2] == [False, False], a); p.wait_for_function("brain.ready === 'maia' && brain.loading"); a = p.evaluate(ask + '(1, 9000)'); check('Maia alone', a[:2] == [True, False], a)
    p.close(); p = visit(cx); p.evaluate(start); p.wait_for_function("brain.ready === 'maia' && brain.loading"); check('left normally: the next visit loads the big one again', 'small' not in p.evaluate("performance.getEntriesByType('resource').map(e => e.name).join()"))
    def die():                       # ends the page the way Safari does: without a goodbye
        try:
            with p.expect_event('crash', timeout=5000):
                try: p.goto('chrome://crash')
                except Exception: pass
            return True
        except Exception: return False
    gone = die(); p.close(); p = visit(cx); p.evaluate(start); p.wait_for_function("brain.ready === 'maia' && brain.loading"); check('page killed once while loading: the next visit tries again', gone and p.evaluate("localStorage.getItem('fischer-net-died')").startswith('1 '), f'really killed: {gone}')
    gone = die(); LOG.clear()
    p.close(); SPEED.clear(); p = visit(cx); p.evaluate(start); p.wait_for_function("brain.ready === 'maia' && S.length > 1"); p.wait_for_timeout(1500); check('killed twice: the next visit leaves the big one out', gone and p.evaluate('brain.lost') == 'device' and p.evaluate('brain.ready') == 'maia', f'really killed: {gone}')
    a = p.evaluate(ask + '(2, 9000)'); check('... and Maia answers', a[:2] == [True, False], a); p.evaluate("localStorage.setItem('fischer-net-died', '2 ' + (Date.now() - 4 * 864e5))"); p.close()
    p = visit(cx); p.evaluate(start.replace('?v=1', '?slowbig')); p.wait_for_function("brain.ready === 'both'"); a = p.evaluate(ask + '(3, 9000)'); check('four days later it is tried again; both answer', a[:2] == [True, True], a)
    m = p.evaluate("(async () => { const [t] = await input(4), a = performance.now(); await brain.ask(t, null, 9e3); return performance.now() - a })()"); a = p.evaluate(ask + f'(5, {int(m + 250)})'); check('time is up between the two answers: Maia only', a[:2] == [True, False], a); p.wait_for_timeout(1500)
    b = [p.evaluate(ask + f'({i}, {ms})') for i, ms in ((6, int(m + 250)), (7, 9000))]; check('too slow twice: from then on Maia answers alone, without waiting', b[0][:2] == [True, False] == b[1][:2] and b[1][2] < b[0][2] + 900, b); p.wait_for_timeout(5200); check('note about loading is gone', p.evaluate("localStorage.getItem('fischer-net-trying')") is None)
    p.close(); FAULT.update({f: ['404'] * 3 for f in M}); cx.clear_cookies(); p = visit(cx); p.evaluate("(async()=>{for(const k of await caches.keys())await caches.delete(k)})()"); p.evaluate(start); p.wait_for_function('S.length > 0'); a = p.evaluate(ask + '(0, 1500)'); check('nothing can be loaded: asks are answered at once with nothing', a[:2] == [False, False] and a[2] < 500 and p.evaluate('brain.ready') is False, a)

if __name__ == '__main__':
    COUNT = int(next((a for a in sys.argv[1:] if a.isdigit()), 20)); srv = Server(('127.0.0.1', 8141), Handler); threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(); print('Chromium', br.version)
        for name in [a for a in sys.argv[1:] if not a.isdigit()] or TESTS:
            print(name); FAULT.clear(); SPEED.clear(); build(T + 'net', *((REAL,) if name == 'real' else (QUICK, 5_000_000))); cx = br.new_context(); t = time.time(); errors = []; cx.on('weberror', lambda e: errors.append(str(e.error)[:200]))
            try: TESTS[name](cx)
            except Exception as e: check('ran to the end', False, repr(e)[:300])
            check('no page errors', not errors, errors or '(%.0f s)' % (time.time() - t)); cx.close()
        br.close()
    srv.shutdown(); srv.server_close(); print('FAILED: %d' % bad if bad else 'ALL OK'); sys.exit(bad > 0)
