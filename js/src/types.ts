/** Response of every tool: typed `data` (when the tool has it) plus the markdown briefing. */
export interface ToolResult<D = Record<string, unknown> | null> {
  tool: string;
  data: D;
  /** The briefing for an agent's context. Show it, do not parse it: read `data` for fields. */
  report_markdown: string;
  /** Attribution link. Keep it visible wherever you show the result. */
  source: string;
}

export interface ToolInfo {
  id: string;
  question: string;
  summary: string;
  endpoint: string;
}

export interface ClientOptions {
  /** Defaults to https://www.marian.coach */
  baseUrl?: string;
  /** Names your integration in the API's usage stats (header `x-client`). Default "sdk-js". */
  client?: string;
  /** Custom fetch (tests, proxies, older runtimes). Default: globalThis.fetch. */
  fetch?: typeof fetch;
  /** Per-request timeout in ms. Default 30000. */
  timeoutMs?: number;
}
