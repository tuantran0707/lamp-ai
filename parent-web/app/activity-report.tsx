"use client";

import { useState } from "react";
import type { Snapshot } from "@/lib/protocol";

const labels: Record<Snapshot["activity"][number]["kind"], string> = {
  study_start: "Bắt đầu buổi học", study_end: "Kết thúc buổi học",
  pomodoro_rest: "Bắt đầu nghỉ giải lao", pomodoro_focus: "Quay lại giờ tập trung",
  posture: "Nhắc tư thế", phone: "Nhắc cất điện thoại",
  conversation: "Trò chuyện với Lumi", timetable_question: "Hỏi thời khóa biểu",
  parent_message: "Nhận lời nhắn từ phụ huynh", media: "Mở thư viện", game: "Hoàn thành trò chơi",
};
const details: Record<string, string> = {
  too_close: "Cúi sát bàn", head_down: "Cúi đầu", head_tilt: "Nghiêng đầu", shoulder_tilt: "Lệch vai",
  chin_rest: "Chống cằm", books: "Sách nói", music: "Âm nhạc", videos: "Video",
};
const time = new Intl.DateTimeFormat("vi-VN", {
  timeZone: "Asia/Ho_Chi_Minh", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit",
});

export default function ActivityReport({ snapshot }: { snapshot?: Snapshot | null }) {
  const [filter, setFilter] = useState("all");
  const days = snapshot?.days ?? [];
  const events = (snapshot?.activity ?? []).filter((event) => {
    const reminder = event.kind === "posture" || event.kind === "phone";
    return filter === "all" || (filter === "reminders" ? reminder :
      filter === "study" ? /^(study_|pomodoro_)/.test(event.kind) :
        !reminder && !/^(study_|pomodoro_)/.test(event.kind));
  });
  const total = (sum: (d: Snapshot["days"][number]) => number) => days.reduce((value, day) => value + sum(day), 0);
  const maxMinutes = Math.max(1, ...days.map((day) => day.minutes));
  const maxReminders = Math.max(1, ...days.map((day) => day.posture + day.phone));
  const availableQuality = days.some((day) => typeof day.postureQuality === "number");
  const countData = days.some((day) => day.sessions !== undefined || day.conversations !== undefined);
  const dateLabel = (date: string) => date.slice(8) + "/" + date.slice(5, 7);

  return <div className="report-grid">
    {days.length > 0 && <dl className="report-summary card">
      <div><dt>Thời gian học</dt><dd>{total((d) => d.minutes)} phút</dd></div>
      <div><dt>Lần nhắc</dt><dd>{total((d) => d.posture + d.phone)}</dd></div>
      <div><dt>Buổi học</dt><dd>{countData ? total((d) => d.sessions ?? 0) : "—"}</dd></div>
      <div><dt>Lượt trò chuyện</dt><dd>{countData ? total((d) => d.conversations ?? 0) : "—"}</dd></div>
    </dl>}
    <section className="card"><h2>Thời gian học · 7 ngày</h2>
      {days.length ? <ul className="weekly">{days.map((day) => <li key={day.date}>
        <span>{dateLabel(day.date)}</span><meter min={0} max={maxMinutes} value={day.minutes}
          aria-label={`Ngày ${dateLabel(day.date)}: ${day.minutes} phút`} /><strong>{day.minutes} phút</strong>
      </li>)}</ul> : <p>Chưa có thống kê.</p>}
    </section>
    <section className="card"><h2>Số lần nhắc · 7 ngày</h2>
      <p><span className="key posture" />Tư thế <span className="key phone" />Điện thoại</p>
      <ul className="weekly reminders-chart">{days.map((day) => <li key={day.date}>
        <span>{dateLabel(day.date)}</span>
        <div className="stacked-track" aria-hidden="true">
          <i className="posture" style={{ width: (day.posture * 100 / maxReminders) + "%" }} />
          <i className="phone" style={{ width: (day.phone * 100 / maxReminders) + "%" }} />
        </div>
        <strong aria-label={`${day.posture} tư thế, ${day.phone} điện thoại`}>{day.posture} / {day.phone}</strong>
      </li>)}</ul>
    </section>
    <section className="card"><h2>Chất lượng buổi học · Tư thế</h2>
      <p>Tỷ lệ tư thế đạt trong thời gian camera quan sát đủ dữ liệu sau khi hiệu chuẩn.</p>
      {!availableQuality ? <p className="summary">Chưa đủ dữ liệu tư thế để tính tỷ lệ.</p> :
        <ul className="weekly">{days.map((day) => <li key={day.date}><span>{dateLabel(day.date)}</span>
          {day.postureQuality == null ? <span>Chưa đủ dữ liệu</span> : <>
            <meter min={0} max={100} value={day.postureQuality} aria-label={`Tư thế đạt ${day.postureQuality}%`} />
            <strong>{day.postureQuality}%</strong>
          </>}
        </li>)}</ul>}
    </section>
    <section className="card"><h2>Chi tiết nhắc nhở và tương tác</h2>
      <label className="stack">Lọc hoạt động<select value={filter} onChange={(event) => setFilter(event.target.value)}>
        <option value="all">Tất cả</option><option value="reminders">Nhắc nhở</option>
        <option value="study">Buổi học</option><option value="interaction">Tương tác</option>
      </select></label>
      {events.length ? <ul className="activity report-events">{events.map((event, index) =>
        <li key={`${event.at}-${index}`}><span>{labels[event.kind]}
          {event.detail && details[event.detail] ? ` · ${details[event.detail]}` : ""}</span>
          <time dateTime={new Date(event.at * 1000).toISOString()}>{time.format(event.at * 1000)}</time></li>)}</ul>
        : <p className="summary">Chưa có hoạt động trong mục này.</p>}
    </section>
  </div>;
}
