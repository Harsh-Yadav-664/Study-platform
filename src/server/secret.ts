import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { isLocalDatabase, localDataDir } from "@/server/db";

let cached: string | null = null;

/**
 * The server's signing secret (BETTER_AUTH_SECRET).
 * Required whenever DATABASE_URL is set. In local demo mode a random one is
 * generated once into .data/auth-secret so the demo needs no keys.
 */
export function getServerSecret(): string {
  if (cached) return cached;
  const fromEnv = process.env.BETTER_AUTH_SECRET?.trim();
  if (fromEnv) return (cached = fromEnv);
  if (!isLocalDatabase()) throw new Error("BETTER_AUTH_SECRET is required when DATABASE_URL is set.");
  const dir = localDataDir();
  const file = path.join(dir, "auth-secret");
  if (existsSync(file)) return (cached = readFileSync(file, "utf8").trim());
  mkdirSync(dir, { recursive: true });
  const secret = randomBytes(32).toString("base64url");
  writeFileSync(file, secret, { mode: 0o600 });
  return (cached = secret);
}
