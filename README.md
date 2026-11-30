# Move Quest — Guia de configuração para desenvolvedores

## 1. Visão geral do Move Quest

Este documento apresenta as instruções para desenvolvedores que desejam acessar o ambiente do Move Quest, configurar as credenciais necessárias e executar o backend responsável pela autenticação Google.

- **Backend** — Python + FastAPI
- **Autenticação** — Google OAuth + Supabase Auth
- **Banco de dados** — Supabase PostgreSQL
- **Cliente** — GameMaker (Windows)

## 2. Pré-requisitos e acessos

Para executar o projeto, o desenvolvedor precisa ter acesso a:

| Serviço | Finalidade |
|---|---|
| GitHub | Obter o código-fonte do projeto |
| Supabase | Acessar as configurações e os serviços de autenticação |
| Google Cloud | Consultar a configuração do OAuth, quando necessário |
| Python | Executar o backend |
| GameMaker | Executar o jogo |

O administrador do projeto deverá conceder os acessos individuais aos desenvolvedores.

Instale o Python:

https://www.python.org/downloads/

Recomenda-se utilizar Python 3.11 ou superior.

## 3. Preparar o backend

### 3.1 Configuração automática no Windows

Com Python 3.11 ou superior instalado, execute no PowerShell a partir da raiz do repositório:

```powershell
.\Backend\setup.ps1
```

O script cria ou reutiliza `Backend/venv`, instala as dependências de `requirements.txt` e prepara o `.env`. Um `.env` existente é preservado. Preencha localmente as variáveis que o script indicar. A verificação identifica campos ausentes, vazios ou com o valor do modelo e exibe apenas os nomes. O script informa o comando para iniciar o Uvicorn. Você pode repetir a configuração quando as dependências mudarem.

### 3.2 Configurar o arquivo .env

O script da seção anterior cria `Backend/.env` a partir de `Backend/.env.example` quando o arquivo ainda não existe. Na configuração manual, copie o mesmo modelo para `Backend/.env`. Substitua os valores de exemplo pelas credenciais disponibilizadas pelo administrador.

| Variável | Origem |
|---|---|
| SUPABASE_URL | Supabase → Project Settings → API Keys |
| SUPABASE_KEY | Supabase → Publishable Key |
| SUPABASE_SERVICE_ROLE_KEY | Chave administrativa do Supabase fornecida pelo responsável do projeto |
| BACKEND_URL | Endereço local do backend |

O arquivo `.env` é individual para cada desenvolvedor e não deve ser enviado ao repositório. Consulte a seção 6.1 para localizar as credenciais do Supabase.

### 3.3 Segurança das credenciais

- Não enviar arquivos `.env` ao GitHub.
- Não compartilhar Secret Keys publicamente.
- Não inserir credenciais administrativas no GameMaker.
- Não publicar o Client Secret do Google.
- Utilizar somente credenciais disponibilizadas pelo administrador.
- Não utilizar a chave secreta de produção em ambientes locais de desenvolvimento.

Cada desenvolvedor deverá possuir suas próprias credenciais e permissões de acesso.

### 3.4 Configuração manual

No VS Code:

1. Abra o projeto Move Quest.
2. Entre na pasta Backend.
3. Abra um terminal integrado.

Crie o ambiente virtual em `Backend`:

```bash
python -m venv venv
```

Ative o ambiente virtual no terminal que você está usando.

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Windows CMD:

