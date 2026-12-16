"""Gráfico SVG determinístico: mapa de membros em nós + saúde."""

from __future__ import annotations

import math
from xml.sax.saxutils import escape


def grafico_svg(a: dict) -> str:
    membros = a["membros"]
    largura, altura = 960, 640
    cx, cy, raio = 330, 330, 215
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#0a1408"/>',
        f'<text x="48" y="56" font-family="sans-serif" font-size="27" font-weight="bold" '
        f'fill="#ecfccb">{escape(a["tema"])}</text>',
        f'<text x="48" y="88" font-family="sans-serif" font-size="15" fill="#a3b18a">'
        f'saúde {a["nota"]}/100 · {a["membros_ativos"]}/{a["total_membros"]} ativos · '
        f'rituais em dia {a["rituais_em_dia"]}%</text>',
    ]
    posicoes = []
    for i, membro in enumerate(membros):
        angulo = -math.pi / 2 + 2 * math.pi * i / max(1, len(membros))
        x = cx + raio * math.cos(angulo)
        y = cy + raio * math.sin(angulo)
        posicoes.append((x, y, membro))
        partes.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#365314" stroke-width="2"/>'
        )
    # liga membros que compartilham interesse
    for i in range(len(posicoes)):
        for j in range(i + 1, len(posicoes)):
            comuns = set(posicoes[i][2]["interesses"]) & set(posicoes[j][2]["interesses"])
            if comuns:
                partes.append(
                    f'<line x1="{posicoes[i][0]:.1f}" y1="{posicoes[i][1]:.1f}" '
                    f'x2="{posicoes[j][0]:.1f}" y2="{posicoes[j][1]:.1f}" '
                    f'stroke="#4d7c0f" stroke-width="1" stroke-dasharray="4 5"/>'
                )
    partes.append(
        f'<circle cx="{cx}" cy="{cy}" r="46" fill="#1a2e05" stroke="#a3e635" stroke-width="3"/>'
    )
    partes.append(
        f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family="sans-serif" '
        f'font-size="34" font-weight="bold" fill="#a3e635">{a["nota"]}</text>'
    )
    for x, y, membro in posicoes:
        cor = "#a3e635" if membro["ativo"] else "#57534e"
        inicial = escape(membro["nome"][:1].upper())
        primeiro = escape(membro["nome"].split()[0])
        partes.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="27" fill="#14240a" stroke="{cor}" stroke-width="3"/>'
        )
        partes.append(
            f'<text x="{x:.1f}" y="{y + 7:.1f}" text-anchor="middle" font-family="sans-serif" '
            f'font-size="20" font-weight="bold" fill="{cor}">{inicial}</text>'
        )
        partes.append(
            f'<text x="{x:.1f}" y="{y + 48:.1f}" text-anchor="middle" font-family="sans-serif" '
            f'font-size="14" fill="#d9f99d">{primeiro}</text>'
        )
    # rituais à direita
    partes.append(
        '<text x="640" y="150" font-family="sans-serif" font-size="16" font-weight="bold" '
        'fill="#a3b18a">RITUAIS</text>'
    )
    for i, ritual in enumerate(a["rituais"]):
        y = 190 + i * 86
        cor = "#a3e635" if ritual["em_dia"] else "#f87171"
        estado = f'próximo {ritual["proxima_data"]}' if ritual["em_dia"] else f'atrasado {ritual["atrasado_dias"]}d'
        partes.append(
            f'<rect x="640" y="{y - 34}" width="272" height="70" rx="16" fill="#14240a" '
            f'stroke="{cor}" stroke-width="2"/>'
        )
        partes.append(
            f'<text x="662" y="{y - 4}" font-family="sans-serif" font-size="17" '
            f'fill="#ecfccb">{escape(ritual["nome"])}</text>'
        )
        partes.append(
            f'<text x="662" y="{y + 22}" font-family="sans-serif" font-size="14" '
            f'fill="{cor}">a cada {ritual["frequencia_dias"]}d · {estado}</text>'
        )
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
