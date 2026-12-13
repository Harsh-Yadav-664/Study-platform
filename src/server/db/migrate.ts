import { closeDb, getDb, isDatabaseConfigured, migrationsFolder } from "./index";

/** `npm run db:migrate`: applies /drizzle migrations to DATABASE_URL (or the local PGlite store). */
async function runMigrations() {
  if (isDatabaseConfigured()) {
    const { migrate } = await import("drizzle-orm/postgres-js/migrator");
    const db = await getDb();
    console.log("Running Drizzle migrations against DATABASE_URL ...");
    await migrate(db, { migrationsFolder: migrationsFolder() });
  } else {
    console.log("DATABASE_URL not set: migrating the local embedded database in .data/pglite ...");
    await getDb(); // PGlite migrates on open
  }
  console.log("Migrations completed.");
  await closeDb();
}

runMigrations().catch(async (err) => {
  console.error("Migration failed:", err);
  await closeDb();
  process.exit(1);
});
