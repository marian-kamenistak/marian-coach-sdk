import { TOOL_IDS, type GeneratedTools, type ToolInputs } from "./generated.js";
import type { ClientOptions, ToolInfo, ToolResult } from "./types.js";

export * from "./generated.js";
export type { ClientOptions, ToolInfo, ToolResult } from "./types.js";

/** Thrown for any non-2xx answer. `body` is the parsed JSON error when there is one. */
export class MarianCoachError extends Error {
  constructor(message: string, readonly status: number, readonly body: unknown) {
    super(message);
    this.name = "MarianCoachError";
  }
}

export interface MarianCoach extends GeneratedTools {}

/**
 * Client for the free engineering-leadership API (https://www.marian.coach/mcp).
 * Typed methods exist for every tool in the bundled spec; `call()` reaches any tool,
 * including ones added after this version was published.
 */
export class MarianCoach {
  private readonly baseUrl: string;
  private readonly client: string;
  private readonly fetchImpl: typeof fetch;
  private readonly timeoutMs: number;

  constructor(options: ClientOptions = {}) {
    this.baseUrl = (options.baseUrl ?? "https://www.marian.coach").replace(/\/+$/, "");
    this.client = options.client ?? "sdk-js";
    const f = options.fetch ?? globalThis.fetch;
    if (!f) throw new Error("No fetch available. Use Node 18+ or pass options.fetch.");
    this.fetchImpl = f.bind(globalThis);
    this.timeoutMs = options.timeoutMs ?? 30000;
    for (const id of TOOL_IDS) {
      (this as unknown as Record<string, unknown>)[id] = (args?: Record<string, unknown>) => this.call(id, args);
    }
  }

  /** Call any tool by id. Typed overload for the tools known at build time. */
  call<K extends keyof ToolInputs>(tool: K, args?: ToolInputs[K]): Promise<ToolResult>;
  call(tool: string, args?: Record<string, unknown>): Promise<ToolResult>;
  async call(tool: string, args: Record<string, unknown> = {}): Promise<ToolResult> {
    return this.request<ToolResult>(`/mcp/api/${encodeURIComponent(tool)}`, { method: "POST", body: JSON.stringify(args) });
  }

  /** Live tool index (id, question, summary, endpoint). Reflects tools newer than this package. */
  async tools(): Promise<ToolInfo[]> {
    return (await this.request<{ tools: ToolInfo[] }>("/mcp/api")).tools;
  }

  /** The live OpenAPI 3.1 document, with the JSON Schema of every tool's arguments. */
  spec(): Promise<Record<string, any>> {
    return this.request("/mcp/openapi.json");
  }

  private async request<T>(path: string, init: { method?: string; body?: string } = {}): Promise<T> {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), this.timeoutMs);
    try {
      const res = await this.fetchImpl(this.baseUrl + path, {
        method: init.method ?? "GET",
        body: init.body,
        headers: { "content-type": "application/json", accept: "application/json", "x-client": this.client },
        signal: ctrl.signal,
      });
      const text = await res.text();
      let json: unknown;
      try { json = text ? JSON.parse(text) : null; } catch { json = text; }
      if (!res.ok) {
        const msg = (json as { message?: string } | null)?.message ?? `HTTP ${res.status}`;
        throw new MarianCoachError(msg, res.status, json);
      }
      return json as T;
    } finally {
      clearTimeout(timer);
    }
  }
}

export default MarianCoach;
