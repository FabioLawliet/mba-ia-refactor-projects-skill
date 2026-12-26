```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.1.1
Dependencies:  flask-cors 5.0.1, sqlite3 (biblioteca padrão)
Domain:        API de E-commerce (produtos, usuários, pedidos, relatório de vendas)
Architecture:  Separação nominal — controllers.py e models.py existem, mas regra,
               validação, SQL e serialização de todos os domínios se misturam neles
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido
Endpoints:     19 routes
================================
```

================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1 + SQLite
Files:   4 analyzed | ~780 lines of code
Date:    2026-12-26

## Summary
CRITICAL: 6 | HIGH: 5 | MEDIUM: 7 | LOW: 4

## Findings

### [CRITICAL] Injeção de SQL (AP-01)
File: models.py:28,47-50,57-61,68,92,109-111,126-129,140,148-151,155,157-161,163-166,174,188,192,220,224,279-281,289-297
Description: Todas as queries com valores são montadas por concatenação. No login, `admin@loja.com' --` como e-mail comenta a checagem de senha.
Impact: Login como administrador sem senha (confirmado em execução: status 200), leitura e alteração de qualquer dado. Nomes legítimos com apóstrofo também quebram o cadastro.
Recommendation: Usar parâmetros `?` em todas as queries, dentro de models por entidade (T-01).

### [CRITICAL] Operações administrativas e debugger sem proteção (AP-06)
File: app.py:8,47-57,59-78,88
Description: `POST /admin/query` executa o SQL enviado no corpo e `POST /admin/reset-db` apaga todas as tabelas, ambos sem autenticação. O servidor sobe com `debug=True` em `0.0.0.0`.
Impact: Qualquer cliente na rede lê ou destrói o banco; o debugger do Werkzeug abre caminho para execução remota de código.
Recommendation: Exigir `X-Admin-Token` vindo do ambiente, fechado por padrão; limitar a query a leitura; desligar debug e usar `127.0.0.1` por padrão (T-06, T-02).

