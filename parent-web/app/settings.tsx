"use client";

import { useEffect, useState, type FormEvent } from "react";
import { Bell, BookOpen, Check, Lightbulb, UserRound } from "lucide-react";
import { preferences, type Command, type SettingsGroup, type Snapshot } from "@/lib/protocol";

type Value = string | number | boolean;
type Field = { name: string; label: string; help?: string } & (
  | { type: "number"; min: number; max: number; unit?: string }
  | { type: "text"; maxLength: number }
  | { type: "check" }
  | { type: "select"; options: Record<string, string> }
);
const groups = [
  { id: "profile", icon: UserRound, title: "Hồ sơ và giọng nói", fields: [
    { name: "childName", label: "Tên Lumi dùng để gọi con", type: "text", maxLength: 60 },
    { name: "voice", label: "Giọng Lumi", type: "select", options: { male: "Giọng nam", female: "Giọng nữ" } },
    { name: "speed", label: "Tốc độ nói", type: "number", min: 70, max: 140, unit: "%", help: "100% là tốc độ chuẩn." },
  ] },
  { id: "rules", icon: Bell, title: "Nhắc nhở khi học", fields: [
    { name: "posture_bad_seconds", label: "Nhắc khi ngồi sai liên tục", type: "number", min: 5, max: 120, unit: "giây" },
    { name: "phone_seconds", label: "Nhắc khi dùng điện thoại liên tục", type: "number", min: 3, max: 120, unit: "giây" },
    { name: "alert_gap_s", label: "Khoảng cách tối thiểu giữa hai lời nhắc", type: "number", min: 5, max: 300, unit: "giây" },
    { name: "calibrate_on_study_start", label: "Ghi nhớ tư thế chuẩn khi bắt đầu học", type: "check" },
  ] },
  { id: "lamp", icon: Lightbulb, title: "Đèn học", fields: [
    { name: "study_mode", label: "Màu đèn khi học", type: "select", options: { warm: "Vàng", neutral: "Trung tính", cool: "Trắng" } },
    { name: "study_brightness", label: "Độ sáng khi học", type: "number", min: 1, max: 100, unit: "%" },
    { name: "study_light_on_start", label: "Bật đèn khi bắt đầu học", type: "check" },
    { name: "auto_light", label: "Tự tăng sáng khi bàn học tối", type: "check" },
  ] },
  { id: "fun", icon: BookOpen, title: "Vui học", fields: [
    { name: "daily_limit_min", label: "Giới hạn video và trò chơi mỗi ngày", type: "number", min: 0, max: 600, unit: "phút", help: "Đặt 0 để không giới hạn." },
    { name: "volume", label: "Âm lượng nhạc, truyện và video", type: "number", min: 0, max: 100, unit: "%" },
    { name: "allow_in_study", label: "Cho phép giải trí trong giờ tập trung", type: "check" },
  ] },
] satisfies { id: SettingsGroup; icon: typeof Bell; title: string; fields: Field[] }[];

type Props = {
  settings: Snapshot["settings"] | undefined;
  disabled: boolean;
  send: (command: Command) => Promise<boolean>;
};

export default function Settings({ settings, disabled, send }: Props) {
  return <div className="settings-grid">
    {groups.map((group) => {
      const current = group.id === "profile"
        ? settings && { childName: settings.childName, voice: settings.voice, speed: settings.speed }
        : settings?.[group.id];
      return <SettingsCard key={group.id} group={group} current={current} disabled={disabled} send={send} />;
    })}
  </div>;
}

function SettingsCard({ group, current, disabled, send }: Pick<Props, "disabled" | "send"> & {
  group: typeof groups[number];
  current?: Record<string, Value | undefined>;
}) {
  const [draft, setDraft] = useState<Record<string, string | boolean>>({});
  const [submitted, setSubmitted] = useState<Record<string, Value> | null>(null);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");
  const Icon = group.icon;
  const fields = group.fields as Field[];

  useEffect(() => {
    if (!submitted || !current || !Object.entries(submitted).every(([name, value]) => current[name] === value)) return;
    setDraft((previous) => Object.fromEntries(Object.entries(previous).filter(([name]) => !(name in submitted))));
    setSubmitted(null);
    setSaved(true);
  }, [current, submitted]);

  function edit(name: string, value: string | boolean) {
    setDraft((previous) => ({ ...previous, [name]: value }));
    setSubmitted(null);
    setSaved(false);
    setError("");
  }

  const dirty = fields.some((field) => field.name in draft && String(draft[field.name]).trim() !== String(current?.[field.name]));

  async function submit(event: FormEvent) {
    event.preventDefault();
    const changes: Record<string, Value> = {};
    for (const field of fields) {
      const next = draft[field.name];
      if (next === undefined) continue;
      const value = field.type === "number" ? Number(next) : typeof next === "string" ? next.trim() : next;
      if (value !== current?.[field.name]) changes[field.name] = value;
    }
    const result = preferences.safeParse({ group: group.id, changes });
    if (!result.success) {
      setError("Bạn kiểm tra lại giá trị vừa nhập nhé.");
      return;
    }
    if (await send({ kind: "preferences", value: result.data })) setSubmitted(changes);
  }

  return <section className="card settings-card" aria-labelledby={`settings-${group.id}`}>
    <h2 id={`settings-${group.id}`}><Icon size={22} />{group.title}</h2>
    <form onSubmit={submit}>
      {fields.map((field) => {
        const { name, label, help } = field;
        const id = `field-${name}`;
        const original = current?.[name];
        const value = draft[name] ?? original;
        return <div key={name} className={`setting-field ${field.type}`}>
          <div><label htmlFor={id}>{label}</label>{help && <small id={`${id}-help`}>{help}</small>}</div>
          {field.type === "check" ? <input id={id} type="checkbox" role="switch" checked={value === true}
            disabled={original === undefined || disabled} onChange={(event) => edit(name, event.target.checked)} />
            : field.type === "select" ? <select id={id} value={String(value ?? "")}
              disabled={original === undefined || disabled} onChange={(event) => edit(name, event.target.value)}>
              {value === undefined && <option value="">Chưa có dữ liệu</option>}
              {Object.entries(field.options).map(([key, text]) => <option key={key} value={key}>{text}</option>)}
            </select> : field.type === "number" ? <div className="setting-number"><input id={id} type="number" step="1"
              min={name in draft ? field.min : undefined} max={name in draft ? field.max : undefined}
              value={String(value ?? "")} disabled={original === undefined || disabled} required
              aria-describedby={help ? `${id}-help` : undefined} onChange={(event) => edit(name, event.target.value)} />
              {field.unit && <span>{field.unit}</span>}</div>
              : <input id={id} type="text" value={String(value ?? "")} maxLength={field.maxLength}
                disabled={original === undefined || disabled} onChange={(event) => edit(name, event.target.value)} />}
        </div>;
      })}
      {error && <p className="notice error" role="alert">{error}</p>}
      <div className="setting-actions">
        <button className="primary" disabled={disabled || !dirty}><Check size={18} />Lưu cài đặt</button>
        <span role="status">{saved ? "Đã lưu trên Lumi" : ""}</span>
      </div>
    </form>
  </section>;
}
