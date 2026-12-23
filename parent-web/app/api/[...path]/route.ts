import { NextRequest, NextResponse } from "next/server";
import { randomUUID } from "node:crypto";
import { database, expireCommands, transaction } from "@/lib/db";
import { deviceAuthorized, parentAuthorized, parentPassword, sameOrigin, setSession } from "@/lib/auth";
import { audioExtensions, cameraUpdate, commandRequest, MEDIA_LIMIT, mediaKind, syncRequest } from "@/lib/protocol";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
type Context = { params: Promise<{ path: string[] }> };

const defaultNetworks = [
  { name: "Bi Bo", ip: "192.168.1.36" },
  { name: "Anh Thu", ip: "172.20.10.4" },
];

function cameraLink() {
  try {
    const url = new URL(process.env.LUMI_CAMERA_URL ?? "");
    return url.protocol === "https:" && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}

function reply(body: object, status = 200) {
  return NextResponse.json(body, { status, headers: { "Cache-Control": "no-store" } });
}

async function readJson(request: NextRequest) {
  if (!request.headers.get("content-type")?.startsWith("application/json") || !request.body) return null;
  const reader = request.body.getReader();
  const decoder = new TextDecoder();
  let length = 0;
  let body = "";
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      length += value.length;
      if (length > 64000) { await reader.cancel(); return null; }
      body += decoder.decode(value, { stream: true });
    }
    return JSON.parse(body + decoder.decode()) as unknown;
  } catch {
    return null;
  }
}

export async function GET(request: NextRequest, { params }: Context) {
  try {
    const path = (await params).path.join("/");
    const upload = /^device\/media\/([a-f0-9-]{36})$/i.exec(path);
    if (upload) {
      if (!deviceAuthorized(request)) return reply({ error: "Unauthorized" }, 401);
      if (!/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/i.test(upload[1])) return reply({ error: "Not found" }, 404);
      const { rows: [file] } = await database().query<{ data: Buffer }>(
        "SELECT m.data FROM lumi_media_upload m JOIN lumi_command c USING (id) WHERE m.id = $1 AND c.status = 'sent'",
        [upload[1]],
      );
      if (!file) return reply({ error: "Not found" }, 404);
      return new NextResponse(new Uint8Array(file.data), { headers: {
        "Content-Type": "application/octet-stream", "X-Lumi-File-Size": String(file.data.length), "Cache-Control": "no-store",
      } });
    }
    if (path !== "dashboard") return reply({ error: "Không tìm thấy." }, 404);
    if (!parentAuthorized(request)) return reply({ error: "Bạn cần đăng nhập." }, 401);
    const { rows: [device] } = await database().query(`
      SELECT lumi_device.*,
        COALESCE(last_seen > now() - interval '15 seconds', false) AS online,
        (SELECT COALESCE(jsonb_agg(to_jsonb(recent) - 'created_at' ORDER BY created_at DESC), '[]')
          FROM (SELECT id, message, created_at, CASE
            WHEN status = 'pending' AND created_at < now() - interval '12 seconds' THEN 'expired'
            WHEN status = 'sent' AND delivered_at < now() - interval '20 seconds' THEN 'unknown'
            ELSE status END AS status FROM lumi_command ORDER BY created_at DESC LIMIT 24) recent) AS commands
      FROM lumi_device WHERE id = 1`);
    return reply({
      snapshot: device?.snapshot, lastSeen: device?.last_seen, online: device?.online, commands: device?.commands ?? [],
      cameraNetworks: device?.camera_networks ?? defaultNetworks,
      cameraUrl: cameraLink(),
    });
  } catch (error) {
    console.error("Lumi dashboard unavailable", error instanceof Error ? error.name : "error");
    return reply({ error: "Web đang tạm gián đoạn. Bạn thử lại nhé." }, 503);
  }
}

