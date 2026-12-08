const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  kids.forEach((k) => k != null && e.append(k));
  return e;
};
const SVGNS = 'http://www.w3.org/2000/svg';
const icon = (name) => {
  const s = document.createElementNS(SVGNS, 'svg');
  const u = document.createElementNS(SVGNS, 'use');
  u.setAttribute('href', `#i-${name}`);
  s.append(u);
  return s;
};

const toLogin = () => { location.replace(`/parent/login${location.hash}`); return new Promise(() => {}); };
async function api(path, opts = {}) {
  const r = await fetch(`/api/parent/${path}`, { headers: { 'Content-Type': 'application/json' }, ...opts });
  if (r.status === 401) return toLogin();
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}
const put = (p, b) => api(p, { method: 'PUT', body: JSON.stringify(b) });
const post = (p, b) => api(p, { method: 'POST', body: JSON.stringify(b) });
const del = (p) => api(p, { method: 'DELETE' });

const EVENT_VI = {
  posture: 'Nhắc tư thế', phone: 'Nhắc cất điện thoại', break: 'Nhắc nghỉ giải lao', praise: 'Khen ngồi đúng',
  left: 'Rời bàn học', returned: 'Quay lại bàn học', greet: 'Chào con', dark: 'Bàn tối, tự tăng sáng',
  calibrated: 'Đã ghi nhớ tư thế chuẩn', calibration_failed: 'Chưa ghi nhớ được tư thế',
  study_start: 'Bắt đầu học', study_end: 'Kết thúc học', parent_message: 'Tin nhắn của bố mẹ',
  media: 'Nghe / xem', game: 'Chơi trò chơi tiếng Anh',
};
// kind -> [icon, colour, filter category]
const EVENT_STYLE = {
  posture: ['posture', 'warn', 'alert'], phone: ['phone', 'warn', 'alert'], break: ['clock', 'info', 'alert'],
  dark: ['bulb', 'info', 'alert'], calibration_failed: ['target', 'warn', 'alert'],
  praise: ['heart', 'ok', 'study'], calibrated: ['target', 'ok', 'study'], study_start: ['book', 'ok', 'study'],
  study_end: ['book', '', 'study'], greet: ['heart', '', 'study'], left: ['user', '', 'study'], returned: ['user', 'ok', 'study'],
  parent_message: ['send', 'info', 'msg'],
};
const POSTURE_VI = { too_close: 'cúi sát', head_down: 'cúi đầu', head_tilt: 'nghiêng đầu', shoulder_tilt: 'lệch vai', chin_rest: 'chống cằm' };
const TTS_VI = {
  gemini: ['Google AI Studio · online', 'ok'],
  azure: ['Azure · online', 'ok'],
  piper: ['Piper · offline', 'ok'],
  espeak: ['espeak · giọng máy', 'warn'],
};
const VOICE_VI = {
  ready: ['Sẵn sàng', 'ok'], ready_no_wake: ['Không có từ đánh thức', 'warn'], no_mic: ['Chưa có micro', 'bad'],
  disabled: ['Đang tắt', 'warn'], starting: ['Đang khởi động', 'warn'],
};
const PAGES = {
  overview: ['Tổng quan', 'Hôm nay con học thế nào'],
  stats: ['Thống kê', 'Thói quen học tập trong 7 ngày gần nhất'],
  chat: ['Trò chuyện', 'Con đã nói chuyện gì với Lumi'],
  fun: ['Giải trí & học', 'Sách nói, nhạc, video, từ mới tiếng Anh và trò chơi'],
  profile: ['Hồ sơ của con', 'Giúp Lumi hiểu con hơn'],
  settings: ['Cài đặt', 'Giọng nói, nhắc nhở và nhận diện'],
};
// [key, label, description, step]
const SETTING_GROUPS = [
  ['posture', 'Tư thế ngồi', [
    ['rules.posture_bad_seconds', 'Nhắc sau khi ngồi sai', 'giây liên tục', 1],
    ['rules.posture_cooldown_s', 'Nhắc lại cùng lỗi sau', 'giây', 10],
    ['rules.too_close_ratio', 'Độ nhạy "cúi sát"', '1.3 = mặt to hơn 30% so với tư thế chuẩn', 0.05],
    ['rules.head_down_ratio', 'Độ nhạy "cúi đầu"', 'nhỏ hơn = ít nhạy hơn', 0.05],
    ['rules.head_tilt_deg', 'Nghiêng đầu quá', 'độ', 1],
    ['rules.shoulder_tilt_deg', 'Lệch vai quá', 'độ', 1],
    ['rules.calibrate_on_study_start', 'Ghi nhớ tư thế khi bắt đầu học', 'Lumi nhắc con ngồi thẳng vài giây', 'bool'],
  ]],
  ['phone', 'Điện thoại', [
    ['rules.phone_seconds', 'Nhắc sau khi cầm điện thoại', 'giây trong giờ học', 1],
    ['rules.phone_cooldown_s', 'Nhắc lại sau', 'giây', 10],
  ]],
  ['book', 'Giờ học & nghỉ ngơi', [
    ['rules.break_after_min', 'Nhắc nghỉ giải lao sau', 'phút học liên tục', 5],
    ['rules.break_repeat_min', 'Nhắc nghỉ lại nếu con chưa nghỉ', 'phút', 1],
    ['rules.praise_after_min', 'Khen khi ngồi đúng liên tục', 'phút', 1],
    ['rules.praise_cooldown_min', 'Khen lại sau ít nhất', 'phút', 1],
    ['rules.greet_after_absent_min', 'Chào khi con quay lại bàn sau', 'phút vắng mặt', 1],
    ['rules.absent_seconds', 'Rời bàn bao lâu thì tính là nghỉ', 'giây', 5],
    ['rules.alert_gap_s', 'Khoảng cách tối thiểu giữa 2 lần nhắc', 'giây', 5],
  ]],
  ['bulb', 'Ánh sáng & trò chuyện AI', [
    ['lamp.study_light_on_start', 'Bật đèn học khi bắt đầu học', 'mặc định: trung tính 60%, ánh sáng khuyến nghị cho đọc viết', 'bool'],
    ['lamp.study_mode', 'Màu đèn học', 'dùng khi bắt đầu học, khi nói "đèn học" hoặc khi bật đèn', [['neutral', 'Trung tính (khuyến nghị)'], ['warm', 'Vàng'], ['cool', 'Trắng']]],
    ['lamp.study_brightness', 'Độ sáng đèn học', '% (khuyến nghị 60)', 5],
    ['lamp.auto_light', 'Tự tăng sáng khi bàn học tối', 'dựa vào độ sáng camera', 'bool'],
    ['rules.dark_luma', 'Ngưỡng "bàn học tối"', '0–255, cao hơn = tăng sáng sớm hơn', 1],
    ['rules.dark_seconds', 'Tối liên tục bao lâu thì tăng sáng', 'giây', 5],
    ['rules.dark_cooldown_min', 'Tự tăng sáng lại sau ít nhất', 'phút', 1],
    ['llm.daily_turn_limit', 'Số lượt trò chuyện tối đa mỗi ngày', 'giới hạn thời gian nói chuyện', 5],
    ['llm.model', 'Mô hình AI', 'Claude', 'readonly'],
  ]],
  ['play', 'Giải trí & học', [
    ['fun.allow_in_study', 'Cho xem video, chơi game, nghe truyện trong giờ học', 'tắt: chỉ cho nghe nhạc và học từ mới khi đang học', 'bool'],
    ['fun.daily_limit_min', 'Giới hạn xem video và chơi game mỗi ngày', 'phút, 0 = không giới hạn', 5],
    ['fun.volume', 'Âm lượng nhạc, truyện và video', '0–100 %', 5],
  ]],
];
const QUICK_MSG = ['Con nhớ uống nước nhé!', 'Nghỉ tay 5 phút đi con.', 'Bố mẹ yêu con!', 'Học xong xuống ăn cơm nhé.'];
const EDGES = [[0, 1], [0, 2], [1, 3], [2, 4], [5, 6], [5, 7], [7, 9], [6, 8], [8, 10], [5, 11], [6, 12], [11, 12]];
const fmtTime = (t) => new Date(t * 1000).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
const fmtDur = (sec) => {
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  return h ? `${h} giờ ${String(m).padStart(2, '0')} phút` : `${m} phút`;
};
const DOW = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
let state = null;
let ws = null;
let currentTab = 'overview';
let yesterday = null;
let events = [];
let evFilter = 'all';
let lastVision = 0;

