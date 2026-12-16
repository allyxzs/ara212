"""Servidor HTTP local (só stdlib), apenas em 127.0.0.1."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import PORTA
from .core import analise_demo, analisar
from .web import pagina


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio: nada de log com dados do usuário
        pass

    def _responder(self, codigo: int, corpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _json(self, codigo: int, valor) -> None:
        self._responder(codigo, json.dumps(valor, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802 - nome da stdlib
        caminho = self.path.split("?")[0]
        if caminho == "/":
            self._responder(200, pagina().encode(), "text/html; charset=utf-8")
        elif caminho == "/api/health":
            self._json(200, {"ok": True, "agente": "ara212", "porta": PORTA})
        elif caminho == "/api/demo":
            self._json(200, analise_demo())
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):  # noqa: N802
        if self.path.split("?")[0] != "/api/analisar":
            self._json(404, {"erro": "rota não encontrada"})
            return
        tamanho = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
        try:
            entrada = json.loads(self.rfile.read(tamanho) or b"{}")
            self._json(200, analisar(entrada))
        except (ValueError, TypeError, AttributeError) as erro:
            self._json(400, {"erro": str(erro) or "entrada inválida"})


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def serve() -> None:
    servidor = criar_servidor()
    print(f"ARA 212 Comunidade do Zero em http://127.0.0.1:{PORTA} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