export async function POST(request: NextRequest, { params }: Context) {
  const path = (await params).path.join("/");
  try {
    if (path === "device/sync") {
      if (!deviceAuthorized(request)) return reply({ error: "Unauthorized" }, 401);
      const parsed = syncRequest.safeParse(await readJson(request));
      if (!parsed.success) return reply({ error: "Invalid device data" }, 400);
      const { snapshot, ack } = parsed.data;
      return await transaction(async (client) => {
        await client.query("UPDATE lumi_device SET snapshot = $1, last_seen = now() WHERE id = 1", [snapshot]);
        if (ack) {
          const { rows: [completed] } = await client.query(`UPDATE lumi_command SET status = $2, message = $3
            WHERE id = $1 AND status IN ('sent','unknown') AND delivered_at > now() - interval '5 minutes'
            RETURNING body->>'kind' AS kind`, [ack.id, ack.ok ? "done" : "failed", ack.message]);
          if (completed?.kind === "media_upload") await client.query("DELETE FROM lumi_media_upload WHERE id = $1", [ack.id]);
        }
        await expireCommands(client);
        const { rows: [command] } = await client.query(`UPDATE lumi_command SET status = 'sent', delivered_at = now()
          WHERE id = (SELECT id FROM lumi_command WHERE status = 'pending' AND NOT EXISTS
            (SELECT 1 FROM lumi_command WHERE status = 'sent') ORDER BY created_at, id LIMIT 1)
          RETURNING id, body`);
        await client.query("DELETE FROM lumi_command WHERE created_at < now() - interval '1 day'");
        return reply({ command: command ?? null });
      });
    }

    if (!sameOrigin(request)) return reply({ error: "Yêu cầu không hợp lệ." }, 403);
    if (path === "login") {
      const data = await readJson(request) as { password?: unknown } | null;
      if (typeof data?.password !== "string" || data.password.length > 256) {
        return reply({ error: "Vui lòng nhập mật khẩu." }, 400);
      }
      const allowed = await transaction(async (client) => {
        await client.query("INSERT INTO lumi_login_window(id, attempts) VALUES (1, 0) ON CONFLICT DO NOTHING");
        const { rows: [window] } = await client.query(`SELECT attempts,
          started_at < now() - interval '5 minutes' AS reset FROM lumi_login_window WHERE id = 1 FOR UPDATE`);
        if (window.reset) await client.query("UPDATE lumi_login_window SET attempts = 0, started_at = now() WHERE id = 1");
        if (!window.reset && window.attempts >= 10) return null;
        const valid = parentPassword(data.password as string);
        await client.query(valid ? "UPDATE lumi_login_window SET attempts = 0, started_at = now() WHERE id = 1" :
          "UPDATE lumi_login_window SET attempts = attempts + 1 WHERE id = 1");
        return valid;
      });
      if (allowed === null) return reply({ error: "Thử lại sau vài phút." }, 429);
      if (!allowed) return reply({ error: "Mật khẩu chưa đúng." }, 401);
      const response = reply({ ok: true });
      setSession(response, true);
      return response;
    }
    if (path === "logout") {
      const response = reply({ ok: true });
      setSession(response, false);
      return response;
    }
    if (path === "camera-networks") {
      if (!parentAuthorized(request)) return reply({ error: "Bạn cần đăng nhập." }, 401);
      const parsed = cameraUpdate.safeParse(await readJson(request));
      if (!parsed.success) return reply({ error: "Kiểm tra tên Wi-Fi và IP nội bộ của Pi." }, 400);
      const { previous, networks } = parsed.data;
      const db = database();
      // Existing installations can keep serving the dashboard before the first save.
      const { fields } = await db.query("SELECT * FROM lumi_device LIMIT 0");
      if (!fields.some(field => field.name === "camera_networks")) {
        await db.query("ALTER TABLE lumi_device ADD COLUMN IF NOT EXISTS camera_networks jsonb");
      }
      const result = await db.query(`UPDATE lumi_device SET camera_networks = $1::jsonb
        WHERE id = 1 AND COALESCE(camera_networks, $2::jsonb) = $3::jsonb`,
        [JSON.stringify(networks), JSON.stringify(defaultNetworks), JSON.stringify(previous)]);
      if (!result.rowCount) return reply({ error: "Danh sách Wi-Fi đã thay đổi. Hãy đóng và mở lại biểu mẫu." }, 409);
      return reply({ ok: true });
    }
    if (path === "media") {
      if (!parentAuthorized(request)) return reply({ error: "Bạn cần đăng nhập." }, 401);
      const contentLength = Number(request.headers.get("content-length"));
      if (!contentLength || contentLength > MEDIA_LIMIT + 16384) return reply({ error: "Tệp tối đa 3 MB." }, 413);
      const data = await request.formData();
      const kind = mediaKind.safeParse(data.get("kind"));
      const file = data.get("file");
      if (!kind.success || !(file instanceof File) || file.size < 1 || file.size > MEDIA_LIMIT ||
          file.name.length > 140 || /[\x00-\x1f\/\\]/.test(file.name)) {
        return reply({ error: "Tệp hoặc loại nội dung không hợp lệ." }, 400);
      }
      const extension = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
      if (!audioExtensions.includes(extension) && !(kind.data === "books" && extension === ".txt")) {
        return reply({ error: "Định dạng tệp chưa được hỗ trợ." }, 415);
      }
      const bytes = Buffer.from(await file.arrayBuffer());
      const id = randomUUID();
      return await transaction(async (client) => {
        const { rows: [device] } = await client.query(`SELECT last_seen > now() - interval '15 seconds' AS online,
          snapshot ? 'library' AS compatible FROM lumi_device WHERE id = 1 FOR UPDATE`);
        if (!device?.online || !device.compatible) return reply({ error: "Lumi cần trực tuyến và chạy bản hỗ trợ thư viện." }, 409);
        await expireCommands(client);
        // One media transfer at a time and remove files as soon as the device confirms.
        await client.query("DELETE FROM lumi_media_upload WHERE id IN (SELECT id FROM lumi_command WHERE status NOT IN ('pending','sent'))");
        const { rowCount } = await client.query("SELECT id FROM lumi_media_upload LIMIT 1");
        if (rowCount) return reply({ error: "Đang có tệp chuyển tới Lumi." }, 429);
        const { rows: [queue] } = await client.query("SELECT count(*)::int AS size FROM lumi_command WHERE status IN ('pending','sent')");
        if (queue.size >= 4) return reply({ error: "Lumi đang xử lý nhiều yêu cầu." }, 429);
        await client.query("INSERT INTO lumi_command(id, body) VALUES ($1,$2)",
          [id, { kind: "media_upload", value: { kind: kind.data, name: file.name } }]);
        await client.query("INSERT INTO lumi_media_upload(id, data) VALUES ($1,$2)", [id, bytes]);
        return reply({ id }, 202);
      });
    }
    if (path !== "commands") return reply({ error: "Không tìm thấy." }, 404);
    if (!parentAuthorized(request)) return reply({ error: "Bạn cần đăng nhập." }, 401);
    const parsed = commandRequest.safeParse(await readJson(request));
    if (!parsed.success) return reply({ error: "Nội dung điều khiển chưa hợp lệ." }, 400);
    const { id, body } = parsed.data;

    return await transaction(async (client) => {
      const { rows: [device] } = await client.query(`SELECT snapshot, last_seen > now() - interval '15 seconds' AS online
        FROM lumi_device WHERE id = 1 FOR UPDATE`);
      const previous = await client.query("SELECT id FROM lumi_command WHERE id = $1", [id]);
      if (previous.rowCount) return reply({ id }, 202);
      if (!device?.online) return reply({ error: "Lumi đang ngoại tuyến." }, 409);
      if (body.kind === "lamp" && !device.snapshot.lamp.connected && !device.snapshot.lamp.simulated) {
        return reply({ error: "Lumi chưa kết nối với đèn." }, 409);
      }
      await expireCommands(client);
      const { rows: [queue] } = await client.query("SELECT count(*)::int AS size FROM lumi_command WHERE status IN ('pending','sent')");
      if (queue.size >= 4) return reply({ error: "Lumi đang xử lý nhiều yêu cầu. Bạn chờ một chút nhé." }, 429);
      await client.query("INSERT INTO lumi_command(id, body) VALUES ($1, $2)", [id, body]);
      return reply({ id }, 202);
    });
  } catch (error) {
    console.error("Lumi request unavailable", error instanceof Error ? error.name : "error");
    return reply({ error: "Web đang tạm gián đoạn. Bạn thử lại nhé." }, 503);
  }
}
