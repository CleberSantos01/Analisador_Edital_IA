# Analisador de Editais com IA (P0)

Aplicação Python pelo terminal que analisa editais de licitação (PDF ou TXT) usando a API **Devel** (compatível com o formato OpenAI REST) para:
1. Listar **documentos de habilitação** e **declarações obrigatórias**.
2. **Pesquisar uma palavra ou contexto** específico no edital.

## Nível atual: `p0-avancado`

## Problema e usuário
- **Problema:** Uma pessoa que participa de licitações precisa transformar o texto de um edital em PDF em uma lista organizada de documentos de habilitação e declarações obrigatórias — além de consultar palavras ou contextos específicos — porque atualmente enfrenta leitura manual lenta e sujeita a erros em documentos extensos.
- **Justificativa para utilizar um LLM:** Embora buscas literais possam ser feitas com regras fixas, distinguir documentos de habilitação de declarações obrigatórias e responder perguntas de contexto exige interpretação de linguagem jurídica/administrativa.

## Limites do projeto
O projeto permanece enxuto conforme o escopo do P0:
- Execução local pelo terminal (sem aplicação web, interface gráfica ou banco de dados).
- Chamada a um único LLM via API REST (sem RAG, múltiplos agentes ou nuvem).

## Versões e dependências
- **Python:** 3.13.17 (compatível com Python 3.10+)
- **Principais bibliotecas** (`requirements.txt`):
  - `requests>=2.31.0` — chamadas HTTP REST à API compatível com OpenAI
  - `pypdf>=5.0.0` — extração local de texto de arquivos PDF
  - `python-dotenv>=1.0.0` — leitura opcional de arquivo `.env`

## Estrutura do código

```text
Desafio de IA/
├── analisador_edital.py        # Orquestração CLI, logs e apresentação do resultado
├── src/
│   ├── __init__.py
│   ├── config.py               # Configurações e parâmetros do LLM via ambiente
│   ├── entrada.py              # Captura e validação de arquivo, opção e consulta
│   ├── prompt.py               # Preparação do prompt e do payload JSON
│   ├── cliente_llm.py          # Chamada REST e tratamento de erros HTTP/rede
│   ├── resposta.py             # Validação e extração do texto da resposta
│   ├── excecoes.py             # Exceções próprias com mensagens amigáveis
│   └── logger.py               # Logging simples sem expor segredos ou texto do edital
├── tests/
│   └── test_analisador.py      # Testes unitários locais (sem chamada real ao LLM)
├── exemplos/
│   └── edital_exemplo.txt      # Edital fictício para testes
├── .env.example                # Modelo de configuração sem credenciais reais
├── .gitignore
├── requirements.txt
└── RELATORIO_EXECUCAO.md
```

## Instalação (incluindo validação em ambiente limpo)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuração

Configure as variáveis sem nunca versionar credenciais reais:

### Opção A — Variáveis temporárias no terminal (PowerShell)
```powershell
$env:LLM_BASE_URL="https://sua-url-da-api-devel/v1"
$env:LLM_API_KEY="sua_chave_aqui"
$env:LLM_MODEL="nome_do_modelo_disponivel"

# Opcionais (ajustam geração e logs sem alterar o código)
$env:LLM_TIMEOUT="60"
$env:LLM_MAX_TOKENS="1024"
$env:LLM_TEMPERATURE="0.2"
$env:LOG_LEVEL="INFO"
```

### Opção B — Arquivo `.env` local
Copie `.env.example` para `.env` e preencha os valores. O arquivo `.env` está protegido pelo `.gitignore`.

## Execução

```powershell
python analisador_edital.py
```

### Exemplo de entrada
- Caminho: `exemplos/edital_exemplo.txt` (ou o caminho completo até um arquivo `.pdf`)
- Opção: `1` (habilitação e declarações) ou `2` (pesquisa de palavra/contexto, ex.: `vistoria`)

### Exemplo de saída (opção 1)
```text
14:40:01 | INFO | Configuracao carregada (modelo=seu-modelo, timeout=60s, max_tokens=1024, temperature=0.2)
14:40:04 | INFO | Entrada validada (opcao=1, tamanho_texto=2625 caracteres)
Consultando o LLM...
14:40:06 | INFO | Resposta recebida com sucesso (duracao=1.82s, tamanho_resposta=742 caracteres)

=== Resultado ===
1. Documentos de habilitação:
   - Jurídica: ato constitutivo/contrato social, RG e CPF dos representantes legais.
   - Fiscal, social e trabalhista: CNPJ, certidão federal, FGTS, CNDT, estadual e municipal.
   - Técnica: atestado de capacidade técnica e registro no CREA.
   - Econômico-financeira: certidão negativa de falência (máx. 90 dias).
2. Declarações obrigatórias:
   - Não emprego de menor (art. 7º, XXXIII, CF)
   - Inexistência de fatos impeditivos
   - Reserva de cargos para PcD e reabilitados
   - Elaboração independente de proposta
   - Enquadramento como ME/EPP (quando aplicável)
```

## Execução dos testes (sem chamada real ao LLM)

```powershell
python -m unittest -v
```

### Testes reais vs. simulados
- **Testes reais:** executados com `python analisador_edital.py` apontando para a API Devel configurada no ambiente (requer acesso de rede/VPN ao servidor e credencial válida).
- **Testes simulados:** `tests/test_analisador.py` valida entrada, configuração, prompt, resposta e erros HTTP/rede usando `unittest.mock`, sem depender de acesso externo à API.

## Logs e segurança
Os logs registram apenas metadados da execução (modelo, timeout, opção, tamanho em caracteres, duração e classe do erro). **Nunca** registram `LLM_API_KEY`, headers de autorização ou o texto do edital.

## Limitações conhecidas
- PDFs escaneados apenas como imagem não possuem texto extraível pelo `pypdf` (não há OCR neste P0).
- O acesso à URL interna `llm-internal.softex:9001` depende de conectividade com a rede/VPN da Softex.

## Vídeo de demonstração
- Link (YouTube não listado, máx. 5 min): _[ADICIONAR LINK AQUI]_

## Tags e evolução do projeto
- `p0-basico` — Primeiro fluxo funcional no terminal lendo PDF/TXT e consultando a API Devel.
- `p0-intermediario` — Separação de responsabilidades em módulos (`src/`), tratamento controlado de erros e `.env.example`.
- `p0-avancado` — Parâmetros configuráveis sem alterar o código, logs seguros, testes automatizados (`unittest`) e `RELATORIO_EXECUCAO.md`.

