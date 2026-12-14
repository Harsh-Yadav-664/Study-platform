import { migrate } from "drizzle-orm/postgres-js/migrator";
import { closeDb, getDb } from "./index";

async function runMigrations() {
  const db = getDb();
  console.log("Running Drizzle migrations from ./drizzle ...");
  await migrate(db, { migrationsFolder: "./drizzle" });
  console.log("Migrations completed successfully.");
  await closeDb();
}

runMigrations().catch(async (err) => {
  console.error("Migration failed:", err);
  await closeDb();
  process.exit(1);
});
