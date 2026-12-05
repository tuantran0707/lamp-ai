import { Face } from './face.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const face = new Face($('#face'));
face.start();
if (new URLSearchParams(location.search).has('kiosk')) document.body.classList.add('kiosk');

let ws = null;
let state = null;
let dragging = false;
let brightTimer = null;
let captionTimer = null;
let toastTimer = null;

// ---------- websocket ----------
function connect() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`);
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.type === 'state') applyState(msg.state);
    else if (msg.type === 'caption') showCaption(msg.who, msg.text);
    else if (msg.type === 'toast') showToast(msg.text);
  };
  ws.onclose = () => {
    face.setExpression('sleepy');
    setChip('#chip-ai', 'off');
    setTimeout(connect, 2000);
  };
}
const send = (obj) => ws && ws.readyState === 1 && ws.send(JSON.stringify(obj));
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
  face.setExpression(s.face);
  face.setSpeaking(s.speaking);
  setChip('#chip-cam', s.vision.online ? 'ok' : 'off');
  setChip('#chip-mic', s.voice === 'ready' ? 'ok' : s.voice === 'ready_no_wake' ? 'warn' : 'off');
  setChip('#chip-lamp', s.lamp.connected ? 'ok' : 'warn', s.lamp.connected ? 'ESP32' : 'Chế độ giả lập');
  setChip('#chip-ai', s.llm ? 'ok' : 'warn');
  $('#chip-watch').classList.toggle('hidden', !s.watchers);

  $('#btn-power').classList.toggle('on', s.lamp.power);
  if (!dragging) {
    $('#bright').value = s.lamp.brightness;
    $('#bright-val').textContent = `${s.lamp.brightness}%`;
  }
  const sl = s.study_light || { mode: 'neutral', brightness: 60 };
  const isStudyLight = s.lamp.power && s.lamp.mode === sl.mode && Math.abs(s.lamp.brightness - sl.brightness) <= 5;
  $$('.mode[data-mode]').forEach((b) => b.classList.toggle('active', s.lamp.power && !isStudyLight && b.dataset.mode === s.lamp.mode));
  $('#btn-study-light').classList.toggle('active', isStudyLight);

  const study = $('#btn-study');
  study.classList.toggle('on', s.study);
  study.textContent = s.study ? 'Kết thúc học' : 'Bắt đầu học';
  $('#btn-talk').classList.toggle('on', s.listening);
  updateBadge();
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

function showToast(text) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add('hidden'), 3500);
}

// ---------- controls ----------
$('#btn-power').onclick = () => state && send({ type: 'lamp', power: !state.lamp.power });
$('#btn-dim').onclick = () => send({ type: 'lamp_delta', delta: -10 });
$('#btn-bright').onclick = () => send({ type: 'lamp_delta', delta: 10 });
const slider = $('#bright');
slider.addEventListener('pointerdown', () => { dragging = true; });
slider.addEventListener('pointerup', () => { dragging = false; });
slider.addEventListener('input', () => {
  $('#bright-val').textContent = `${slider.value}%`;
  clearTimeout(brightTimer);
  brightTimer = setTimeout(() => send({ type: 'lamp', brightness: Number(slider.value) }), 150);
});
$$('.mode[data-mode]').forEach((b) => { b.onclick = () => send({ type: 'lamp', mode: b.dataset.mode }); });
$('#btn-study-light').onclick = () => send({ type: 'lamp_preset' });
$('#btn-study').onclick = () => state && send({ type: 'study', on: !state.study });
$('#btn-talk').onclick = () => {
  if (state && state.voice.startsWith('ready')) send({ type: 'talk' });
  else openChat();
};
$('#face').onclick = () => (state && state.speaking ? send({ type: 'stop' }) : send({ type: 'poke' }));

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
$$('.quick button').forEach((b) => { b.onclick = () => { send({ type: 'chat', text: b.dataset.q }); closeChat(); }; });
$('#chat-form').onsubmit = (e) => {
  e.preventDefault();
  const text = $('#chat-input').value.trim();
  if (text) send({ type: 'chat', text });
  $('#chat-input').value = '';
  closeChat();
};

// ---------- clock ----------
function tickClock() {
  const d = new Date();
  $('#clock').textContent = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  updateBadge();
}
tickClock();
setInterval(tickClock, 1000);
