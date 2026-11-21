const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  kids.forEach((k) => e.append(k));
  return e;
};

async function api(path, opts = {}) {
  const r = await fetch(`/api/parent/${path}`, { headers: { 'Content-Type': 'application/json' }, ...opts });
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
};
const POSTURE_VI = { too_close: 'cúi sát', head_down: 'cúi đầu', head_tilt: 'nghiêng đầu', shoulder_tilt: 'lệch vai', chin_rest: 'chống cằm' };
const RULE_VI = {
  posture_bad_seconds: ['Tư thế sai bao lâu thì nhắc (giây)', 1],
  posture_cooldown_s: ['Nhắc lại cùng lỗi sau (giây)', 10],
  alert_gap_s: ['Khoảng cách tối thiểu giữa 2 lần nhắc (giây)', 5],
  too_close_ratio: ['Độ nhạy "cúi sát" (1.3 = mặt to hơn 30%)', 0.05],
  head_down_ratio: ['Độ nhạy "cúi đầu" (nhỏ hơn = ít nhạy)', 0.05],
  head_tilt_deg: ['Nghiêng đầu quá (độ)', 1],
  shoulder_tilt_deg: ['Lệch vai quá (độ)', 1],
  phone_seconds: ['Cầm điện thoại bao lâu thì nhắc (giây)', 1],
  phone_cooldown_s: ['Nhắc điện thoại lại sau (giây)', 10],
  absent_seconds: ['Rời bàn bao lâu thì tính là nghỉ (giây)', 5],
  break_after_min: ['Nhắc nghỉ giải lao sau (phút học)', 5],
  praise_after_min: ['Khen sau khi ngồi đúng (phút)', 1],
  dark_luma: ['Ngưỡng bàn học tối (0-255)', 1],
};
const EDGES = [[0, 1], [0, 2], [1, 3], [2, 4], [5, 6], [5, 7], [7, 9], [6, 8], [8, 10], [5, 11], [6, 12], [11, 12]];
const fmtTime = (t) => new Date(t * 1000).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
let state = null;
let ws = null;

function toast(text) {
  const t = $('#toast');
  t.textContent = text;
  t.classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => t.classList.add('hidden'), 3000);
}

// ---------- tabs ----------
const loaders = { overview: loadOverview, stats: loadStats, chat: loadChat, profile: loadProfile, settings: loadSettings };
$$('.tabs button').forEach((b) => {
  b.onclick = () => {
    $$('.tabs button').forEach((x) => x.classList.toggle('active', x === b));
    $$('.tab').forEach((s) => s.classList.toggle('hidden', s.id !== `tab-${b.dataset.tab}`));
    loaders[b.dataset.tab]().catch((e) => toast(`Lỗi: ${e.message}`));
  };
});

