"""Minimal JSON-RPC client for Odoo 18."""

import json
import urllib.request


class OdooClient:
    """Thin JSON-RPC wrapper around Odoo's /jsonrpc endpoint."""

    def __init__(self, url: str, db: str, username: str, password: str) -> None:
        self.endpoint = f"{url.rstrip('/')}/jsonrpc"
        self.db = db
        self.username = username
        self.password = password
        self._req_id = 0
        self.uid = self._call("common", "authenticate", [db, username, password, {}])
        if not self.uid:
            raise RuntimeError(f"Authentication failed for {username} on database {db}")

    def _call(self, service: str, method: str, args: list):
        self._req_id += 1
        payload = json.dumps({
            "jsonrpc": "2.0",
            "method": "call",
            "params": {"service": service, "method": method, "args": args},
            "id": self._req_id,
        }).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "error" in data:
            raise RuntimeError(data["error"])
        return data.get("result")

    def kw(self, model: str, method: str, args: list, kwargs: dict | None = None):
        """Invoke execute_kw on an Odoo model."""
        return self._call(
            "object",
            "execute_kw",
            [self.db, self.uid, self.password, model, method, args, kwargs or {}],
        )

    def find_id(self, model: str, domain: list) -> int | None:
        """Return the first matching record ID or None."""
        ids = self.kw(model, "search", [domain], {"limit": 1})
        return ids[0] if ids else None

    def get_or_create(self, model: str, domain: list, vals: dict) -> tuple[int, bool]:
        """Find existing record ID matching domain or create a new one."""
        rid = self.find_id(model, domain)
        if rid:
            return rid, False
        return self.kw(model, "create", [vals]), True
