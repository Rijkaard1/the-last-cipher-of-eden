// Subtitle preview for a conversation between two characters. Two styles to compare.
export function initSubtitles(root, d) {
  root.innerHTML = `
    <div class="tabs">
      <button data-style="bar" class="on">Style A: cinematic bar</button>
      <button data-style="log">Style B: conversation log</button>
    </div>
    <div class="screen" data-style="bar" tabindex="0">
      <div class="who left"><div class="face" style="--c:${d.left.color}">${d.left.letter}</div><span>${d.left.name}</span></div>
      <div class="who right"><div class="face" style="--c:${d.right.color}">${d.right.letter}</div><span>${d.right.name}</span></div>
      <div class="bar"><div class="tag"></div><div class="txt"></div><div class="more">&#9660;</div></div>
      <div class="log"></div>
    </div>
    <div class="ctl">
      <button class="b-prev">&#9664; Back</button>
      <button class="b-next">Next &#9654;</button>
      <button class="b-replay">Replay</button>
      <label><input type="checkbox" class="b-auto"> Auto-play</label>
      <span class="count"></span>
    </div>`;

  const screen = root.querySelector('.screen');
  const bar = root.querySelector('.bar');
  const tag = root.querySelector('.tag');
  const txt = root.querySelector('.txt');
  const more = root.querySelector('.more');
  const log = root.querySelector('.log');
  const count = root.querySelector('.count');
  const auto = root.querySelector('.b-auto');
  const whoEls = { left: root.querySelector('.who.left'), right: root.querySelector('.who.right') };
  const L = d.lines;
  let i = -1, timer = null, wait = null, typing = false;

  function stop() { clearInterval(timer); clearTimeout(wait); typing = false; }

  function render(n, full) {
    const line = L[n];
    const side = line.who;
    const sp = d[side];
    whoEls.left.classList.toggle('on', side === 'left');
    whoEls.right.classList.toggle('on', side === 'right');
    bar.dataset.side = side;
    bar.style.setProperty('--c', sp.color);
    tag.textContent = sp.name;
    log.innerHTML = '';
    L.slice(Math.max(0, n - 2), n + 1).forEach((l, k, arr) => {
      const b = document.createElement('div');
      b.className = 'bub ' + l.who + (k === arr.length - 1 ? ' cur' : '');
      b.style.setProperty('--c', d[l.who].color);
      b.innerHTML = '<b>' + d[l.who].name + '</b><span></span>';
      b.lastChild.textContent = k === arr.length - 1 && !full ? '' : l.text;
      log.appendChild(b);
    });
    count.textContent = 'Line ' + (n + 1) + ' of ' + L.length;
    more.style.visibility = 'hidden';
    const targets = [txt, log.querySelector('.cur span')];
    if (full) {
      targets[0].textContent = line.text;
      more.style.visibility = n < L.length - 1 ? 'visible' : 'hidden';
      return;
    }
    let c = 0;
    typing = true;
    timer = setInterval(() => {
      c++;
      const s = line.text.slice(0, c);
      targets[0].textContent = s;
      if (targets[1]) targets[1].textContent = s;
      if (c >= line.text.length) {
        clearInterval(timer);
        typing = false;
        more.style.visibility = n < L.length - 1 ? 'visible' : 'hidden';
        if (auto.checked && n < L.length - 1) wait = setTimeout(next, 1500 + line.text.length * 22);
      }
    }, 24);
  }

  function show(n, full) { stop(); i = n; render(n, full); }
  function next() {
    if (typing) { show(i, true); return; }
    if (i < L.length - 1) show(i + 1, false);
  }
  function prev() { if (i > 0) show(i - 1, true); }

  root.querySelector('.b-next').onclick = next;
  root.querySelector('.b-prev').onclick = prev;
  root.querySelector('.b-replay').onclick = () => show(0, false);
  screen.onclick = next;
  screen.onkeydown = (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); next(); } };
  auto.onchange = () => { if (auto.checked && !typing) { clearTimeout(wait); wait = setTimeout(next, 600); } };
  root.querySelectorAll('.tabs button').forEach((b) => {
    b.onclick = () => {
      root.querySelectorAll('.tabs button').forEach((x) => x.classList.toggle('on', x === b));
      screen.dataset.style = b.dataset.style;
    };
  });
  show(0, false);
}
