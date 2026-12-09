import { Face } from './face.js';
import { initApps } from './apps.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const kiosk = new URLSearchParams(location.search).has('kiosk');
const face = new Face($('#face'), { lowPower: kiosk });
face.start();
if (kiosk) document.body.classList.add('kiosk');

let ws = null;
let state = null;
let dragging = false;
let captionTimer = null;
let toastTimer = null;
let greetName = '';
const DAYS = ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'];

// ---------- websocket ----------
function connect() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`);
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.type === 'state') applyState(msg.state);
    else if (msg.type === 'caption') showCaption(msg.who, msg.text);
    else if (msg.type === 'toast') showToast(msg.text, msg.ok);
    else apps.onMessage(msg);
  };
  ws.onclose = () => {
    state = null;
    face.setExpression('sleepy');
    face.setSpeaking(false);
    showActivity(null);
    updateBadge();
    for (const control of $$('.speaker button, .lamp button, .lamp input, .modes button, #btn-study')) control.disabled = true;
    updateSpeaker(null);
    $('#btn-talk').classList.remove('on');
    $('#talk-label').textContent = 'Nói chuyện';
    for (const id of ['cam', 'mic', 'lamp', 'ai']) setChip(`#chip-${id}`, 'off', 'Mất kết nối với Lumi');
    setTimeout(connect, 2000);
  };
}
function send(obj) {
  if (ws?.readyState !== WebSocket.OPEN) return false;
  ws.send(JSON.stringify(obj));
  return true;
}
const apps = initApps({ send });
connect();

// ---------- state -> UI ----------
function setChip(sel, level, title) {
  const el = $(sel);
  el.classList.remove('ok', 'warn');
  if (level !== 'off') el.classList.add(level);
  if (title) el.title = title;
}

function applyState(s) {
  state = s;
  apps.onState(s);
  face.setExpression(s.face);
  face.setSpeaking(s.speaking && !s.listening);
  setChip('#chip-cam', s.vision.online ? 'ok' : 'off');
  setChip('#chip-mic', s.voice === 'ready' ? 'ok' : s.voice === 'ready_no_wake' ? 'warn' : 'off');
  setChip('#chip-lamp', s.lamp.connected ? 'ok' : 'warn', s.lamp.connected ? 'ESP32'
    : s.lamp.simulated ? 'Đèn giả lập' : 'ESP32 chưa kết nối');
  setChip('#chip-ai', s.llm ? 'ok' : 'warn');
  $('#chip-watch').classList.toggle('hidden', !s.watchers);
  updateSpeaker(s.speaker_volume);

  $('#btn-power').classList.toggle('on', s.lamp.power);
  $('#btn-power').setAttribute('aria-pressed', String(s.lamp.power));
  if (!dragging) {
    $('#bright').value = s.lamp.brightness;
    $('#bright-val').textContent = `${s.lamp.connected && s.lamp.estimated ? '≈' : ''}${s.lamp.brightness}%`;
  }
  for (const ctrl of $$('.lamp button, .lamp input, .modes button')) {
    ctrl.disabled = s.lamp_feedback?.phase === 'working';
  }
  const sl = s.study_light || { mode: 'neutral', brightness: 60 };
  const isStudyLight = s.lamp.power && s.lamp.mode === sl.mode && Math.abs(s.lamp.brightness - sl.brightness) <= 5;
  $$('.mode[data-mode]').forEach((b) => b.classList.toggle('active', s.lamp.power && !isStudyLight && b.dataset.mode === s.lamp.mode));
  $('#btn-study-light').classList.toggle('active', isStudyLight);

  const study = $('#btn-study');
  study.disabled = false;
  study.classList.toggle('on', s.study);
  $('#study-label').textContent = s.study ? 'Kết thúc học' : 'Bắt đầu học';
  greetName = s.child || '';
  $('#btn-talk').classList.toggle('on', s.listening);
  $('#talk-label').textContent = s.voice_phase === 'arming' ? 'Chuẩn bị nghe'
    : s.listening ? 'Đang nghe' : s.voice_phase === 'processing' && !s.speaking ? 'Đang xử lý' : 'Nói chuyện';
  showActivity(s);
  updateBadge();
}

