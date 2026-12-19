"""Comunicação HTTP REST com a API Devel (compatível com OpenAI)."""

import requests

from src.config import ConfigLLM
from src.excecoes import (
    ErroAutenticacao,
    ErroComunicacao,
    ErroRespostaLLM,
    ErroTimeout,
)


def enviar_solicitacao(config: ConfigLLM, payload: dict) -> dict:
    """Envia a requisição POST /chat/completions e retorna o JSON da resposta."""
    url = f"{config.base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.api_key}",
        "Content-Type": "application/json",
    }

    try:
        resposta = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=config.timeout,
        )
    except requests.exceptions.Timeout as exc:
        raise ErroTimeout(
            f"Tempo limite esgotado ({config.timeout}s) ao aguardar resposta do servidor "
            f"({config.base_url}). Tente novamente ou aumente LLM_TIMEOUT."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise ErroComunicacao(
            f"Falha de comunicação ao conectar em '{config.base_url}'. "
            "Verifique sua internet, se a URL está correta ou se é necessário estar em VPN/rede interna."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise ErroComunicacao(
            "Ocorreu uma falha inesperada na requisição ao serviço de LLM."
        ) from exc

    if resposta.status_code in (401, 403):
        raise ErroAutenticacao(
            f"Credencial inválida ou sem permissão (HTTP {resposta.status_code}). "
            "Verifique o valor de LLM_API_KEY."
        )

    if resposta.status_code == 429:
        raise ErroComunicacao(
            "Limite de requisições atingido no serviço de LLM (HTTP 429). "
            "Aguarde alguns instantes e tente novamente."
        )

    if resposta.status_code >= 500:
        raise ErroComunicacao(
            f"O serviço de LLM está temporariamente indisponível (HTTP {resposta.status_code}). "
            "Tente novamente mais tarde."
        )

    if resposta.status_code >= 400:
        raise ErroComunicacao(
            f"A API do LLM recusou a solicitação (HTTP {resposta.status_code}). "
            "Verifique LLM_BASE_URL e LLM_MODEL."
        )

    try:
        return resposta.json()
    except ValueError as exc:
        raise ErroRespostaLLM(
            "A resposta recebida do servidor não está em formato JSON válido."
        ) from exc
