// English learning games for the screen. Each game renders into a container and calls
// done({game, score, total, right, wrong, seconds}) when it ends.
// ctx: { words, speak(parts), sfx(name), img(word) }

const shuffle = (a) => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
const pickN = (a, n, not = []) => shuffle(a.filter((x) => !not.includes(x))).slice(0, n);
const h = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

function imgEl(ctx, w, cls = 'g-img') {
  const i = h('img', cls);
  i.src = ctx.img(w);
  i.alt = '';
  i.draggable = false;
  return i;
}

function header(root, title, onRepeat) {
  const bar = h('div', 'g-bar');
  const score = h('div', 'g-score', '');
  bar.append(h('div', 'g-title', title), score);
  if (onRepeat) {
    const b = h('button', 'g-repeat');
    b.innerHTML = '<img src="/static/screen/icons/1f50a.svg" alt=""> Nghe lại';
    b.onclick = onRepeat;
    bar.append(b);
  }
  root.append(bar);
  return score;
}

// ---------- 1. Nghe và chọn hình ----------
export async function pickGame(root, ctx, done) {
  const rounds = Math.min(10, ctx.words.length);
  const targets = pickN(ctx.words, rounds);
  const right = [], wrong = [];
  let current = null;
  const t0 = Date.now();
  const scoreEl = header(root, 'Nghe và chọn hình', () => current && ctx.speak([['en', current.en]]));
  const prompt = h('div', 'g-prompt', '');
  const grid = h('div', 'g-grid4');
  root.append(prompt, grid);
  for (let r = 0; r < rounds; r++) {
    if (!root.isConnected) return;
    current = targets[r];
    scoreEl.textContent = `Câu ${r + 1}/${rounds} · ⭐ ${right.length}`;
    prompt.textContent = 'Lumi nói từ nào? Chạm vào hình đúng nhé!';
    const pool = ctx.allWords.filter((w) => w.en !== current.en);
    const options = shuffle([current, ...pickN(pool, 3)]);
    grid.replaceChildren();
    let missed = false;
    await new Promise((resolve) => {
      options.forEach((w) => {
        const b = h('button', 'g-card');
        b.append(imgEl(ctx, w));
        b.onclick = async () => {
          if (b.disabled) return;
          if (w === current) {
            [...grid.children].forEach((x) => { x.disabled = true; });
            b.classList.add('ok');
            ctx.sfx('correct');
            (missed ? wrong : right).push(current.id);
            prompt.textContent = `${current.en} — ${current.vi}`;
            await ctx.speakWait([['en', current.en], ['vi', current.vi]], 2200);
            resolve();
          } else {
            b.classList.add('bad');
            b.disabled = true;
            ctx.sfx('wrong');
            missed = true;
          }
        };
        grid.append(b);
      });
      ctx.speak([['en', current.en]]);
    });
  }
  done({ game: 'pick', score: right.length, total: rounds, right, wrong, seconds: Math.round((Date.now() - t0) / 1000) });
}

// ---------- 2. Lật thẻ ghép cặp ----------
export async function matchGame(root, ctx, done) {
  const pairs = pickN(ctx.words, Math.min(6, ctx.words.length));
  const cards = shuffle(pairs.flatMap((w) => [{ w, face: 'img' }, { w, face: 'word' }]));
  const t0 = Date.now();
  let moves = 0, found = 0, open = [], busy = false;
  const scoreEl = header(root, 'Lật thẻ ghép cặp');
  const info = h('div', 'g-prompt', 'Tìm hình và từ tiếng Anh giống nhau nhé!');
  const grid = h('div', 'g-grid-match');
  root.append(info, grid);
  const update = () => { scoreEl.textContent = `Lượt: ${moves} · Cặp: ${found}/${pairs.length}`; };
  update();
  await new Promise((resolve) => {
    cards.forEach((c) => {
      const b = h('button', 'g-flip');
      const back = h('div', 'g-back', '?');
      const front = h('div', 'g-front');
      if (c.face === 'img') front.append(imgEl(ctx, c.w, 'g-img-sm'));
      else front.append(h('span', 'g-word', c.w.en));
      b.append(back, front);
      b.onclick = async () => {
        if (busy || b.classList.contains('open')) return;
        b.classList.add('open');
        ctx.sfx('flip');
        if (c.face === 'word') ctx.speak([['en', c.w.en]], false);
        open.push({ b, c });
        if (open.length < 2) return;
        moves++;
        const [a, d] = open;
        open = [];
        if (a.c.w === d.c.w) {
          found++;
          a.b.classList.add('done');
          d.b.classList.add('done');
          ctx.sfx('correct');
          info.textContent = `${c.w.en} — ${c.w.vi}`;
          update();
          if (found === pairs.length) { await wait(900); resolve(); }
        } else {
          busy = true;
          update();
          await wait(1000);
          a.b.classList.remove('open');
          d.b.classList.remove('open');
          busy = false;
        }
      };
      grid.append(b);
    });
  });
  // score: 10 for a perfect game (one move per pair), one less for every two extra moves
  const score = Math.max(1, 10 - Math.floor((moves - pairs.length) / 2));
  done({ game: 'match', score, total: 10, right: pairs.map((w) => w.id), wrong: [], seconds: Math.round((Date.now() - t0) / 1000) });
}