function toast(text) {
  const t = $('#toast');
  t.textContent = text;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), 3200);
}
const guard = (fn) => (...a) => Promise.resolve(fn(...a)).catch((e) => toast(`Lỗi: ${e.message}`));

// cmp: [text, 'up' | 'down' | '']
function kpi(iconName, value, unit, label, level = '', cmp = null) {
  return el('div', { className: `kpi ${level}` },
    el('div', { className: 'kpi-top' }, el('span', { textContent: label }), el('div', { className: 'ic' }, icon(iconName))),
    el('b', {}, String(value), unit ? el('small', { textContent: unit }) : null),
    cmp ? el('div', { className: `cmp ${cmp[1]}`, textContent: cmp[0] }) : null);
}
// Compare today with yesterday. lowerIsBetter flips the colour.
function vsYesterday(today, prev, unit, lowerIsBetter = false) {
  if (prev == null) return null;
  const d = Math.round((today - prev) * 10) / 10;
  if (!d) return [`Hôm qua: ${prev} ${unit}`, ''];
  const good = lowerIsBetter ? d < 0 : d > 0;
  return [`${d > 0 ? '▲' : '▼'} ${Math.abs(d)} ${unit} so với hôm qua`, good ? 'up' : 'down'];
}

// ---------- theme ----------
function setTheme(t) {
  if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t;
  else delete document.documentElement.dataset.theme;
  try { if (t === 'light' || t === 'dark') localStorage.setItem('lumi-theme', t); else localStorage.removeItem('lumi-theme'); } catch (e) { /* private mode */ }
  $$('[data-theme-set]').forEach((b) => b.classList.toggle('on', b.dataset.themeSet === (t || 'auto')));
}
$$('[data-theme-set]').forEach((b) => { b.onclick = () => setTheme(b.dataset.themeSet); });
setTheme(document.documentElement.dataset.theme || 'auto');

async function logout() {
  try { await fetch('/api/parent/logout', { method: 'POST' }); } catch (e) { /* ignore */ }
  location.replace('/parent/login');
}
$$('[data-logout]').forEach((b) => { b.onclick = logout; });
$('#today-date').textContent = new Date().toLocaleDateString('vi-VN', { weekday: 'long', day: 'numeric', month: 'numeric', year: 'numeric' });

// ---------- navigation ----------
const loaders = { overview: loadOverview, stats: loadStats, chat: () => loadChat(), fun: loadFun, profile: loadProfile, settings: loadSettings };
function showTab(tab) {
  const changed = currentTab !== tab;
  currentTab = tab;
  $$('.nav button').forEach((x) => {
    const active = x.dataset.tab === tab;
    x.classList.toggle('active', active);
    if (active) x.setAttribute('aria-current', 'page');
    else x.removeAttribute('aria-current');
  });
  $$('.tab').forEach((s) => s.classList.toggle('hidden', s.id !== `tab-${tab}`));
  const [title, sub] = PAGES[tab];
  $('#page-title').textContent = title;
  $('#page-sub').textContent = sub;
  if (location.hash !== `#${tab}`) history.replaceState(null, '', `#${tab}`);
  if (changed) window.scrollTo(0, 0);
  guard(loaders[tab])();
  updateVideoWanted();
}
$$('.nav button').forEach((b) => { b.onclick = () => showTab(b.dataset.tab); });

