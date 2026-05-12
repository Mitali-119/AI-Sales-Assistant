#!/usr/bin/env python3
"""
Small HTTP API for the React frontend.

Uses only the Python standard library so the project can run without adding
Flask or FastAPI. The CLI app in app.py remains unchanged.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from typing import Any, Dict
from urllib.parse import urlparse
from uuid import uuid4

from agent import process_message


HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
API_VERSION = "email-end-commands-v2"

SESSION_STORE: Dict[str, dict] = {}


class SalesBotApiHandler(BaseHTTPRequestHandler):
    server_version = "SalesBotAPI/1.0"

    def do_OPTIONS(self) -> None:
        self._send_empty(204)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/health":
            self._send_json(
                {
                    "status": "ok",
                    "service": "ai-sales-assistant",
                    "version": API_VERSION,
                }
            )
            return

        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/chat":
            self._handle_chat()
            return

        if path == "/api/reset":
            self._handle_reset()
            return

        self._send_json({"error": "Not found"}, status=404)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[API] {self.address_string()} - {format % args}")

    def _handle_chat(self) -> None:
        body = self._read_json()
        message = str(body.get("message", "")).strip()
        session_id = str(body.get("session_id", "")).strip() or uuid4().hex

        if not message:
            self._send_json(
                {
                    "error": "Message is required",
                    "session_id": session_id,
                    "reply": "Please enter a message.",
                },
                status=400,
            )
            return

        state = SESSION_STORE.get(session_id, {})

        try:
            reply, updated_state = process_message(message, state)
            if updated_state.get("ended"):
                SESSION_STORE.pop(session_id, None)
            else:
                SESSION_STORE[session_id] = updated_state
            self._send_json(
                {
                    "reply": reply,
                    "session_id": session_id,
                    "state": _public_state(updated_state),
                    "ended": bool(updated_state.get("ended")),
                }
            )
        except Exception as exc:
            print(f"[API ERROR] {exc}")
            self._send_json(
                {
                    "reply": "I had trouble processing that. Please try again.",
                    "session_id": session_id,
                    "state": _public_state(state),
                    "ended": False,
                },
                status=500,
            )

    def _handle_reset(self) -> None:
        body = self._read_json()
        session_id = str(body.get("session_id", "")).strip()

        if session_id:
            SESSION_STORE.pop(session_id, None)

        self._send_json({"session_id": uuid4().hex, "state": _public_state({})})

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}

        raw_body = self.rfile.read(length).decode("utf-8")
        try:
            return json.loads(raw_body)
        except json.JSONDecodeError:
            return {}

    def _send_empty(self, status: int) -> None:
        self.send_response(status)
        self._send_headers()
        self.end_headers()

    def _send_json(self, payload: Dict[str, Any], status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._send_headers()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")


def _public_state(state: dict) -> Dict[str, str]:
    return {
        "lead_stage": str(state.get("lead_stage", "initial")),
        "intent": str(state.get("intent", "")),
        "name": str(state.get("name", "")),
        "email": str(state.get("email", "")),
        "service_interest": str(state.get("platform", "")),
        "ended": str(bool(state.get("ended", False))).lower(),
    }


def run() -> None:
    server = ThreadingHTTPServer((HOST, PORT), SalesBotApiHandler)
    print(f"AI Sales Assistant API running at http://{HOST}:{PORT}")
    print("Endpoints: GET /api/health, POST /api/chat, POST /api/reset")
    server.serve_forever()


if __name__ == "__main__":
    run()
