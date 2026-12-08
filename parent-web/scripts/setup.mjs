import { readFileSync } from "node:fs";
import { loadEnvFile } from "node:process";
import pg from "pg";

try { loadEnvFile(".env.local"); } catch (error) {
  if (error.code !== "ENOENT") throw error;
}
if (!process.env.DATABASE_URL) throw new Error("DATABASE_URL is required");
const client = new pg.Client({ connectionString: process.env.DATABASE_URL });
await client.connect();
try {
  await client.query(readFileSync(new URL("./schema.sql", import.meta.url), "utf8"));
  console.log("Lumi database ready");
} finally {
  await client.end();
}
