import { spawnSync } from "node:child_process";
const result = spawnSync(process.execPath, ["node_modules/@playwright/test/cli.js", "test"], {
  stdio: "inherit",
  env: { ...process.env, FOUNDATION_PRODUCTION: "true" },
});
process.exitCode = result.status ?? 1;
