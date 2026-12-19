"""Testes automatizados locais (sem chamadas reais ao LLM).

Execute com:
    python -m unittest -v
"""

import os
import unittest
from unittest.mock import MagicMock, patch

import requests

from src.cliente_llm import enviar_solicitacao
from src.config import ConfigLLM, carregar_configuracao
from src.entrada import ler_documento, validar_consulta, validar_opcao
from src.excecoes import (
    ErroAutenticacao,
    ErroComunicacao,
    ErroConfiguracao,
    ErroEntrada,
    ErroRespostaLLM,
    ErroTimeout,
)
from src.prompt import montar_payload_chat, montar_prompt_usuario
from src.resposta import extrair_texto_resposta


class TestEntrada(unittest.TestCase):
    def test_ler_edital_exemplo_valido(self) -> None:
        texto = ler_documento("exemplos/edital_exemplo.txt")
        self.assertIn("HABILITAÇÃO", texto)
        self.assertIn("DECLARAÇÕES", texto)

    def test_rejeitar_caminho_vazio(self) -> None:
        with self.assertRaises(ErroEntrada):
            ler_documento("   ")

    def test_rejeitar_pasta_como_arquivo(self) -> None:
        with self.assertRaises(ErroEntrada) as ctx:
            ler_documento("exemplos")
        self.assertIn("pasta", str(ctx.exception).lower())

    def test_rejeitar_arquivo_inexistente(self) -> None:
        with self.assertRaises(ErroEntrada):
            ler_documento("exemplos/nao_existe.pdf")

    def test_validar_opcao_e_consulta(self) -> None:
        self.assertEqual(validar_opcao("1"), "1")
        self.assertEqual(validar_opcao(" 2 "), "2")
        with self.assertRaises(ErroEntrada):
            validar_opcao("3")
        self.assertEqual(validar_consulta("vistoria técnica"), "vistoria técnica")
        with self.assertRaises(ErroEntrada):
            validar_consulta("   ")


class TestConfiguracao(unittest.TestCase):
    def test_configuracao_valida_com_parametros_opcionais(self) -> None:
        env = {
            "LLM_BASE_URL": "https://exemplo.com/v1/",
            "LLM_API_KEY": "chave-simulada",
            "LLM_MODEL": "modelo-teste",
            "LLM_TIMEOUT": "30",
            "LLM_MAX_TOKENS": "500",
            "LLM_TEMPERATURE": "0.2",
            "LLM_SYSTEM_PROMPT": "Responda em tópicos.",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = carregar_configuracao()

        self.assertEqual(cfg.base_url, "https://exemplo.com/v1")
        self.assertEqual(cfg.timeout, 30)
        self.assertEqual(cfg.max_tokens, 500)
        self.assertEqual(cfg.temperature, 0.2)
        self.assertEqual(cfg.system_prompt, "Responda em tópicos.")

    def test_rejeitar_credencial_ausente(self) -> None:
        env = {
            "LLM_BASE_URL": "https://exemplo.com/v1",
            "LLM_API_KEY": "",
            "LLM_MODEL": "modelo-teste",
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ErroConfiguracao) as ctx:
                carregar_configuracao()
        self.assertIn("Credencial ausente", str(ctx.exception))

    def test_rejeitar_temperatura_invalida(self) -> None:
        env = {
            "LLM_BASE_URL": "https://exemplo.com/v1",
            "LLM_API_KEY": "chave-simulada",
            "LLM_MODEL": "modelo-teste",
            "LLM_TEMPERATURE": "3.5",
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ErroConfiguracao):
                carregar_configuracao()


class TestPromptEResposta(unittest.TestCase):
    def test_montar_prompt_opcao_1_e_2(self) -> None:
        p1 = montar_prompt_usuario("texto do edital", "1")
        self.assertIn("habilitação", p1.lower())
        p2 = montar_prompt_usuario("texto do edital", "2", "vistoria")
        self.assertIn("vistoria", p2)

    def test_montar_payload_com_parametros_opcionais(self) -> None:
        payload = montar_payload_chat(
            model="modelo-teste",
            prompt_usuario="Pergunta",
            system_prompt="Sistema",
            max_tokens=300,
            temperature=0.1,
        )
        self.assertEqual(payload["model"], "modelo-teste")
        self.assertEqual(payload["max_tokens"], 300)
        self.assertEqual(payload["temperature"], 0.1)
        self.assertEqual(payload["messages"][0]["content"], "Sistema")

    def test_extrair_texto_resposta_valida(self) -> None:
        dados = {"choices": [{"message": {"content": "  Resposta OK  "}}]}
        self.assertEqual(extrair_texto_resposta(dados), "Resposta OK")

    def test_rejeitar_resposta_vazia_ou_invalida(self) -> None:
        for invalido in ({}, {"choices": []}, {"choices": [{"message": {"content": "  "}}]}):
            with self.assertRaises(ErroRespostaLLM):
                extrair_texto_resposta(invalido)


class TestClienteLLMSimulado(unittest.TestCase):
    def setUp(self) -> None:
        self.config = ConfigLLM(
            base_url="https://exemplo.com/v1",
            api_key="chave-simulada",
            model="modelo-teste",
            timeout=5,
        )
        self.payload = montar_payload_chat(self.config.model, "Teste")

    def test_credencial_invalida_401(self) -> None:
        resp = MagicMock(status_code=401)
        with patch("src.cliente_llm.requests.post", return_value=resp):
            with self.assertRaises(ErroAutenticacao):
                enviar_solicitacao(self.config, self.payload)

    def test_indisponibilidade_503(self) -> None:
        resp = MagicMock(status_code=503)
        with patch("src.cliente_llm.requests.post", return_value=resp):
            with self.assertRaises(ErroComunicacao):
                enviar_solicitacao(self.config, self.payload)

    def test_falha_de_comunicacao(self) -> None:
        with patch(
            "src.cliente_llm.requests.post",
            side_effect=requests.exceptions.ConnectionError("DNS falhou"),
        ):
            with self.assertRaises(ErroComunicacao):
                enviar_solicitacao(self.config, self.payload)

    def test_timeout(self) -> None:
        with patch(
            "src.cliente_llm.requests.post",
            side_effect=requests.exceptions.Timeout(),
        ):
            with self.assertRaises(ErroTimeout):
                enviar_solicitacao(self.config, self.payload)


if __name__ == "__main__":
    unittest.main()
