import { createHash, createHmac, timingSafeEqual } from "node:crypto";
import { NextRequest, NextResponse } from "next/server";

const cookieName = "lumi_parent";
const lifetime = 12 * 60 * 60;

function secret(name: string, min: number) {
  const value = process.env[name];
  if (!value || value.length < min) throw new Error(`${name} is missing or too short`);
  return value;
}

function matches(actual: string, expected: string) {
  const digest = (value: string) => createHash("sha256").update(value).digest();
  return timingSafeEqual(digest(actual), digest(expected));
}

function signature(expiry: string) {
  return createHmac("sha256", secret("LUMI_SESSION_SECRET", 32))
    .update(expiry).update("\0").update(secret("LUMI_PARENT_PASSWORD", 12)).digest("base64url");
}

export function parentPassword(value: string) {
  return matches(value, secret("LUMI_PARENT_PASSWORD", 12));
}

export function deviceAuthorized(request: NextRequest) {
  return matches(request.headers.get("authorization") ?? "", `Bearer ${secret("LUMI_DEVICE_TOKEN", 32)}`);
}

function configuredOrigin() {
  const address = process.env.LUMI_WEB_ORIGIN ?? (process.env.VERCEL === "1" ? null : "http://127.0.0.1:3000");
  if (!address) return null;
  const origin = new URL(address);
  if (origin.protocol !== "https:" && !["127.0.0.1", "localhost"].includes(origin.hostname)) {
    throw new Error("LUMI_WEB_ORIGIN requires HTTPS");
  }
  return origin;
}

function vercelOrigins() {
  if (process.env.VERCEL !== "1") return [];
  const urls = process.env.VERCEL_ENV === "production"
    ? [process.env.VERCEL_URL, process.env.VERCEL_BRANCH_URL, process.env.VERCEL_PROJECT_PRODUCTION_URL]
    : [process.env.VERCEL_URL, process.env.VERCEL_BRANCH_URL];
  return urls
    .filter((domain): domain is string => Boolean(domain && /^[a-z0-9.-]+\.vercel\.app$/i.test(domain)))
    .map((domain) => new URL("https://" + domain).origin);
}

export function sameOrigin(request: NextRequest) {
  const origin = request.headers.get("origin");
  return origin !== null && [configuredOrigin()?.origin, ...vercelOrigins()].includes(origin);
}

export function parentAuthorized(request: NextRequest) {
  const [expiry, given] = (request.cookies.get(cookieName)?.value ?? "").split(".");
  return Boolean(given && /^\d{10}$/.test(expiry) && Number(expiry) > Date.now() / 1000 &&
    matches(given, signature(expiry)));
}

export function setSession(response: NextResponse, enabled: boolean) {
  const expiry = String(Math.floor(Date.now() / 1000) + lifetime);
  response.cookies.set(cookieName, enabled ? `${expiry}.${signature(expiry)}` : "", {
    httpOnly: true, secure: process.env.VERCEL === "1" || configuredOrigin()?.protocol === "https:", sameSite: "strict",
    path: "/", maxAge: enabled ? lifetime : 0,
  });
}
