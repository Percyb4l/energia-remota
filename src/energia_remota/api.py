"""Minimal HTTP API so the rolling deployment can be demonstrated live."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from energia_remota.cli import procesar
from energia_remota.mercado import Mercado
from energia_remota.modelos import ErrorMercado

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
INSTANCE_ID = os.getenv("INSTANCE_ID", "local")
PORT = int(os.getenv("PORT", "8080"))

_mercado = Mercado()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A003
        print(f"[{INSTANCE_ID}] {self.address_string()} - {format % args}")

    def _send(self, status: int, payload: dict | str, content_type: str = "application/json"):
        body = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-App-Version", APP_VERSION)
        self.send_header("X-Instance-Id", INSTANCE_ID)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/health"):
            self._send(
                200,
                {
                    "ok": True,
                    "service": "energia-remota",
                    "version": APP_VERSION,
                    "instance": INSTANCE_ID,
                },
            )
            return
        if self.path == "/version":
            self._send(
                200,
                {"version": APP_VERSION, "instance": INSTANCE_ID},
            )
            return
        if self.path == "/catalogo":
            ofertas = [
                {
                    "id": oferta.id,
                    "generador": oferta.generador,
                    "planta": oferta.planta,
                    "fuente": oferta.fuente,
                    "kwh_disponibles": oferta.kwh_disponibles,
                    "precio_kwh": oferta.precio_kwh,
                }
                for oferta in _mercado.catalogo()
            ]
            self._send(200, {"ofertas": ofertas, "instance": INSTANCE_ID})
            return
        self._send(404, {"error": "Not found"})

    def do_POST(self):  # noqa: N802
        if self.path != "/comando":
            self._send(404, {"error": "Not found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        try:
            data = json.loads(raw) if raw else {}
            comando = data.get("comando", "")
            resultado = procesar(_mercado, comando)
            self._send(200, {"resultado": resultado, "instance": INSTANCE_ID})
        except ErrorMercado as exc:
            self._send(400, {"error": str(exc), "instance": INSTANCE_ID})
        except json.JSONDecodeError:
            self._send(400, {"error": "Invalid JSON body", "instance": INSTANCE_ID})


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(
        f"Energia remota API listening on :{PORT} "
        f"(version={APP_VERSION}, instance={INSTANCE_ID})"
    )
    server.serve_forever()


if __name__ == "__main__":
    main()
