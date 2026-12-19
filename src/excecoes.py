"""Exceções próprias para encerramento controlado e mensagens claras ao usuário."""


class ErroAplicacao(Exception):
    """Erro base da aplicação com mensagem compreensível ao usuário."""


class ErroEntrada(ErroAplicacao):
    """Erro relacionado à entrada fornecida pelo usuário (arquivo, opção ou consulta)."""


class ErroConfiguracao(ErroAplicacao):
    """Erro quando a configuração ou credencial do LLM está ausente ou inválida."""


class ErroAutenticacao(ErroAplicacao):
    """Erro quando a API do LLM recusa a credencial (HTTP 401 ou 403)."""


class ErroComunicacao(ErroAplicacao):
    """Erro de rede, DNS ou indisponibilidade do servidor do LLM."""


class ErroTimeout(ErroAplicacao):
    """Erro quando o servidor do LLM não responde dentro do tempo limite."""


class ErroRespostaLLM(ErroAplicacao):
    """Erro quando o LLM retorna resposta vazia ou em formato inesperado."""
