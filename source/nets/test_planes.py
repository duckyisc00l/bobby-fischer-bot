# Checks planes.js. usage: test_planes.py [Fischer positions per game] [made-up games of each kind]
# 1. leelaPlanes() equals the Python reference planes() (net.py), on Fischer's games (FS, FM, Fst) and on made-up games
#    full of rare events: underpromotions, en passant, rooks taken at home, long shuffling without captures.
# 2. the reference itself against Leela's own rules, with an encoder written from the C++ code (encoder.cc, position.cc, board.cc).
import sys, os, json, random, subprocess, collections
sys.dont_write_bytecode = True; sys.path.insert(0, '/home/claude'); os.chdir('/home/claude')
from evf import *; import prep, chess
torch.set_num_threads(1); HERE = '/home/claude/port/'; T = HERE + 'tmp/'; os.makedirs(T, exist_ok=True); rng = random.Random(5)
PER, MADE = (int(x) for x in (sys.argv[1:] + ['3', '40'][len(sys.argv) - 1:]))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'; CORNER = {0: 4, 7: 4, 56: 60, 63: 60}

def fischer(g):   # the moves of game g, decoded as prep.py does
    mv = g.split('|')[4]; b = chess.Board()
    for i in range(0, len(mv), 2):
        f, t = A.index(mv[i]), A.index(mv[i + 1]); m = chess.Move(f, t, 5 if b.piece_type_at(f) == 1 and t >> 3 in (0, 7) else None)
        if m not in b.legal_moves: break
        b.push(m)
    return b.move_stack

def wild(b, m):   # weights for random moves: a taste for the rare ones
    p = b.piece_type_at(m.from_square)
    if m.promotion: return 40
    if len(b.move_stack) > 1 and (m.from_square, m.to_square) == (b.move_stack[-2].to_square, b.move_stack[-2].from_square): return 12  # straight back again
    if b.is_capture(m): return 30 if m.to_square in CORNER else 6 if b.is_en_passant(m) else .7
    return 25 if b.is_castling(m) else 3 if p in (4, 6) else 2 if p == 1 and len(b.piece_map()) < 16 else 1
def corners(b, m):  # kings and rooks stay at home and get visitors
    p = b.piece_type_at(m.from_square); return 500 if m.to_square in CORNER and b.is_capture(m) else 60 if b.is_en_passant(m) else .02 if p in (4, 6) else .3 if b.is_capture(m) and p != 1 else 1
def shuffle(b, m):  # after a while no captures and no pawn moves, for hundreds of plies
    return 1 if len(b.move_stack) < 24 else 1e-4 if b.is_capture(m) or b.piece_type_at(m.from_square) == 1 else 1
def madeup(w, lo, hi):
    b = chess.Board()
    for _ in range(rng.randrange(lo, hi)):
        L = list(b.legal_moves)
        if not L: break
        b.push(rng.choices(L, [w(b, m) for m in L])[0])
    return b.move_stack

def run(name, games, S, M, start, pos):
    json.dump(dict(games=[[m.uci() for m in g] for g in games], pos=pos), open(T + 'pos.json', 'w'))
    subprocess.run(['node', HERE + 'test_planes.js', T + 'pos.json', T + 'planes.bin'], check=True)
    J = np.fromfile(T + 'planes.bin', np.uint8).reshape(-1, 7168); s = np.array([start[g] for g, _ in pos]); i = s + np.array([p for _, p in pos]); bad = []; C = collections.Counter()
    for k in range(0, len(i), 512):
        R = planes(S, M, s[k:k + 512], i[k:k + 512]).flatten(1).numpy(); bad += [k + int(x) for x in np.nonzero((R != J[k:k + 512]).any(1))[0]]
        rep = R.reshape(-1, 112, 64)[:, 12:104:13, 0]; C['repeated now'] += int((rep[:, 0] > 0).sum()); C['repetition within the last 8'] += int(rep.any(1).sum())
    f = M[i, 1] & 15; r50 = M[i, 2]; p = i - s
    C.update({'black to move': int((p & 1).sum()), 'fewer than 8 plies': int((p < 8).sum()), 'clock 20+': int((r50 >= 20).sum()), 'clock 50+': int((r50 >= 50).sum()), 'clock 100+': int((r50 >= 100).sum()), 'highest clock': int(r50.max()),
              'all castling rights': int((f == 15).sum()), 'none': int((f == 0).sum()), 'some': int(((f > 0) & (f < 15)).sum())})
    for g, q in pos:
        mv = games[g][:q]; b = {m.from_square for m in mv}; t = {m.to_square for m in mv}; C['rook taken at home, king unmoved'] += any(c in t and c not in b and k not in b for c, k in CORNER.items())
        C['after an underpromotion'] += any(m.promotion and m.promotion < 5 for m in mv); B = chess.Board(); ep = 0
        for m in mv: ep |= B.is_en_passant(m); B.push(m)
        C['after an en passant capture'] += ep
    print(f'{name}: {len(pos)} positions from {len({g for g, _ in pos})} games, DIFFERENT: {len(bad)}', dict(C), flush=True)
    for k in bad[:3]: g, q = pos[k]; print('   e.g. game', g, 'ply', q)
    os.remove(T + 'planes.bin'); os.remove(T + 'pos.json'); return len(bad)

