import { attachPosterViewer } from './poster-viewer.js';

const ICONS = {
  math: 'M5 2h14a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Zm2 5h10M8 12h1m6 0h1m-8 5h1m6 0h1',
  literature: 'M12 5C9 3 6 2 2 3v16c4-1 7 0 10 2 3-2 6-3 10-2V3c-4-1-7 0-10 2Zm0 0v16',
  english: 'M2 5h13M8 2v3m4 0c0 5-4 9-10 12m3-9c1 3 3 5 6 6m1 8 5-12 5 12m-8-4h6',
  science: 'M8 2h8m-6 0v8L4 19a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-9V2M8 15h8',
  timetable: 'M3 5h18v17H3zM3 10h18M8 2v6m8-6v6m-8 7h1m6 0h1m-8 4h1m6 0h1',
  skills: 'M12 21C8 17 2 13 2 7a5 5 0 0 1 10-1 5 5 0 0 1 10 1c0 6-6 10-10 14ZM5 12h4l2-3 3 6 2-3h3',
  reading: 'M3 3h5v18H3zM8 3h5v18H8zM14 4l4-1 5 17-4 1z',
  music: 'M9 17V5l12-3v12M9 17c0 4-7 5-7 1s7-5 7-1Zm12-3c0 4-7 5-7 1s7-5 7-1Z',
};

const LESSON_MINUTES = 45; // one class period at school

export const LEARNING_TILES = [
  ['math', 'Toán', 'Sơ đồ và bài học', '#2760a9'],
  ['literature', 'Ngữ văn', 'Nhân vật và câu chuyện', '#974274'],
  ['english', 'Tiếng Anh', 'Từ vựng và trò chơi', '#0c795f'],
  ['science', 'KHTN', 'Khám phá khoa học', '#6446a7'],
  ['timetable', 'Thời khóa biểu', 'Xem lịch học', '#006d91'],
  ['skills', 'Kĩ năng sống', 'Kỹ năng và an toàn', '#a75a1b'],
  ['reading', 'Góc yêu sách', 'Sách nói và video', '#97386f'],
  ['music', 'Nhạc', 'Nghe nhạc thư giãn', '#a63e57'],
];

function symbol(id) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  const path = document.createElementNS(ns, 'path');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  path.setAttribute('d', ICONS[id]);
  svg.append(path);
  return svg;
}

