// "Góc vui học": audiobooks, music, videos, English words and games on the 800x480 screen.
import { GAMES } from './games.js';

const $ = (s, r = document) => r.querySelector(s);
const h = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const icon = (code, cls = 'ic') => { const i = h('img', cls); i.src = `/static/screen/icons/${code}.svg`; i.alt = ''; i.draggable = false; return i; };
const fmt = (s) => { s = Math.max(0, Math.round(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };

const TILES = [
  { id: 'words', title: 'Học từ mới', icon: '1f524', color: '#10b981', color2: '#047857', count: (l, e) => e && `${e.topics.length} chủ đề · ${e.words.length} từ` },
  { id: 'games', title: 'Trò chơi', icon: '1f3ae', color: '#3b82f6', color2: '#4338ca', count: () => `${GAMES.length} trò tiếng Anh` },
  { id: 'books', title: 'Sách nói', icon: '1f4da', color: '#a855f7', color2: '#6d28d9', count: (l) => l && `${l.books.length} truyện` },
  { id: 'music', title: 'Nghe nhạc', icon: '1f3b5', color: '#ec4899', color2: '#be185d', count: (l) => l && `${l.music.length} bài nhạc` },
  { id: 'videos', title: 'Xem video', icon: '1f3ac', color: '#f97316', color2: '#c2410c', count: (l) => l && `${l.videos.length} video` },
];
const GAME_COLORS = { pick: ['#f59e0b', '#b45309'], match: ['#a855f7', '#6d28d9'], spell: ['#10b981', '#047857'], quiz: ['#ef4444', '#b91c1c'] };
const bar = (ratio, cls = '') => { const b = h('div', 'meter ' + cls); const f = h('i'); f.style.width = `${Math.round(Math.min(1, Math.max(0, ratio)) * 100)}%`; b.append(f); return b; };
const TITLES = { home: 'Góc vui học', books: 'Sách nói', music: 'Nghe nhạc', videos: 'Xem video', words: 'Học từ mới', games: 'Trò chơi tiếng Anh' };

export function initApps({ send }) {
  const root = $('#apps');
  const body = $('#apps-body');
  const player = $('#apps-player');
  const notice = $('#apps-notice');
  const title = $('#apps-title');
  const mini = $('#now-playing');
  let state = null;
  let view = null;           // current top-level view id, null = closed
  let lib = null;
  let eng = null;
  let reader = null;         // { id, marks, spans }
  let video = null;          // <video> element while one is open
  let gameRunning = false;
  let noticeTimer;

  function sendControl(message) {
    if (send(message)) return;
    notice.textContent = 'Mất kết nối với Lumi. Bạn thử lại nhé.';
    notice.classList.remove('hidden');
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => notice.classList.add('hidden'), 2400);
  }

  async function api(path) {
    const response = await fetch(path, { cache: 'no-store' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }
  const speak = (parts, caption = true) => send({ type: 'speak', parts, caption, interrupt: true });
  const speakWait = (parts, ms) => { speak(parts); return new Promise((r) => setTimeout(r, ms)); };
  const sfx = (name) => send({ type: 'sfx', name });
  const blocked = (id) => state && state.fun && state.fun.blocked.includes(id);

  async function loadLib(force) { if (!lib || force) lib = await api('/api/media'); return lib; }
  async function loadEng(force) { if (!eng || force) eng = await api('/api/english'); return eng; }

  // ---------- open / close ----------
  function open(id = 'home') {
    if (id !== 'home' && TILES.some((t) => t.id === id) && blocked(id)) {
      send({ type: 'app', app: id });       // the brain explains why (study time / daily limit)
      id = 'home';
    }
    closeVideo(false);
    gameRunning = false;
    reader = null;
    view = id;
    root.classList.remove('hidden');
    title.textContent = TITLES[id] || 'Góc vui học';
    const back = $('#apps-back');
    back.textContent = id === 'home' ? '✕' : '←';
    back.setAttribute('aria-label', id === 'home' ? 'Đóng Góc vui học' : 'Quay lại Góc vui học');
    send({ type: 'app', app: id === 'home' ? null : id });
    body.replaceChildren();
    player.replaceChildren();
    body.scrollTop = 0;
    const render = { home: renderHome, books: renderBooks, music: renderMusic, videos: renderVideos,
      words: renderTopics, games: renderGames }[id] || renderHome;
    const loading = h('p', 'apps-note', 'Đang tải…');
    body.append(loading);
    Promise.resolve().then(render).then(() => loading.remove()).catch(() => {
      if (!loading.isConnected) return;
      const retry = h('button', null, 'Thử lại');
      retry.onclick = () => open(id);
      body.replaceChildren(h('p', 'apps-note', 'Chưa tải được nội dung.'), retry);
    });
  }
  function close() {
    closeVideo(false);
    gameRunning = false;
    reader = null;
    view = null;
    root.classList.add('hidden');
    send({ type: 'app', app: null });
  }
  $('#apps-back').onclick = () => (view && view !== 'home' ? open('home') : close());
  $('#btn-apps').onclick = () => open('home');

  // ---------- home ----------
  function renderHome() {
    // hero: greeting + today's progress
    const hero = h('div', 'hero');
    const hi = h('div', 'hero-hi');
    const name = state?.child ? `, ${state.child}` : '';
    hi.append(icon('1f44b', 'hero-wave'), h('div', 'hero-t', `Hôm nay mình học gì nào${name}?`));
    const f = state?.fun;
    const sub = f?.study_block ? 'Đang giờ học: video, trò chơi và truyện sẽ mở lại khi học xong.'
      : 'Học từ mới, chơi trò chơi tiếng Anh, nghe truyện và nghe nhạc cùng Lumi.';
    const hiTxt = h('div', 'hero-txt');
    hiTxt.append(hi, h('div', 'hero-s', sub));
    const stats = h('div', 'hero-stats');
    const stat = (ic, label, value, ratio, cls) => {
      const s = h('div', 'hstat ' + (cls || ''));
      const top = h('div', 'hstat-top');
      top.append(icon(ic, 'hstat-ic'), h('span', 'hstat-l', label));
      s.append(top, h('div', 'hstat-v', value), bar(ratio, cls));
      return s;
    };
    const wordsStat = stat('1f4af', 'Từ đã thuộc', '…', 0, 'green');
    const funStat = f?.limit_min ? stat('23f1', 'Giải trí hôm nay', `${f.used_min}/${f.limit_min} phút`, f.used_min / f.limit_min,
      f.used_min >= f.limit_min ? 'red' : f.used_min / f.limit_min > 0.75 ? 'amber' : 'blue') : null;
    stats.append(wordsStat);
    if (funStat) stats.append(funStat);
    hero.append(hiTxt, stats);
    body.append(hero);

    const grid = h('div', 'tiles');
    const subs = {};
    TILES.forEach((t, i) => {
      const b = h('button', 'tile');
      b.style.setProperty('--tile', t.color);
      b.style.setProperty('--tile2', t.color2);
      b.style.animationDelay = `${i * 50}ms`;
      const ic = h('div', 'tile-icw');
      ic.append(icon(t.icon, 'tile-ic'));
      subs[t.id] = h('span', 'tile-s', ' ');
      b.append(ic, h('span', 'tile-t', t.title), subs[t.id]);
      if (blocked(t.id)) { b.classList.add('locked'); b.append(icon('1f512', 'tile-lock')); }
      b.onclick = () => open(t.id);
      grid.append(b);
    });
    body.append(grid);
    Promise.all([loadLib().catch(() => null), loadEng().catch(() => null)]).then(([l, e]) => {
      if (view !== 'home') return;
      TILES.forEach((t) => { subs[t.id].textContent = t.count(l, e) || ' '; });
      if (e) {
        const learned = Object.values(e.progress).filter((p) => p.l).length;
        wordsStat.querySelector('.hstat-v').textContent = `${learned}/${e.words.length} từ`;
        wordsStat.querySelector('.meter i').style.width = `${Math.round((learned / Math.max(1, e.words.length)) * 100)}%`;
      }
    });
  }

  // ---------- audiobooks ----------
  async function renderBooks() {
    const l = await loadLib(true);
    if (view !== 'books') return;
    const list = h('div', 'list');
    if (!l.books.length) list.append(h('div', 'empty', 'Chưa có sách nói. Bố mẹ có thể thêm trong trang phụ huynh.'));
    l.books.forEach((b, i) => {
      const row = h('button', 'row');
      row.dataset.id = b.id;
      row.style.setProperty('--hue', `${(i * 47 + 260) % 360}`);
      const badge = h('div', 'row-badge');
      badge.append(icon('1f4d6', 'row-ic'));
      row.append(badge);
      const txt = h('div', 'row-txt');
      txt.append(h('div', 'row-t', b.title));
      const sub = b.story && !b.ready ? (b.progress != null ? `Lumi đang chuẩn bị… ${Math.round(b.progress * 100)}%` : 'Lumi sẽ chuẩn bị khi bạn chọn')
        : `${b.author ? b.author + ' · ' : ''}${fmt(b.duration)}`;
      txt.append(h('div', 'row-s', sub));
      row.append(txt, h('span', 'row-play', '▶'));
      row.onclick = () => openReader(b);
      list.append(row);
    });
    body.append(list);
  }

  async function openReader(b) {
    send({ type: 'media_play', id: b.id });
    body.replaceChildren();
    title.textContent = b.title;
    const wrap = h('div', 'reader');
    const text = h('div', 'reader-text');
    wrap.append(text);
    body.append(wrap);
    player.replaceChildren(playerBar());
    reader = { id: b.id, marks: [], spans: [] };
    const fill = async () => {
      const book = await api(`/api/media/book/${b.id}`);
      if (!reader || reader.id !== b.id) return;
      text.replaceChildren();
      if (book.marks.length) {
        let para = -1, p = null;
        reader.marks = book.marks;
        reader.spans = book.marks.map(([, pi, s]) => {
          if (pi !== para) { para = pi; p = h('p'); text.append(p); }
          const sp = h('span', 'sent', s + ' ');
          p.append(sp);
          return sp;
        });
      } else {
        book.paragraphs.forEach((t) => text.append(h('p', null, t)));
        if (b.story) setTimeout(fill, 4000);    // still rendering: marks arrive when it is ready
      }
    };
    fill();
  }

  function volumeControls() {
    const group = h('div', 'media-volume');
    group.innerHTML = `<button aria-label="Giảm âm lượng">−</button>
      <span>Âm lượng<output aria-live="polite"></output><i aria-hidden="true"></i></span>
      <button aria-label="Tăng âm lượng">+</button>`;
    const [down, up] = group.querySelectorAll('button');
    updateVolume(group, state?.fun?.volume);
    down.onclick = () => sendControl({ type: 'media_volume', delta: -10 });
    up.onclick = () => sendControl({ type: 'media_volume', delta: 10 });
    return group;
  }

  function updateVolume(group, value) {
    const label = Number.isFinite(value) ? value + '%' : '–';
    const out = group.querySelector('output');
    if (out.textContent !== label) out.textContent = label;
    group.style.setProperty('--volume', Number.isFinite(value) ? label : '0%');
  }

  function displayVolume(value) {
    if (!Number.isFinite(value)) return;
    root.querySelectorAll('.media-volume').forEach((group) => updateVolume(group, value));
    if (video) video.volume = (value / 100) * (state?.speaking ? 0.2 : 1);
  }

  root.addEventListener('click', (event) => {
    const button = event.target.closest('.pbar button, .vbar button, #apps-back');
    if (button) button.animate([
      { filter: 'brightness(1.65)', transform: 'scale(.96)' },
      { filter: 'brightness(1)', transform: 'scale(1)' },
    ], 200);
  }, { capture: true });

  function playerBar() {
    const bar = h('div', 'pbar');
    bar.innerHTML = `
      <button data-a="prev" aria-label="Bài trước">⏮</button>
      <button data-a="toggle" class="big">Phát</button>
      <button data-a="next" aria-label="Bài tiếp">⏭</button>
      <span class="pbar-time">0:00 / 0:00</span>
      <button data-a="stop" aria-label="Dừng">Dừng</button>`;
    bar.insertBefore(volumeControls(), bar.lastElementChild);
    bar.onclick = (e) => {
      const a = e.target.closest('button')?.dataset.a;
      const m = state && state.media;
      if (!a) return;
      const action = a === 'toggle' ? (m && !m.paused ? 'pause' : 'resume') : a;
      sendControl({ type: 'media_ctl', action });
    };
    updateTransport(bar, state?.media);
    return bar;
  }

  // ---------- music ----------
  async function renderMusic() {
    const l = await loadLib(true);
    if (view !== 'music') return;
    const list = h('div', 'list');
    if (!l.music.length) list.append(h('div', 'empty', 'Chưa có bài nhạc nào. Bố mẹ có thể thêm trong trang phụ huynh.'));
    l.music.forEach((m, i) => {
      const row = h('button', 'row');
      row.dataset.id = m.id;
      row.style.setProperty('--hue', `${(i * 53 + 320) % 360}`);
      const badge = h('div', 'row-badge');
      badge.append(icon(i % 2 ? '1f3b6' : '1f3b5', 'row-ic'));
      const eq = h('span', 'eq');
      eq.append(h('i'), h('i'), h('i'));
      const txt = h('div', 'row-txt');
      txt.append(h('div', 'row-t', m.title), h('div', 'row-s', [m.author, fmt(m.duration)].filter(Boolean).join(' · ')));
      row.append(badge, txt, eq, h('span', 'row-play', '▶'));
      row.onclick = () => send({ type: 'media_play', id: m.id });
      list.append(row);
    });
    body.append(list);
    if (l.music.length) player.replaceChildren(playerBar());
    const credits = l.music.filter((m) => m.license).map((m) => `${m.title}: ${m.author || '?'} (${m.license})`);
    if (credits.length) body.append(h('div', 'credits', 'Nguồn: ' + credits.join(' · ')));
    markPlaying();
  }

  // ---------- videos ----------
  async function renderVideos() {
    const l = await loadLib(true);
    if (view !== 'videos') return;
    const grid = h('div', 'vgrid');
    if (!l.videos.length) grid.append(h('div', 'empty', 'Chưa có video nào. Bố mẹ có thể thêm trong trang phụ huynh.'));
    l.videos.forEach((v) => {
      const b = h('button', 'vcard');
      const im = h('img', 'vthumb');
      im.src = v.thumb;
      im.alt = '';
      im.onerror = () => { im.replaceWith(icon('1f3ac', 'vthumb ph')); };
      const th = h('div', 'vthumb-w');
      th.append(im, h('span', 'vplay', '▶'), h('div', 'vdur', fmt(v.duration)));
      b.append(th, h('div', 'vtitle', v.title));
      b.onclick = () => playVideo(v);
      grid.append(b);
    });
    body.append(grid);
    const credits = l.videos.filter((v) => v.license).map((v) => `${v.title}: ${v.author || '?'} (${v.license})`);
    if (credits.length) body.append(h('div', 'credits', 'Nguồn: ' + credits.join(' · ')));
  }

  function playVideo(v) {
    if (blocked('videos')) { send({ type: 'app', app: 'videos' }); return; }
    closeVideo(false);
    const box = h('div', 'vplayer');
    video = h('video');
    video.src = v.src;
    video.autoplay = true;
    video.playsInline = true;
    video.volume = Math.min(1, (state?.fun?.volume ?? 70) / 100) * (state?.speaking ? 0.2 : 1);
    const bar = h('div', 'vbar');
    const tog = h('button', 'video-toggle', 'Phát');
    const time = h('span', 'vtime', '');
    const seek = h('input');
    seek.type = 'range'; seek.min = 0; seek.max = 1000; seek.value = 0;
    const closeB = h('button', null, 'Đóng');
    seek.setAttribute('aria-label', 'Vị trí phát video');
    bar.append(tog, seek, time, volumeControls(), closeB);
    box.append(video, bar);
    root.append(box);
    const report = () => send({ type: 'video', id: v.id, title: v.title, playing: !video.paused && !video.ended });
    video.onplay = () => { tog.textContent = 'Tạm dừng'; report(); };
    video.onpause = () => { tog.textContent = 'Phát'; report(); };
    video.onended = () => closeVideo();
    video.ontimeupdate = () => {
      if (!video.duration) return;
      seek.value = Math.round((video.currentTime / video.duration) * 1000);
      time.textContent = `${fmt(video.currentTime)} / ${fmt(video.duration)}`;
    };
    seek.oninput = () => { if (video.duration) video.currentTime = (seek.value / 1000) * video.duration; };
    tog.onclick = () => {
      if (video.paused) resumeVideo();
      else video.pause();
    };
    video.onclick = tog.onclick;
    closeB.onclick = () => closeVideo();
  }

  function resumeVideo() {
    const current = video;
    current.play().catch(() => {
      if (video === current) current.closest('.vplayer').querySelector('.vtime').textContent = 'Chưa phát được video';
    });
  }

  function closeVideo(report = true) {
    if (!video) return;
    video.onplay = video.onpause = video.onended = video.ontimeupdate = null;
    video.pause();
    video.removeAttribute('src');
    video.load();
    video.closest('.vplayer')?.remove();
    video = null;
    if (report) send({ type: 'video', id: null });
  }

  // ---------- English words ----------
  async function renderTopics() {
    const e = await loadEng(true);
    if (view !== 'words') return;
    const learned = Object.values(e.progress).filter((p) => p.l).length;
    const head = h('div', 'progress-card');
    const ptxt = h('div', 'pc-txt');
    ptxt.append(h('div', 'pc-t', `Bạn đã thuộc ${learned}/${e.words.length} từ`), h('div', 'pc-s', 'Chọn một chủ đề, chạm vào hình để nghe Lumi đọc.'));
    head.append(icon('1f31f', 'pc-ic'), ptxt, bar(learned / Math.max(1, e.words.length), 'green big'));
    body.append(head);
    const grid = h('div', 'topics');
    const review = hardWords(e);
    const topics = [...(review.length >= 4 ? [{ id: '_review', name: 'Ôn từ khó' }] : []), ...e.topics];
    topics.forEach((t) => {
      const ws = t.id === '_review' ? review : e.words.filter((w) => w.topic === t.id);
      const done = ws.filter((w) => e.progress[w.id]?.l).length;
      const b = h('button', 'topic' + (t.id === '_review' ? ' review' : '') + (ws.length && done === ws.length ? ' done' : ''));
      b.append(h('img', 'topic-img'), h('div', 'topic-t', t.name), h('div', 'topic-s', `${done}/${ws.length} từ`), bar(done / Math.max(1, ws.length), 'green'));
      b.firstChild.src = t.id === '_review' ? '/static/screen/icons/1f3af.svg' : `/static/screen/vocab/${ws[0]?.img}`;
      b.onclick = () => openCards(t.name, ws);
      grid.append(b);
    });
    body.append(grid);
  }

  function hardWords(e) {
    return e.words.filter((w) => { const p = e.progress[w.id]; return p && !p.l && (p.x > 0 || p.s > 0); })
      .sort((a, b) => (e.progress[b.id].x - e.progress[b.id].r) - (e.progress[a.id].x - e.progress[a.id].r)).slice(0, 12);
  }

  function openCards(name, words) {
    body.replaceChildren();
    title.textContent = name;
    let i = 0;
    const card = h('div', 'wcard');
    const img = h('img', 'wimg');
    const en = h('div', 'wen');
    const vi = h('div', 'wvi');
    const ex = h('button', 'wex');
    const count = h('div', 'wcount');
    const nav = h('div', 'wnav');
    const prev = h('button', null, '← Trước');
    const say = h('button', 'primary');
    say.append(icon('1f50a', 'ic-sm'), document.createTextNode(' Nghe'));
    const learn = h('button', 'learn');
    const next = h('button', null, 'Tiếp →');
    nav.append(prev, say, learn, next);
    const info = h('div', 'winfo');
    info.append(en, vi, ex);
    card.append(img, info);
    body.append(count, card, nav);
    const show = () => {
      const w = words[i];
      img.src = `/static/screen/vocab/${w.img}`;
      en.textContent = w.en;
      vi.textContent = w.vi;
      ex.textContent = `“${w.ex}”  ${w.ex_vi}`;
      count.replaceChildren(h('span', null, `Từ ${i + 1}/${words.length}`), bar((i + 1) / words.length, 'blue'));
      const isLearned = eng.progress[w.id]?.l;
      learn.textContent = isLearned ? '✓ Đã thuộc' : 'Mình nhớ rồi';
      learn.classList.toggle('on', !!isLearned);
      prev.disabled = i === 0;
      speak([['en', w.en], ['vi', w.vi]]);
      send({ type: 'word_seen', id: w.id });
    };
    say.onclick = () => speak([['en', words[i].en], ['vi', words[i].vi]]);
    ex.onclick = () => speak([['en', words[i].ex], ['vi', words[i].ex_vi]]);
    img.onclick = say.onclick;
    prev.onclick = () => { if (i > 0) { i--; show(); } };
    next.onclick = () => {
      if (i < words.length - 1) { i++; show(); return; }
      sfx('win');
      speak([['vi', `Giỏi quá! Bạn đã học xong ${words.length} từ. Chơi trò chơi để nhớ lâu hơn nhé!`]]);
      open('games');
    };
    learn.onclick = () => {
      const w = words[i];
      const on = !eng.progress[w.id]?.l;
      eng.progress[w.id] = { ...(eng.progress[w.id] || { r: 0, x: 0, s: 1 }), l: on };
      send({ type: 'word_learned', id: w.id, on });
      if (on) sfx('correct');
      show();
    };
    show();
  }

  // ---------- games ----------
  async function renderGames() {
    const e = await loadEng(true);
    if (view !== 'games') return;
    const grid = h('div', 'games');
    GAMES.forEach((g) => {
      const b = h('button', 'game');
      const best = e.best[g.id];
      const [c1, c2] = GAME_COLORS[g.id] || ['#3b82f6', '#4338ca'];
      b.style.setProperty('--g1', c1);
      b.style.setProperty('--g2', c2);
      const icw = h('div', 'game-icw');
      icw.append(icon(g.icon, 'game-ic'));
      const txt = h('div', 'game-txt');
      txt.append(h('div', 'game-t', g.title), h('div', 'game-s', g.desc));
      const bestEl = h('div', 'game-best');
      if (best) { bestEl.append(icon('1f3c6', 'ic-sm'), document.createTextNode(` Kỷ lục: ${best}`)); } else bestEl.textContent = 'Chưa chơi';
      txt.append(bestEl);
      b.append(icw, txt);
      b.onclick = () => chooseTopic(g);
      grid.append(b);
    });
    body.append(grid);
  }

  function chooseTopic(g) {
    body.replaceChildren();
    title.textContent = g.title;
    body.append(h('div', 'apps-note', 'Chọn chủ đề từ vựng:'));
    const grid = h('div', 'topics');
    const all = [{ id: '_all', name: 'Tất cả các từ' }, ...eng.topics];
    all.forEach((t) => {
      const ws = t.id === '_all' ? eng.words : eng.words.filter((w) => w.topic === t.id);
      const b = h('button', 'topic');
      b.append(h('img', 'topic-img'), h('div', 'topic-t', t.name), h('div', 'topic-s', `${ws.length} từ`));
      b.firstChild.src = t.id === '_all' ? '/static/screen/icons/1f31f.svg' : `/static/screen/vocab/${ws[0]?.img}`;
      b.onclick = () => runGame(g, ws);
      grid.append(b);
    });
    body.append(grid);
  }

  function runGame(g, words) {
    if (blocked('games')) { send({ type: 'app', app: 'games' }); return; }
    body.replaceChildren();
    const stage = h('div', 'gstage');
    body.append(stage);
    gameRunning = true;
    const ctx = { words, allWords: eng.words, speak, speakWait, sfx, img: (w) => `/static/screen/vocab/${w.img}` };
    g.run(stage, ctx, (res) => {
      if (!gameRunning || !stage.isConnected) return;
      gameRunning = false;
      send({ type: 'game_result', ...res });
      showResult(g, words, res);
    });
  }

  function showResult(g, words, res) {
    body.replaceChildren();
    const ratio = res.total ? res.score / res.total : 0;
    const stars = ratio >= 0.9 ? 3 : ratio >= 0.6 ? 2 : 1;
    const box = h('div', 'result');
    const st = h('div', 'stars');
    for (let i = 0; i < 3; i++) st.append(icon(i < stars ? '2b50' : '2b50', i < stars ? 'star on' : 'star'));
    box.append(st, h('div', 'result-t', `${res.score}${g.id === 'match' ? '/10 điểm' : ` / ${res.total}`}`));
    const rec = h('div', 'result-rec', '');
    box.append(rec);
    const again = h('button', 'primary', 'Chơi lại');
    const other = h('button', null, 'Trò khác');
    again.onclick = () => runGame(g, words);
    other.onclick = () => open('games');
    const btns = h('div', 'result-btns');
    btns.append(again, other);
    box.append(btns);
    body.append(box);
    if (stars >= 2) confetti(box);
    sfx('win');
    const praise = stars === 3 ? 'Xuất sắc! Bạn giỏi quá!' : stars === 2 ? 'Giỏi lắm! Cố thêm chút nữa nhé!' : 'Bạn đã cố gắng rồi! Chơi lại để giỏi hơn nhé!';
    setTimeout(() => speak([['vi', praise]]), 700);
    showResult.rec = rec;
  }

  function confetti(where) {
    const layer = h('div', 'confetti');
    const colors = ['#f472b6', '#facc15', '#34d399', '#60a5fa', '#a78bfa', '#fb923c'];
    for (let i = 0; i < 40; i++) {
      const p = h('i');
      p.style.left = `${Math.random() * 100}%`;
      p.style.background = colors[i % colors.length];
      p.style.animationDelay = `${Math.random() * 0.6}s`;
      p.style.animationDuration = `${1.6 + Math.random() * 1.2}s`;
      p.style.setProperty('--x', `${(Math.random() - 0.5) * 160}px`);
      p.style.setProperty('--r', `${Math.random() * 720}deg`);
      layer.append(p);
    }
    where.append(layer);
    setTimeout(() => layer.remove(), 3500);
  }

  // ---------- now playing (audio) ----------
  function markPlaying() {
    const id = state?.media?.id;
    const paused = !!state?.media?.paused;
    document.querySelectorAll('#apps .row[data-id]').forEach((r) => {
      r.classList.toggle('playing', r.dataset.id === id);
      r.classList.toggle('paused', r.dataset.id === id && paused);
    });
  }

  function updateTransport(bar, media, position = media?.pos) {
    bar.querySelector('.pbar-time').textContent = media
      ? (media.duration ? `${fmt(position)} / ${fmt(media.duration)}` : fmt(position))
      : 'Chưa phát';
    bar.querySelector('[data-a=toggle]').textContent = media && !media.paused ? 'Tạm dừng' : 'Phát';
    for (const button of bar.querySelectorAll('[data-a]')) button.disabled = !media;
  }

  function tick() {
    const m = state && state.media;
    const pos = m ? m.pos + (m.paused || m.held ? 0 : Date.now() / 1000 - m.t) : 0;
    mini.classList.toggle('hidden', !m);
    if (m) {
      $('#np-title').textContent = `${m.kind === 'books' ? '📖' : '🎵'} ${m.title}`;
      $('#np-toggle').textContent = m.paused ? '▶' : '⏸';
      $('#np-time').textContent = m.duration ? `${fmt(pos)} / ${fmt(m.duration)}` : fmt(pos);
    }
    const bar = player.firstElementChild;
    if (bar) updateTransport(bar, m, pos);
    if (reader && reader.spans.length && m && m.id === reader.id) {
      let k = 0;
      while (k + 1 < reader.marks.length && reader.marks[k + 1][0] <= pos) k++;
      reader.spans.forEach((s, j) => s.classList.toggle('now', j === k));
      const cur = reader.spans[k];
      if (cur && !cur.dataset.seen) {
        reader.spans.forEach((s) => delete s.dataset.seen);
        cur.dataset.seen = '1';
        cur.scrollIntoView({ block: 'center', behavior: 'smooth' });
      }
    }
  }
  setInterval(tick, 250);
  $('#np-toggle').onclick = () => send({ type: 'media_ctl', action: state?.media?.paused ? 'resume' : 'pause' });
  $('#np-stop').onclick = () => send({ type: 'media_ctl', action: 'stop' });
  $('#np-title').onclick = () => open(state?.media?.kind === 'books' ? 'books' : 'music');

  // open a view straight from the URL (screen tests): /screen/#app=games
  const startView = location.hash.match(/^#app=(\w+)/);
  if (startView) setTimeout(() => open(startView[1]), 600);

  // ---------- from the brain ----------
  return {
    onState(s) {
      const prevBlocked = state?.fun?.blocked?.join();
      state = s;
      if (s.fun) displayVolume(s.fun.volume);
      if (player.firstElementChild) updateTransport(player.firstElementChild, s.media);
      markPlaying();
      if (view === 'home' && prevBlocked !== s.fun?.blocked?.join()) open('home');
    },
    onMessage(msg) {
      if (msg.type === 'app') {
        if (msg.open) open(msg.open);
        else if (view) close();
      } else if (msg.type === 'media_cmd' && msg.action === 'volume') {
        if (state?.fun) state.fun.volume = msg.volume;
        displayVolume(msg.volume);
      } else if (msg.type === 'media_cmd' && video) {
        if (msg.action === 'pause') video.pause();
        else if (msg.action === 'resume') resumeVideo();
        else if (msg.action === 'stop') closeVideo();
      } else if (msg.type === 'media_cmd' && msg.action === 'stop' && view === 'videos') {
        closeVideo();
      } else if (msg.type === 'library') {
        lib = null;
        if (['books', 'music', 'videos'].includes(view) && !video && !reader) open(view);
      } else if (msg.type === 'game_saved' && msg.record && showResult.rec?.isConnected) {
        showResult.rec.textContent = '🏆 Kỷ lục mới!';
      }
    },
    isOpen: () => view !== null,
  };
}