// ---------- websocket ----------
function connect() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws?role=parent`);
  ws.onopen = () => $('#conn-dot').classList.add('ok');
  ws.onclose = () => { $('#conn-dot').classList.remove('ok'); setTimeout(connect, 3000); };
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type === 'state') applyState(m.state);
    else if (m.type === 'vision') drawVision(m);
    else if (m.type === 'event') addEvent({ t: m.t, kind: m.kind, data: m.data }, true);
  };
}
const send = (o) => ws && ws.readyState === 1 && ws.send(JSON.stringify(o));

function chip(text, level) { return el('span', { className: `chip ${level}`, textContent: text }); }

function applyState(s) {
  state = s;
  $('#title').textContent = s.child ? `${s.name} & ${s.child}` : s.name;
  const voice = { ready: ['Micro sẵn sàng', 'ok'], ready_no_wake: ['Micro (không có từ đánh thức)', 'warn'], no_mic: ['Chưa có micro', 'bad'], disabled: ['Micro tắt', 'warn'], starting: ['Micro…', 'warn'] }[s.voice] || [s.voice, 'warn'];
  $('#chips').replaceChildren(
    chip(s.vision.online ? `Camera AI ${s.vision.fps || ''} fps` : 'Camera AI offline', s.vision.online ? 'ok' : 'bad'),
    chip(...voice),
    chip(s.lamp.connected ? 'Đèn: ESP32' : 'Đèn: giả lập', s.lamp.connected ? 'ok' : 'warn'),
    chip(s.llm ? 'Trò chuyện AI: bật' : 'Trò chuyện AI: chưa có API key', s.llm ? 'ok' : 'warn'),
    chip(`Giọng nói: ${s.tts || 'không có'}`, s.tts === 'azure' ? 'ok' : 'warn'),
    chip(s.study ? 'Đang trong giờ học' : 'Ngoài giờ học', s.study ? 'ok' : ''),
  );
  $('#p-power').textContent = s.lamp.power ? 'Tắt đèn' : 'Bật đèn';
  $('#p-bright').value = s.lamp.brightness;
  $('#p-bright-val').textContent = `${s.lamp.brightness}%`;
  $$('.p-mode').forEach((b) => b.classList.toggle('active', b.dataset.mode === s.lamp.mode));
  $('#p-study').textContent = s.study ? 'Kết thúc giờ học' : 'Bắt đầu giờ học';
  const t = s.today;
  $('#today-cards').replaceChildren(
    ...[[t.study_min, 'phút học hôm nay'], [t.posture_alerts, 'lần nhắc tư thế'], [t.phone_min, 'phút cầm điện thoại khi học'], [t.chat_turns, 'lượt trò chuyện']]
      .map(([v, l]) => el('div', { className: 'stat' }, el('b', { textContent: v }), el('span', { textContent: l }))),
  );
}

// ---------- AI view ----------
function drawVision(v) {
  const c = $('#aiview');
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.fillStyle = '#0b1020';
  ctx.fillRect(0, 0, W, H);
  $('#ai-fps').textContent = v.fps ? `${v.fps} fps` : '';
  const kp = v.kp || [];
  const bad = (v.flags || []).length > 0;
  ctx.lineWidth = 4;
  ctx.strokeStyle = bad ? '#f87171' : '#4ade80';
  for (const [a, b] of EDGES) {
    if (kp[a] && kp[b] && kp[a][2] > 0.3 && kp[b][2] > 0.3) {
      ctx.beginPath();
      ctx.moveTo(kp[a][0] * W, kp[a][1] * H);
      ctx.lineTo(kp[b][0] * W, kp[b][1] * H);
      ctx.stroke();
    }
  }
  ctx.fillStyle = '#5ee7ff';
  kp.forEach(([x, y, s]) => { if (s > 0.3) { ctx.beginPath(); ctx.arc(x * W, y * H, 5, 0, 7); ctx.fill(); } });
  ctx.strokeStyle = '#fb923c';
  ctx.fillStyle = '#fb923c';
  ctx.font = '16px sans-serif';
  (v.phones || []).forEach(({ box, score }) => {
    ctx.strokeRect(box[0] * W, box[1] * H, (box[2] - box[0]) * W, (box[3] - box[1]) * H);
    ctx.fillText(`điện thoại ${Math.round(score * 100)}%`, box[0] * W + 4, box[1] * H + 18);
  });
  const parts = [];
  parts.push(v.present ? 'Có người ngồi học' : 'Không thấy ai');
  if (v.calibrating) parts.push('đang ghi nhớ tư thế chuẩn');
  if (bad) parts.push(`Tư thế: ${(v.flags || []).map((f) => POSTURE_VI[f] || f).join(', ')}`);
  if (v.phone) parts.push('đang cầm điện thoại');
  if (v.luma != null) parts.push(`độ sáng ảnh ${Math.round(v.luma)}`);
  if (!v.has_baseline) parts.push('chưa ghi nhớ tư thế chuẩn');
  $('#ai-status').textContent = parts.join(' · ');
}

// ---------- overview ----------
function addEvent(ev, prepend = false) {
  let label = EVENT_VI[ev.kind] || ev.kind;
  if (ev.kind === 'posture' && ev.data && ev.data.type) label += `: ${POSTURE_VI[ev.data.type] || ev.data.type}`;
  if (ev.kind === 'study_end' && ev.data) label += ` (${ev.data.minutes} phút)`;
  if (ev.kind === 'parent_message' && ev.data) label += `: ${ev.data.text}`;
  const li = el('li', {}, el('time', { textContent: fmtTime(ev.t) }), el('span', { textContent: label }));
  const list = $('#events');
  if (prepend) list.prepend(li); else list.append(li);
}

async function loadOverview() {
  const o = await api('overview');
  applyState(o.state);
  const src = `${location.protocol}//${location.hostname}:${o.stream.port}/${o.stream.path}`;
  if ($('#video').src !== src) $('#video').src = src;
  $('#events').replaceChildren();
  o.events.slice().reverse().forEach((e) => addEvent(e));
}

$('#p-power').onclick = () => state && send({ type: 'lamp', power: !state.lamp.power });
$('#p-bright').onchange = (e) => send({ type: 'lamp', brightness: Number(e.target.value) });
$$('.p-mode').forEach((b) => { b.onclick = () => send({ type: 'lamp', mode: b.dataset.mode }); });
$('#p-study').onclick = () => state && send({ type: 'study', on: !state.study });
$('#p-calib').onclick = () => { send({ type: 'calibrate' }); toast('Lumi sẽ nhắc con ngồi thẳng để ghi nhớ tư thế'); };
$('#say-form').onsubmit = async (e) => {
  e.preventDefault();
  const text = $('#say-text').value.trim();
  if (!text) return;
  await post('say', { text });
  $('#say-text').value = '';
  toast('Đã gửi, Lumi sẽ đọc cho con nghe');
};

