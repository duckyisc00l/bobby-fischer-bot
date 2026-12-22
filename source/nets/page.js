// The page's side of worker.js.
//   const brain = startNets('net/worker.js?v=…', b => …)   the function is called whenever something below has changed
//   brain.ready    false, 'maia' (only the small network answers) or 'both'
//   brain.loading  null or {p: percent, name, stored} while something is being loaded; stored: from this device, not downloaded
//   brain.lost     null, 'net' (the download failed: call brain.again() to go on) or 'device' (it can't hold the big network)
//   brain.ask(t, p, ms) -> Promise<{m, l}>   as soon as all answers are there, or after ms with those that are; null = none
function startNets(url, changed = () => {}) {
  let wait = {}, n = 0, late = 0, busy = false, w = null, broke = 0;
  const none = () => Promise.resolve({ m: null, l: null }), brain = { ready: false, loading: null, lost: null, ask: none, again: start };
  // Safari ends a page that takes too much memory and loads it again, which would end it again, and so on. So leave a
  // note while the big network is being loaded and the page is on screen. If it is still there at the start, the last
  // visit ended that way; after two of those, do without the big network for three days.
  const KEY = 'fischer-net-trying', DIED = 'fischer-net-died', keep = (k, v) => { try { v ? localStorage.setItem(k, v) : localStorage.removeItem(k) } catch (e) {} };
  let died = 0; try {
    const [count, when] = (localStorage.getItem(DIED) || '0 0').split(' ').map(Number), last = +localStorage.getItem(KEY), now = Date.now();
    died = now - when < 3 * 864e5 ? count : 0; if (now - last < 3 * 864e5) keep(DIED, ++died + ' ' + now); keep(KEY);
  } catch (e) {}
  const note = () => keep(KEY, busy && !document.hidden && died < 2 ? Date.now() : 0), quiet = () => { busy = false; note() };
  document.addEventListener('visibilitychange', note); addEventListener('pagehide', quiet);
  const set = (ready, loading = null, lost = null) => { Object.assign(brain, { ready, loading, lost }); changed(brain) };
  const gone = lost => { if (w) w.terminate(); w = null; quiet(); brain.ask = none; for (const id in wait) wait[id]({ l: null }); wait = {}; set(false, null, lost) };
  function start() {
    if (w) w.terminate(); brain.lost = null;
    try { w = new Worker(url + (died >= 2 ? (url.includes('?') ? '&' : '?') + 'small' : '')) } catch (e) { return gone('device') }
    w.onerror = () => gone(++broke > 4 ? 'device' : 'net');
    w.onmessage = ({ data: d }) => {
      if (d.id) { if (wait[d.id]) wait[d.id](d) }
      else if (d.bad) gone(d.net ? 'net' : 'device');
      else if (d.ready) {
        if (d.only && !d.lost) { busy = true; note() } else setTimeout(() => { quiet(); if (!d.lost) keep(DIED) }, d.lost ? 0 : 5000);
        set(d.only || 'both', null, d.lost ? d.net ? 'net' : 'device' : null);
      } else set(brain.ready, d);
    };
    brain.ask = ask;
  }
  const ask = (t, p, ms = 6000) => new Promise(done => {
    // a big network that wasn't done in time twice is too slow here: leave it out, or it would hold up every move
    const id = ++n, got = { m: null, l: null }, two = brain.ready === 'both' && p && late < 2;
    const end = () => { clearTimeout(clock); delete wait[id]; done(got) }, clock = setTimeout(() => { if (two) late++; end() }, ms);
    wait[id] = d => { if (d.m) got.m = d.m; if (d.l !== undefined) { got.l = d.l; end() } };
    w.postMessage({ id, t, p: two ? p : null });
  });
  start(); return brain;
}
