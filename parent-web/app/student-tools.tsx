"use client";

import { useState } from "react";
import { audioExtensions, MEDIA_LIMIT, studentFields, type Command, type StudentProfile, type TimetableEntry, type Snapshot } from "@/lib/protocol";

type Send = (command: Command) => Promise<boolean>;
const weekdays = ["Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật"];
const fieldGroups: (keyof StudentProfile)[][] = [
  ["age", "grade", "interests"],
  ["favorite_subjects", "hard_subjects", "goals"],
  ["personality", "support_style", "when_upset"],
  ["avoid_topics", "parent_notes"],
];
const groupNames = ["Thông tin cơ bản", "Học tập", "Tính cách và cảm xúc", "Lưu ý cho Lumi"];
// Examples help parents write details Claude can act on, instead of a single word.
const placeholders: Record<keyof StudentProfile, string> = {
  age: "Ví dụ: 15",
  grade: "Ví dụ: 9/2",
  interests: "Ví dụ: bóng chuyền, vẽ tranh, nghe nhạc K-pop, nuôi mèo",
  favorite_subjects: "Ví dụ: Hóa học vì thích làm thí nghiệm",
  hard_subjects: "Ví dụ: Tiếng Anh, nhất là phần nghe",
  goals: "Ví dụ: tự tin hơn khi nói tiếng Anh, ngủ trước 23 giờ",
  personality: "Ví dụ: hướng nội, ít nói khi mới quen, nhạy cảm với lời chê",
  support_style: "Ví dụ: nói nhẹ nhàng, khen cụ thể khi con cố gắng, không thúc ép",
  when_upset: "Ví dụ: để con yên một lát, hỏi han nhẹ nhàng, gợi ý hít thở hoặc nghe nhạc",
  avoid_topics: "Ví dụ: bạo lực, chuyện điểm số so với bạn khác",
  parent_notes: "Ví dụ: nhắc con uống nước, khuyến khích con kể chuyện ở trường",
};

export function StudentDetails({ current, disabled, send }: { current?: StudentProfile; disabled: boolean; send: Send }) {
  const [draft, setDraft] = useState<StudentProfile>({});
  const changes = Object.fromEntries(Object.entries(draft).filter(([key, value]) =>
    value?.trim() !== (current?.[key as keyof StudentProfile] ?? "")));
  return <section className="card extended-card">
    <h2>Hồ sơ học sinh cho Claude</h2>
    <p>Lumi dùng hồ sơ này để trò chuyện hợp với con: giọng nói theo tuổi, ví dụ từ sở thích, cách động viên
      và cách xoa dịu khi con buồn theo đúng mong muốn của bố mẹ. Chủ đề cần tránh sẽ không bao giờ được Lumi nhắc tới.
      Ghi càng cụ thể, Lumi càng hiểu con.</p>
    <p className="notice">Dù hồ sơ ghi gì, Lumi luôn giữ lời nói tích cực, không kể chuyện đáng sợ hay bạo lực, không chê bai,
      và khuyên con tìm bố mẹ hoặc thầy cô khi con gặp chuyện cần người lớn giúp.</p>
    {current === undefined && <p className="notice">Hồ sơ sẽ hiển thị khi Pi đồng bộ bản mới.</p>}
    <form onSubmit={(event) => { event.preventDefault(); void send({ kind: "student", value: changes }); }}>
      {fieldGroups.map((keys, group) => <details key={group} open={group === 0 || undefined}>
        <summary>{groupNames[group]}</summary>
        <div className="detail-form">{keys.map((key) => {
          const value = draft[key] ?? current?.[key] ?? "";
          const update = (value: string) => setDraft({ ...draft, [key]: value });
          return <label key={key}>{studentFields[key]}
            {key === "age" || key === "grade"
              ? <input type="text" value={value} maxLength={30} placeholder={placeholders[key]}
                onChange={(event) => update(event.target.value)} />
              : <textarea rows={2} value={value} maxLength={500} placeholder={placeholders[key]}
                onChange={(event) => update(event.target.value)} />}
          </label>;
        })}</div>
      </details>)}
      <button className="primary" disabled={disabled || current === undefined || !Object.keys(changes).length}>Lưu hồ sơ</button>
    </form>
  </section>;
}