const voiceActivity = {
  wake: ['●', 'Đã nghe tiếng gọi'],
  arming: ['…', 'Chuẩn bị nghe'],
  listening: ['●', 'Đang nghe · Bạn nói đi'],
  recording: ['▮▮▮', 'Đang nghe lời bạn'],
  pause: ['●', 'Đang chờ bạn nói tiếp'],
  processing: ['…', 'Đã nghe xong · Đang xử lý'],
};

function showActivity(s) {
  const el = $('#activity');
  const voice = voiceActivity[s?.voice_phase];
  const lamp = s?.lamp_feedback;
  let activity;
  if (!s) {
    activity = ['error', '!', 'Mất kết nối với Lumi'];
  } else if (voice && s.voice_phase !== 'processing') {
    activity = [s.voice_phase, ...voice];
  } else if (lamp) {
    const icon = { working: '…', done: '✓', error: '!' }[lamp.phase];
    activity = [s.lamp_reply_playing && lamp.phase === 'done' ? 'speaking' : lamp.phase,
      s.lamp_reply_playing ? '🔊' : icon, lamp.text];
  } else if (s.speaking) {
    activity = ['speaking', '🔊', 'Lumi đang nói'];
  } else if (s.speech_preparing) {
    activity = ['processing', '…', 'Lumi đang chuẩn bị trả lời'];
  } else if (voice) {
    activity = [s.voice_phase, ...voice];
  }
  el.classList.toggle('hidden', !activity);
  if (activity) {
    const [phase, icon, label] = activity;
    el.dataset.phase = phase;
    const text = $('#activity-label');
    const symbol = $('#activity-icon');
    if (text.textContent !== label) text.textContent = label;
    if (symbol.textContent !== icon) symbol.textContent = icon;
  }
}

function updateBadge() {
  const badge = $('#study-badge');
  if (!state || !state.study) { badge.classList.add('hidden'); return; }
  badge.classList.remove('hidden');
  if (state.vision.calibrating) {
    badge.classList.add('calib');
    badge.textContent = 'Ngồi thẳng lưng nhé, mình đang ghi nhớ tư thế…';
    return;
  }
  badge.classList.remove('calib');
  const timer = state.pomodoro;
  if (timer?.endsAt) {
    const time = Math.max(0, Math.ceil(timer.endsAt - Date.now() / 1000));
    const minutes = String(Math.floor(time / 60)).padStart(2, '0');
    const seconds = String(time % 60).padStart(2, '0');
    badge.textContent = `${timer.phase === 'rest' ? 'Nghỉ giải lao' : 'Tập trung'} · ${minutes}:${seconds}`;
    return;
  }
  const sec = Math.max(0, Math.floor(Date.now() / 1000 - (state.study_since || Date.now() / 1000)));
  const mm = String(Math.floor(sec / 60)).padStart(2, '0');
  const ss = String(sec % 60).padStart(2, '0');
  badge.textContent = `Đang học ${mm}:${ss}`;
}

function showCaption(who, text) {
  const el = $('#caption');
  el.textContent = text;
  el.classList.toggle('child', who === 'child');
  el.classList.remove('hidden');
  clearTimeout(captionTimer);
  captionTimer = setTimeout(() => el.classList.add('hidden'), Math.max(5000, text.length * 90));
}

function showToast(text, ok = false) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.toggle('ok', ok);
  el.classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add('hidden'), 3500);
}

// ---------- controls ----------
function updateSpeaker(volume) {
  const available = Number.isFinite(volume);
  const output = $('#speaker-val');
  const value = available ? `${volume}%` : '—';
  if (output.textContent !== value) output.textContent = value;
  $('#btn-volume-down').disabled = !available || volume <= 0;
  $('#btn-volume-up').disabled = !available || volume >= 100;
}

