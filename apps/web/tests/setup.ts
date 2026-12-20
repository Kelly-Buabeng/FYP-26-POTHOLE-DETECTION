import "@testing-library/jest-dom/vitest";
import "fake-indexeddb/auto";
import { afterAll, afterEach, beforeAll } from "vitest";
import { cleanup } from "@testing-library/react";
import { setupServer } from "msw/node";
import { createMockHandlers } from "@/mocks/handlers";
export const server = setupServer(...createMockHandlers());
beforeAll(() => server.listen({ onUnhandledFrame: "error" }));
afterEach(() => {
  server.resetHandlers(...createMockHandlers());
  cleanup();
});
afterAll(() => server.close());