export function Timetable({ current, disabled, send }: { current?: TimetableEntry[]; disabled: boolean; send: Send }) {
  const [draft, setDraft] = useState<TimetableEntry[] | null>(null);
  const entries = draft ?? current ?? [];
  const ordered = [...entries].sort((a, b) => a.day - b.day || a.time.localeCompare(b.time));
  const hasChanges = draft !== null && JSON.stringify(ordered) !== JSON.stringify(current);
  const edit = (index: number, changes: Partial<TimetableEntry>) =>
    setDraft(entries.map((entry, i) => i === index ? { ...entry, ...changes } : entry));
  return <section className="card extended-card">
    <h2>Thời khóa biểu của con</h2>
    <p>Lịch lặp lại hằng tuần. Con có thể hỏi “Lumi ơi, hôm nay học gì?” hoặc “Ngày mai học gì?”.</p>
    {current === undefined && <p className="notice">Thời khóa biểu sẽ hiển thị khi Pi đồng bộ bản mới.</p>}
    <form className="stack" onSubmit={(event) => {
      event.preventDefault();
      void send({ kind: "timetable", value: ordered.map((entry) => ({ ...entry, subject: entry.subject.trim() })) });
    }}>
      {entries.map((entry, index) => <div className="timetable-row" key={index}>
        <label>Ngày<select value={entry.day} onChange={(event) => edit(index, { day: Number(event.target.value) })}>
          {weekdays.map((text, day) => <option value={day} key={day}>{text}</option>)}
        </select></label>
        <label>Giờ<input type="time" required value={entry.time} onChange={(event) => edit(index, { time: event.target.value })} /></label>
        <label>Môn học<input type="text" required maxLength={70} value={entry.subject}
          onChange={(event) => edit(index, { subject: event.target.value })} /></label>
        <button type="button" aria-label={`Xóa môn thứ ${index + 1}`} onClick={() =>
          setDraft(entries.filter((_, i) => i !== index))}>Xóa</button>
      </div>)}
      <div className="segmented">
        <button type="button" disabled={current === undefined || entries.length >= 32} onClick={() =>
          setDraft([...entries, { day: 0, time: "07:00", subject: "" }])}>Thêm môn</button>
        <button className="primary" disabled={disabled || current === undefined || !hasChanges || entries.some((entry) => !entry.subject.trim())}>Lưu thời khóa biểu</button>
      </div>
    </form>
  </section>;
}

export function Library({ items, disabled, upload }: { items?: Snapshot["library"]; disabled: boolean;
  upload: (kind: string, file: File) => Promise<boolean> }) {
  const [error, setError] = useState("");
  return <section className="card extended-card">
    <h2>Thư viện Lumi</h2>
    <p>Pi lưu và phát nội dung ở mục Vui học. Mỗi tệp tải lên tối đa 3 MB.</p>
    {items === undefined && <p className="notice">Thư viện sẽ hiển thị khi Pi đồng bộ bản mới.</p>}
    {(["books", "music", "videos"] as const).map((kind) => <details key={kind} open={kind === "books" || undefined}>
      <summary>{{ books: "Sách nói", music: "Âm nhạc", videos: "Video" }[kind]}</summary>
      {kind === "videos" ? <p>Chưa hỗ trợ tải video lên từ web.</p> :
        <form onSubmit={async (event) => {
          event.preventDefault();
          const form = event.currentTarget;
          const file = new FormData(form).get("file");
          if (!(file instanceof File) || !file.size || file.size > MEDIA_LIMIT) {
            setError("Hãy chọn tệp có dung lượng tối đa 3 MB.");
            return;
          }
          setError("");
          if (await upload(kind, file)) form.reset();
        }}>
          <label>{kind === "books" ? "Chọn truyện .txt hoặc tệp âm thanh" : "Chọn tệp âm thanh"}
            <input type="file" required name="file" accept={[...audioExtensions, ...(kind === "books" ? [".txt"] : [])].join(",")}
              disabled={disabled || items === undefined} /></label>
          <button className="primary" disabled={disabled || items === undefined}>Gửi tới Lumi</button>
        </form>}
      <ul className="library-list">{items?.filter((item) => item.kind === kind).map((item) => <li key={item.id}>{item.title}</li>)}</ul>
    </details>)}
    {error && <p className="notice error" role="alert">{error}</p>}
  </section>;
}
