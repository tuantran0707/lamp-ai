"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Activity, ArrowRight, BookOpen, Camera, Check, Clock3, Eye, EyeOff, House, Lightbulb, LogOut, Mic,
  Power, Send, Settings2, Timer, Wifi, WifiOff } from "lucide-react";
import { presets, type Command, type Dashboard, type Plan } from "@/lib/protocol";
import Settings from "./settings";
import { Library, StudentDetails, Timetable } from "./student-tools";
import ActivityReport from "./activity-report";
import CameraLinks from "./camera-links";

const sections = [
  { id: "home", label: "Tổng quan", icon: House },
  { id: "study", label: "Lịch học", icon: Timer },
  { id: "activity", label: "Hoạt động", icon: Activity },
  { id: "library", label: "Thư viện", icon: BookOpen },
  { id: "settings", label: "Cài đặt", icon: Settings2 },
] as const;
type Section = typeof sections[number]["id"];
const quickMessages = ["Con nhớ uống nước nhé!", "Nghỉ tay 5 phút đi con.", "Bố mẹ yêu con!", "Học xong xuống ăn cơm nhé."];
const modes = { warm: "Vàng", neutral: "Trung tính", cool: "Trắng" };
const statusText = { pending: "Đang chờ Lumi nhận lệnh…", sent: "Lumi đang xử lý…",
  done: "Đã thực hiện.", failed: "Lumi chưa thực hiện được lệnh.",
  expired: "Lệnh đã hết hạn. Bạn có thể thử lại.",
  unknown: "Chưa nhận được xác nhận. Hãy xem lại trạng thái thiết bị." };

async function post(path: string, body: object = {}) {
  const response = await fetch("/api/" + path, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    signal: AbortSignal.timeout(8000),
  });
  const value = await response.json();
  if (!response.ok) throw new Error(value.error ?? "Yêu cầu chưa thành công.");
  return value;
}

function Logo() {
  return <a className="brand" href="/" aria-label="Lumi"><span className="lumi-face" aria-hidden="true"><i /><i /></span><strong>LUMI</strong></a>;
}

