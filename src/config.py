"""Carregamento e validação das configurações de acesso ao LLM."""

from dataclasses import dataclass
import os
from urllib.parse import urlparse

from dotenv import load_dotenv

from src.excecoes import ErroConfiguracao


@dataclass(frozen=True)
class ConfigLLM:
    base_url: str
    api_key: str
    model: str
    timeout: int = 60


def carregar_configuracao() -> ConfigLLM:
    """Lê variáveis de ambiente (ou .env, se existir) e valida os campos obrigatórios."""
    load_dotenv()

    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()
    timeout_raw = os.getenv("LLM_TIMEOUT", "60").strip()

    if not base_url:
        raise ErroConfiguracao(
            "Configuração ausente: defina a variável de ambiente LLM_BASE_URL "
            "(ex.: https://seu-servidor/v1)."
        )

    url_analisada = urlparse(base_url)
    if url_analisada.scheme not in ("http", "https") or not url_analisada.netloc:
        raise ErroConfiguracao(
            f"Configuração inválida: LLM_BASE_URL ('{base_url}') deve começar com "
            "http:// ou https:// e conter um endereço válido."
        )

    if not api_key:
        raise ErroConfiguracao(
            "Credencial ausente: defina a variável de ambiente LLM_API_KEY "
            "antes de executar a aplicação."
        )

    if not model:
        raise ErroConfiguracao(
            "Configuração ausente: defina a variável de ambiente LLM_MODEL "
            "com o nome do modelo disponível na API."
        )

    try:
        timeout = int(timeout_raw)
        if timeout <= 0:
            raise ValueError
    except ValueError as exc:
        raise ErroConfiguracao(
            f"Configuração inválida: LLM_TIMEOUT ('{timeout_raw}') deve ser um número inteiro positivo."
        ) from exc

    return ConfigLLM(
        base_url=base_url,
        api_key=api_key,
        model=model,
        timeout=timeout,
    )
