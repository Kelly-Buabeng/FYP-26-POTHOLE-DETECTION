import { setupWorker } from "msw/browser";
import { createMockHandlers } from "./handlers";
const worker = setupWorker(...createMockHandlers());
let startup: Promise<void> | undefined;
export function startMocks() {
  startup ??= worker.start({ quiet: true, onUnhandledFrame: "bypass" }).then(() => undefined);
  return startup;
}
