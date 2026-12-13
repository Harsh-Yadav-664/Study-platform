import path from "node:path";
import { mkdirSync } from "node:fs";
import { drizzle as drizzlePg, type PostgresJsDatabase } from "drizzle-orm/postgres-js";
import postgres from "postgres";
import { schema } from "./schema";

/**
 * One database API for the whole app.
 *
 * - DATABASE_URL set: real Postgres (production, staging, CI).
 * - DATABASE_URL unset: PGlite, an embedded Postgres stored in `.data/pglite`.
 *   This is what makes `npm run demo` work with zero keys. It is refused in production.
 *
 * Both run the same Drizzle migrations from /drizzle on first use.
 */
export type AppDb = PostgresJsDatabase<typeof schema>;

type DbHolder = { db: AppDb; close: () => Promise<void>; kind: "postgres" | "pglite" };

const globalForDb = globalThis as unknown as { __lfDb?: Promise<DbHolder> };

export function isDatabaseConfigured(): boolean {
  return Boolean(process.env.DATABASE_URL?.trim());
}

/** True when the app runs on the embedded local database (demo mode). */
export function isLocalDatabase(): boolean {
  return !isDatabaseConfigured();
}

export function migrationsFolder(): string {
  return path.join(process.cwd(), "drizzle");
}

export function localDataDir(): string {
  return path.join(process.cwd(), ".data");
}

async function openPostgres(url: string): Promise<DbHolder> {
  const client = postgres(url, { max: 5, prepare: false });
  const db = drizzlePg(client, { schema });
  if (process.env.LOGICFORGE_AUTO_MIGRATE === "1") {
    const { migrate } = await import("drizzle-orm/postgres-js/migrator");
    await migrate(db, { migrationsFolder: migrationsFolder() });
  }
  return { db, close: () => client.end(), kind: "postgres" };
}

async function openPglite(): Promise<DbHolder> {
  if (process.env.NODE_ENV === "production" && process.env.LOGICFORGE_LOCAL_DEMO !== "1") {
    throw new Error(
      "DATABASE_URL is required in production. The embedded database is only for `npm run demo` and `npm run dev`."
    );
  }
  const dir = process.env.LOGICFORGE_PGLITE_DIR || path.join(localDataDir(), "pglite");
  if (dir !== "memory://") mkdirSync(dir, { recursive: true });
  const { PGlite } = await import("@electric-sql/pglite");
  const { drizzle } = await import("drizzle-orm/pglite");
  const { migrate } = await import("drizzle-orm/pglite/migrator");
  const client = new PGlite(dir);
  const pgliteDb = drizzle(client, { schema });
  await migrate(pgliteDb, { migrationsFolder: migrationsFolder() });
  // The query-builder API is identical; only the driver type differs.
  return { db: pgliteDb as unknown as AppDb, close: () => client.close(), kind: "pglite" };
}

export function getDb(): Promise<AppDb> {
  if (!globalForDb.__lfDb) {
    const url = process.env.DATABASE_URL?.trim();
    globalForDb.__lfDb = (url ? openPostgres(url) : openPglite()).catch((err) => {
      globalForDb.__lfDb = undefined;
      throw err;
    });
  }
  return globalForDb.__lfDb.then((h) => h.db);
}

export async function closeDb(): Promise<void> {
  const holder = globalForDb.__lfDb;
  globalForDb.__lfDb = undefined;
  if (holder) await (await holder).close();
}
