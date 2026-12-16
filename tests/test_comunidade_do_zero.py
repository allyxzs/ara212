import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from comunidade_do_zero.core import analise_demo, analisar, entrada_demo, mascarar, relatorio
from comunidade_do_zero.grafico import grafico_svg
from comunidade_do_zero.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_coerente(self):
        a = analise_demo()
        self.assertEqual(a["total_membros"], 8)
        self.assertEqual(a["membros_ativos"], 6)
        self.assertEqual(a["atividade"], 75)
        self.assertTrue(all(a["cobertura_papeis"].values()))
        self.assertEqual(a["rituais_em_dia"], 67)
        self.assertEqual(a["nota"], 84)
        self.assertEqual(len(a["plano_30_dias"]), 4)

    def test_ritual_atrasado_e_proxima_data(self):
        a = analise_demo()
        duvidas = next(r for r in a["rituais"] if r["nome"] == "Dúvidas do forno")
        self.assertEqual(duvidas["proxima_data"], "2026-12-09")
        self.assertEqual(duvidas["atrasado_dias"], 7)
        self.assertFalse(duvidas["em_dia"])
        self.assertTrue(any("atrasado" in alerta for alerta in a["alertas"]))

    def test_papel_vago_e_sem_ritual_alertam(self):
        a = analisar({
            "tema": "Clube de leitura",
            "referencia": "2026-12-16",
            "membros": [{"nome": "Ana", "papel": "fundadora", "interesses": ["romance"], "ativo": True}],
            "rituais": [],
            "regras": [],
        })
        juntos = " | ".join(a["alertas"])
        self.assertIn("moderação", juntos)
        self.assertIn("nenhum ritual", juntos)
        self.assertLess(a["nota"], 60)

    def test_clusters_de_interesse(self):
        a = analise_demo()
        self.assertEqual(a["clusters"][0]["membros"], 3)
        nomes = {c["interesse"] for c in a["clusters"]}
        self.assertEqual(nomes, {"torno", "esmaltes", "modelagem", "fornos", "história"})

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            analisar({"referencia": "2026-12-16", "membros": [{"nome": "Ana"}]})
        with self.assertRaises(ValueError):
            analisar({"tema": "x", "referencia": "16/12/2026", "membros": [{"nome": "Ana"}]})
        with self.assertRaises(ValueError):
            analisar({"tema": "x", "referencia": "2026-12-16", "membros": []})
        entrada = entrada_demo()
        entrada["rituais"][0]["frequencia_dias"] = 0
        with self.assertRaises(ValueError):
            analisar(entrada)

    def test_segredo_mascarado(self):
        self.assertEqual(mascarar("token=abc123 fim"), "token=••• fim")
        entrada = entrada_demo()
        entrada["tema"] = "Clube token=abc123segredo"
        entrada["membros"][0]["nome"] = "Lia senha: minhassenha"
        a = analisar(entrada)
        saida = relatorio(a) + json.dumps(a, ensure_ascii=False)
        self.assertNotIn("abc123segredo", saida)
        self.assertNotIn("minhassenha", saida)

    def test_grafico_e_relatorio_deterministicos(self):
        self.assertEqual(grafico_svg(analise_demo()), grafico_svg(analise_demo()))
        self.assertEqual(relatorio(analise_demo()), relatorio(analise_demo()))
        self.assertIn("RITUAIS", grafico_svg(analise_demo()))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as resp:
            return resp.status, resp.read().decode()

    def test_health_demo_e_pagina(self):
        codigo, corpo = self._get("/api/health")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo), {"ok": True, "agente": "ara212", "porta": 2120})
        codigo, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["nota"], 84)
        codigo, corpo = self._get("/")
        self.assertIn("Mapa de membros", corpo)

    def test_post_analisar_valido_e_invalido(self):
        dados = json.dumps(entrada_demo()).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read())["total_membros"], 8)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=b"{}",
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
