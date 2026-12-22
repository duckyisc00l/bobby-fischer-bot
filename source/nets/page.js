// The page's side of worker.js: an example that the test page uses; take from it what is needed.
//   const brain = startNets('net/worker.js?v=…', b => …)   the function is called whenever something below has changed
//   brain.ready    false, 'maia' (only the small network answers) or 'both'
//   brain.loading  null or {p: percent, name} while something is being downloaded
//   brain.ask(t, p, ms) -> Promise<{m, l}>   as soon as all answers are there, or after ms with those that are; null = none
function startNets(url, changed = () => {}) {
  const wait = {}, none = () => Promise.resolve({ m: null, l: null }), brain = { ready: false, loading: null, ask: none }; let n = 0, late = 0, w;
  // Safari ends a page that takes too much memory and loads it again, which would end it again, and so on. So leave a
  // note while the big network is being loaded and the page is on screen; if it is still there at the start, the last
  // visit ended that way: do without the big network for three days.
  const KEY = 'fischer-net-trying'; let busy = false, crashed = false;
  const note = () => { if (!crashed) try { busy && !document.hidden ? localStorage.setItem(KEY, Date.now()) : localStorage.removeItem(KEY) } catch (e) {} };
  try { crashed = Date.now() - localStorage.getItem(KEY) < 3 * 864e5 } catch (e) {}
  document.addEventListener('visibilitychange', note); addEventListener('pagehide', () => { busy = false; note() });
  const set = (ready, loading = null) => { brain.ready = ready; brain.loading = loading; changed(brain) };
  const gone = () => { if (w) w.terminate(); busy = false; note(); brain.ask = none; for (const id in wait) wait[id]({ l: null }); set(false) };
  try { w = new Worker(url + (crashed ? (url.includes('?') ? '&' : '?') + 'small' : '')) } catch (e) { gone(); return brain }
  w.onerror = gone;
  w.onmessage = ({ data: d }) => {
    if (d.id) { if (wait[d.id]) wait[d.id](d) }
    else if (d.bad) gone();
    else if (d.ready) {
      set(d.only || 'both');
      if (d.only && !d.lost) { busy = true; note() } else setTimeout(() => { busy = false; note() }, d.lost ? 0 : 5000);
    } else set(brain.ready, d);
  };
  brain.ask = (t, p, ms = 6000) => new Promise(done => {
    // a big network that wasn't done in time twice is too slow here: leave it out, or it would hold up every move
    const id = ++n, got = { m: null, l: null }, two = brain.ready === 'both' && p && late < 2;
    const end = () => { clearTimeout(clock); delete wait[id]; done(got) }, clock = setTimeout(() => { if (two) late++; end() }, ms);
    wait[id] = d => { if (d.m) got.m = d.m; if (d.l !== undefined) { got.l = d.l; end() } };
    w.postMessage({ id, t, p: two ? p : null });
  });
  return brain;
}
