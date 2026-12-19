# Analisador de Editais com IA (P0)

Aplicação Python pelo terminal que analisa editais de licitação (PDF ou TXT) usando a API **Devel** (compatível com o formato OpenAI REST) para:
1. Listar **documentos de habilitação** e **declarações obrigatórias**.
2. **Pesquisar uma palavra ou contexto** específico no edital.

## Nível atual: `p0-basico`

## Requisitos
- Python 3.10+ (desenvolvido com Python 3.13)
- Acesso à API Devel (URL base, chave de API e nome do modelo)

## Instalação

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuração

Defina as variáveis de ambiente em um arquivo `.env` na raiz do projeto (não versione esse arquivo):

```env
LLM_BASE_URL=https://sua-url-da-api-devel/v1
LLM_API_KEY=sua_chave_aqui
LLM_MODEL=nome_do_modelo_disponivel
```

## Execução

```powershell
python analisador_edital.py
```

Informe o caminho do arquivo PDF ou TXT (você pode testar com `exemplos/edital_exemplo.txt`).
