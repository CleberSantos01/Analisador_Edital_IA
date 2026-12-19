"""Preparação da solicitação (prompt) enviada ao modelo."""

SYSTEM_PROMPT = (
    "Você é um assistente especialista em análise de editais de licitação brasileiros. "
    "Responda sempre em português, de forma clara e objetiva, utilizando apenas as "
    "informações presentes no texto fornecido."
)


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


def montar_payload_chat(model: str, prompt_usuario: str) -> dict:
    """Prepara o corpo JSON no formato compatível com OpenAI Chat Completions."""
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt_usuario},
        ],
    }
