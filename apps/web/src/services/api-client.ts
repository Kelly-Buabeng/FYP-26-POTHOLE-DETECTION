import { z } from "zod";
export type ApiErrorCode =
  "unauthorized" | "forbidden" | "conflict" | "validation" | "unavailable" | "network" | "aborted";
export class ApiError extends Error {
  constructor(
    public readonly code: ApiErrorCode,
    public readonly status?: number,
    public readonly correlationId?: string,
  ) {
    super(code);
    this.name = "ApiError";
  }
}
export function createApiClient(options: {
  baseUrl: string;
  fetcher?: typeof fetch;
  headers?: () => Record<string, string>;
}) {
  const base = new URL(options.baseUrl);
  return {
    async request<T>(path: string, schema: z.ZodType<T>, init: RequestInit = {}): Promise<T> {
      if (!path.startsWith("/") || path.startsWith("//") || path.includes(".."))
        throw new ApiError("validation");
      const url = new URL(base.pathname.replace(/\/$/, "") + path, base.origin);
      if (url.origin !== base.origin) throw new ApiError("validation");
      const headers = new Headers(options.headers?.());
      new Headers(init.headers).forEach((value, key) => headers.set(key, value));
      let response: Response;
      try {
        response = await (options.fetcher ?? fetch)(url, {
          ...init,
          headers,
          credentials: "omit",
          redirect: "error",
        });
      } catch (error) {
        if (init.signal?.aborted || (error instanceof Error && error.name === "AbortError"))
          throw new ApiError("aborted");
        throw new ApiError("network");
      }
      const correlationId = response.headers.get("x-correlation-id") ?? undefined;
      if (!response.ok) {
        const code =
          response.status === 401
            ? "unauthorized"
            : response.status === 403
              ? "forbidden"
              : response.status === 409
                ? "conflict"
                : response.status >= 500
                  ? "unavailable"
                  : "validation";
        throw new ApiError(code, response.status, correlationId);
      }
      let body: unknown;
      try {
        body = await response.json();
      } catch {
        if (init.signal?.aborted) throw new ApiError("aborted");
        throw new ApiError("validation", response.status, correlationId);
      }
      const result = schema.safeParse(body);
      if (!result.success) throw new ApiError("validation", response.status, correlationId);
      return result.data;
    },
  };
}
export type ApiClient = ReturnType<typeof createApiClient>;
