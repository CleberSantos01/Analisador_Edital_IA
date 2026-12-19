"""Nível Básico (p0-basico) — Analisador de Editais em PDF com LLM.

Fluxo simples pelo terminal:
1. Lê o texto de um edital em PDF (ou arquivo TXT).
2. Permite escolher entre:
   - Extrair documentos de habilitação e declarações exigidas.
   - Pesquisar uma palavra ou contexto específico no edital.
3. Envia a solicitação para a API Devel (compatível com OpenAI) e exibe a resposta.
"""

import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from pypdf import PdfReader


def ler_documento(caminho: str) -> str:
    """Extrai o texto de um arquivo PDF ou TXT."""
    arquivo = Path(caminho)
    if arquivo.suffix.lower() == ".pdf":
        leitor = PdfReader(str(arquivo))
        paginas = [pagina.extract_text() or "" for pagina in leitor.pages]
        return "\n".join(paginas).strip()
    return arquivo.read_text(encoding="utf-8").strip()


def montar_prompt(texto_edital: str, opcao: str, consulta: str = "") -> str:
    """Monta o prompt conforme a opção escolhida pelo usuário."""
    if opcao == "1":
        return (
            "Analise o texto do edital abaixo e liste de forma organizada e objetiva:\n"
            "1. Documentos exigidos para habilitação (jurídica, fiscal/trabalhista, técnica e econômico-financeira, se houver).\n"
            "2. Declarações obrigatórias que devem ser apresentadas.\n"
            "Cite apenas o que estiver no texto. Se alguma seção não aparecer, informe.\n\n"
            f"TEXTO DO EDITAL:\n{texto_edital}"
        )

    return (
        f"Com base exclusivamente no texto do edital abaixo, pesquise e explique tudo o que "
        f"for relevante sobre a seguinte palavra ou contexto: '{consulta}'.\n"
        "Apresente trechos ou referências aos itens do edital quando disponível.\n\n"
        f"TEXTO DO EDITAL:\n{texto_edital}"
    )


def consultar_llm(prompt: str) -> str:
    """Envia o prompt para a API REST compatível com OpenAI (Devel)."""
    base_url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "")

    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Você é um assistente especialista em análise de editais de licitação brasileiros. Responda sempre em português.",
            },
            {"role": "user", "content": prompt},
        ],
    }

    resposta = requests.post(url, headers=headers, json=payload, timeout=60)
    resposta.raise_for_status()
    dados = resposta.json()
    return dados["choices"][0]["message"]["content"]


def main() -> None:
    load_dotenv()

    print("=== Analisador de Editais com IA (p0-basico) ===")
    caminho = input("Informe o caminho do arquivo PDF (ou TXT) do edital: ").strip().strip('"')
    texto_edital = ler_documento(caminho)

    print("\nEscolha uma opção:")
    print("1 - Listar documentos de habilitação e declarações exigidas")
    print("2 - Pesquisar uma palavra ou contexto no edital")
    opcao = input("Opção (1 ou 2): ").strip()

    consulta = ""
    if opcao == "2":
        consulta = input("Digite a palavra ou contexto para pesquisar: ").strip()

    prompt = montar_prompt(texto_edital, opcao, consulta)
    print("\nConsultando o LLM...\n")
    resultado = consultar_llm(prompt)

    print("=== Resultado ===")
    print(resultado)


if __name__ == "__main__":
    main()
