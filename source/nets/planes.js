// Input of the Leela network for a game given as UCI moves from the normal start: 112 planes of 64 squares, seen
// from the side to move. Same numbers as planes() in net.py, which is what the network was trained with.
// E is the rules engine to replay the game on (it ends up on the last position). Every makeEngine() takes 12 MB, so
// pass one that is already there.
function leelaPlanes(moves, E = leelaPlanes.e || (leelaPlanes.e = makeEngine())) {
  const boards = [], again = [], seen = new Set(), used = new Set();
  const snap = () => {
    let b = '';
    for (let s = 0; s < 64; s++) b += E.pieceAt(s & 7, s >> 3) || '.';
    again.push(seen.has(E.side + b)); seen.add(E.side + b); boards.push(b);
  };
  E.setFen('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'); snap();
  for (const u of moves) { E.make(u[4] ? E.fromUci(u) : E.quick(u)); used.add(u.slice(0, 2)).add(u.slice(2, 4)); snap(); }

  const x = new Uint8Array(112 * 64), me = E.side, fill = (plane, v) => x.fill(v, plane * 64, plane * 64 + 64);
  // the last 8 positions, newest first: my pieces (6 planes), the opponent's (6), "this position was there before" (1)
  for (let h = 0; h < 8 && h <= moves.length; h++) {
    const b = boards[moves.length - h];
    for (let s = 0; s < 64; s++) {
      const k = (me ? 'pnbrqkPNBRQK' : 'PNBRQKpnbrqk').indexOf(b[me ? s ^ 56 : s]);
      if (k >= 0) x[(h * 13 + k) * 64 + s] = 1;
    }
    if (again[moves.length - h]) fill(h * 13 + 12, 1);
  }
  // a castling right is gone once anything has moved from or to the king's or that rook's home square
  const can = (rook, rank) => used.has('e' + rank) || used.has(rook + rank) ? 0 : 1, mine = me ? 8 : 1, theirs = 9 - mine;
  [can('a', mine), can('h', mine), can('a', theirs), can('h', theirs), me, Math.min(E.half, 255), 0, 1].forEach((v, i) => fill(104 + i, v));
  return x;
}
