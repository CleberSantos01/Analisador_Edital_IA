"""Preparação da solicitação (prompt) enviada ao modelo."""

from src.config import SYSTEM_PROMPT_PADRAO


def montar_prompt_usuario(texto_edital: str, opcao: str, consulta: str = "") -> str:
    """Constrói o prompt do usuário conforme a tarefa escolhida."""
    if opcao == "1":
        return (
            "Analise o texto do edital abaixo e liste de forma organizada e objetiva:\n"
            "1. Documentos exigidos para habilitação (jurídica, fiscal/trabalhista, técnica "
            "e econômico-financeira, se houver).\n"
            "2. Declarações obrigatórias que devem ser apresentadas.\n"
            "Cite apenas o que estiver no texto. Se alguma seção não aparecer, informe.\n\n"
            f"TEXTO DO EDITAL:\n{texto_edital}"
        )

    return (
        "Com base exclusivamente no texto do edital abaixo, pesquise e explique tudo o que "
        f"for relevante sobre a seguinte palavra ou contexto: '{consulta}'.\n"
        "Apresente trechos ou referências aos itens do edital quando disponível. "
        "Se o termo ou contexto não aparecer no edital, informe isso claramente.\n\n"
        f"TEXTO DO EDITAL:\n{texto_edital}"
    )


def montar_payload_chat(
    model: str,
    prompt_usuario: str,
    system_prompt: str = SYSTEM_PROMPT_PADRAO,
    max_tokens: int | None = None,
    temperature: float | None = None,
) -> dict:
    """Prepara o corpo JSON no formato compatível com OpenAI Chat Completions."""
    payload: dict = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt_usuario},
        ],
    }

    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    if temperature is not None:
        payload["temperature"] = temperature

    return payload