// ---------- websocket ----------
function connect() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws?role=parent`);
  ws.onopen = () => { $('#conn-dot').classList.add('ok'); $('#conn-text').textContent = 'Đã kết nối với đèn'; };
  ws.onclose = async () => {
    $('#conn-dot').classList.remove('ok');
    $('#conn-text').textContent = 'Mất kết nối, đang thử lại…';
    renderLamp(null);
    try { if ((await fetch('/api/parent/overview')).status === 401) return toLogin(); } catch (e) { /* offline */ }
    setTimeout(connect, 3000);
  };
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type === 'state') applyState(m.state);
    else if (m.type === 'vision') drawVision(m);
    else if (m.type === 'event') addEvent({ t: m.t, kind: m.kind, data: m.data });
    else if (m.type === 'toast') toast(m.text);
  };
}
function send(message) {
  if (ws?.readyState !== WebSocket.OPEN) {
    toast('Mất kết nối với Lumi. Hãy thử lại sau.');
    return false;
  }
  ws.send(JSON.stringify(message));
  return true;
}
const tag = (text, level = '', ic = null) => el('span', { className: `tag ${level}` }, ic ? icon(ic) : null, text);

function renderDevices(s) {
  const v = VOICE_VI[s.voice] || [s.voice || '—', 'warn'];
  const [tts, ttsLvl] = TTS_VI[s.tts] || ['Không có', 'bad'];
  const rows = [
    ['Camera AI', s.vision.online ? `${s.vision.fps || 0} FPS` : 'Ngoại tuyến', s.vision.online ? 'ok' : 'bad'],
    ['Micro', ...v],
    ['Giọng nói', tts.split(' · ')[0], ttsLvl],
    ['Đèn', s.lamp.connected ? (s.lamp.estimated ? 'ESP32 · ước tính' : 'ESP32')
      : s.lamp.simulated ? 'Giả lập' : 'Chưa kết nối', s.lamp.connected ? 'ok' : 'warn'],
    ['Trò chuyện AI', s.llm ? 'Sẵn sàng' : 'Chưa có khóa', s.llm ? 'ok' : 'warn'],
  ];
  const make = () => rows.map(([name, val, lvl]) => el('li', {},
    el('span', {}, el('i', { className: `st ${lvl}` }), name), el('b', { textContent: val })));
  $('#devices').replaceChildren(...make());
  $('#devices-m').replaceChildren(...make());
}

function renderHero(s) {
  const who = s.child || 'Con';
  const v = s.vision;
  const now = Date.now() / 1000;
  const flags = v.flags || [];
  let title;
  const studied = s.study_since ? Math.max(0, now - s.study_since) : 0;
  if (s.study) title = studied >= 60 ? `${who} đã học ${fmtDur(studied)}` : `${who} vừa bắt đầu học`;
  else if (!v.online) title = 'Camera AI chưa hoạt động';
  else title = v.present ? `${who} đang ở bàn học` : `${who} chưa ngồi vào bàn học`;
  $('#hero-title').textContent = title;
  $('#hero-kicker').textContent = s.study ? 'Đang trong giờ học' : 'Ngoài giờ học';

  const tags = [];
  if (v.online && v.present) {
    if (v.calibrating) tags.push(tag('Đang ghi nhớ tư thế…', '', 'target'));
    else if (flags.length) tags.push(tag(`Tư thế: ${flags.map((f) => POSTURE_VI[f] || f).join(', ')}`, 'bad', 'posture'));
    else if (v.has_baseline) tags.push(tag('Ngồi đúng tư thế', 'ok', 'check'));
    else tags.push(tag('Chưa ghi nhớ tư thế chuẩn', 'warn', 'target'));
    if (v.phone) tags.push(tag('Đang cầm điện thoại', 'bad', 'phone'));
  } else if (s.study && v.online) {
    tags.push(tag('Đang rời bàn', 'warn', 'user'));
  }
  if (s.speaking) tags.push(tag('Lumi đang nói', '', 'speaker'));
  else if (s.listening) tags.push(tag('Lumi đang nghe', '', 'chat'));
  else if (s.speech_preparing) tags.push(tag('Lumi đang chuẩn bị trả lời', '', 'chat'));
  tags.push(tag(s.lamp.power ? `Đèn ${s.lamp.brightness}%` : 'Đèn tắt', '', 'bulb'));
  const APP_VI = { books: 'Sách nói', music: 'Nghe nhạc', videos: 'Xem video', words: 'Học từ mới', games: 'Trò chơi tiếng Anh' };
  if (s.media) tags.push(tag(`${s.media.paused ? 'Tạm dừng' : s.media.kind === 'books' ? 'Đang nghe truyện' : 'Đang phát nhạc'}: ${s.media.title}`, '', 'speaker'));
  if (s.video && s.video.title) tags.push(tag(`Đang xem: ${s.video.title}`, '', 'play'));
  else if (s.app && APP_VI[s.app]) tags.push(tag(`Màn hình: ${APP_VI[s.app]}`, '', 'play'));
  if (s.fun && s.fun.limit_min) tags.push(tag(`Giải trí ${s.fun.used_min}/${s.fun.limit_min} phút`, s.fun.over_limit ? 'warn' : '', 'clock'));
  $('#hero-tags').replaceChildren(...tags);

  let mood = '';
  if (s.study && (flags.length || v.phone)) mood = 'concerned';
  else if (s.face === 'happy') mood = 'happy';
  else if (s.face === 'sleepy' && !s.study) mood = 'sleepy';
  $('#hero-face').className = `lumi-face ${mood}`;

  const b = $('#p-study');
  b.replaceChildren(icon(s.study ? 'clock' : 'book'), s.study ? 'Kết thúc giờ học' : 'Bắt đầu giờ học');
  b.classList.toggle('primary', !s.study);
}

function renderToday(s) {
  const t = s.today;
  const y = yesterday;
  const yPosture = y ? Object.entries(y.alerts || {}).filter(([k]) => k !== 'phone' && k !== 'break').reduce((a, [, n]) => a + n, 0) : null;
  $('#today-cards').replaceChildren(
    kpi('book', t.study_min, 'phút', 'Thời gian học', 'ok', vsYesterday(t.study_min, y ? Math.round(y.study_s / 60) : null, 'phút')),
    kpi('posture', t.posture_alerts, 'lần', 'Nhắc tư thế', t.posture_alerts > 5 ? 'warn' : '', vsYesterday(t.posture_alerts, yPosture, 'lần', true)),
    kpi('phone', t.phone_min, 'phút', 'Cầm điện thoại khi học', t.phone_min > 5 ? 'bad' : t.phone_min > 0 ? 'warn' : 'ok',
      vsYesterday(t.phone_min, y ? Math.round((y.phone_s / 60) * 10) / 10 : null, 'phút', true)),
    kpi('chat', t.chat_turns, 'lượt', 'Trò chuyện với Lumi', '', y ? [`Hôm qua: ${y.chat_turns || 0} lượt`, ''] : null),
  );
}

function applyState(s) {
  state = s;
  renderDevices(s);
  renderHero(s);
  renderToday(s);

  const w = $('#watchers');
  w.classList.toggle('hidden', !s.watchers);
  w.querySelector('span').textContent = `${s.watchers} đang xem camera`;

  renderLamp(s);
  updateAiOff();
}

let editingBrightness = false;
function renderLamp(s) {
  const busy = s?.lamp_feedback?.phase === 'working';
  for (const control of $$('#p-power, #p-bright, .p-mode')) control.disabled = !s || busy;
  const feedback = $('#parent-lamp-feedback');
  const detail = s?.lamp_feedback;
  const text = s ? detail?.text : 'Mất kết nối với Lumi.';
  feedback.classList.toggle('hidden', !text);
  feedback.dataset.phase = s ? detail?.phase || '' : 'error';
  if (feedback.textContent !== (text || '')) feedback.textContent = text || '';
  if (!s) return;
  const lamp = s.lamp;
  $('#p-power').checked = !!lamp.power;
  if (!editingBrightness || busy) {
    $('#p-bright').value = lamp.brightness;
    $('#p-bright-val').textContent = `${lamp.brightness}%`;
  }
  $$('.p-mode').forEach((b) => {
    const active = lamp.power && b.dataset.mode === lamp.mode;
    b.classList.toggle('active', active);
    b.setAttribute('aria-pressed', String(active));
  });
  $('#lamp-src').textContent = lamp.connected
    ? (lamp.estimated ? 'Độ sáng và màu đèn được ước tính.' : '')
    : lamp.simulated ? 'Đang dùng đèn giả lập.' : 'ESP32 chưa kết nối.';
}
setInterval(() => { if (state && state.study) renderHero(state); }, 20000);

// ---------- AI view ----------
function paintAiBackground(ctx, W, H) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#0f172a');
  g.addColorStop(1, '#1e1b4b');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(148,163,184,.08)';
  ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 48) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = 0; y < H; y += 48) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
}
function updateAiOff() {
  const stale = Date.now() - lastVision > 5000;
  $('#ai-off').classList.toggle('hidden', !stale);
  if (stale) {
    $('#ai-off').textContent = state && !state.vision.online ? 'Camera AI chưa gửi dữ liệu' : 'Đang chờ dữ liệu…';
    $('#ai-fps').textContent = '—';
  }
}
setInterval(updateAiOff, 2000);
paintAiBackground($('#aiview').getContext('2d'), $('#aiview').width, $('#aiview').height);

function drawVision(v) {
  lastVision = Date.now();
  const c = $('#aiview');
  if (!c.offsetParent) return;
  $('#ai-off').classList.add('hidden');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  paintAiBackground(ctx, W, H);
  $('#ai-fps').textContent = v.fps ? `${v.fps} FPS` : '—';
  const kp = v.kp || [];
  const bad = (v.flags || []).length > 0;
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.strokeStyle = bad ? '#f87171' : '#34d399';
  for (const [a, b] of EDGES) {
    if (kp[a] && kp[b] && kp[a][2] > 0.3 && kp[b][2] > 0.3) {
      ctx.beginPath();
      ctx.moveTo(kp[a][0] * W, kp[a][1] * H);
      ctx.lineTo(kp[b][0] * W, kp[b][1] * H);
      ctx.stroke();
    }
  }
  ctx.fillStyle = '#e0e7ff';
  kp.forEach(([x, y, s]) => { if (s > 0.3) { ctx.beginPath(); ctx.arc(x * W, y * H, 5, 0, 7); ctx.fill(); } });
  ctx.lineWidth = 3;
  ctx.strokeStyle = '#fb923c';
  ctx.font = '600 16px "Be Vietnam Pro", Segoe UI, sans-serif';
  (v.phones || []).forEach(({ box, score }) => {
    const [x0, y0, x1, y1] = [box[0] * W, box[1] * H, box[2] * W, box[3] * H];
    ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
    const label = `Điện thoại ${Math.round(score * 100)}%`;
    ctx.fillStyle = '#fb923c';
    ctx.fillRect(x0, y0 - 24, ctx.measureText(label).width + 12, 24);
    ctx.fillStyle = '#111827';
    ctx.fillText(label, x0 + 6, y0 - 7);
  });
  const parts = [v.present ? 'Có người ngồi học' : 'Không thấy ai'];
  if (v.calibrating) parts.push('đang ghi nhớ tư thế chuẩn');
  if (bad) parts.push(`tư thế: ${(v.flags || []).map((f) => POSTURE_VI[f] || f).join(', ')}`);
  if (v.phone) parts.push('đang cầm điện thoại');
  if (!v.has_baseline) parts.push('chưa ghi nhớ tư thế chuẩn');
  $('#ai-status').textContent = parts.join(' · ');
}

// ---------- live video (WebRTC / WHEP via /api/parent/whep) ----------
const player = { pc: null, want: false, retry: 0, retryTimer: null, stopTimer: null, watchdog: null };
function setLive(kind, text) {
  $('#live-badge').className = `live ${kind}`;
  $('#live-badge span').textContent = text;
}
function playerMsg(text, { spin = false, retry = false } = {}) {
  $('#player-msg').classList.toggle('hidden', !text);
  $('#player-msg .spinner').classList.toggle('hidden', !spin);
  $('#player-msg p').textContent = text || '';
  $('#player-retry').classList.toggle('hidden', !retry);
}
function closePc() {
  clearTimeout(player.watchdog);
  if (player.pc) { player.pc.ontrack = null; player.pc.onconnectionstatechange = null; player.pc.close(); }
  player.pc = null;
  $('#video').srcObject = null;
}
function iceGathered(pc, ms) {
  if (pc.iceGatheringState === 'complete') return Promise.resolve();
  return new Promise((res) => {
    const done = () => { pc.removeEventListener('icegatheringstatechange', check); clearTimeout(t); res(); };
    const check = () => pc.iceGatheringState === 'complete' && done();
    const t = setTimeout(done, ms);
    pc.addEventListener('icegatheringstatechange', check);
  });
}
function videoFailed(msg) {
  closePc();
  if (!player.want) return;
  setLive('off', 'Mất tín hiệu');
  playerMsg(msg, { retry: true });
  const wait = Math.min(15, 2 ** player.retry) * 1000;
  player.retry += 1;
  clearTimeout(player.retryTimer);
  player.retryTimer = setTimeout(startVideo, wait);
}
async function startVideo() {
  clearTimeout(player.retryTimer);
  if (player.pc || !player.want) return;
  if (!window.RTCPeerConnection) { setLive('off', 'Không hỗ trợ'); playerMsg('Trình duyệt này không phát được video WebRTC.'); return; }
  setLive('', 'Đang kết nối');
  playerMsg('Đang kết nối camera…', { spin: true });
  const pc = new RTCPeerConnection();
  player.pc = pc;
  pc.addTransceiver('video', { direction: 'recvonly' });
  pc.ontrack = (e) => {
    const v = $('#video');
    v.srcObject = e.streams[0] || new MediaStream([e.track]);
    v.play().catch(() => {});
  };
  pc.onconnectionstatechange = () => {
    if (pc !== player.pc) return;
    if (['failed', 'disconnected', 'closed'].includes(pc.connectionState)) videoFailed('Mất kết nối với camera.');
  };
  try {
    await pc.setLocalDescription(await pc.createOffer());
    await iceGathered(pc, 1500);
    if (pc !== player.pc) return;
    const r = await fetch('/api/parent/whep', { method: 'POST', headers: { 'Content-Type': 'application/sdp' }, body: pc.localDescription.sdp });
    if (r.status === 401) { toLogin(); return; }
    if (r.status !== 201) throw new Error(r.status === 502 ? 'Camera chưa phát hình. Dịch vụ camera có thể đang khởi động.' : `Lỗi máy chủ ${r.status}.`);
    const sdp = await r.text();
    if (pc !== player.pc) return;
    await pc.setRemoteDescription({ type: 'answer', sdp });
    player.watchdog = setTimeout(() => { if (pc === player.pc && !$('#video').videoWidth) videoFailed('Không nhận được hình từ camera.'); }, 12000);
  } catch (e) {
    if (pc === player.pc) videoFailed(e instanceof TypeError ? 'Không kết nối được với đèn.' : e.message);
  }
}
$('#video').addEventListener('playing', () => {
  player.retry = 0;
  clearTimeout(player.watchdog);
  setLive('on', 'TRỰC TIẾP');
  playerMsg(null);
});
function updateVideoWanted() {
  const want = currentTab === 'overview' && document.visibilityState === 'visible';
  clearTimeout(player.stopTimer);
  if (want) {
    player.want = true;
    if (!player.pc) startVideo();
  } else if (player.want) {
    // short grace period so quick tab switches don't reconnect
    player.stopTimer = setTimeout(() => {
      player.want = false;
      clearTimeout(player.retryTimer);
      closePc();
      setLive('', 'Tạm dừng');
      playerMsg('Video tạm dừng khi bạn không xem.');
    }, 8000);
  }
}
document.addEventListener('visibilitychange', updateVideoWanted);
$('#player-retry').onclick = () => { player.retry = 0; closePc(); startVideo(); };
$('#snap').onclick = () => {
  const v = $('#video');
  if (!v.videoWidth) { toast('Chưa có hình để chụp'); return; }
  const c = el('canvas', { width: v.videoWidth, height: v.videoHeight });
  c.getContext('2d').drawImage(v, 0, 0);
  const d = new Date();
  const stamp = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}-${String(d.getHours()).padStart(2, '0')}${String(d.getMinutes()).padStart(2, '0')}`;
  c.toBlob((blob) => {
    const a = el('a', { href: URL.createObjectURL(blob), download: `lumi-${stamp}.png` });
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 3000);
    toast('Đã lưu ảnh chụp');
  }, 'image/png');
};
const toggleFullscreen = () => {
  const p = $('#player'), v = $('#video');
  if (document.fullscreenElement) document.exitFullscreen();
  else if (p.requestFullscreen) p.requestFullscreen();
  else if (v.webkitEnterFullscreen) v.webkitEnterFullscreen();
};
$('#fullscreen').onclick = toggleFullscreen;
$('#video').ondblclick = toggleFullscreen;

