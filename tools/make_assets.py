#!/usr/bin/env python3
"""Gera logo.svg, print.png e demo.gif do ARA 212 (PIL, offline).

Reflete a UI real: verde-escuro lima, mapa de membros em nós,
rituais em cartões.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FUNDO = (10, 20, 8)
VIDRO = (20, 36, 10)
BORDA = (77, 124, 15)
LIMA = (163, 230, 53)
TEXTO = (236, 252, 203)
SUAVE = (163, 177, 138)
ALERTA = (248, 113, 113)
CINZA = (87, 83, 78)

MEMBROS = [("Lia", "anfitriã", True), ("Tomás", "moderador", True),
           ("Bia", "acolhimento", True), ("Rui", "conteúdo", True),
           ("Nina", "membro", True), ("Caio", "membro", True),
           ("Mel", "membro", False), ("Ivo", "sem papel", False)]
RITUAIS = [("Foto da peça da semana", "a cada 7d · próximo 2026-12-21", True),
           ("Dúvidas do forno", "a cada 14d · atrasado há 7 dia(s)", False),
           ("Encontro no ateliê", "a cada 30d · próximo 2026-12-28", True)]


def f(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def cartao(d, caixa, raio=24):
    d.rounded_rectangle(caixa, radius=raio, fill=VIDRO, outline=BORDA, width=2)


def quadro(progresso=1.0, destaque=0):
    img = Image.new("RGB", (1200, 750), FUNDO)
    d = ImageDraw.Draw(img)
    d.ellipse([-240, -260, 380, 260], fill=(26, 46, 5))
    d.text((56, 34), "ARA 212 · LOCAL E PRIVADO · 127.0.0.1:2120", font=f(FONTE_B, 17), fill=SUAVE)
    d.text((56, 60), "Comunidade do Zero", font=f(FONTE_B, 46), fill=TEXTO)
    d.text((56, 118), "Cerâmica para iniciantes (comunidade fictícia)", font=f(FONTE, 21), fill=SUAVE)
    cartao(d, [56, 160, 720, 694])
    d.text((88, 186), "MAPA DE MEMBROS", font=f(FONTE_B, 16), fill=SUAVE)
    cx, cy, raio = 388, 440, 185
    posicoes = []
    for i, (nome, papel, ativo) in enumerate(MEMBROS):
        ang = -math.pi / 2 + 2 * math.pi * i / len(MEMBROS)
        x, y = cx + raio * math.cos(ang), cy + raio * math.sin(ang)
        posicoes.append((x, y))
        d.line([cx, cy, x, y], fill=(54, 83, 20), width=2)
    for i in range(len(posicoes)):
        for j in range(i + 2, len(posicoes), 3):
            d.line([*posicoes[i], *posicoes[j]], fill=(54, 83, 20), width=1)
    d.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=(26, 46, 5), outline=LIMA, width=4)
    nota = str(int(84 * progresso))
    d.text((cx - d.textlength(nota, font=f(FONTE_B, 44)) / 2, cy - 26), nota, font=f(FONTE_B, 44), fill=LIMA)
    for i, ((nome, papel, ativo), (x, y)) in enumerate(zip(MEMBROS, posicoes)):
        cor = LIMA if ativo else CINZA
        if i == destaque and ativo:
            d.ellipse([x - 38, y - 38, x + 38, y + 38], outline=LIMA, width=2)
        d.ellipse([x - 29, y - 29, x + 29, y + 29], fill=VIDRO, outline=cor, width=4)
        d.text((x - d.textlength(nome[0], font=f(FONTE_B, 24)) / 2, y - 16), nome[0],
               font=f(FONTE_B, 24), fill=cor)
        d.text((x - d.textlength(nome, font=f(FONTE_B, 16)) / 2, y + 36), nome,
               font=f(FONTE_B, 16), fill=TEXTO)
        d.text((x - d.textlength(papel, font=f(FONTE, 13)) / 2, y + 56), papel,
               font=f(FONTE, 13), fill=SUAVE)
    cartao(d, [748, 160, 1144, 694])
    d.text((780, 186), "SAÚDE DA COMUNIDADE", font=f(FONTE_B, 16), fill=SUAVE)
    d.text((778, 212), str(int(84 * progresso)), font=f(FONTE_B, 76), fill=LIMA)
    d.text((780, 304), "6/8 ativos · rituais em dia 67%", font=f(FONTE, 18), fill=TEXTO)
    d.text((780, 344), "RITUAIS", font=f(FONTE_B, 16), fill=SUAVE)
    for i, (nome, quando, em_dia) in enumerate(RITUAIS):
        y = 378 + i * 104
        cor = LIMA if em_dia else ALERTA
        d.rounded_rectangle([780, y, 1112, y + 88], radius=18, fill=(13, 26, 6), outline=cor, width=2)
        d.text((802, y + 14), nome, font=f(FONTE_B, 19), fill=TEXTO)
        d.text((802, y + 48), quando, font=f(FONTE, 16), fill=cor)
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as fh:
        fh.write(
            '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
            '<rect width="240" height="240" rx="52" fill="#0a1408"/>'
            '<line x1="120" y1="120" x2="120" y2="48" stroke="#365314" stroke-width="5"/>'
            '<line x1="120" y1="120" x2="184" y2="156" stroke="#365314" stroke-width="5"/>'
            '<line x1="120" y1="120" x2="56" y2="156" stroke="#365314" stroke-width="5"/>'
            '<circle cx="120" cy="120" r="30" fill="#1a2e05" stroke="#a3e635" stroke-width="6"/>'
            '<circle cx="120" cy="44" r="20" fill="#14240a" stroke="#a3e635" stroke-width="5"/>'
            '<circle cx="188" cy="160" r="20" fill="#14240a" stroke="#a3e635" stroke-width="5"/>'
            '<circle cx="52" cy="160" r="20" fill="#14240a" stroke="#a3e635" stroke-width="5"/></svg>\n'
        )
    quadro(1.0, 0).save(os.path.join(ASSETS, "print.png"))
    quadros = [quadro(p / 10, min(5, p - 3)) for p in range(3, 11)]
    quadros += [quadro(1.0, 5)] * 4
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=220, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()