# ---- 2: Leela's own rules. A position counts as repeated only if castling rights and a possible en passant capture are the same too ----
def leela(moves):
    b = chess.Board(); P = []
    for m in moves + [None]:
        ep = b.ep_square; ep = ep if ep is not None and b.attackers_mask(b.turn, ep) & b.pawns & b.occupied_co[b.turn] else None; k = (b.board_fen(), b.turn, b.clean_castling_rights(), ep); rep = 0
        if b.halfmove_clock >= 4:
            for j in range(len(P) - 4, -1, -2):
                if P[j]['k'] == k: rep = 1; break
                if P[j]['clock'] < 2: break
        Q, K = b.has_queenside_castling_rights, b.has_kingside_castling_rights
        P.append(dict(k=k, clock=b.halfmove_clock, rep=rep, bb=[(b.pieces_mask(p, True), b.pieces_mask(p, False)) for p in range(1, 7)], c=[Q(True), K(True), Q(False), K(False)], black=not b.turn))
        if m: b.push(m)
    return P
def encode(P, i):
    x = np.zeros((112, 64), np.float32); bl = P[i]['black']; bits = lambda m: np.unpackbits(np.frombuffer(m.to_bytes(8, 'big' if bl else 'little'), np.uint8), bitorder='little')
    for h in range(min(8, i + 1)):
        q = P[i - h]; x[h * 13 + 12] = q['rep']
        for t, (w, k) in enumerate(q['bb']): x[h * 13 + t], x[h * 13 + 6 + t] = (bits(k), bits(w)) if bl else (bits(w), bits(k))
    c = P[i]['c']; x[104:112] = np.array((c[2:] + c[:2] if bl else c) + [bl, P[i]['clock'], 0, 1], np.float32)[:, None]; return x
def rules(G):
    n = flags = full = other = 0
    for g, mv in enumerate(G):
        P = leela(mv); a = Fst[g]; d = [i for i in range(Fn[g]) if bool(FM[a + i, 1] & 16) != bool(P[i]['rep'])]; n += Fn[g]; flags += len(d); S = np.array([i for i in rng.sample(range(Fn[g]), 2) if not any(0 <= i - j < 8 for j in d)], int)
        if len(S): full += len(S); other += sum((r != encode(P, i)).any() for r, i in zip(planes(FS, FM, np.full(len(S), a), a + S).flatten(2).numpy(), S))
    print(f"the reference against Leela's own rules: 'repeated' flag differs in {flags} of {n} Fischer positions (castling rights changed in between); all 112 planes compared on {full} others, DIFFERENT: {other}")

G = [fischer(x) for x in json.load(open('games2.json'))]; assert [len(x) for x in G] == list(Fn); pos = []
for g, n in enumerate(Fn):
    a = Fst[g]; rep = [p for p in range(n) if (FM[a + max(0, p - 7):a + p + 1, 1] & 16).any()]; high = [p for p in range(n) if FM[a + p, 2] >= 20]
    q = {rng.randrange(min(8, n))} | set(rng.sample(range(n), min(n, PER))) | set(rng.sample(rep, min(len(rep), 4))) | set(rng.sample(high, min(len(high), 4))); pos += [[g, p] for p in sorted(q)]
bad = run('Fischer games', G, FS, FM, Fst, pos); rules(G)
for name, w, lo, hi in (('made up, wild', wild, 20, 240), ('made up, rooks taken at home', corners, 12, 70), ('made up, long shuffling', shuffle, 60, 420)):
    G = [madeup(w, lo, hi) for _ in range(MADE)]; R = [prep.game(g) for g in G]; n = [len(g) for g in G]; st = np.concatenate([[0], np.cumsum(n)[:-1]])
    bad += run(name, G, np.concatenate([r[0] for r in R]), np.concatenate([r[1] for r in R]), st, [[g, p] for g in range(MADE) for p in sorted(rng.sample(range(n[g]), min(n[g], 20)))])
print('ALL EQUAL' if not bad else 'NOT EQUAL'); sys.exit(bad > 0)