// ---------- overview ----------
function eventLabel(ev) {
  let label = EVENT_VI[ev.kind] || ev.kind;
  if (ev.kind === 'posture' && ev.data && ev.data.type) label += `: ${POSTURE_VI[ev.data.type] || ev.data.type}`;
  if (ev.kind === 'study_end' && ev.data) label += ` (${ev.data.minutes} phút)`;
  if (ev.kind === 'parent_message' && ev.data) label += `: “${ev.data.text}”`;
  return label;
}
function renderEvents() {
  const shown = events.filter((e) => evFilter === 'all' || (EVENT_STYLE[e.kind] || [])[2] === evFilter);
  $('#events').replaceChildren(...(shown.length ? shown.map((ev) => {
    const [ic, lvl] = EVENT_STYLE[ev.kind] || ['clock', ''];
    return el('li', {}, el('span', { className: `ev ${lvl}` }, icon(ic)), el('span', { textContent: eventLabel(ev) }), el('time', { textContent: fmtTime(ev.t) }));
  }) : [el('li', { className: 'empty', textContent: evFilter === 'all' ? 'Chưa có hoạt động nào hôm nay.' : 'Không có hoạt động nào thuộc loại này.' })]));
}
function addEvent(ev) {
  events.unshift(ev);
  events = events.slice(0, 120);
  renderEvents();
}
$$('#ev-filters button').forEach((b) => {
  b.onclick = () => {
    evFilter = b.dataset.f;
    $$('#ev-filters button').forEach((x) => x.classList.toggle('on', x === b));
    renderEvents();
  };
});

