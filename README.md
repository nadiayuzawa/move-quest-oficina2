<h1 align="center">🎮 Move Quest 🎮</h1> 

> **[Jogar Move Quest na Web](https://move-quest-oficina2.onrender.com/jogo/)**

## 1. Visão geral

O projeto foi desenvolvido para a disciplina **Oficina de Integração 2**, em parceria com o projeto de extensão **ELLP — Ensino Lúdico de Lógica e Programação**.

**Proposta original:** Desenvolver uma ferramenta visual que permita programar os movimentos de um pequeno personagem pela tela, utilizando comandos básicos de movimentação: frente, trás, direita e esquerda. O controle poderia ser realizado por meio de botões na tela ou pelas setas do teclado.

**Proposta adaptada:** A proposta consiste no desenvolvimento do Move Quest, um jogo educativo no qual o jogador deve elaborar uma sequência de comandos para movimentar um personagem por um tabuleiro, superar desafios e alcançar um objetivo. Dessa forma, o jogo busca estimular o raciocínio lógico e o pensamento computacional por meio de uma experiência lúdica e interativa.

Este documento tem como objetivo orientar os desenvolvedores na configuração e execução do ambiente do Move Quest, apresentando os procedimentos necessários para acessar o projeto, configurar as credenciais e executar o backend responsável pela autenticação de usuários por meio do Google. Além disso, busca documentar o planejamento, a estrutura e os aspectos técnicos envolvidos no desenvolvimento do projeto.

- **Backend** — Python + FastAPI
- **Autenticação** — Google OAuth + Supabase Auth
- **Banco de dados** — Supabase PostgreSQL
- **Cliente** — GameMaker (Windows e HTML5)

###  Sobre o jogo

O jogo é composto por um tabuleiro dividido em células. Em cada fase, o personagem inicia em uma determinada posição e deverá chegar até um objetivo localizado em outro ponto do mapa.

Para movimentar o personagem, o jogador poderá inserir quatro tipos de comandos:

- ⬆️ Cima
- ⬇️ Baixo
- ⬅️ Esquerda
- ➡️ Direita

Os comandos escolhidos serão adicionados a uma sequência. Depois de finalizar a programação, o jogador poderá pressionar ▶️ (**Play**) para que o personagem execute os movimentos na ordem definida.

A proposta inicial prevê **três fases**, com aumento gradual de dificuldade:

- **Fase 1:** introdução à mecânica e movimentação básica;
- **Fase 2:** inclusão de obstáculos;
- **Fase 3:** aumento da quantidade de obstáculos e da complexidade do caminho.

O objetivo é estimular o raciocínio lógico e trabalhar conceitos introdutórios de lógica de programação de forma lúdica.

## 2. Pré-requisitos e acessos

Para executar o projeto localmente, o desenvolvedor precisa ter acesso a:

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

Em `/jogo/`, o HTML5 usa a mesma origem para chamar a API. Para testar com **Executar (F5)** no alvo HTML5 do GameMaker, mantenha o backend em `http://127.0.0.1:8000` e use a prévia padrão em `http://127.0.0.1:51264`. No `Backend/.env` local, configure `CORS_ALLOWED_ORIGINS=http://127.0.0.1:51264` e reinicie o backend se a variável tiver mudado.

## 5. Execução dos testes automatizados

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
| Cobertura combinada de `Backend/app/main.py` medida no fechamento | 81,05% |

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

## 8. Planejamento

Esta seção reúne os principais artefatos da etapa de planejamento do projeto.

### 8.1 Requisitos funcionais

| ID | Descrição | Prioridade |
| :--- | :--- | :--- |
| RF01 | Permitir o cadastro e a autenticação de usuários por meio de uma conta Google. | Essencial  |
| RF02 | Permitir que o usuário encerre sua sessão por meio da funcionalidade de logout. | Importante |
| RF03 | Identificar unicamente cada usuário autenticado e associar seus dados e progresso à sua identificação. | Essencial  |
| RF04 | Impedir que usuários não autenticados acessem as funcionalidades restritas do jogo. | Importante |
| RF05 | Permitir que o usuário acesse e execute o jogo por meio de um navegador web. | Desejável  |
| RF06 | Permitir inserir, visualizar e limpar comandos de movimento na sequência de programação. | Essencial  |
| RF07 | Permitir iniciar a execução da sequência de comandos por meio do botão Play. | Essencial  |
| RF08 | Movimentar o personagem bloco a bloco, conforme a sequência de comandos definida pelo usuário. | Essencial  |
| RF09 | Interromper a execução da sequência quando o personagem colidir com obstáculos ou sair dos limites do mapa. | Essencial  |
| RF10 | Identificar e notificar o usuário quando ocorrer uma vitória ou derrota durante a fase. | Desejável  |
| RF11 | Permitir reiniciar a fase quando o personagem não alcançar o objetivo. | Importante |
| RF12 | Avançar para a próxima fase quando o personagem alcançar o objetivo da fase atual. | Desejável  |
| RF13 | Registrar e atualizar individualmente o progresso do usuário, incluindo a fase atual e o status de conclusão das fases. | Importante |
| RF14 | Recuperar o progresso do usuário após a autenticação, permitindo retomar a última fase não concluída. | Essencial  |
| RF15 | Desbloquear a próxima fase somente após a conclusão da fase anterior. | Importante |
| RF16 | Garantir que os dados e o progresso de cada usuário sejam mantidos de forma independente dos demais usuários. | Essencial  |

### 8.2 Diagrama de casos de uso

O diagrama abaixo representa as principais ações disponíveis ao usuário no sistema, incluindo autenticação e interação com a sequência de movimentos.

<img alt="arquitetura de caso de uso" src="./views/assets/diagrama-caso-de-uso.jpeg" />

Entre as principais ações do usuário estão:

- cadastrar-se;
- realizar login;
- realizar logout;
- inserir movimentos na sequência;
- remover movimentos da sequência;
- limpar a sequência;
- executar os movimentos.

### 8.3 Diagrama de classes

O diagrama de classes apresenta as principais entidades inicialmente identificadas para o sistema:

- **Usuário**
- **Fase**
- **Personagem**
- **Tabuleiro**
- **Sequência de Comandos**

<img alt="diagrama de classes" src="./views/assets/diagrama-classes.jpeg" />

A modelagem poderá ser refinada ao longo do desenvolvimento conforme os requisitos e decisões de implementação forem validados.

### 8.4 Arquitetura de alto nível

<img alt="arquitetura de alto nivel" src="./views/assets/arquitetura-alto-nivel.png" />

### 8.5 Tecnologias

A tabela apresenta as tecnologias usadas na implementação. No planejamento inicial, o Trello foi indicado para gerenciamento de tarefas e parte da pilha ainda estava em definição.

| Categoria | Tecnologia |
|---|---|
| Jogo e interface | GameMaker e GML, com alvos Windows e HTML5 |
| Backend | Python, FastAPI e Uvicorn |
| Banco de dados | PostgreSQL no Supabase |
| Autenticação | Google OAuth com Supabase Auth |
| Testes automatizados | `unittest`, `coverage.py` e suítes GML, conforme a seção 5 |
| Versionamento | Git e GitHub |
| Gerenciamento de tarefas | GitHub Projects |
| Hospedagem Web | Render |

### 8.6 Quadro Kanban

A equipe acompanha as tarefas no quadro Kanban [move-quest-project](https://github.com/users/nadiayuzawa/projects/4), disponível na aba **Projects** do repositório. Os cartões são vinculados às issues correspondentes. Assim, a equipe pode acompanhar o status de cada tarefa no quadro e abrir a issue pelo cartão para consultar a descrição e o histórico da entrega.

## 9. Cronograma

| Semana            | Atividades                                                                                                                                                                         |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **08/09 a 14/09** | Reuniões entre os integrantes do grupo para análise das propostas disponíveis, definição inicial da ideia e levantamento de requisitos.                                            |
| **15/09 a 21/09** | Reunião com o professor no dia **15/09** para apresentação e discussão da proposta. Continuação das reuniões do grupo para refinamento da ideia e dos requisitos.                  |
| **22/09 a 28/09** | Finalização do planejamento: requisitos funcionais, arquitetura, tecnologias, estratégia de testes, organização do GitHub/Kanban e cronograma. **Entrega do Planejamento: 28/09.** |
| **29/09 a 05/10** | Configuração inicial do projeto e desenvolvimento da estrutura básica do jogo.                                                                                                     |
| **06/10 a 12/10** | Desenvolvimento da sequência de comandos e da lógica principal de movimentação.                                                                                                    |
| **13/10 a 16/10** | Integração das funcionalidades, implementação da primeira fase, testes e correções. **Entrega da Sprint 1: 16/10.**                                                                |
| **17/10 a 23/10** | Implementação de obstáculos e ajustes apontados após a Sprint 1.                                                                                                                   |
| **24/10 a 30/10** | Desenvolvimento e testes da segunda fase.                                                                                                                                          |
| **31/10 a 06/11** | Desenvolvimento e testes da terceira fase.                                                                                                                                         |
| **07/11 a 13/11** | Desenvolvimento e integração das funcionalidades de usuário, autenticação e persistência.                                                                                          |
| **14/11 a 20/11** | Melhorias na interface e integração geral das funcionalidades.                                                                                                                     |
| **21/11 a 27/11** | Testes automatizados, análise de cobertura, correção de bugs e ajustes finais.                                                                                                     |
| **28/11 a 30/11** | Revisão final, documentação e preparação da apresentação. **Entrega da Sprint 2: 30/11.**                                                                                          |

## 10. Equipe

| Integrante                         | RA      |
| ---------------------------------- | ------- |
| Augusto Thiago dos Santos Laureano | 2565781 |
| Beatriz Milanezi Lopes             | 2588420 |
| Jefferson Lima Silva               | 2601419 |
| Nádia Akemi Yuzawa                 | 2576279 |
| Vitor Akio Suguimoto Kaneko        | 2576350 |