### [CRITICAL] Dados sensíveis nas respostas (AP-04)
File: controllers.py:285-289; models.py:83,99
Description: `GET /health` devolve `secret_key`, `db_path` e `debug`. `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `senha`.
Impact: As senhas de todos os usuários são obtidas com um único GET público.
Recommendation: Serializadores com lista explícita de campos e health check só com status e contagens (T-04).

### [CRITICAL] Senhas em texto puro (AP-05)
File: models.py:105-111,122-129; database.py:75-83
Description: A senha é gravada como recebida e comparada no `WHERE` do login.
Impact: Qualquer vazamento do banco entrega as senhas prontas para uso.
Recommendation: Hash com salt do Werkzeug e conversão das senhas já gravadas (T-05).

### [CRITICAL] Credenciais no código (AP-02)
File: app.py:7; controllers.py:289; database.py:76-78
Description: `SECRET_KEY` literal, repetida na resposta do health check, e contas de seed com senha fixa, inclusive a de administrador.
Impact: Quem lê o repositório pode forjar sessões e entrar com a conta admin em qualquer ambiente que rode o seed.
Recommendation: Ler segredos do ambiente e permitir desligar o seed por configuração (T-02).

### [CRITICAL] God Module (AP-03)
File: models.py:1-314
Description: Um arquivo concentra SQL, regra de negócio, controle de estoque, relatório e serialização de quatro domínios.
Impact: Nada é testável em isolamento e uma mudança em pedidos pode afetar usuários.
Recommendation: Separar em um model por entidade, services para pedido e relatório, e serializadores na camada de view (T-03).

### [HIGH] Regra de negócio e acesso a dados na camada errada (AP-07)
File: models.py:256-262; controllers.py:208-210,247-250,264-274; app.py:47-78
Description: A política de desconto está na consulta do relatório, o disparo de notificações está no controller, e o health check e as rotas admin executam SQL diretamente.
Impact: Regras não reutilizáveis e só testáveis por HTTP.
Recommendation: Mover para services e deixar o controller só com o fluxo (T-07).

### [HIGH] Conexão global compartilhada (AP-08)
File: database.py:4-10
Description: Uma única conexão SQLite global, com `check_same_thread=False`, atende todas as threads.
Impact: Uma requisição pode confirmar ou desfazer a transação de outra.
Recommendation: Uma conexão por requisição via `flask.g`, fechada no teardown (T-08).

### [HIGH] Pedido sem transação nem invariante de estoque (AP-09)
File: models.py:133-169
Description: O estoque é verificado em um laço e baixado em outro, sem rollback em caso de erro. O mesmo produto repetido no pedido passa pela checagem duas vezes.
Impact: Estoque negativo (confirmado em execução) e pedidos parciais pendentes na conexão global.
Recommendation: `UPDATE ... WHERE estoque >= ?` dentro de uma transação única (T-09).

### [HIGH] Sucesso informado sem verificar o resultado (AP-10)
File: controllers.py:245-252; models.py:275-283
Description: Atualizar o status de um pedido inexistente responde 200 "Status atualizado" e dispara notificação.
Impact: O cliente acredita em uma operação que não aconteceu.
Recommendation: Conferir as linhas afetadas e responder 404 (T-10).

### [HIGH] Autenticação sem efeito (AP-11)
File: controllers.py:167-183; app.py:11-28
Description: O login não gera sessão nem token e nenhuma rota exige identidade; dados de usuários e pedidos são públicos.
Impact: Qualquer cliente lê dados pessoais e altera pedidos de terceiros.
Recommendation: Definir com os consumidores da API um esquema de autenticação. Muda o contrato de todas as rotas, por isso não é aplicado automaticamente (T-06).

### [MEDIUM] Queries N+1 e agregação repetida (AP-12)
File: models.py:154-156,187-199,219-231,239-254
Description: Cada pedido dispara uma query de itens e cada item dispara outra de produto; o relatório usa cinco consultas sobre a mesma tabela.
Impact: Listar 100 pedidos com 3 itens gera 401 queries.
Recommendation: `LEFT JOIN` agrupado em memória e uma única agregação com `SUM(CASE ...)` (T-11).

### [MEDIUM] Integridade incompleta entre pedidos e produtos (AP-09)
File: controllers.py:249-250; models.py:65-70; database.py:36-53
Description: Cancelar um pedido só imprime "Devolver estoque", sem devolver. As tabelas não têm chave estrangeira e um produto já vendido pode ser excluído.
Impact: O estoque fica menor que o real e pedidos antigos passam a mostrar "Desconhecido".
Recommendation: Definir a regra de devolução e bloquear ou arquivar produtos vendidos (T-09). É decisão de produto, por isso não é aplicado automaticamente.

### [MEDIUM] Código duplicado (AP-13)
File: models.py:12-21,31-40,304-313,79-86,95-102,177-200,209-232; controllers.py:28-50,72-90
Description: O mapeamento de produto aparece três vezes, o de usuário e o de pedido duas, e a validação de produto é copiada entre criar e atualizar.
Impact: As cópias já divergiram: a atualização não valida o tamanho do nome nem a categoria.
Recommendation: Um serializador por entidade e um validador único (T-12).

### [MEDIUM] Validação ausente ou inconsistente (AP-14)
File: controllers.py:43-46,87-92,118-121,157-160,195-203,239-240; models.py:294-297
Description: Tipos não são verificados, `float()` recebe query string sem tratamento, e quantidade negativa, usuário inexistente e e-mail repetido são aceitos. O filtro `preco_max=0` é ignorado.
Impact: Erros 500 por falha do cliente; quantidade negativa aumenta o estoque e gera total negativo (confirmado em execução).
Recommendation: Validadores que conferem tipo antes do valor e respondem 4xx (T-12).

### [MEDIUM] Tratamento de erros repetido e com vazamento (AP-15)
File: controllers.py:10-12,21-22,60-62,95-96,108-109,125-126,133-134,143-144,164-165,185-186,218-220,226-227,234-235,254-255,261-262,291-292; app.py:77-78
Description: O mesmo `try/except Exception` em todos os handlers devolve `str(e)` ao cliente.
Impact: Expõe detalhes de SQL e transforma erros do cliente em 500.
Recommendation: Exceções de domínio e um error handler central (T-10).

### [MEDIUM] Configuração fixa e CORS aberto (AP-17)
File: app.py:8-9,88; database.py:5
Description: CORS para qualquer origem, e debug, host, porta e caminho do banco fixos no código.
Impact: Todos os ambientes rodam com a mesma configuração permissiva.
Recommendation: Módulo de configuração lido do ambiente (T-02).

### [MEDIUM] Dependências com vulnerabilidades (AP-22)
File: requirements.txt:1-2
Description: `pip-audit` aponta 4 alertas: 1 no `flask` 3.1.1 (corrigido na 3.1.3) e 3 no `flask-cors` 5.0.1 (corrigidos na 6.0.0).
Impact: Falhas públicas e conhecidas nas bibliotecas que atendem todas as rotas.
Recommendation: Atualizar o Flask já; avaliar o `flask-cors` 6 à parte, por ser versão major (T-13).

### [LOW] Valores mágicos (AP-18)
File: controllers.py:47-52,242; models.py:257-262
Description: Limites de nome, categorias, status e faixas de desconto literais no meio da lógica.
Impact: O significado se perde e a mudança exige caçar ocorrências.
Recommendation: Constantes nomeadas junto do domínio (T-14).

### [LOW] Nomes ruins (AP-19)
File: controllers.py:14,56,64,98,136,160; models.py:24,54,65,89,187,191,219,223
Description: `id` sobrescreve a função nativa; `cursor2` e `cursor3` não dizem o que percorrem.
Impact: Leitura mais lenta e risco de confusão.
Recommendation: `produto_id`, `usuario_id` e nomes pelo conteúdo (T-14).

### [LOW] Imports sem uso (AP-20)
File: models.py:2; database.py:2
Description: `sqlite3` em models.py e `os` em database.py nunca são usados.
Impact: Ruído e dependência aparente que não existe.
Recommendation: Remover (T-14).

### [LOW] `print` como log (AP-21)
File: app.py:56,83-86; controllers.py:8,11,57,61,106,161,179,182,208-210,219,248,250
Description: Eventos e erros vão para a saída padrão, sem nível, incluindo o e-mail de quem tenta entrar.
Impact: Sem filtro por severidade e com dado pessoal no log.
Recommendation: `logging`, registrando identificadores em vez de dados pessoais (T-14).

## Deprecated APIs
| File | API | Status | Replacement |
|------|-----|--------|-------------|
| — | Nenhuma encontrada | — | — |

Verification: aplicação original executada com `python -W default` (Python 3.14) durante as requisições de `validation/project-1`, que cobrem as 19 rotas, sem nenhum `DeprecationWarning`; busca textual pela tabela do catálogo sem ocorrências.

## Proposed Changes
Target structure: `app.py` (entrada) + `src/{config,database,models,services,controllers,views,middlewares}`

Contract changes: `/usuarios*` sem `senha`; `/health` sem configuração interna; `/admin/*` exige `X-Admin-Token` e a query passa a ser somente leitura; entradas inválidas que geravam 500 ou dado corrompido passam a responder 4xx; a atualização de produto segue as mesmas regras da criação; o servidor escuta em `127.0.0.1` por padrão.

Not applied automatically: autenticação nas rotas de negócio (AP-11), pois quebraria os clientes atuais; devolução de estoque e exclusão de produtos vendidos (AP-09); `preco_max=0` (AP-14); `flask-cors` 6 (AP-22).

================================
Total: 22 findings
================================