```cmd
venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## 4. Executar o Move Quest

### 4.1 Iniciar o backend e verificar a API

No VS Code, abra a pasta `Backend` em um terminal integrado e ative o ambiente virtual conforme a seção 3.4.

Execute:

```bash
uvicorn app.main:app --reload
```

Se a inicialização ocorrer corretamente, o backend estará disponível em:

```text
http://127.0.0.1:8000
```

Acesse pelo navegador:

http://127.0.0.1:8000/docs

A documentação interativa do FastAPI permite consultar os endpoints disponibilizados pelo backend.

### 4.2 Executar o jogo no GameMaker

Com o backend em execução:

1. Abra o GameMaker.
2. Abra o projeto `moveQuestOficina.yyp`.
3. Selecione **Windows** e execute o jogo. O endereço local da API é definido em `GameMaker/scripts/scr_progresso/scr_progresso.gml`.
4. Na interface de login, clique em **Entrar com Google**. O navegador padrão será aberto.
5. Selecione uma conta Google autorizada e retorne ao jogo após a autenticação.

O GameMaker consultará o backend para verificar o resultado da autenticação.

**Observação:** o backend precisa permanecer em execução enquanto o jogo estiver utilizando os serviços de autenticação locais.

### 4.3 Executar a versão HTML5 em /jogo/

1. No GameMaker, selecione o alvo **HTML5** e gere o pacote local. Se o GameMaker gerar um ZIP, descompacte-o. Coloque o `index.html`, a pasta `html5game/` e os demais arquivos Web da exportação diretamente em `Backend/Build/html5/`. Essa subpasta é a exceção à regra que ignora pastas `Build` no Git.
2. Confira que `BACKEND_URL` no `Backend/.env` aponta para `http://127.0.0.1:8000` e inicie ou reinicie o backend após colocar o build na pasta. O FastAPI monta `/jogo/` quando encontra o `index.html` na inicialização.
3. Abra [http://127.0.0.1:8000/jogo/](http://127.0.0.1:8000/jogo/) no Firefox. Clique em **Entrar com Google**, depois na seta no canto superior esquerdo. Conclua o login na outra aba e volte ao jogo.

O HTML5 resolve as chamadas à API na mesma origem que entrega o jogo. Use o endereço da etapa 3 para testar a integração. O servidor de prévia do GameMaker pode ser usado para conferir a compilação, mas não serve as rotas da API.

### 4.4 Preparar a publicação no Render

Gere o pacote HTML5 a partir da mesma versão do código que será publicada. Confira os arquivos da exportação antes de incluí-los no Git. A branch selecionada no Render precisa conter o FastAPI com a rota `/jogo/` e o build em `Backend/Build/html5/`. O Render instala as dependências do backend e usa a exportação pronta do GameMaker.

| Configuração do Web Service | Valor |
|---|---|
| Runtime | Python |
| Branch | Branch que contém o código e a exportação HTML5 |
| Root Directory | `Backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Auto-Deploy | **Off**, para controlar os próximos deploys manualmente |

No painel do serviço, configure `SUPABASE_URL`, `SUPABASE_KEY` e `SUPABASE_SERVICE_ROLE_KEY` com os valores autorizados. Defina `BACKEND_URL` como a origem HTTPS do serviço, sem `/jogo/`. A chave administrativa fica apenas no ambiente do backend. Como o jogo e a API usam a mesma origem, esse deploy dispensa `CORS_ALLOWED_ORIGINS`.

Antes de testar o login publicado, autorize no Supabase a URL HTTPS de retorno em `/auth/callback`, incluindo o parâmetro dinâmico `flow_id` conforme a lista de redirecionamentos do projeto. Depois, abra `/jogo/` no endereço do Render e valide login, conclusão de fase, logout e retomada com uma conta de teste.

Mantenha uma instância e um processo do Uvicorn enquanto as sessões estiverem em memória. Um reinício do serviço exige novo login. O progresso salvo fica no Supabase.

## 5. Executar os testes automatizados (T52)

Execute os comandos abaixo no PowerShell, a partir da raiz do repositório na branch `master`. Para os comandos Python, use o ambiente virtual com as dependências do backend instaladas, conforme a seção 3. Para as suítes do jogo e de integração, use o alvo Windows com VM no GameMaker.

### 5.1 Testes do backend

```powershell
$python = '.\Backend\venv\Scripts\python.exe'
& $python -B -m unittest discover -s Backend/tests -v
```

A suíte verifica autenticação, CORS, avanço de fase e rotas de progresso. Ela usa dados fictícios e simula os clientes do Supabase. Pode ser executada sem o arquivo `.env` e sem iniciar o Uvicorn. O resultado esperado é `Ran 20 tests` seguido de `OK`.

### 5.2 Cobertura do backend

Instale o `coverage.py` no ambiente virtual e execute a suíte com a opção `--branch`. O filtro `--include` limita a medição a `Backend/app/main.py`. Os dados da medição ficam na pasta temporária do Windows.

```powershell
& $python -m pip install coverage
$env:COVERAGE_FILE = Join-Path $env:TEMP ('movequest-coverage-' + [guid]::NewGuid())
& $python -B -m coverage run --branch --include='*/app/main.py' -m unittest discover -s Backend/tests -v
if ($LASTEXITCODE -ne 0) { throw 'A suíte do backend falhou.' }
& $python -B -m coverage report -m --precision=2 --fail-under=80
```

A coluna `Cover` combina linhas executáveis e ramificações. A coluna `Missing` mostra as linhas e os caminhos não executados. O relatório retorna um código de erro se a cobertura ficar abaixo de 80%.

### 5.3 Testes do GameMaker

1. Abra `GameMaker/moveQuestOficina.yyp` e use **Executar (F5)** para compilar. O menu normal deve abrir com **Entrar com Google**.
2. No painel **Saída**, localize o caminho do `Runner.exe` usado pelo runtime e o caminho do `moveQuestOficina.win` gerado pela compilação. Copie os caminhos da sua máquina para as duas variáveis abaixo.
3. Execute as três suítes. O argumento `-output` grava as mensagens em um arquivo temporário. O comando aguarda o Runner encerrar antes de ler o relatório.

```powershell
$runner = 'C:\caminho\do\runtime\Runner.exe'
$game = 'C:\caminho\da\compilacao\moveQuestOficina.win'

foreach ($suite in 'fila', 'movimento', 'colisao') {
    $log = Join-Path $env:TEMP ("movequest-$suite-" + [guid]::NewGuid() + '.log')
    $argumentos = '-game "{0}" --testar-{1} -output "{2}"' -f $game, $suite, $log
    Start-Process -FilePath $runner -ArgumentList $argumentos -Wait
    Get-Content -LiteralPath $log -Encoding utf8 | Select-String '^\[(Fila|Movimento|Colisao)\]'
}
```

Cada suíte deve terminar com `0 falha(s)`. A fila tem 8 verificações, a movimentação e os limites têm 10, e a colisão e a chegada ao objetivo têm 5.

### 5.4 Integração GameMaker–API

Use o mesmo Runner e o mesmo arquivo `.win` da seção anterior:

```powershell
& $python -B Backend/tests/run_progress_integration.py --runner $runner --game $game
```

O executor inicia uma API simulada em uma porta temporária de `127.0.0.1`. Ele confere as requisições de leitura e gravação e confirma pelo log que o jogo processou as respostas. A execução usa dados fictícios e dispensa credenciais. O relatório deve indicar **2 testes aprovados**.

### 5.5 Resultados verificados

| Suíte | Resultado |
|---|---:|
| Backend | 20 testes aprovados |
| GameMaker | 23 verificações aprovadas |
| Integração GameMaker–API simulada | 2 testes aprovados |
| Cobertura combinada de `Backend/app/main.py` medida no fechamento da T52 | 81,05% |

## 6. Referência de configuração

### 6.1 Acessar o Supabase e localizar as credenciais

1. Acesse https://supabase.com/dashboard.
2. Entre com sua conta autorizada.
3. Localize o projeto Move Quest.
4. Abra o projeto.

#### Obter a URL e a chave pública

No painel do projeto:

1. Acesse **Project Settings**.
2. Entre em **API Keys**.
3. Localize **Project URL**.
4. Copie o endereço.
5. Localize **Publishable Key**.
6. Copie a chave pública.

Esses valores serão utilizados nas variáveis de ambiente do backend.

#### Obter a chave secreta

Ainda em **Project Settings → API Keys**:

1. Localize a seção **Secret Keys**.
2. Identifique a chave utilizada pelo backend.
3. Solicite ao administrador a disponibilização segura dessa credencial, caso sua conta não tenha permissão para acessá-la.

**Importante:** a chave secreta não deve ser compartilhada pelo GitHub, incluída no código-fonte ou enviada ao GameMaker. Ela deve ser disponibilizada somente aos desenvolvedores autorizados que realmente precisam executar o backend localmente.

### 6.2 Consultar a configuração do Google OAuth

O Google OAuth já está configurado no projeto Supabase.

O desenvolvedor não precisa criar outro aplicativo OAuth nem gerar novas credenciais para executar o projeto.

Caso precise consultar as configurações:

1. Acesse https://console.cloud.google.com/.
2. Entre no projeto Google Cloud do Move Quest.
3. Acesse Google Auth Platform.
4. Consulte a seção Clients para visualizar o cliente OAuth cadastrado, conforme suas permissões.

As credenciais Client ID e Client Secret são administradas pelo responsável pelo projeto e já estão cadastradas no Supabase.

#### Usuários de teste

Se o aplicativo Google estiver em modo Testing:

1. Acesse Google Auth Platform → Audience.
2. Verifique se o e-mail do desenvolvedor está cadastrado em Test users.
3. Caso não esteja, solicite ao administrador que o adicione.

Sem essa autorização, o login poderá ser bloqueado pelo Google.

### 6.3 Criar as tabelas de progresso

O progresso do jogador (última fase e fases concluídas) fica no Supabase. Uma única vez:

1. Abra o Supabase → **SQL Editor** → **New query**.
2. Cole o conteúdo de `Backend/sql/progress.sql` e clique em **Run**.

| Tabela | Conteúdo |
|---|---|
| `player_progress` | Última fase (`last_level`) de cada jogador |
| `level_progress` | Status de conclusão de cada fase por jogador |

Endpoints (visíveis em `/docs`):

| Método | Rota | Função |
|---|---|---|
| GET | `/progress/{player_id}` | Retorna `last_level` e `completed_levels` |
| POST | `/progress/complete` | Registra a fase concluída (`player_id`, `level`) e atualiza `last_level` |

Se o jogo tiver mais ou menos de 3 fases, ajuste `TOTAL_LEVELS` no `.env`.

## 7. Problemas comuns

| Problema | Possível solução |
|---|---|
| Erro de conexão com o backend | Verificar se o servidor Python está ativo |
| Erro de credenciais Supabase | Conferir as variáveis do arquivo `.env` |
| Acesso negado pelo Google | Verificar se o e-mail está em Test users |
| Erro de redirect URL | Conferir os endereços autorizados no Supabase |
| Dependência não encontrada | Executar novamente `pip install -r requirements.txt` |
| Porta 8000 ocupada | Verificar se outro processo está utilizando a porta |
