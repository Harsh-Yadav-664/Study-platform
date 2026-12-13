import { defineConfig } from "vitest/config";
import path from "node:path";

export default defineConfig({
  test: {
    environment: "node",
    include: ["tests/**/*.test.ts"],
    // A fixed test secret so nothing writes .data/auth-secret during tests.
    env: { BETTER_AUTH_SECRET: "test-secret-test-secret-test-secret-00" },
    testTimeout: 30_000,
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "./src"),
    },
  },
});