export function learningViews({ body, h, icon, api, open, active, play, backLabel, restoreBack, showTitle }) {
  let releasePoster;

  function disposePreview() {
    releasePoster?.();
    releasePoster = null;
  }

  function home() {
    const panel = h('div', 'learning-home');
    const banner = h('div', 'learning-banner');
    const intro = h('div', 'learning-greeting');
    intro.append(icon('1f44b'), h('strong', null, 'Hôm nay mình học gì nào?'));
    banner.append(intro, h('p', null, 'Chọn một môn học hoặc hoạt động cùng Lumi.'));
    const tiles = h('div', 'learning-tiles');
    for (const [id, name, detail, color] of LEARNING_TILES) {
      const button = h('button', 'learning-tile');
      button.type = 'button';
      button.style.setProperty('--subject-color', color);
      button.append(symbol(id), h('strong', null, name), h('span', null, detail));
      button.onclick = () => open(id);
      tiles.append(button);
    }
    panel.append(banner, tiles);
    body.append(panel);
  }

  function link(label, subtitle, action, code = '1f4d6') {
    const row = h('button', 'row learning-row');
    const badge = h('span', 'row-badge');
    badge.append(icon(code, 'row-ic'));
    const text = h('span', 'row-txt');
    text.append(h('span', 'row-t', label), h('span', 'row-s', subtitle));
    row.append(badge, text, h('span', 'learning-chevron', '›'));
    row.onclick = action;
    return row;
  }

  function english() {
    const list = h('div', 'list');
    list.append(link('Học Từ Mới', 'Nghe phát âm và luyện từ vựng theo chủ đề', () => open('words'), '1f524'),
      link('Trò Chơi', 'Luyện tiếng Anh qua các trò chơi hiện có', () => open('games'), '1f3ae'));
    body.append(list);
  }

  function preview(item, view) {
    disposePreview();
    restoreBack(() => open(view));
    backLabel('Quay lại danh sách');
    body.replaceChildren();
    body.scrollTop = 0;
    if (item.kind === 'image') {
      showTitle(item.title);
      const viewer = h('div', 'learning-poster-viewer');
      const image = h('img', 'learning-poster');
      image.alt = item.title;
      image.draggable = false;
      const frame = h('div', 'learning-poster-frame');
      frame.tabIndex = 0;
      frame.setAttribute('role', 'region');
      frame.setAttribute('aria-label', 'Ảnh học liệu có thể thu phóng và kéo');
      const controls = h('div', 'learning-poster-tools');
      const zoomOut = h('button', null, '−');
      const reset = h('button', null, 'Vừa màn hình');
      const zoomIn = h('button', null, '+');
      zoomOut.setAttribute('aria-label', 'Thu nhỏ');
      zoomIn.setAttribute('aria-label', 'Phóng to');
      controls.append(zoomOut, reset, zoomIn);
      frame.append(image);
      viewer.append(frame, controls);
      body.append(viewer);
      releasePoster = attachPosterViewer(frame, image, { zoomOut, reset, zoomIn });
      image.onerror = () => frame.append(h('p', 'empty', 'Chưa mở được ảnh học liệu.'));
      image.src = item.src;
    }
  }

  async function subject(view) {
    const { subjects } = await api('/api/learning');
    if (!active(view)) return;
    const items = (subjects[view] || []).filter((item) => item.kind !== 'document');
    const list = h('div', 'list');
    if (view === 'reading') list.append(link('Sách nói', 'Nghe Lumi đọc truyện', () => open('books')));
    if (view === 'science') list.append(link('Thư viện video', 'Mở các video đã lưu', () => open('videos'), '1f3ac'));
    if (!items.length) list.append(h('div', 'empty', 'Chưa có học liệu trong mục này.'));
    let group = '';
    for (const item of items) {
      if (item.group && item.group !== group) list.append(h('h2', 'learning-group', item.group));
      group = item.group;
      const description = item.kind === 'video' ? 'Phát video' : 'Xem học liệu';
      list.append(link(item.title, description, () => item.kind === 'video' ? play(item) : preview(item, view),
        item.kind === 'video' ? '1f3ac' : '1f4dd'));
    }
    body.append(list);
  }

  async function timetable() {
    const { timetable: lessons, subjects } = await api('/api/learning');
    if (!active('timetable')) return;
    const posters = (subjects.timetable || []).filter((item) => item.kind === 'image');
    const dayNames = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ nhật'];
    const today = (new Date().getDay() + 6) % 7;
    const tabs = h('div', 'learning-days');
    const list = h('div', 'list');
    const buttons = dayNames.map((name, day) => {
      const button = h('button', null, name);
      button.onclick = () => show(day);
      tabs.append(button);
      return button;
    });
    function show(day) {
      buttons.forEach((button, index) => button.setAttribute('aria-pressed', String(day === index)));
      list.replaceChildren();
      const today = lessons.filter((entry) => entry.day === day).sort((a, b) => a.time.localeCompare(b.time));
      today.forEach((lesson, index) => {
        const [hour, minute] = lesson.time.split(':').map(Number);
        const end = hour * 60 + minute + LESSON_MINUTES;
        const clock = (h0, m0) => `${h0}:${String(m0).padStart(2, '0')}`;
        const row = h('div', 'learning-lesson');
        row.append(h('span', 'learning-period', `Tiết ${index + 1}`),
          h('time', null, `${clock(hour, minute)} – ${clock(Math.floor(end / 60), end % 60)}`),
          h('strong', null, lesson.subject));
        list.append(row);
      });
      if (!list.childElementCount) list.append(h('div', 'empty', 'Chưa có môn học được lưu cho ngày này.'));
    }
    const sheet = h('div', 'list');
    for (const item of posters) sheet.append(link(item.title, 'Xem ảnh thời khóa biểu', () => preview(item, 'timetable'), '1f4dd'));
    body.append(sheet, tabs, list);
    show(today);
  }

  return { home, english, timetable, subject, disposePreview };
}