async function loadOverview() {
  const [o, rows] = await Promise.all([api('overview'), api('stats?days=2').catch(() => null)]);
  yesterday = rows && rows.length > 1 ? (rows[0].stats || { study_s: 0, phone_s: 0, alerts: {}, chat_turns: 0 }) : null;
  applyState(o.state);
  const today = new Date().toDateString();
  events = o.events.filter((e) => new Date(e.t * 1000).toDateString() === today).reverse();
  renderEvents();
}

$('#p-power').onchange = (e) => {
  const requested = e.target.checked;
  e.target.checked = !!state?.lamp.power;
  send({ type: 'lamp', power: requested });
};
$('#p-bright').oninput = (e) => {
  editingBrightness = true;
  $('#p-bright-val').textContent = `${e.target.value}%`;
};
$('#p-bright').onchange = (e) => {
  editingBrightness = false;
  if (!send({ type: 'lamp', brightness: Number(e.target.value), silent: true })) renderLamp(state);
};
$('#p-bright').onpointercancel = () => { editingBrightness = false; renderLamp(state); };
$$('.p-mode').forEach((b) => { b.onclick = () => send({ type: 'lamp', mode: b.dataset.mode }); });
$('#p-study').onclick = () => state && send({ type: 'study', on: !state.study });
$('#p-calib').onclick = () => { send({ type: 'calibrate' }); toast('Lumi sẽ nhắc con ngồi thẳng để ghi nhớ tư thế'); };
const sayCount = () => { $('#say-count').textContent = `${$('#say-text').value.length}/300`; };
$('#say-text').oninput = sayCount;
$('#say-quick').replaceChildren(...QUICK_MSG.map((m) => {
  const b = el('button', { type: 'button', textContent: m });
  b.onclick = () => { $('#say-text').value = m; sayCount(); $('#say-text').focus(); };
  return b;
}));
$('#say-form').onsubmit = guard(async (e) => {
  e.preventDefault();
  const text = $('#say-text').value.trim();
  if (!text) return;
  await post('say', { text });
  $('#say-text').value = '';
  sayCount();
  toast('Đã gửi, Lumi sẽ đọc cho con nghe');
});

