"""Núcleo: saúde da comunidade, papéis, rituais, interesses e plano.

Determinístico e offline: a data de referência vem na entrada.
Segredos que aparecerem nos textos são mascarados na saída.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from datetime import date, timedelta

_RE_SEGREDO = re.compile(r"\b(token|senha|secret|api[_-]?key|password)(\s*[:=]\s*)\S+", re.IGNORECASE)

# Papéis que sustentam uma comunidade pequena (sinônimos aceitos).
PAPEIS_ESSENCIAIS = {
    "anfitrião": {"anfitriao", "anfitria", "fundador", "fundadora", "organizador", "organizadora"},
    "moderação": {"moderador", "moderadora", "moderacao"},
    "acolhimento": {"acolhimento", "boas-vindas", "boas vindas", "recepcao"},
    "conteúdo": {"conteudo", "curadoria", "editor", "editora"},
}


def mascarar(texto: str) -> str:
    return _RE_SEGREDO.sub(r"\1\2•••", texto or "")


def _sem_acento(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    ).strip()


def _data(valor: str, campo: str) -> date:
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ValueError(f"{campo} deve ser AAAA-MM-DD: {valor!r}") from None


def analisar(entrada: dict) -> dict:
    tema = mascarar(str(entrada.get("tema", "")).strip())
    objetivo = mascarar(str(entrada.get("objetivo", "")).strip())
    referencia = _data(entrada.get("referencia", ""), "referencia")
    membros_brutos = entrada.get("membros") or []
    rituais_brutos = entrada.get("rituais") or []
    regras = [mascarar(str(r).strip()) for r in (entrada.get("regras") or []) if str(r).strip()]

    if not tema:
        raise ValueError("informe o tema da comunidade")
    if not membros_brutos:
        raise ValueError("informe ao menos um membro (a comunidade começa com quem funda)")

    membros = []
    for bruto in membros_brutos:
        membros.append(
            {
                "nome": mascarar(str(bruto.get("nome", "")).strip()) or "(sem nome)",
                "papel": mascarar(str(bruto.get("papel", "")).strip()),
                "interesses": [mascarar(str(i).strip()) for i in (bruto.get("interesses") or []) if str(i).strip()],
                "ativo": bool(bruto.get("ativo", True)),
            }
        )
    ativos = [m for m in membros if m["ativo"]]
    atividade = round(len(ativos) * 100 / len(membros))

    papeis_presentes = {_sem_acento(m["papel"]) for m in membros if m["papel"]}
    cobertura_papeis = {}
    for papel, sinonimos in PAPEIS_ESSENCIAIS.items():
        cobertura_papeis[papel] = bool(papeis_presentes & sinonimos)
    pontos_papeis = round(sum(cobertura_papeis.values()) * 100 / len(PAPEIS_ESSENCIAIS))

    rituais = []
    for bruto in rituais_brutos:
        frequencia_bruta = bruto.get("frequencia_dias")
        frequencia = 7 if frequencia_bruta is None else int(frequencia_bruta)
        if frequencia <= 0:
            raise ValueError("frequencia_dias do ritual deve ser positiva")
        ultima = _data(bruto.get("ultima_data", ""), "ultima_data do ritual")
        proxima = ultima + timedelta(days=frequencia)
        atraso = (referencia - proxima).days
        rituais.append(
            {
                "nome": mascarar(str(bruto.get("nome", "")).strip()) or "ritual",
                "frequencia_dias": frequencia,
                "ultima_data": ultima.isoformat(),
                "proxima_data": proxima.isoformat(),
                "atrasado_dias": max(0, atraso),
                "em_dia": atraso <= 0,
            }
        )
    rituais_em_dia = (
        round(sum(1 for r in rituais if r["em_dia"]) * 100 / len(rituais)) if rituais else 0
    )

    interesses = Counter(i for m in membros for i in m["interesses"])
    clusters = [
        {"interesse": nome, "membros": total}
        for nome, total in sorted(interesses.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
    diversidade = min(100, len(clusters) * 20)  # 5+ interesses distintos = teto
    pontos_regras = 100 if len(regras) >= 3 else len(regras) * 33

    nota = round(
        atividade * 0.30 + pontos_papeis * 0.25 + rituais_em_dia * 0.25
        + pontos_regras * 0.10 + diversidade * 0.10
    )

    alertas = []
    for papel, presente in cobertura_papeis.items():
        if not presente:
            alertas.append(f"papel de {papel} vago — alguém precisa assumir, nem que seja rodízio")
    for ritual in rituais:
        if not ritual["em_dia"]:
            alertas.append(
                f"ritual '{ritual['nome']}' atrasado há {ritual['atrasado_dias']} dia(s) "
                f"(era para {ritual['proxima_data']})"
            )
    if not rituais:
        alertas.append("nenhum ritual definido — comunidade sem ritmo vira grupo de avisos")
    if atividade < 60:
        alertas.append(f"só {atividade}% dos membros ativos — reative ou aceite o tamanho real")
    sem_papel = [m["nome"] for m in membros if not m["papel"]]
    if sem_papel:
        alertas.append(f"membros sem papel definido: {', '.join(sem_papel)}")
    if len(regras) < 3:
        alertas.append("regras de convivência curtas demais: 3 combinados claros evitam 30 atritos")

    sugestoes = [
        "ritual pequeno e certo vale mais que evento grande e raro",
        "quem chega recebe boas-vindas com nome e uma pergunta fácil de responder",
        "feche o mês agradecendo quem sustentou a casa (moderação e acolhimento)",
    ]
    if clusters:
        sugestoes.insert(0, f"o interesse '{clusters[0]['interesse']}' reúne {clusters[0]['membros']} membros — comece por ele")

    plano = [
        {"semana": 1, "foco": "fundação", "acoes": [
            "escrever tema, objetivo e 3 regras em uma página",
            "definir anfitrião, moderação e acolhimento (rodízio vale)",
            "convidar as primeiras 5–10 pessoas pessoalmente"]},
        {"semana": 2, "foco": "primeiro ritual", "acoes": [
            "estrear o ritual semanal no dia/hora fixos",
            "post de boas-vindas com apresentação de cada membro",
            "pergunta fácil para quem nunca fala"]},
        {"semana": 3, "foco": "conteúdo da casa", "acoes": [
            "curadoria: juntar os melhores recursos do tema",
            "membro convidado conta como começou",
            "enquete sobre o próximo tema do ritual"]},
        {"semana": 4, "foco": "revisão e convite", "acoes": [
            "revisar o que funcionou e ajustar o ritmo",
            "agradecer publicamente quem ajudou",
            "cada membro convida uma pessoa — crescimento por confiança"]},
    ]

    return {
        "tema": tema,
        "objetivo": objetivo,
        "referencia": referencia.isoformat(),
        "nota": nota,
        "total_membros": len(membros),
        "membros_ativos": len(ativos),
        "atividade": atividade,
        "cobertura_papeis": cobertura_papeis,
        "rituais_em_dia": rituais_em_dia,
        "membros": membros,
        "rituais": rituais,
        "regras": regras,
        "clusters": clusters,
        "plano_30_dias": plano,
        "alertas": alertas,
        "sugestoes": sugestoes,
    }


def entrada_demo() -> dict:
    """Comunidade fictícia de cerâmica, referência fixa em 2026-12-16."""
    return {
        "tema": "Cerâmica para iniciantes (comunidade fictícia)",
        "objetivo": "Aprender junto, mostrar peças e trocar fornecedores locais",
        "referencia": "2026-12-16",
        "membros": [
            {"nome": "Lia (fictícia)", "papel": "anfitriã", "interesses": ["torno", "esmaltes"], "ativo": True},
            {"nome": "Tomás (fictício)", "papel": "moderador", "interesses": ["torno", "fornos"], "ativo": True},
            {"nome": "Bia (fictícia)", "papel": "acolhimento", "interesses": ["modelagem", "esmaltes"], "ativo": True},
            {"nome": "Rui (fictício)", "papel": "conteúdo", "interesses": ["fornos", "história"], "ativo": True},
            {"nome": "Nina (fictícia)", "papel": "membro", "interesses": ["modelagem"], "ativo": True},
            {"nome": "Caio (fictício)", "papel": "membro", "interesses": ["torno"], "ativo": True},
            {"nome": "Mel (fictícia)", "papel": "membro", "interesses": ["esmaltes", "modelagem"], "ativo": False},
            {"nome": "Ivo (fictício)", "papel": "", "interesses": ["história"], "ativo": False},
        ],
        "rituais": [
            {"nome": "Foto da peça da semana", "frequencia_dias": 7, "ultima_data": "2026-12-14"},
            {"nome": "Dúvidas do forno", "frequencia_dias": 14, "ultima_data": "2026-11-25"},
            {"nome": "Encontro no ateliê", "frequencia_dias": 30, "ultima_data": "2026-11-28"},
        ],
        "regras": [
            "Crítica à peça, nunca à pessoa",
            "Foto de trabalho alheio só com crédito e permissão",
            "Venda só no tópico de sexta",
        ],
    }


def analise_demo() -> dict:
    return analisar(entrada_demo())


def relatorio(a: dict) -> str:
    linhas = [
        f"Comunidade: {a['tema']} — saúde {a['nota']}/100",
    ]
    if a["objetivo"]:
        linhas.append(f"Objetivo: {a['objetivo']}")
    linhas.append(
        f"Membros: {a['membros_ativos']}/{a['total_membros']} ativos ({a['atividade']}%) · "
        f"rituais em dia: {a['rituais_em_dia']}%"
    )
    papeis = ", ".join(
        f"{papel} {'✓' if presente else '✗'}" for papel, presente in a["cobertura_papeis"].items()
    )
    linhas.append(f"Papéis essenciais: {papeis}")
    linhas.append("")
    linhas.append("Rituais:")
    for ritual in a["rituais"]:
        estado = "em dia" if ritual["em_dia"] else f"ATRASADO há {ritual['atrasado_dias']} dia(s)"
        linhas.append(
            f"  {ritual['nome']} (a cada {ritual['frequencia_dias']}d) — "
            f"último {ritual['ultima_data']}, próximo {ritual['proxima_data']}: {estado}"
        )
    if a["clusters"]:
        linhas.append("")
        linhas.append("Interesses que juntam gente:")
        for cluster in a["clusters"]:
            linhas.append(f"  {cluster['interesse']}: {cluster['membros']} membros")
    if a["alertas"]:
        linhas.append("")
        linhas.append("Alertas:")
        linhas.extend(f"  - {alerta}" for alerta in a["alertas"])
    linhas.append("")
    linhas.append("Plano dos primeiros 30 dias:")
    for semana in a["plano_30_dias"]:
        linhas.append(f"  Semana {semana['semana']} — {semana['foco']}: {'; '.join(semana['acoes'])}")
    linhas.append("")
    linhas.append("Sugestões:")
    linhas.extend(f"  {i}. {s}" for i, s in enumerate(a["sugestoes"], 1))
    return "\n".join(linhas) + "\n"
