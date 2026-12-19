# Relatório de Execução — P0 (Analisador de Editais com IA)

## 1. Evolução por nível
- **Básico (`p0-basico`):** Script único (`analisador_edital.py`) que lê arquivos PDF/TXT, monta prompts para listar documentos de habilitação/declarações ou pesquisar palavra/contexto e consulta a API Devel (compatível com OpenAI REST) usando variáveis de ambiente.
- **Intermediário (`p0-intermediario`):** Separação de responsabilidades em módulos dentro de `src/` (`config`, `entrada`, `prompt`, `cliente_llm`, `resposta`, `excecoes`), tratamento controlado de erros com mensagens claras, criação de `.env.example`, atualização do `README.md` e evolução em branch de desenvolvimento (`feat/p0-intermediario`).
- **Avançado (`p0-avancado`):** Parâmetros de geração e comportamento configuráveis sem alterar o código (`LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_TIMEOUT`, `LLM_SYSTEM_PROMPT`), logging simples e seguro (`src/logger.py`) sem expor segredos ou texto do edital, e suíte de testes unitários locais em `tests/test_analisador.py` (`unittest`, sem chamada real ao LLM).

## 2. Decisões principais

1. **Extração local de PDF + envio direto ao LLM (sem RAG)**
   - *Alternativa considerada:* Implementar RAG com banco vetorial.
   - *Justificativa:* O documento do P0 orienta manter o escopo pequeno e aponta explicitamente RAG e banco de dados como fora do escopo obrigatório.

2. **Uso de `requests` diretamente na API REST compatível com OpenAI (Devel)**
   - *Alternativa considerada:* Usar o SDK oficial `openai`.
   - *Justificativa:* Deixa explícita a chamada HTTP REST (`POST /chat/completions`), facilita o tratamento controlado de códigos HTTP/rede e reforça a competência C03.

3. **Configuração via variáveis de ambiente (sem criar `.env` no repositório)**
   - *Alternativa considerada:* Gravar credenciais em arquivo de configuração.
   - *Justificativa:* Evita exposição acidental de chaves no Git e permite rodar tanto com variáveis de sessão do PowerShell quanto com `.env` local (ignorado pelo `.gitignore`).

4. **Testes automatizados com `unittest` e `unittest.mock`**
   - *Alternativa considerada:* Adicionar `pytest` às dependências.
   - *Justificativa:* Mantém o projeto leve, usando apenas a biblioteca padrão do Python para validar lógica e falhas simuladas sem depender de chamadas reais ao LLM.

## 3. Testes e resultados

| Teste | Entrada ou Situação | Resultado esperado | Resultado obtido |
| :--- | :--- | :--- | :--- |
| Leitura de edital (real/local) | `exemplos/edital_exemplo.txt` | Texto extraído com sucesso | Aprovado |
| Leitura de PDF real (real/local) | Arquivo `.pdf` de edital real | Texto extraído e envio iniciado | Aprovado |
| Caminho de pasta (real/local) | Pasta sem arquivo `.pdf` no `p0-basico` | Erro ao tentar abrir diretório | Falhou com `PermissionError` (corrigido no intermediário) |
| Caminho de pasta (simulado/local) | `exemplos` no `p0-intermediario`/`p0-avancado` | Mensagem amigável (`ErroEntrada`) | Aprovado |
| Entrada/consulta vazia (simulado) | Caminho vazio, opção inválida ou consulta vazia | Impedir envio e orientar usuário | Aprovado |
| Credencial ausente (simulado) | `LLM_API_KEY=""` | Informar erro sem expor dados | Aprovado |
| Credencial inválida (simulado) | HTTP 401 simulado | Encerramento controlado (`ErroAutenticacao`) | Aprovado |
| Indisponibilidade (simulado) | HTTP 503 simulado | Mensagem compreensível (`ErroComunicacao`) | Aprovado |
| Falha de comunicação (real) | `https://llm-internal.softex:9001/v1` sem rede/VPN | Mensagem clara sem traceback extenso | Aprovado (`[Erro] Falha de comunicação...`) |
| Timeout (simulado) | `requests.exceptions.Timeout` | Mensagem clara (`ErroTimeout`) | Aprovado |
| Resposta vazia/inesperada (simulado) | `{}`, `choices: []`, `content: " "` | Encerramento controlado (`ErroRespostaLLM`) | Aprovado |