// ---------- stats ----------
async function loadStats() {
  const rows = await api('stats?days=7');
  const mins = rows.map((r) => (r.stats ? Math.round(r.stats.study_s / 60) : 0));
  const max = Math.max(30, ...mins);
  const todayStr = rows.length ? rows[rows.length - 1].date : '';
  $('#stats-bars').replaceChildren(...rows.map((r, i) => {
    const col = el('div', { className: 'col' });
    col.style.height = `${(mins[i] / max) * 85}%`;
    return el('div', { className: `bar ${r.date === todayStr ? 'today' : ''}`, title: `${r.date}: ${mins[i]} phút` }, el('span', { className: 'v', textContent: mins[i] }), col);
  }));
  let x = $('#stats-bars').nextElementSibling;
  if (!x || !x.classList.contains('chart-x')) { x = el('div', { className: 'chart-x' }); $('#stats-bars').after(x); }
  x.replaceChildren(...rows.map((r) => {
    const d = new Date(`${r.date}T00:00:00`);
    return el('span', { textContent: r.date === todayStr ? 'Hôm nay' : `${DOW[d.getDay()]} ${r.date.slice(8)}/${r.date.slice(5, 7)}` });
  }));

  const sum = (f) => rows.reduce((a, r) => a + (r.stats ? f(r.stats) : 0), 0);
  const postureOf = (s) => Object.entries(s.alerts || {}).filter(([k]) => k !== 'phone' && k !== 'break').reduce((a, [, v]) => a + v, 0);
  const total = sum((s) => s.study_s / 60);
  const days = rows.filter((r) => r.stats && r.stats.study_s > 0).length;
  $('#week-cards').replaceChildren(
    kpi('book', Math.round(total), 'phút', 'Tổng thời gian học', 'ok', [`${days} ngày có học`, '']),
    kpi('clock', days ? Math.round(total / days) : 0, 'phút', 'Trung bình mỗi ngày học'),
    kpi('posture', sum(postureOf), 'lần', 'Nhắc tư thế'),
    kpi('phone', sum((s) => s.phone_s / 60).toFixed(1), 'phút', 'Cầm điện thoại khi học'),
  );

  const kinds = [...Object.keys(POSTURE_VI), 'phone', 'break'];
  const label = { ...Object.fromEntries(Object.entries(POSTURE_VI).map(([k, v]) => [k, v[0].toUpperCase() + v.slice(1)])), phone: 'Cầm điện thoại', break: 'Nhắc nghỉ giải lao' };
  const counts = kinds.map((k) => sum((s) => (s.alerts || {})[k] || 0));
  const badMin = kinds.map((k) => sum((s) => ((s.bad_s || {})[k] || 0) / 60) + (k === 'phone' ? sum((s) => s.phone_s / 60) : 0));
  const topCount = Math.max(1, ...counts);
  $('#alert-total').textContent = `${counts.reduce((a, b) => a + b, 0)} lần nhắc`;
  $('#alert-breakdown').replaceChildren(...kinds.map((k, i) => hbar(label[k], counts[i] / topCount, `${counts[i]} lần`,
    k === 'break' ? 'ok' : k === 'phone' ? 'warn' : 'accent',
    k === 'break' ? '' : `${badMin[i].toFixed(1)} phút ${k === 'phone' ? 'cầm máy' : 'sai tư thế'}`)));

  const head = el('tr', {}, ...['Ngày', 'Phút học', 'Nhắc tư thế', 'Điện thoại (phút)', 'Khen', 'Trò chuyện'].map((h) => el('th', { textContent: h })));
  const body = rows.slice().reverse().map((r) => {
    const s = r.stats || { study_s: 0, phone_s: 0, alerts: {}, praise: 0, chat_turns: 0 };
    return el('tr', {}, ...[r.date, Math.round(s.study_s / 60), postureOf(s), (s.phone_s / 60).toFixed(1), s.praise || 0, s.chat_turns || 0].map((v) => el('td', { textContent: v })));
  });
  $('#stats-table').replaceChildren(head, ...body);
}

// ---------- chat ----------
async function loadChat(date) {
  const res = await api(`logs/chat${date ? `?date=${date}` : ''}`);
  const sel = $('#chat-date');
  if (!date) {
    sel.replaceChildren(...(res.dates.length ? res.dates : [new Date().toISOString().slice(0, 10)]).map((d) => el('option', { value: d, textContent: d })));
  }
  const log = $('#chat-log');
  log.replaceChildren(...(res.items.length
    ? res.items.map((m) => el('div', { className: `bubble ${m.role}` }, el('time', { textContent: `${m.role === 'child' ? 'Con' : 'Lumi'} · ${fmtTime(m.t)}` }), m.text))
    : [el('p', { className: 'empty', textContent: 'Chưa có cuộc trò chuyện nào trong ngày này.' })]));
  log.scrollTop = log.scrollHeight;
}
$('#chat-date').onchange = (e) => guard(loadChat)(e.target.value);
$('#test-form').onsubmit = async (e) => {
  e.preventDefault();
  const text = $('#test-text').value.trim();
  if (!text) return;
  const box = $('#test-reply');
  box.classList.remove('hidden');
  box.textContent = 'Lumi đang nghĩ…';
  try {
    const r = await post('chat', { text, speak: $('#test-speak').checked });
    box.textContent = r.reply || '(không có trả lời)';
  } catch (err) { box.textContent = `Lỗi: ${err.message}`; }
};

// ---------- profile & memories ----------
const LONG = new Set(['interests', 'goals', 'personality', 'avoid_topics', 'parent_notes']);
async function loadProfile() {
  const { profile, labels } = await api('profile');
  const form = $('#profile-form');
  form.replaceChildren(...Object.keys(labels).map((k) => {
    const input = LONG.has(k) ? el('textarea', { name: k, rows: 2, value: profile[k] || '' }) : el('input', { type: 'text', name: k, value: profile[k] || '' });
    return el('label', { className: LONG.has(k) ? 'wide' : '' }, labels[k], input);
  }), el('button', { type: 'submit', className: 'btn primary', textContent: 'Lưu hồ sơ' }));
  form.onsubmit = guard(async (e) => {
    e.preventDefault();
    await put('profile', Object.fromEntries(new FormData(form)));
    toast('Đã lưu hồ sơ');
  });
  renderMemories(await api('memories'));
  $('#persona').value = (await api('persona')).text;
}
function renderMemories(mem) {
  const s = $('#mem-summary');
  s.classList.toggle('hidden', !mem.summary);
  s.textContent = mem.summary ? `Tóm tắt: ${mem.summary}` : '';
  $('#mem-count').textContent = mem.notes.length ? `${mem.notes.length} ghi nhớ` : '';
  $('#mem-list').replaceChildren(...(mem.notes.length ? mem.notes.map((n, i) => {
    const b = el('button', { className: 'x', title: 'Xóa ghi nhớ này' }, icon('trash'));
    b.onclick = guard(async () => renderMemories(await del(`memories/${i}`)));
    return el('li', {}, el('div', {}, el('small', { textContent: n.date }), n.text), b);
  }) : [el('li', { className: 'empty', textContent: 'Lumi chưa ghi nhớ điều gì.' })]));
}
$('#mem-form').onsubmit = guard(async (e) => {
  e.preventDefault();
  const text = $('#mem-text').value.trim();
  if (!text) return;
  renderMemories(await post('memories', { text }));
  $('#mem-text').value = '';
});
$('#mem-clear').onclick = guard(async () => {
  if (confirm('Xóa toàn bộ ghi nhớ của Lumi về con?')) renderMemories(await del('memories'));
});
$('#persona-save').onclick = guard(async () => { await put('persona', { text: $('#persona').value }); toast('Đã lưu tính cách'); });
$('#persona-reset').onclick = guard(async () => {
  if (!confirm('Khôi phục tính cách mặc định?')) return;
  $('#persona').value = (await put('persona', { reset: true })).text;
  toast('Đã khôi phục');
});

