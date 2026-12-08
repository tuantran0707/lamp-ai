import { NextRequest, NextResponse } from "next/server";
import { database, expireCommands, transaction } from "@/lib/db";
import { deviceAuthorized, parentAuthorized, parentPassword, sameOrigin, setSession } from "@/lib/auth";
import { commandRequest, syncRequest } from "@/lib/protocol";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
type Context = { params: Promise<{ path: string[] }> };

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
      if (length > 16000) { await reader.cancel(); return null; }
      body += decoder.decode(value, { stream: true });
    }
    return JSON.parse(body + decoder.decode()) as unknown;
  } catch {
    return null;
  }
}

export async function GET(request: NextRequest, { params }: Context) {
  try {
    if ((await params).path.join("/") !== "dashboard") return reply({ error: "Không tìm thấy." }, 404);
    if (!parentAuthorized(request)) return reply({ error: "Bạn cần đăng nhập." }, 401);
    const { rows: [device] } = await database().query(`
      SELECT snapshot, last_seen AS "lastSeen",
        COALESCE(last_seen > now() - interval '15 seconds', false) AS online,
        (SELECT COALESCE(jsonb_agg(to_jsonb(recent) - 'created_at' ORDER BY created_at DESC), '[]')
          FROM (SELECT id, message, created_at, CASE
            WHEN status = 'pending' AND created_at < now() - interval '12 seconds' THEN 'expired'
            WHEN status = 'sent' AND delivered_at < now() - interval '20 seconds' THEN 'unknown'
            ELSE status END AS status FROM lumi_command ORDER BY created_at DESC LIMIT 24) recent) AS commands
      FROM lumi_device WHERE id = 1`);
    return reply(device);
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
        if (ack) await client.query(`UPDATE lumi_command SET status = $2, message = $3
          WHERE id = $1 AND status IN ('sent','unknown') AND delivered_at > now() - interval '5 minutes'`,
        [ack.id, ack.ok ? "done" : "failed", ack.message]);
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
