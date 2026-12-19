"""Tratamento e validação da resposta retornada pelo modelo."""

from src.excecoes import ErroRespostaLLM


def extrair_texto_resposta(dados: dict) -> str:
    """Extrai o conteúdo textual no formato padrão OpenAI Chat Completions."""
    if not isinstance(dados, dict):
        raise ErroRespostaLLM(
            "Resposta em formato inesperado: era esperado um objeto JSON."
        )

    choices = dados.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ErroRespostaLLM(
            "Resposta em formato inesperado: campo 'choices' ausente ou vazio."
        )

    mensagem = choices[0].get("message") if isinstance(choices[0], dict) else None
    if not isinstance(mensagem, dict):
        raise ErroRespostaLLM(
            "Resposta em formato inesperado: campo 'message' ausente."
        )

    conteudo = mensagem.get("content")
    if not isinstance(conteudo, str) or not conteudo.strip():
        raise ErroRespostaLLM(
            "O modelo retornou uma resposta vazia."
        )

    return conteudo.strip()