// ---------- settings ----------
const getPath = (obj, path) => path.split('.').reduce((o, k) => (o == null ? o : o[k]), obj);
function voiceLabels() {
  $('#v-vol-val').textContent = `Mức ${$('#v-vol').value}/18`;
  $('#v-speed-val').textContent = `${$('#v-speed').value}%`;
  $('#v-pitch-val').textContent = `${$('#v-pitch').value}%`;
}
['#v-vol', '#v-speed', '#v-pitch'].forEach((s) => { $(s).oninput = voiceLabels; });
const voiceBody = () => ({
  voice_style: $('#v-style').value,
  volume_boost_db: Number($('#v-vol').value),
  speed: Number($('#v-speed').value),
  pitch: Number($('#v-pitch').value),
});

async function loadSettings() {
  const [s, { profile }] = await Promise.all([api('settings'), api('profile')]);
  $('#settings-name').value = profile.name || '';
  const v = s.voice || {};
  $('#v-style').value = v.voice_style ?? 'male';
  $('#v-vol').value = v.volume_boost_db ?? 12;
  $('#v-speed').value = v.speed ?? 100;
  $('#v-pitch').value = v.pitch ?? 100;
  voiceLabels();
  const [tl, lvl] = TTS_VI[v.provider] || ['Không có giọng', 'warn'];
  $('#tts-badge').textContent = tl;
  $('#tts-badge').className = `badge ${lvl}`;

  $('#settings-form').replaceChildren(...SETTING_GROUPS.map(([ic, title, items]) => el('div', { className: 'card' },
    el('div', { className: 'card-head' }, el('h2', {}, icon(ic), title)),
    ...items.map(([key, label, desc, step]) => {
      const val = getPath(s, key);
      let input;
      if (step === 'bool') input = el('label', { className: 'switch' }, el('input', { type: 'checkbox', name: key, checked: !!val }), el('span'));
      else if (step === 'readonly') input = el('input', { type: 'text', value: val ?? '', disabled: true });
      else if (Array.isArray(step)) input = el('select', { name: key, className: 'select' }, ...step.map(([v, t]) => el('option', { value: v, textContent: t, selected: v === val })));
      else input = el('input', { type: 'number', name: key, step, value: val ?? '' });
      return el('div', { className: 'set-row' }, el('div', {}, el('div', { className: 't', textContent: label }), el('div', { className: 'd', textContent: desc })), input);
    }))));
  $('#baseline').textContent = s.baseline ? '✓ Đã ghi nhớ tư thế chuẩn của con.' : 'Chưa ghi nhớ tư thế chuẩn: bấm "Ghi nhớ tư thế" ở Tổng quan khi con ngồi thẳng.';
}
$('#settings-name-form').onsubmit = guard(async (event) => {
  event.preventDefault();
  const name = $('#settings-name');
  const saved = await api('profile', { method: 'PATCH', body: JSON.stringify({ name: name.value }) });
  name.value = saved.profile.name;
  toast('Đã lưu tên học sinh.');
});
$('#settings-save').onclick = guard(async () => {
  const body = { rules: {}, lamp: {}, llm: {}, fun: {}, voice: voiceBody() };
  $$('#settings-form [name]').forEach((i) => {
    const [grp, key] = i.name.split('.');
    body[grp][key] = i.type === 'checkbox' ? i.checked : i.tagName === 'SELECT' ? i.value : Number(i.value);
  });
  await put('settings', body);
  $('#settings-msg').textContent = 'Đã lưu ✓';
  setTimeout(() => { $('#settings-msg').textContent = ''; }, 2500);
});
$('#v-test').onclick = guard(async () => {
  const result = await put('settings', { voice: voiceBody() });
  const [label, level] = TTS_VI[result.voice?.provider] || ['Không có giọng', 'warn'];
  $('#tts-badge').textContent = label;
  $('#tts-badge').className = `badge ${level}`;
  await post('say', { text: 'Chào bạn, mình là Lumi. Mình bật đèn rồi nhé. Hôm nay bạn muốn học gì cùng mình?', test: true });
  $('#v-msg').textContent = 'Lumi đang đọc thử. Với giọng offline có thể mất vài giây.';
  setTimeout(() => { $('#v-msg').textContent = ''; }, 8000);
});

// ---------- entertainment & learning ----------
const KIND_VI = { books: ['Sách nói', 'book'], music: ['Nhạc', 'speaker'], videos: ['Video', 'play'] };
const ACCEPT = { books: 'audio/*,.txt', music: 'audio/*', videos: 'video/mp4,video/webm,.mkv,.mov' };
const mmss = (s) => (s ? `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}` : '—');

