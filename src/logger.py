"""Configuração de logs simples e seguros para acompanhar a execução.

Nunca registra chaves, tokens, credenciais, headers ou o conteúdo do edital.
"""

import logging
import os


def configurar_logger(nome: str = "analisador_edital") -> logging.Logger:
    """Cria e configura o logger da aplicação conforme LOG_LEVEL."""
    nivel_texto = os.getenv("LOG_LEVEL", "INFO").strip().upper()
    nivel = getattr(logging, nivel_texto, logging.INFO)

    logger = logging.getLogger(nome)
    logger.setLevel(nivel)

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(nivel)
        formato = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formato)
        logger.addHandler(handler)

    logger.propagate = False
    return logger