## 4. Falhas e limitações
- **Erro ao informar pasta em vez de arquivo (`PermissionError`):**
  - *O que aconteceu:* No teste inicial (`p0-basico`), foi informado o caminho de uma pasta sem o nome do `.pdf`.
  - *Como foi identificado:* Traceback `PermissionError: [Errno 13] Permission denied` no terminal.
  - *Como foi tratado:* No `p0-intermediario`, `src/entrada.py` passou a validar `arquivo.is_dir()`, `arquivo.exists()` e extensões permitidas (`.pdf`, `.txt`), retornando mensagem amigável.
- **Servidor interno inacessível (`llm-internal.softex:9001`):**
  - *O que aconteceu:* Ao tentar enviar o edital real, o DNS não resolveu o host `llm-internal.softex`.
  - *Como foi identificado:* `NameResolutionError` no `p0-basico`, depois exibido de forma controlada no `p0-intermediario`.
  - *Por que permanece:* O endereço depende de acesso à rede interna/VPN da Softex ou confirmação da URL externa da API Devel.
- **PDFs escaneados (imagem):** O `pypdf` extrai apenas texto digital; arquivos escaneados retornam aviso de ausência de texto legível.

## 5. Uso de IA no desenvolvimento
- **Ferramenta utilizada:** Google Antigravity (assistente de código integrado à IDE).
- **Tarefa delegada:** Estruturação inicial do projeto `p0-basico`, modularização para `p0-intermediario`, criação dos testes unitários e do logging seguro para `p0-avancado` e apoio no diagnóstico dos erros de execução.
- **Resultado aproveitado:** Estrutura de módulos em `src/`, exceções próprias, testes com `unittest.mock`, `.env.example`, `README.md` e estrutura deste relatório.
- **Correções e ajustes realizados:** Adaptação da configuração para a API Devel compatível com OpenAI e execução via variáveis de ambiente no terminal (sem criar arquivo `.env`), além do tratamento específico para caminhos de pasta.
- **Forma de verificação:** Execução manual no terminal integrado com PDF real e edital fictício, além da suíte automatizada `python -m unittest -v`.

## 6. Reflexão final
- **Principal aprendizado:** O principal aprendizado foi estruturar um fluxo completo com LLM em Python, desde a leitura do edital até a consulta à API, separando as responsabilidades em módulos (config, entrada, prompt, cliente_llm, resposta e excecoes). O maior desafio ocorreu nos testes iniciais do p0-basico, quando o caminho de uma pasta foi informado no lugar do arquivo e gerou um PermissionError. Essa falha evidenciou que o código deve prever o uso incorreto, e não apenas o uso ideal. No p0-intermediario, a validação da entrada e a criação de exceções próprias permitiram exibir mensagens claras, sem traceback extenso. Também foi possível compreender a importância de proteger credenciais por meio de variáveis de ambiente e de validar falhas simuladas com unittest.mock, sem depender de chamadas reais ao LLM.
- **Competência mais desenvolvida:** IA competência mais desenvolvida foi a integração REST com tratamento de erros (C03). A utilização direta da biblioteca requests no endpoint POST /chat/completions exigiu o tratamento de credencial inválida (HTTP 401), indisponibilidade do serviço (HTTP 503), timeout e respostas vazias ou inesperadas, sempre com mensagens compreensíveis. Houve também evolução na organização e na reprodutibilidade do projeto (C01 e C04), por meio do README.md, do .env.example, do logging seguro, que não expõe segredos nem o texto do edital, e da suíte de testes automatizados, que pode ser executada por qualquer pessoa com o comando python -m unittest -v.
- **Aspecto que ainda precisa ser aprimorado:** O principal ponto de melhoria é a validação da chamada real e completa à API Devel. O servidor llm-internal.softex:9001 não pôde ser acessado, pois depende de rede interna ou VPN da Softex. Por isso, essa etapa foi coberta apenas por testes simulados e pela verificação de que a falha de comunicação é tratada de forma clara. Em projetos futuros, pretende-se ainda oferecer suporte a PDFs muito extensos e a arquivos escaneados, por meio de OCR, uma vez que o pypdf extrai somente texto digital.
