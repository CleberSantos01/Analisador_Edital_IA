"""Nível Avançado (p0-avancado) — Analisador de Editais em PDF com LLM.

Inclui:
- Separação de responsabilidades em módulos (`src/`)
- Tratamento controlado de erros com mensagens claras
- Parâmetros de geração e comportamento configuráveis sem editar o código
- Logging simples sem expor credenciais, tokens ou conteúdo do edital
- Testes automatizados locais em `tests/test_analisador.py`
"""

import logging
import sys
import time

from src.cliente_llm import enviar_solicitacao
from src.config import carregar_configuracao
from src.entrada import ler_documento, validar_consulta, validar_opcao
from src.excecoes import ErroAplicacao
from src.logger import configurar_logger
from src.prompt import montar_payload_chat, montar_prompt_usuario
from src.resposta import extrair_texto_resposta


def capturar_entradas() -> tuple[str, str, str]:
    """Solicita ao usuário o arquivo do edital, a tarefa e (se aplicável) a consulta."""
    caminho = input("Informe o caminho do arquivo PDF (ou TXT) do edital: ")
    texto_edital = ler_documento(caminho)

    print("\nEscolha uma opção:")
    print("1 - Listar documentos de habilitação e declarações exigidas")
    print("2 - Pesquisar uma palavra ou contexto no edital")
    opcao = validar_opcao(input("Opção (1 ou 2): "))

    consulta = ""
    if opcao == "2":
        consulta = validar_consulta(
            input("Digite a palavra ou contexto para pesquisar: ")
        )

    return texto_edital, opcao, consulta


def apresentar_resultado(texto_resposta: str) -> None:
    """Exibe o resultado final formatado no terminal."""
    print("\n=== Resultado ===")
    print(texto_resposta)


def main() -> int:
    logger = configurar_logger()
    print("=== Analisador de Editais com IA (p0-avancado) ===")

    try:
        config = carregar_configuracao()
        logger.info(
            "Configuracao carregada (modelo=%s, timeout=%ss, max_tokens=%s, temperature=%s)",
            config.model,
            config.timeout,
            config.max_tokens if config.max_tokens is not None else "padrao",
            config.temperature if config.temperature is not None else "padrao",
        )

        texto_edital, opcao, consulta = capturar_entradas()
        logger.info(
            "Entrada validada (opcao=%s, tamanho_texto=%s caracteres)",
            opcao,
            len(texto_edital),
        )

        prompt_usuario = montar_prompt_usuario(texto_edital, opcao, consulta)
        payload = montar_payload_chat(
            model=config.model,
            prompt_usuario=prompt_usuario,
            system_prompt=config.system_prompt,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
        )

        print("\nConsultando o LLM...")
        inicio = time.monotonic()
        dados_resposta = enviar_solicitacao(config, payload)
        duracao = time.monotonic() - inicio
        texto_resposta = extrair_texto_resposta(dados_resposta)

        logger.info(
            "Resposta recebida com sucesso (duracao=%.2fs, tamanho_resposta=%s caracteres)",
            duracao,
            len(texto_resposta),
        )
        apresentar_resultado(texto_resposta)
        return 0
    except ErroAplicacao as exc:
        logger.warning("Execucao encerrada com erro controlado (%s)", type(exc).__name__)
        print(f"\n[Erro] {exc}")
        return 1
    except KeyboardInterrupt:
        logger.info("Operacao cancelada pelo usuario")
        print("\n\nOperação cancelada pelo usuário.")
        return 130


if __name__ == "__main__":
    logging.captureWarnings(False)
    sys.exit(main())
