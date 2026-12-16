# ARA 212 · Comunidade do Zero

![Demonstração do ARA 212 em ação](assets/demo.gif)

<img src="assets/logo.svg" alt="Logo do ARA 212" width="96">

**Criar e cuidar de um grupo em torno de um tema — com ritmo, papéis e acolhimento.**

O ARA 212 mede a saúde da sua comunidade (atividade, papéis essenciais,
rituais em dia, regras, diversidade de interesses), desenha o mapa de
membros em nós, alerta ritual atrasado e papel vago, e entrega o plano dos
primeiros 30 dias. Tudo local e privado, só em `127.0.0.1:2120`, Python
com biblioteca padrão e zero dependências. Segredos na entrada são mascarados.

> Ressalva honesta: "moderação" aqui é organização da casa (quem cuida do
> quê), não julgamento de pessoas. Decisões sobre membros são sempre suas.

## O que ele faz

- **Saúde da comunidade** (0–100) com os componentes abertos.
- **Mapa de membros em nós**: ativos em lima, inativos em cinza, linhas
  tracejadas ligando quem compartilha interesse.
- **Rituais em cartões** com próxima data e atraso em dias.
- **Papéis essenciais** (anfitrião, moderação, acolhimento, conteúdo) e
  clusters de interesse que juntam gente.
- **Plano de 30 dias** semana a semana: fundação, primeiro ritual,
  conteúdo da casa, revisão e convite.

## Exemplo (saída real da demo)

```text
$ ./bin/ara212 demo
Comunidade: Cerâmica para iniciantes (comunidade fictícia) — saúde 84/100
Objetivo: Aprender junto, mostrar peças e trocar fornecedores locais
Membros: 6/8 ativos (75%) · rituais em dia: 67%
Papéis essenciais: anfitrião ✓, moderação ✓, acolhimento ✓, conteúdo ✓

Rituais:
  Foto da peça da semana (a cada 7d) — último 2026-12-14, próximo 2026-12-21: em dia
  Dúvidas do forno (a cada 14d) — último 2026-11-25, próximo 2026-12-09: ATRASADO há 7 dia(s)
  Encontro no ateliê (a cada 30d) — último 2026-11-28, próximo 2026-12-28: em dia
...
Alertas:
  - ritual 'Dúvidas do forno' atrasado há 7 dia(s) (era para 2026-12-09)
  - membros sem papel definido: Ivo (fictício)
```

![Página do ARA 212: verde-escuro lima, mapa de nós e rituais](assets/print.png)

![Gráfico do mapa de membros gerado pelo próprio código](assets/grafico.svg)

## Como rodar

Requer Python 3.10+. Sem dependências externas.

```sh
./bin/ara212 demo                            # comunidade fictícia analisada
./bin/ara212 analisar exemplo/comunidade.json
./bin/ara212 grafico assets/grafico.svg
./bin/ara212 serve                           # http://127.0.0.1:2120
make check                                   # testes + gráfico byte a byte
```

Entrada: `{"tema": "...", "objetivo": "...", "referencia": "2026-12-16",
"membros": [{"nome": "...", "papel": "anfitriã", "interesses": ["..."],
"ativo": true}], "rituais": [{"nome": "...", "frequencia_dias": 7,
"ultima_data": "2026-12-14"}], "regras": ["..."]}`.

## API local

| Rota | Descrição |
| --- | --- |
| `GET /api/health` | `{"ok":true,"agente":"ara212","porta":2120}` |
| `GET /api/demo` | análise da comunidade fictícia em JSON |
| `POST /api/analisar` | analisa o JSON enviado no corpo |

## Testes

`python3 -m unittest discover -s tests -v` — núcleo, rituais, papéis,
clusters, mascaramento, determinismo e servidor (health/demo/POST/página).

## Privacidade

Nenhuma plataforma é acessada e nenhum membro é contatado: você descreve a
comunidade num JSON local e a análise fica na sua máquina.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