export default function ParentDashboard() {
  const [signedIn, signIn] = useState<boolean | null>(null);
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [section, setSection] = useState<Section>("home");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [signing, setSigning] = useState(false);
  const [serviceError, setServiceError] = useState("");
  const [commandError, setCommandError] = useState("");
  const [sending, setSending] = useState(false);
  const [commandId, setCommandId] = useState<string | null>(null);
  const [sentAt, setSentAt] = useState(0);
  const [planDraft, setPlanDraft] = useState<Plan | null>(null);
  const [message, setMessage] = useState("");
  const [brightness, setBrightness] = useState<number | null>(null);
  const [now, setNow] = useState(0);

  const refresh = useCallback(async () => {
    try {
      const response = await fetch("/api/dashboard", { cache: "no-store", signal: AbortSignal.timeout(5500) });
      if (response.status === 401) { signIn(false); setDashboard(null); return; }
      if (!response.ok) throw new Error();
      setDashboard(await response.json());
      signIn(true);
      setServiceError("");
    } catch {
      setServiceError("Chưa kết nối được với web Lumi. Đang thử lại…");
    }
  }, []);

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      await refresh();
      if (active) timer = setTimeout(poll, 2000);
    }
    void poll();
    const clock = setInterval(() => setNow(Date.now()), 500);
    return () => { active = false; clearTimeout(timer); clearInterval(clock); };
  }, [refresh]);

  async function login(event: FormEvent) {
    event.preventDefault();
    setShowPassword(false);
    setSigning(true);
    setCommandError("");
    try { await post("login", { password }); setPassword(""); await refresh(); }
    catch (error) { setCommandError((error as Error).message); }
    finally { setSigning(false); }
  }

  async function logout() {
    try {
      await post("logout");
      signIn(false);
      setDashboard(null);
      setCommandId(null);
      setPlanDraft(null);
      setMessage("");
      setBrightness(null);
      setSection("home");
    } catch (error) { setCommandError((error as Error).message); }
  }

  async function send(body: Command) {
    setSending(true);
    setCommandError("");
    setCommandId(null);
    const id = crypto.randomUUID();
    try {
      await post("commands", { id, body });
      setCommandId(id);
      setSentAt(Date.now());
      return true;
    } catch (error) {
      setCommandError((error as Error).message);
      return false;
    } finally { setSending(false); }
  }

  const snapshot = dashboard?.snapshot;
  async function upload(kind: string, file: File) {
    setSending(true);
    setCommandId(null);
    setCommandError("");
    try {
      const form = new FormData();
      form.set("kind", kind);
      form.set("file", file);
      const response = await fetch("/api/media", { method: "POST", body: form, signal: AbortSignal.timeout(30000) });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Tải tệp thất bại.");
      setCommandId(result.id);
      setSentAt(Date.now());
      return true;
    } catch (error) {
      setCommandError(error instanceof Error ? error.message : "Tải tệp thất bại.");
      return false;
    } finally { setSending(false); }
  }
  const online = Boolean(dashboard?.online && !serviceError);
  const lastCommand = dashboard?.commands.find((command) => command.id === commandId);
  const missingResult = Boolean(commandId && !lastCommand && now - sentAt > 35000);
  const waiting = Boolean(commandId && !missingResult && (!lastCommand || ["pending", "sent"].includes(lastCommand.status)));
  const controlsDisabled = !online || sending || waiting;
  const lamp = snapshot?.lamp;
  const lampDisabled = controlsDisabled || !(lamp?.connected || lamp?.simulated);
  const plan = planDraft ?? snapshot?.study.plan ?? { preset: "standard", rounds: 4 };
  const planChanged = planDraft && (planDraft.preset !== snapshot?.study.plan.preset || planDraft.rounds !== snapshot?.study.plan.rounds);
  const suggested = presets[plan.preset];
  const focusMinutes = suggested.focus * plan.rounds;
  const restMinutes = suggested.rest * (plan.rounds - 1);
  const clock = snapshot?.study;
  const offset = dashboard?.lastSeen ? Date.parse(dashboard.lastSeen) : now;
  const seconds = clock?.endsAt == null ? 0 :
    Math.max(0, Math.ceil(clock.endsAt - clock.sampledAt - Math.max(0, (now - offset) / 1000)));
  const countdown = [Math.floor(seconds / 60), seconds % 60].map((n) => String(n).padStart(2, "0")).join(":");
  const phase = clock?.phase ?? "idle";
  const today = snapshot?.days.at(-1);
  const title = sections.find((entry) => entry.id === section)?.label;

  if (signedIn !== true) {
    return <main className="login-shell"><div className="login-card">
      <Logo /><h1>Trang phụ huynh</h1>
      {signedIn === null ? <p role="status">{serviceError || "Đang kết nối…"}</p> :
        <form onSubmit={login}>
          <label htmlFor="password">Mật khẩu phụ huynh</label>
          <div className="password-field">
            <input id="password" type={showPassword ? "text" : "password"} autoComplete="current-password" value={password}
              onChange={(event) => setPassword(event.target.value)} required maxLength={256} />
            <button type="button" aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
              aria-controls="password" disabled={signing} onClick={() => setShowPassword(visible => !visible)}>
              {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
            </button>
          </div>
          {(commandError || serviceError) && <p className="notice error" role="alert">{commandError || serviceError}</p>}
          <button className="primary" disabled={signing}>{signing ? "Đang đăng nhập…" : "Đăng nhập"}<ArrowRight size={19} /></button>
        </form>}
    </div></main>;
  }

  return <div className="shell">
    <aside className="sidebar">
      <Logo />
      <nav aria-label="Trang phụ huynh">{sections.map(({ id, label, icon: Icon }) =>
        <button key={id} onClick={() => {
          setSection(id);
          window.scrollTo(0, 0);
          if (!waiting && !sending) { setCommandId(null); setCommandError(""); }
        }} aria-current={section === id ? "page" : undefined}>
          <Icon size={21} /><span>{label}</span>
        </button>)}</nav>
      <button className="logout" aria-label="Đăng xuất" onClick={() => void logout()}><LogOut size={20} /><span>Đăng xuất</span></button>
    </aside>
    <main className="main">
      <header className="page-heading">
        <div><p>TRANG PHỤ HUYNH</p><h1>{title}</h1></div>
        <div className={online ? "connection online" : "connection"}>
          {online ? <Wifi size={18} /> : <WifiOff size={18} />}
          {online ? "Lumi trực tuyến" : snapshot ? "Lumi ngoại tuyến" : "Đang chờ Lumi"}
        </div>
      </header>
      {(serviceError || !online) && <p className="notice" role="status">{serviceError ||
        (dashboard?.lastSeen ? "Dữ liệu lần cuối lúc " + formatTime(Date.parse(dashboard.lastSeen)) : "Trạng thái sẽ xuất hiện khi thiết bị được kết nối.")}</p>}
      <div className="feedback" role="status" aria-live="polite">
        {commandError ? <p className="notice error">{commandError}</p> :
          (sending || commandId) && <p className={"notice " + (lastCommand?.status === "done" ? "success" : "")}>
            {sending ? "Đang gửi lệnh…" : lastCommand ? lastCommand.message || statusText[lastCommand.status] :
              missingResult ? statusText.unknown : statusText.pending}</p>}
      </div>

      {section === "home" && <>
        {dashboard?.cameraNetworks && <CameraLinks networks={dashboard.cameraNetworks} remote={dashboard.cameraUrl}
          save={async (previous, networks) => {
            await post("camera-networks", { previous, networks });
            setDashboard(current => current && { ...current, cameraNetworks: networks });
          }} />}
        <div className="overview">
          <section className="card hero">
            <Timer size={24} /><h2>{phase === "focus" ? "Đang tập trung" : phase === "rest" ? "Đang nghỉ giải lao" : "Buổi học hôm nay"}</h2>
            <strong className="hero-value">{phase !== "idle" ? countdown : (today ? today.minutes + " phút" : "—")}</strong>
            <p>{phase !== "idle" ? `Vòng ${clock?.round}/${clock?.totalRounds}` : "Thời gian học ghi nhận trong ngày"}</p>
            <button className="hero-button" disabled={controlsDisabled} onClick={() => void send({ kind: "study", value: phase === "idle" })}>
              {phase === "idle" ? "Bắt đầu học" : "Kết thúc buổi học"}<ArrowRight size={19} /></button>
          </section>
          <section className="card device">
            <h2><Lightbulb size={23} /> Đèn học</h2>
            <div className="split"><p>{lamp?.simulated ? "Đèn mô phỏng" : !lamp?.connected ? "ESP32 chưa kết nối" :
              lamp.estimated ? "ESP32 kết nối · trạng thái ước tính" : "ESP32 đã kết nối"}</p>
              <button className={lamp?.power ? "toggle primary" : "toggle"} disabled={lampDisabled}
                onClick={() => void send({ kind: "lamp", value: { power: !lamp?.power } })}>
                <Power size={19} />{lamp?.power ? "Tắt đèn" : "Bật đèn"}</button></div>
            <label className="split" htmlFor="brightness"><span>Độ sáng</span><strong>{brightness ?? lamp?.brightness ?? "—"}%</strong></label>
            <div className="split range-row">
              <input id="brightness" type="range" min="1" max="100" disabled={lampDisabled}
                value={Math.max(1, brightness ?? lamp?.brightness ?? 60)} onChange={(event) => setBrightness(Number(event.target.value))} />
              <button disabled={lampDisabled || brightness === null} onClick={async () => {
                if (brightness !== null && await send({ kind: "lamp", value: { brightness } })) setBrightness(null);
              }}>Áp dụng</button>
            </div>
            <div className="segmented" aria-label="Màu ánh sáng">{Object.entries(modes).map(([mode, label]) =>
              <button key={mode} aria-pressed={lamp?.mode === mode} disabled={lampDisabled}
                onClick={() => void send({ kind: "lamp", value: { mode: mode as keyof typeof modes } })}>
                <i className={mode} />{label}</button>)}</div>
          </section>
        </div>
        <div className="overview lower">
          <section className="card">
            <h2>Trạng thái thiết bị</h2>
            <ul className="devices">
              {[[Camera, "Camera", snapshot?.camera], [Mic, "Micro", snapshot?.microphone],
                [Lightbulb, "ESP32", lamp?.connected], [Activity, "Trò chuyện AI", snapshot?.ai]].map(([Icon, label, ready]) => {
                const StatusIcon = Icon as typeof Camera;
                return <li key={String(label)}><span><StatusIcon size={20} />{String(label)}</span>
                  <strong className={online && ready ? "ready" : ""}>{online ? ready ? "Sẵn sàng" : "Chưa sẵn sàng" : "—"}</strong></li>;
              })}
            </ul>
          </section>
          <section className="card">
            <h2><Send size={21} /> Nhắn cho Lumi</h2>
            <form className="stack" onSubmit={async (event) => {
              event.preventDefault();
              if (await send({ kind: "message", value: message.trim() })) setMessage("");
            }}>
              <label htmlFor="message">Lumi sẽ đọc lời nhắn trên loa</label>
              <textarea id="message" value={message} onChange={(event) => setMessage(event.target.value)}
                maxLength={160} placeholder="Ví dụ: Con nhớ uống nước nhé." />
              <div className="segmented">{quickMessages.map((sample) =>
                <button type="button" key={sample} onClick={() => setMessage(sample)}>{sample}</button>)}</div>
              <button className="primary" disabled={controlsDisabled || !message.trim()}><Send size={18} />Gửi lời nhắn</button>
            </form>
          </section>
        </div>
      </>}

      {section === "study" && <div className="extended-stack"><section className="card narrow">
        <h2><Clock3 size={22} /> Nhịp học Pomodoro</h2>
        <p>Mỗi vòng có một khoảng tập trung và một lần nghỉ giữa hai vòng.</p>
        <fieldset><legend>Chọn nhịp học</legend><div className="presets">
          {Object.entries(presets).map(([key, value]) => <label key={key} className={plan.preset === key ? "selected" : ""}>
            <input type="radio" name="preset" value={key} checked={plan.preset === key}
              onChange={() => setPlanDraft({ ...plan, preset: key as Plan["preset"] })} />
            <span><strong>{value.label}</strong><small>{value.focus} phút học · {value.rest} phút nghỉ</small></span>
          </label>)}
        </div></fieldset>
        <label className="stack" htmlFor="rounds">Số vòng mỗi buổi
          <select id="rounds" value={plan.rounds} onChange={(event) => setPlanDraft({ ...plan, rounds: Number(event.target.value) })}>
            {[1, 2, 3, 4].map((round) => <option key={round} value={round}>{round} vòng</option>)}</select>
        </label>
        <div className="plan-summary"><strong>{focusMinutes + restMinutes} phút / buổi</strong>
          <span>{focusMinutes} phút học · {restMinutes} phút nghỉ</span></div>
        <button className="primary" disabled={controlsDisabled || !planChanged} onClick={() => void send({ kind: "schedule", value: plan })}>
          <Check size={19} /> Lưu cho buổi tiếp theo</button>
      </section><Timetable current={snapshot?.timetable} disabled={controlsDisabled} send={send} /></div>}

      {section === "activity" && <ActivityReport snapshot={snapshot} />}
      {section === "library" && <Library items={snapshot?.library} disabled={controlsDisabled} upload={upload} />}

      {section === "settings" && <div className="extended-stack">
        <StudentDetails current={snapshot?.student} disabled={controlsDisabled} send={send} />
        <Settings settings={snapshot?.settings} disabled={controlsDisabled} send={send} />
      </div>}
    </main>
  </div>;
}

function formatTime(timestamp: number) {
  return new Intl.DateTimeFormat("vi-VN", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })
    .format(timestamp);
}