// ---------- stats ----------
async function loadStats() {
  const rows = await api('stats?days=7');
  const max = Math.max(30, ...rows.map((r) => (r.stats ? r.stats.study_s / 60 : 0)));
  $('#stats-bars').replaceChildren(...rows.map((r) => {
    const m = r.stats ? Math.round(r.stats.study_s / 60) : 0;
    const bar = el('div');
    bar.style.height = `${(m / max) * 120}px`;
    return el('div', { className: 'bar' }, el('span', { textContent: `${m}'` }), bar, el('span', { textContent: r.date.slice(5) }));
  }));
  const head = el('tr', {}, ...['Ngày', 'Phút học', 'Nhắc tư thế', 'Cầm điện thoại (phút)', 'Khen', 'Trò chuyện'].map((h) => el('th', { textContent: h })));
  const body = rows.slice().reverse().map((r) => {
    const s = r.stats || { study_s: 0, phone_s: 0, alerts: {}, praise: 0, chat_turns: 0 };
    const posture = Object.entries(s.alerts || {}).filter(([k]) => k !== 'phone' && k !== 'break').reduce((a, [, v]) => a + v, 0);
    return el('tr', {}, ...[r.date, Math.round(s.study_s / 60), posture, (s.phone_s / 60).toFixed(1), s.praise || 0, s.chat_turns || 0].map((v) => el('td', { textContent: v })));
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
  $('#chat-log').replaceChildren(...(res.items.length ? res.items.map((m) => el('div', { className: `msg ${m.role}` }, el('time', { textContent: fmtTime(m.t) }), m.text))
    : [el('p', { className: 'hint', textContent: 'Chưa có cuộc trò chuyện nào.' })]));
}
$('#chat-date').onchange = (e) => loadChat(e.target.value);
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
    return el('label', { textContent: labels[k] }, input);
  }), el('button', { type: 'submit', className: 'primary', textContent: 'Lưu hồ sơ' }));
  form.onsubmit = async (e) => {
    e.preventDefault();
    await put('profile', Object.fromEntries(new FormData(form)));
    toast('Đã lưu hồ sơ');
  };
  renderMemories(await api('memories'));
  $('#persona').value = (await api('persona')).text;
}
function renderMemories(mem) {
  const s = $('#mem-summary');
  s.classList.toggle('hidden', !mem.summary);
  s.textContent = mem.summary ? `Tóm tắt: ${mem.summary}` : '';
  $('#mem-list').replaceChildren(...(mem.notes.length ? mem.notes.map((n, i) => {
    const b = el('button', { textContent: 'Xóa' });
    b.onclick = async () => renderMemories(await del(`memories/${i}`));
    return el('li', {}, el('span', { textContent: `${n.date}: ${n.text}` }), b);
  }) : [el('li', { className: 'hint', textContent: 'Chưa có ghi nhớ nào.' })]));
}
$('#mem-form').onsubmit = async (e) => {
  e.preventDefault();
  const text = $('#mem-text').value.trim();
  if (!text) return;
  renderMemories(await post('memories', { text }));
  $('#mem-text').value = '';
};
$('#mem-clear').onclick = async () => {
  if (confirm('Xóa toàn bộ ghi nhớ của Lumi về con?')) renderMemories(await del('memories'));
};
$('#persona-save').onclick = async () => { await put('persona', { text: $('#persona').value }); toast('Đã lưu tính cách'); };
$('#persona-reset').onclick = async () => {
  if (!confirm('Khôi phục tính cách mặc định?')) return;
  $('#persona').value = (await put('persona', { reset: true })).text;
  toast('Đã khôi phục');
};

// ---------- settings ----------
async function loadSettings() {
  const s = await api('settings');
  const form = $('#settings-form');
  const fields = Object.entries(RULE_VI).map(([k, [label, step]]) =>
    el('label', { textContent: label }, el('input', { type: 'number', name: `rules.${k}`, step, value: s.rules[k] })));
  fields.push(
    el('label', { textContent: 'Tự ghi nhớ tư thế khi bắt đầu học' }, el('input', { type: 'checkbox', name: 'rules.calibrate_on_study_start', checked: !!s.rules.calibrate_on_study_start })),
    el('label', { textContent: 'Tự tăng sáng khi bàn học tối' }, el('input', { type: 'checkbox', name: 'lamp.auto_light', checked: !!s.lamp.auto_light })),
    el('label', { textContent: 'Số lượt trò chuyện tối đa mỗi ngày' }, el('input', { type: 'number', name: 'llm.daily_turn_limit', step: 5, value: s.llm.daily_turn_limit })),
    el('label', { textContent: 'Mô hình AI' }, el('input', { type: 'text', value: s.llm.model, disabled: true })),
  );
  form.replaceChildren(...fields);
  $('#baseline').textContent = s.baseline ? `Tư thế chuẩn đã ghi nhớ: ${JSON.stringify(s.baseline)}` : 'Chưa ghi nhớ tư thế chuẩn: bấm "Ghi nhớ tư thế chuẩn" khi con ngồi thẳng.';
}
$('#settings-save').onclick = async () => {
  const body = { rules: {}, lamp: {}, llm: {} };
  $$('#settings-form input[name]').forEach((i) => {
    const [grp, key] = i.name.split('.');
    body[grp][key] = i.type === 'checkbox' ? i.checked : Number(i.value);
  });
  await put('settings', body);
  $('#settings-msg').textContent = 'Đã lưu';
  setTimeout(() => { $('#settings-msg').textContent = ''; }, 2500);
};

connect();
loadOverview().catch((e) => toast(`Lỗi: ${e.message}`));
