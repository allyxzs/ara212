"""CLI do ARA 212: demo, analisar, grafico, serve, --version."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import PORTA, __version__
from .core import analise_demo, analisar, relatorio
from .grafico import grafico_svg
from .server import serve

USO = f"""ARA 212 — Comunidade do Zero v{__version__}

Uso:
  ara212 demo                        comunidade fictícia analisada
  ara212 analisar <arquivo.json>     analisa a sua comunidade
  ara212 grafico [saida.svg]         mapa de membros em SVG (padrão: assets/grafico.svg)
  ara212 serve                       página local em http://127.0.0.1:{PORTA}
  ara212 --version"""


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else ""
    if comando == "demo":
        print(relatorio(analise_demo()), end="")
        return 0
    if comando == "analisar":
        if len(args) < 2:
            print("uso: ara212 analisar <arquivo.json>", file=sys.stderr)
            return 1
        try:
            entrada = json.loads(Path(args[1]).read_text(encoding="utf-8"))
            print(relatorio(analisar(entrada)), end="")
            return 0
        except (OSError, ValueError, TypeError, AttributeError) as erro:
            print(f"entrada inválida: {erro}", file=sys.stderr)
            return 1
    if comando == "grafico":
        saida = args[1] if len(args) > 1 else "assets/grafico.svg"
        Path(saida).write_text(grafico_svg(analise_demo()), encoding="utf-8")
        print(f"gráfico escrito em {saida}")
        return 0
    if comando == "serve":
        serve()
        return 0
    if comando in ("--version", "-V"):
        print(f"ara212 {__version__}")
        return 0
    print(USO)
    return 0