// ---------- 3. Xếp chữ thành từ ----------
export async function spellGame(root, ctx, done) {
  const usable = ctx.words.filter((w) => /^[a-z]{3,8}$/i.test(w.en));
  const pool = usable.length >= 4 ? usable : ctx.allWords.filter((w) => /^[a-z]{3,7}$/i.test(w.en));
  const rounds = Math.min(8, pool.length);
  const targets = pickN(pool, rounds);
  const right = [], wrong = [];
  const t0 = Date.now();
  let current = null;
  const scoreEl = header(root, 'Xếp chữ thành từ', () => current && ctx.speak([['en', current.en]]));
  const top = h('div', 'g-spell-top');
  const slots = h('div', 'g-slots');
  const tiles = h('div', 'g-tiles');
  root.append(top, slots, tiles);
  for (let r = 0; r < rounds; r++) {
    if (!root.isConnected) return;
    current = targets[r];
    scoreEl.textContent = `Từ ${r + 1}/${rounds} · ⭐ ${right.length}`;
    top.replaceChildren(imgEl(ctx, current, 'g-img-md'), h('div', 'g-hint', current.vi));
    const letters = current.en.toLowerCase().split('');
    let pos = 0, mistakes = 0;
    slots.replaceChildren(...letters.map(() => h('span', 'g-slot', '')));
    let order = shuffle(letters.map((ch, i) => ({ ch, i })));
    if (order.map((x) => x.ch).join('') === letters.join('') && letters.length > 2) order = order.reverse();
    await new Promise((resolve) => {
      tiles.replaceChildren(...order.map(({ ch }) => {
        const b = h('button', 'g-tile', ch);
        b.onclick = async () => {
          if (b.disabled) return;
          if (ch === letters[pos]) {
            slots.children[pos].textContent = ch;
            slots.children[pos].classList.add('filled');
            b.disabled = true;
            b.classList.add('used');
            pos++;
            if (pos === letters.length) {
              ctx.sfx('correct');
              (mistakes > 1 ? wrong : right).push(current.id);
              await ctx.speakWait([['en', current.en]], 1500);
              resolve();
            }
          } else {
            mistakes++;
            b.classList.add('shake');
            ctx.sfx('wrong');
            setTimeout(() => b.classList.remove('shake'), 400);
            if (mistakes === 3) slots.children[pos].classList.add('hint');   // show where the next letter goes
          }
        };
        return b;
      }));
      ctx.speak([['en', current.en]]);
    });
  }
  done({ game: 'spell', score: right.length, total: rounds, right, wrong, seconds: Math.round((Date.now() - t0) / 1000) });
}

// ---------- 4. Đố nhanh tính điểm ----------
export async function quizGame(root, ctx, done) {
  const LIMIT = 60;
  const right = [], wrong = [];
  let left = LIMIT, score = 0, asked = 0, ended = false;
  const scoreEl = header(root, 'Đố nhanh 60 giây');
  const bar = h('div', 'g-timer');
  const fill = h('div', 'g-timer-fill');
  bar.append(fill);
  const q = h('div', 'g-quiz-q');
  const opts = h('div', 'g-quiz-opts');
  root.append(bar, q, opts);
  const t0 = Date.now();
  const timer = setInterval(() => {
    left = Math.max(0, LIMIT - (Date.now() - t0) / 1000);
    fill.style.width = `${(left / LIMIT) * 100}%`;
    fill.classList.toggle('low', left < 10);
    if (left <= 0) ended = true;
  }, 200);
  const deck = shuffle(ctx.words.length >= 4 ? ctx.words : ctx.allWords);
  while (!ended && root.isConnected) {
    const w = deck[asked % deck.length];
    asked++;
    scoreEl.textContent = `Điểm: ${score}`;
    const pool = ctx.allWords.filter((x) => x.en !== w.en && x.vi !== w.vi);
    const options = shuffle([w, ...pickN(pool, 3)]);
    const toVi = asked % 2 === 1;   // alternate: English -> Vietnamese, picture -> English
    q.replaceChildren();
    if (toVi) q.append(h('div', 'g-quiz-word', w.en));
    else q.append(imgEl(ctx, w, 'g-img-md'));
    if (toVi) ctx.speak([['en', w.en]], false);
    let first = true;
    await new Promise((resolve) => {
      const check = setInterval(() => { if (ended) { clearInterval(check); resolve(); } }, 200);
      opts.replaceChildren(...options.map((o) => {
        const b = h('button', 'g-opt', toVi ? o.vi : o.en);
        b.onclick = async () => {
          if (b.disabled || ended) return;
          if (o === w) {
            b.classList.add('ok');
            ctx.sfx('correct');
            if (first) { score++; right.push(w.id); } else wrong.push(w.id);
            [...opts.children].forEach((x) => { x.disabled = true; });
            await wait(450);
            clearInterval(check);
            resolve();
          } else {
            first = false;
            b.classList.add('bad');
            b.disabled = true;
            ctx.sfx('wrong');
          }
        };
        return b;
      }));
    });
  }
  clearInterval(timer);
  if (!root.isConnected) return;
  done({ game: 'quiz', score, total: asked, right, wrong, seconds: LIMIT });
}

export const GAMES = [
  { id: 'pick', title: 'Nghe và chọn hình', icon: '1f442', desc: 'Nghe Lumi đọc, chạm hình đúng', run: pickGame },
  { id: 'match', title: 'Lật thẻ ghép cặp', icon: '1f0cf', desc: 'Tìm cặp hình và từ', run: matchGame },
  { id: 'spell', title: 'Xếp chữ thành từ', icon: '1f9e9', desc: 'Xếp chữ cái cho đúng', run: spellGame },
  { id: 'quiz', title: 'Đố nhanh 60 giây', icon: '23f1', desc: 'Trả lời càng nhiều càng tốt', run: quizGame },
];