$('#btn-volume-down').onclick = () => send({ type: 'speaker_volume', delta: -5 });
$('#btn-volume-up').onclick = () => send({ type: 'speaker_volume', delta: 5 });
$('#controls').addEventListener('click', (event) => {
  const button = event.target.closest('button');
  if (!button || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  button.getAnimations().filter((animation) => animation.id === 'press-feedback').forEach((animation) => animation.cancel());
  button.animate([
    { boxShadow: 'inset 0 0 0 2px #bff5ff, 0 0 0 2px #62daed', filter: 'brightness(1.24)' },
    { boxShadow: 'inset 0 0 0 0 transparent, 0 0 0 6px transparent', filter: 'brightness(1)' },
  ], { id: 'press-feedback', duration: 320, easing: 'ease-out' });
});

$('#btn-power').onclick = () => state && send({ type: 'lamp', power: !state.lamp.power });
$('#btn-dim').onclick = () => send({ type: 'lamp_delta', delta: -10 });
$('#btn-bright').onclick = () => send({ type: 'lamp_delta', delta: 10 });
const slider = $('#bright');
slider.addEventListener('pointerdown', () => { dragging = true; });
for (const event of ['pointerup', 'pointercancel', 'blur']) {
  slider.addEventListener(event, () => { dragging = false; });
}
slider.addEventListener('input', () => {
  $('#bright-val').textContent = `${slider.value}%`;
});
slider.addEventListener('change', () => {
  send({ type: 'lamp', brightness: Number(slider.value), silent: true });
});
$$('.mode[data-mode]').forEach((b) => { b.onclick = () => send({ type: 'lamp', mode: b.dataset.mode }); });
$('#btn-study-light').onclick = () => send({ type: 'lamp_preset' });
$('#btn-study').onclick = () => state && send({ type: 'study', on: !state.study });
$('#btn-talk').onclick = () => {
  if (state && state.voice.startsWith('ready')) send({ type: 'talk' });
  else openChat();
};
$('#face').onclick = () => (state?.speaking || state?.speech_preparing ? send({ type: 'stop' }) : send({ type: 'poke' }));

// ---------- keyboard chat ----------
function openChat() {
  $('#chat-modal').classList.remove('hidden');
  setTimeout(() => $('#chat-input').focus(), 50);
}
function closeChat() {
  $('#chat-modal').classList.add('hidden');
  $('#chat-input').blur();
}
$('#btn-keyboard').onclick = openChat;
$('#chat-close').onclick = closeChat;
$('#chat-modal').addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { closeChat(); $('#btn-keyboard').focus(); }
});
function submitChat(text) {
  if (!text) return;
  if (!send({ type: 'chat', text })) {
    $('#chat-error').textContent = 'Lumi đang mất kết nối. Bạn thử gửi lại sau nhé.';
    return;
  }
  $('#chat-error').textContent = '';
  $('#chat-input').value = '';
  closeChat();
}
$$('.quick button').forEach((b) => { b.onclick = () => submitChat(b.dataset.q); });
$('#chat-form').onsubmit = (e) => {
  e.preventDefault();
  submitChat($('#chat-input').value.trim());
};

// ---------- clock ----------
function tickClock() {
  const d = new Date();
  $('#clock').textContent = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  $('#date').textContent = `${DAYS[d.getDay()]}, ${d.getDate()}/${d.getMonth() + 1}`;
  const h = d.getHours();
  const part = h < 11 ? 'buổi sáng' : h < 14 ? 'buổi trưa' : h < 18 ? 'buổi chiều' : 'buổi tối';
  const greeting = `Chào ${part}${greetName ? ', ' : ''}`;
  const greetingTime = $('#greet-time');
  const greetingName = $('#greet-name');
  if (greetingTime.textContent !== greeting) greetingTime.textContent = greeting;
  if (greetingName.textContent !== greetName) greetingName.textContent = greetName;
  updateBadge();
}
tickClock();
setInterval(tickClock, 1000);
