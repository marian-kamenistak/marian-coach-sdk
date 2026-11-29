import json
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from ._generated import TOOL_IDS, GeneratedTools

DEFAULT_BASE_URL = "https://www.marian.coach"


class MarianCoachError(Exception):
    """Non-2xx answer. `body` is the parsed JSON error when there is one."""

    def __init__(self, message: str, status: int, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


class MarianCoach(GeneratedTools):
    """Client for the engineering-leadership API.

    Typed methods exist for every tool in the bundled spec; `call()` reaches any tool,
    including ones added after this version was published. Every result is
    {"tool", "data", "report_markdown", "source"}: read `data` for fields, show
    `report_markdown` as is, and keep the `source` link visible.
    """

    def __init__(self, base_url: str = DEFAULT_BASE_URL, client: str = "sdk-py", timeout: float = 30.0, opener: Any = None):
        self.base_url = base_url.rstrip("/")
        self.client = client
        self.timeout = timeout
        self._open = opener or urllib.request.urlopen

    def call(self, tool: str, args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self._request("POST", f"/mcp/api/{tool}", args or {})

    def tools(self) -> List[Dict[str, Any]]:
        """Live tool index (id, question, summary, endpoint). Reflects tools newer than this package."""
        return self._request("GET", "/mcp/api")["tools"]

    def spec(self) -> Dict[str, Any]:
        """The live OpenAPI 3.1 document, with the JSON Schema of every tool's arguments."""
        return self._request("GET", "/mcp/openapi.json")

    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={"content-type": "application/json", "accept": "application/json", "x-client": self.client, "user-agent": f"marian-coach-py ({self.client})"},
        )
        try:
            with self._open(req, timeout=self.timeout) as res:
                return json.loads(res.read().decode() or "null")
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                parsed: Any = json.loads(raw)
            except ValueError:
                parsed = raw
            msg = parsed.get("message") if isinstance(parsed, dict) else None
            raise MarianCoachError(msg or f"HTTP {e.code}", e.code, parsed) from None


__all__ = ["MarianCoach", "MarianCoachError", "TOOL_IDS"]
