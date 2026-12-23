import { useState } from "react";
import { Camera, ExternalLink, Pencil, Plus, Wifi } from "lucide-react";
import { cameraNetwork, type CameraNetwork } from "@/lib/protocol";

type Props = {
  networks: CameraNetwork[];
  remote?: string | null;
  save: (previous: CameraNetwork[], networks: CameraNetwork[]) => Promise<void>;
};

export default function CameraLinks({ networks, remote, save }: Props) {
  const [edit, setEdit] = useState<{ list: CameraNetwork[]; index: number } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const current = edit?.list[edit.index];

  function open(index: number) {
    setError("");
    setEdit({ list: networks, index });
  }

  async function update(form: FormData | null) {
    if (!edit || busy) return;
    const next = [...edit.list];
    if (form) {
      const address = String(form.get("address")).trim();
      const ip = address.match(/^http:\/\/([\d.]+):8889\/cam\/?$/i)?.[1] ?? address;
      const parsed = cameraNetwork.safeParse({ name: form.get("name"), ip });
      if (!parsed.success) return setError("Nhập tên Wi-Fi và IP nội bộ của Pi hoặc link dạng http://192.168.1.36:8889/cam/.");
      if (next.some((item, i) => i !== edit.index && item.name === parsed.data.name)) {
        return setError("Tên Wi-Fi đã có trong danh sách. Hãy sửa mạng đã lưu.");
      }
      next[edit.index] = parsed.data;
    } else {
      if (!current || !window.confirm("Xóa liên kết camera của mạng " + current.name + "?")) return;
      next.splice(edit.index, 1);
    }
    setBusy(true);
    setError("");
    try {
      await save(edit.list, next);
      setEdit(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Chưa lưu được mạng Wi-Fi.");
    } finally {
      setBusy(false);
    }
  }

  return <section className="card cameras">
    <div className="split">
      <div>
        <h2><Camera size={23} /> Camera của Lumi</h2>
        <p>Kết nối cùng mạng Wi-Fi với Lumi để xem trực tiếp.</p>
      </div>
      <a className="primary camera-open" href="http://raspberry-pi.local:8889/cam/" target="_blank" rel="noopener noreferrer">
        Xem camera <ExternalLink size={18} />
      </a>
    </div>
    {remote && <a className="camera-link" target="_blank" rel="noopener noreferrer" href={remote}>Xem camera từ xa ↗</a>}
    <details>
      <summary>Không mở được camera? Chọn theo Wi-Fi</summary>
      <div className="split">
        <p>Chọn mạng đang dùng hoặc cập nhật IP của Pi nếu địa chỉ đã thay đổi.</p>
        {!edit && networks.length < 24 && <button onClick={() => open(networks.length)}><Plus size={18} /> Thêm Wi-Fi</button>}
      </div>
      <div className="camera-list">
        {networks.map(({ name, ip }, index) => {
          const url = "http://" + ip + ":8889/cam/";
          return <div className="camera-row" key={name}>
            <a href={url} target="_blank" rel="noopener noreferrer">
              <Wifi size={20} /><span><strong>{name}</strong><small>{url}</small></span><ExternalLink size={17} />
            </a>
            <button aria-label={"Sửa Wi-Fi " + name} disabled={!!edit} onClick={() => open(index)}>
              <Pencil size={17} />
            </button>
          </div>;
        })}
      </div>
      {edit && <form className="stack" onSubmit={event => { event.preventDefault(); void update(new FormData(event.currentTarget)); }}>
        <div className="detail-form">
          <label>Tên Wi-Fi<input name="name" required maxLength={64} defaultValue={current?.name} autoFocus /></label>
          <label>IP hoặc liên kết camera<input name="address" required maxLength={80} defaultValue={current?.ip}
            autoCapitalize="none" spellCheck={false} placeholder="192.168.1.36" /></label>
        </div>
        {error && <p className="notice error" role="alert">{error}</p>}
        <div className="segmented">
          <button className="primary" disabled={busy}>{busy ? "Đang lưu…" : "Lưu Wi-Fi"}</button>
          <button type="button" disabled={busy} onClick={() => setEdit(null)}>Hủy</button>
          {current && <button type="button" disabled={busy} onClick={() => void update(null)}>Xóa liên kết</button>}
        </div>
      </form>}
    </details>
  </section>;
}