async function loadFun() {
  const d = await api('fun');
  const e = d.english, f = d.fun;
  const card = (ic, label, value, unit, note) => el('div', { className: 'kpi' },
    el('div', { className: 'kpi-top' }, el('span', { textContent: label }), el('span', { className: 'ic' }, icon(ic))),
    el('b', {}, String(value), el('small', { textContent: unit })), el('div', { className: 'cmp', textContent: note || '' }));
  $('#fun-kpis').replaceChildren(
    card('book', 'Từ tiếng Anh đã thuộc', e.learned, `/ ${e.total} từ`),
    card('target', 'Lượt chơi hôm nay', e.games_today, 'lượt'),
    card('play', 'Xem video & chơi hôm nay', f.used_min, f.limit_min ? `/ ${f.limit_min} phút` : 'phút', f.limit_min ? '' : 'không giới hạn'),
    card('speaker', 'Thư viện', d.library.books.length + d.library.music.length + d.library.videos.length, 'mục',
      `${d.library.books.length} truyện · ${d.library.music.length} nhạc · ${d.library.videos.length} video`));
  const tags = (list, cls) => (list.length ? list.map((t) => el('span', { className: `tag ${cls || ''}`, textContent: t })) : [el('span', { className: 'muted', textContent: 'Chưa có' })]);
  $('#eng-ring').replaceChildren(ring(e.learned / Math.max(1, e.total), `${e.learned}`, `/ ${e.total} từ đã thuộc`));
  $('#eng-topics').replaceChildren(...(e.topics || []).map((t) => hbar(t.name, t.learned / Math.max(1, t.total), `${t.learned}/${t.total}`, 'ok')));
  const GAME_IC = { pick: ['👂', '#f59e0b'], match: ['🃏', '#a855f7'], spell: ['🧩', '#10b981'], quiz: ['⏱️', '#ef4444'] };
  $('#eng-best').replaceChildren(...Object.entries(e.game_names).map(([g, name]) => {
    const [emo, color] = GAME_IC[g] || ['🎮', '#6366f1'];
    const best = (e.best_by_game || {})[g];
    const c = el('div', { className: 'game-card' }, el('span', { className: 'gc-ic', textContent: emo }),
      el('div', {}, el('div', { className: 'gc-t', textContent: name }),
        el('div', { className: 'gc-v' }, best != null ? `🏆 ${best} điểm` : 'Chưa chơi')));
    c.style.setProperty('--gc', color);
    return c;
  }));
  $('#eng-hard').replaceChildren(...tags(e.hard_words, 'warn'));
  $('#eng-learned').replaceChildren(...tags(e.learned_words));
  $('#eng-history').replaceChildren(
    el('tr', {}, ...['Lúc', 'Trò chơi', 'Điểm', 'Thời gian', 'Từ còn nhầm'].map((t) => el('th', { textContent: t }))),
    ...(e.history.length ? e.history.map((h) => el('tr', {},
      el('td', { textContent: `${new Date(h.t * 1000).toLocaleDateString('vi-VN')} ${fmtTime(h.t)}` }),
      el('td', { textContent: e.game_names[h.game] || h.game }),
      el('td', { textContent: h.game === 'match' ? `${h.score}/10` : `${h.score}/${h.total}` }),
      el('td', { textContent: mmss(h.seconds) }),
      el('td', { textContent: (h.wrong || []).join(', ') || '—' }))) : [el('tr', {}, el('td', { colSpan: 5, className: 'muted', textContent: 'Con chưa chơi trò chơi nào.' }))]));
  renderLibrary(d.library);
}

function hbar(name, ratio, value, tone = 'accent', note = '') {
  const fill = el('i');
  fill.style.width = `${Math.round(Math.max(0, Math.min(1, ratio)) * 100)}%`;
  return el('div', { className: `hbar t-${tone}` },
    el('div', { className: 'hb-name' }, el('span', { textContent: name }), note ? el('small', { textContent: note }) : ''),
    el('div', { className: 'hb-track' }, fill), el('b', { className: 'hb-val', textContent: value }));
}

function ring(ratio, big, small) {
  const r = 52, c = 2 * Math.PI * r, p = Math.max(0, Math.min(1, ratio));
  const box = el('div', { className: 'ring' });
  box.innerHTML = `<svg viewBox="0 0 128 128"><defs><linearGradient id="ringg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#6366f1"/></linearGradient></defs>
    <circle cx="64" cy="64" r="${r}" class="ring-bg"/><circle cx="64" cy="64" r="${r}" class="ring-fg" opacity="${p > 0 ? 1 : 0}" stroke-dasharray="${(c * p).toFixed(1)} ${c.toFixed(1)}"/></svg>`;
  box.append(el('div', { className: 'ring-txt' }, el('b', { textContent: big }), el('small', { textContent: small }), el('span', { textContent: `${Math.round(p * 100)}%` })));
  return box;
}

function renderLibrary(lib) {
  $('#media-lib').replaceChildren(...Object.entries(KIND_VI).map(([kind, [label, ic]]) => {
    const file = el('input', { type: 'file', accept: ACCEPT[kind], multiple: true, className: 'hidden' });
    const msg = el('span', { className: 'muted' });
    const up = el('button', { className: 'btn', type: 'button' }, icon('send'), `Tải ${label.toLowerCase()} lên`);
    up.onclick = () => file.click();
    file.onchange = guard(async () => {
      if (!file.files.length) return;
      const fd = new FormData();
      [...file.files].forEach((x) => fd.append('file', x, x.name));
      msg.textContent = 'Đang tải lên…';
      const r = await fetch(`/api/parent/media/${kind}`, { method: 'POST', body: fd });
      const j = await r.json();
      msg.textContent = j.ok ? `Đã thêm: ${j.saved.join(', ')}` : (j.error || 'Không tải lên được');
      file.value = '';
      if (j.library) renderLibrary(j.library);
    });
    const thumb = (it) => {
      if (kind !== 'videos' || !it.thumb) return el('span', { className: `lib-ic k-${kind}`, textContent: kind === 'books' ? '📖' : kind === 'music' ? '🎵' : '🎬' });
      const im = el('img', { className: 'lib-thumb', src: it.thumb, alt: '', loading: 'lazy' });
      im.onerror = () => im.replaceWith(el('span', { className: 'lib-ic k-videos', textContent: '🎬' }));
      return im;
    };
    const rows = lib[kind].map((it) => el('tr', {},
      el('td', {}, el('div', { className: 'lib-item' }, thumb(it), el('div', {}, el('b', { textContent: it.title }),
        it.story && !it.ready ? el('span', { className: 'tag warn', textContent: 'Lumi sẽ chuẩn bị giọng đọc khi con chọn' }) : it.story ? el('span', { className: 'tag ok', textContent: 'Sẵn sàng' }) : ''))),
      el('td', { textContent: mmss(it.duration) }),
      el('td', { className: 'muted' }, it.source === 'user' ? 'Bố mẹ tải lên'
        : [it.author, it.license].filter(Boolean).join(' · ') || 'Có sẵn',
        it.url ? el('a', { href: it.url, target: '_blank', rel: 'noopener', textContent: ' (nguồn)' }) : ''),
      el('td', {}, it.source === 'user' ? (() => {
        const b = el('button', { className: 'btn', type: 'button', title: 'Xoá' }, icon('trash'));
        b.onclick = guard(async () => {
          if (!confirm(`Xoá "${it.title}"?`)) return;
          const j = await del(`media/${it.id}`);
          renderLibrary(j.library);
        });
        return b;
      })() : '')));
    return el('div', { className: 'lib-kind' },
      el('div', { className: 'card-head' }, el('h2', {}, icon(ic), `${label} (${lib[kind].length})`), el('div', {}, msg, up, file)),
      el('div', { className: 'table-wrap' }, el('table', { className: 'tbl' }, ...(rows.length ? rows : [el('tr', {}, el('td', { className: 'muted', textContent: 'Chưa có' }))]))));
  }));
}

const tabFromHash = () => (PAGES[location.hash.slice(1)] ? location.hash.slice(1) : 'overview');
window.addEventListener('hashchange', () => showTab(tabFromHash()));
connect();
showTab(tabFromHash());
