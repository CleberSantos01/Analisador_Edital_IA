"""Captura e validação das entradas do usuário."""

from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from src.excecoes import ErroEntrada

EXTENSOES_SUPORTADAS = {".pdf", ".txt"}


def limpar_caminho(caminho_bruto: str) -> str:
    """Remove espaços extras e aspas ao redor do caminho informado."""
    return caminho_bruto.strip().strip('"').strip("'")


def ler_documento(caminho_bruto: str) -> str:
    """Valida o caminho informado e extrai o texto de um arquivo PDF ou TXT."""
    caminho_limpo = limpar_caminho(caminho_bruto)
    if not caminho_limpo:
        raise ErroEntrada("Nenhum caminho de arquivo foi informado.")

    arquivo = Path(caminho_limpo)

    if not arquivo.exists():
        raise ErroEntrada(f"Arquivo não encontrado: '{caminho_limpo}'.")

    if arquivo.is_dir():
        raise ErroEntrada(
            f"O caminho informado é uma pasta, e não um arquivo: '{caminho_limpo}'. "
            "Informe o caminho completo até o arquivo .pdf ou .txt."
        )

    extensao = arquivo.suffix.lower()
    if extensao not in EXTENSOES_SUPORTADAS:
        raise ErroEntrada(
            f"Formato não suportado ('{extensao or 'sem extensão'}'). "
            "Use um arquivo .pdf ou .txt."
        )

    try:
        if extensao == ".pdf":
            leitor = PdfReader(str(arquivo))
            paginas = [pagina.extract_text() or "" for pagina in leitor.pages]
            texto = "\n".join(paginas).strip()
        else:
            texto = arquivo.read_text(encoding="utf-8").strip()
    except PermissionError as exc:
        raise ErroEntrada(
            f"Sem permissão para ler o arquivo '{caminho_limpo}'. "
            "Verifique se ele não está aberto ou bloqueado."
        ) from exc
    except (PdfReadError, UnicodeDecodeError, OSError) as exc:
        raise ErroEntrada(
            f"Não foi possível ler o conteúdo do arquivo '{caminho_limpo}'."
        ) from exc

    if not texto:
        raise ErroEntrada(
            "O arquivo não possui texto legível (vazio ou PDF escaneado apenas como imagem)."
        )

    return texto


def validar_opcao(opcao_bruta: str) -> str:
    """Valida a opção do menu principal."""
    opcao = opcao_bruta.strip()
    if opcao not in {"1", "2"}:
        raise ErroEntrada("Opção inválida. Digite '1' ou '2'.")
    return opcao


def validar_consulta(consulta_bruta: str) -> str:
    """Impede o envio de consultas vazias na opção de pesquisa."""
    consulta = consulta_bruta.strip()
    if not consulta:
        raise ErroEntrada("A palavra ou contexto de pesquisa não pode estar vazio.")
    return consulta
