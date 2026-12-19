"""Nível Intermediário (p0-intermediario) — Analisador de Editais em PDF com LLM.

Responsabilidades separadas em módulos dentro de `src/`:
- entrada.py: captura e validação do arquivo, opção e consulta
- config.py: carregamento e validação das variáveis de ambiente
- prompt.py: preparação do prompt e do payload JSON
- cliente_llm.py: chamada REST ao LLM (API Devel compatível com OpenAI)
- resposta.py: validação e extração do texto da resposta
- excecoes.py: erros próprios com mensagens amigáveis
"""

import sys

from src.cliente_llm import enviar_solicitacao
from src.config import carregar_configuracao
from src.entrada import ler_documento, validar_consulta, validar_opcao
from src.excecoes import ErroAplicacao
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
    print("=== Analisador de Editais com IA (p0-intermediario) ===")

    try:
        config = carregar_configuracao()
        texto_edital, opcao, consulta = capturar_entradas()
        prompt_usuario = montar_prompt_usuario(texto_edital, opcao, consulta)
        payload = montar_payload_chat(config.model, prompt_usuario)

        print("\nConsultando o LLM...")
        dados_resposta = enviar_solicitacao(config, payload)
        texto_resposta = extrair_texto_resposta(dados_resposta)
        apresentar_resultado(texto_resposta)
        return 0
    except ErroAplicacao as exc:
        print(f"\n[Erro] {exc}")
        return 1
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
