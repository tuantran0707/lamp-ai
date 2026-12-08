import { Pool } from "pg";
import type { PoolClient } from "pg";

let pool: Pool | undefined;

export function database() {
  const connectionString = process.env.DATABASE_URL;
  if (!connectionString) throw new Error("DATABASE_URL is missing");
  return pool ??= new Pool({ connectionString, max: 4, connectionTimeoutMillis: 5000, idleTimeoutMillis: 10000 });
}

export async function transaction<T>(run: (client: PoolClient) => Promise<T>): Promise<T> {
  const client = await database().connect();
  try {
    await client.query("BEGIN");
    const result = await run(client);
    await client.query("COMMIT");
    return result;
  } catch (error) {
    await client.query("ROLLBACK").catch(() => {});
    throw error;
  } finally {
    client.release();
  }
}

export async function expireCommands(client: PoolClient) {
  await client.query(`UPDATE lumi_command SET status = 'expired'
    WHERE status = 'pending' AND created_at < now() - interval '12 seconds'`);
  await client.query(`UPDATE lumi_command SET status = 'unknown'
    WHERE status = 'sent' AND delivered_at < now() - interval '20 seconds'`);
}
