"""Local OCR service. Reads an uploaded image and returns the text lines."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np
from rapidocr import RapidOCR

HOST = os.environ.get("OCR_HOST", "127.0.0.1")
PORT = int(os.environ.get("OCR_PORT", "5055"))
ENGINE = RapidOCR()


def read_lines(image_bytes):
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("unreadable image")
    result = ENGINE(image)
    lines = []
    for text in getattr(result, "txts", None) or []:
        cleaned = str(text).strip()
        if cleaned:
            lines.append(cleaned)
    return lines


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True})
            return
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/ocr":
            self._send(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 8 * 1024 * 1024:
            self._send(400, {"error": "image required"})
            return
        image_bytes = self.rfile.read(length)
        try:
            lines = read_lines(image_bytes)
        except ValueError as exc:
            self._send(400, {"error": str(exc)})
            return
        except Exception as exc:
            self._send(500, {"error": str(exc)})
            return
        self._send(200, {"lines": lines, "text": "\n".join(lines)})


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"OCR listening on http://{HOST}:{PORT}", flush=True)
    server.serve_forever()
