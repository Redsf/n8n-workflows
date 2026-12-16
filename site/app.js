// Search, category filter (kept in the URL) and copy-to-clipboard for the gallery.
(() => {
  const cards = [...document.querySelectorAll('.card')];
  const chips = [...document.querySelectorAll('.chip')];
  const input = document.getElementById('q');
  const shown = document.getElementById('shown');
  const unit = document.getElementById('unit');
  const empty = document.querySelector('.empty');
  const toast = document.querySelector('.toast');
  const COPY_RESET_MS = 2200;

  const readState = () => {
    const p = new URLSearchParams(location.search);
    return { q: p.get('q') || '', cat: p.get('cat') || '' };
  };

  const writeState = ({ q, cat }) => {
    const p = new URLSearchParams();
    if (q) p.set('q', q);
    if (cat) p.set('cat', cat);
    const qs = p.toString();
    history.replaceState(null, '', qs ? `?${qs}` : location.pathname);
  };

  const apply = (state) => {
    const terms = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      const inCat = !state.cat || card.dataset.cat === state.cat;
      const text = card.dataset.search;
      const match = inCat && terms.every((t) => text.includes(t));
      card.hidden = !match;
      if (match) count += 1;
    }
    shown.textContent = count;
    unit.textContent = count === 1 ? 'workflow' : 'workflows';
    empty.hidden = count > 0;
    for (const chip of chips) chip.setAttribute('aria-pressed', String(chip.dataset.cat === state.cat));
  };

  let state = readState();
  input.value = state.q;
  apply(state);

  input.addEventListener('input', () => {
    state = { ...state, q: input.value.trim() };
    apply(state);
    writeState(state);
  });

  for (const chip of chips) {
    chip.addEventListener('click', () => {
      state = { ...state, cat: chip.dataset.cat };
      apply(state);
      writeState(state);
    });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === '/' && document.activeElement !== input) {
      e.preventDefault();
      input.focus();
    }
  });

  // Arrow buttons for the category row when it is wider than the screen.
  const rail = document.querySelector('.chip-rail');
  const track = rail.querySelector('.chips');
  const prev = rail.querySelector('.prev');
  const next = rail.querySelector('.next');
  const EDGE_PX = 4;
  const updateRail = () => {
    const canLeft = track.scrollLeft > EDGE_PX;
    const canRight = track.scrollLeft + track.clientWidth < track.scrollWidth - EDGE_PX;
    prev.hidden = !canLeft;
    next.hidden = !canRight;
    rail.classList.toggle('fade-left', canLeft);
    rail.classList.toggle('fade-right', canRight);
  };
  const step = () => Math.max(track.clientWidth * 0.7, 200);
  prev.addEventListener('click', () => track.scrollBy({ left: -step() }));
  next.addEventListener('click', () => track.scrollBy({ left: step() }));
  track.addEventListener('scroll', updateRail, { passive: true });
  new ResizeObserver(updateRail).observe(track);
  updateRail();

  let toastTimer;
  const say = (msg) => {
    toast.textContent = msg;
    toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toast.hidden = true; }, 3200);
  };

  document.addEventListener('click', async (e) => {
    const btn = e.target.closest('.copy');
    if (!btn) return;
    const label = btn.querySelector('.label');
    // Hand the clipboard a pending blob so the write starts inside the click.
    // Safari refuses a write that only begins after the fetch resolves.
    const text = fetch(btn.dataset.src).then((res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.text();
    });
    try {
      if (window.ClipboardItem && navigator.clipboard.write) {
        const blob = text.then((t) => new Blob([t], { type: 'text/plain' }));
        await navigator.clipboard.write([new ClipboardItem({ 'text/plain': blob })]);
      } else {
        await navigator.clipboard.writeText(await text);
      }
      btn.classList.add('done');
      label.textContent = 'Copied';
      say('Copied. Open n8n and paste onto the canvas.');
      setTimeout(() => { btn.classList.remove('done'); label.textContent = 'Copy workflow'; }, COPY_RESET_MS);
    } catch (err) {
      say('Could not copy. Use the download button instead.');
    }
  });
})();
