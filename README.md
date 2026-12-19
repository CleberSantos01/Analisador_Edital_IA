# Analisador de Editais com IA (P0)

Aplicação Python pelo terminal que analisa editais de licitação (PDF ou TXT) usando a API **Devel** (compatível com o formato OpenAI REST) para:
1. Listar **documentos de habilitação** e **declarações obrigatórias**.
2. **Pesquisar uma palavra ou contexto** específico no edital.

## Nível atual: `p0-intermediario`

## Problema e usuário
- **Problema:** Participantes de licitações precisam extrair rapidamente documentos de habilitação, declarações obrigatórias e consultar contextos específicos em editais extensos em PDF, tarefa que feita manualmente é demorada e sujeita a erros.
- **Justificativa para uso de LLM:** Embora buscas literais possam ser feitas com regras fixas, classificar exigências jurídicas (habilitação vs. declarações) e responder dúvidas de contexto exige interpretação textual.

## Limites do projeto
Este projeto permanece enxuto conforme o escopo do P0:
- Execução local pelo terminal (sem aplicação web, interface gráfica ou banco de dados).
- Chamada a um único LLM via API REST (sem RAG ou múltiplos agentes).

## Estrutura do código

```text
Desafio de IA/
├── analisador_edital.py        # Orquestração CLI e apresentação do resultado
├── src/
│   ├── __init__.py
│   ├── config.py               # Carregamento e validação de variáveis de ambiente
│   ├── entrada.py              # Captura/validação do arquivo, opção e consulta
│   ├── prompt.py               # Preparação do prompt e payload JSON
│   ├── cliente_llm.py          # Chamada HTTP REST à API Devel
│   ├── resposta.py             # Validação e extração da resposta
│   └── excecoes.py             # Erros controlados com mensagens claras
├── exemplos/
│   └── edital_exemplo.txt      # Edital fictício para testes
├── .env.example                # Modelo de configuração sem credenciais reais
├── .gitignore
└── requirements.txt
```

## Requisitos
- Python 3.10+ (desenvolvido com Python 3.13.17)
- Dependências: `requests`, `pypdf`, `python-dotenv`

## Instalação

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuração

Você pode configurar o acesso à API Devel de duas formas (sem nunca versionar credenciais reais):

### Opção A — Variáveis temporárias no terminal (PowerShell)
```powershell
$env:LLM_BASE_URL="https://sua-url-da-api-devel/v1"
$env:LLM_API_KEY="sua_chave_aqui"
$env:LLM_MODEL="nome_do_modelo_disponivel"
$env:LLM_TIMEOUT="60"
```

### Opção B — Arquivo `.env` local
Copie `.env.example` para `.env` e preencha os valores. O arquivo `.env` já está listado no `.gitignore`.

## Execução

```powershell
python analisador_edital.py
```

### Exemplo de entrada
- Arquivo: `exemplos/edital_exemplo.txt` (ou o caminho completo de um `.pdf` real)
- Opção: `1` (habilitação e declarações) ou `2` (pesquisa de palavra/contexto, ex.: `vistoria`)

### Exemplo de saída (opção 1)
```text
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

## Tratamento de erros previsto
A aplicação encerra de forma controlada e sem exibir tracebacks técnicos extensos para:
- Entrada vazia, pasta em vez de arquivo, arquivo inexistente, formato não suportado ou PDF sem texto legível;
- Configuração ou credencial ausente/inválida (`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_TIMEOUT`);
- Credencial recusada pela API (HTTP 401/403);
- Limite de requisições (HTTP 429) e indisponibilidade (HTTP 5xx);
- Falha de comunicação/DNS (ex.: servidor interno inacessível sem VPN) e timeout;
- Resposta vazia ou em formato JSON inesperado.

## Testes reais vs. simulados
- **Testes reais:** executados via `python analisador_edital.py` apontando para a API Devel configurada no ambiente (requer rede/VPN e credencial válida).
- **Testes simulados:** cenários de credencial ausente, credencial inválida (401), indisponibilidade (503), falha de DNS/conexão, timeout e resposta vazia/inesperada são validados localmente sem depender da API estar acessível.
