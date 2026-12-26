```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1, flask-cors 4.0.0
               (marshmallow, requests e python-dotenv declarados, mas não usados)
Domain:        API de Task Manager (tarefas, usuários, categorias, relatórios)
Architecture:  Parcialmente em camadas — há models, routes, services e utils, mas faltam
               controllers e config, e a regra de negócio está nas rotas
Source files:  12 files analyzed (~1.150 lines)
DB tables:     tasks, users, categories
Endpoints:     22 routes
================================
```

================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 + SQLAlchemy 2 + SQLite
Files:   12 analyzed | ~1.150 lines of code
Date:    2026-12-26

## Summary
CRITICAL: 4 | HIGH: 3 | MEDIUM: 7 | LOW: 4

## Findings

### [CRITICAL] Hash de senha exposto nas respostas (AP-04)
File: models/user.py:21; routes/user_routes.py:33,85,129,209
Description: `User.to_dict()` inclui `password` e é devolvido ao buscar, criar e atualizar usuário e no login.
Impact: Qualquer cliente obtém o hash de qualquer usuário com um GET público.
Recommendation: Serializador com lista explícita de campos na camada de view (T-04).

### [CRITICAL] Senhas com MD5 sem salt (AP-05)
File: models/user.py:29,32
Description: `hashlib.md5` puro para gravar e comparar a senha.
Impact: Somado à exposição do hash, a senha é recuperada em segundos com tabelas prontas.
Recommendation: Hash do Werkzeug, com troca do MD5 no próximo login válido (T-05).

### [CRITICAL] Credenciais no código (AP-02)
File: app.py:13; services/notification_service.py:7-10
Description: `SECRET_KEY` e usuário e senha de SMTP em literais.
Impact: Quem lê o repositório assina sessões e envia e-mails em nome da aplicação.
Recommendation: `config/settings.py` lendo do ambiente (T-02).

### [CRITICAL] Debugger exposto na rede (AP-06)
File: app.py:34
Description: `debug=True` com `host='0.0.0.0'` fixos no código.
Impact: O console do Werkzeug abre caminho para execução remota de código por qualquer máquina da rede.
Recommendation: Debug desligado e `127.0.0.1` como padrão, configuráveis por ambiente (T-06, T-02).

### [HIGH] Regra de negócio nas rotas (AP-07)
File: routes/report_routes.py:13-101,104-155; routes/task_routes.py:12-63,86-154,157-223,274-299; routes/user_routes.py:43-90,93-132,186-211
Description: Sem controllers, cada rota valida, consulta o banco, calcula e monta a resposta; `summary_report` tem quase 90 linhas.
Impact: Regras só testáveis por HTTP e impossíveis de reutilizar.
Recommendation: Criar `controllers/` e mover agregações para `services/report_service.py` (T-07).

### [HIGH] Token de login falso e perfil escolhido pelo cliente (AP-11)
File: routes/user_routes.py:52,71-78,119-122,210
Description: O login devolve `fake-jwt-token-<id>`, nenhuma rota verifica token e qualquer cliente pode se cadastrar como `admin`.
Impact: O token de qualquer usuário é adivinhável e não há controle de acesso.
Recommendation: Token assinado com expiração (T-06). Exigi-lo nas rotas quebra os clientes atuais e fica para decisão do usuário.

### [HIGH] Exceções engolidas (AP-10)
File: routes/task_routes.py:62,137,204,236; routes/user_routes.py:130,149; routes/report_routes.py:186,207,221; utils/helpers.py:46,49,88
Description: `except:` sem tipo captura tudo, inclusive `SystemExit`, e responde mensagem genérica sem registrar a causa.
Impact: Falhas de produção ficam invisíveis.
Recommendation: Exceções específicas e error handler central com log (T-10).

### [MEDIUM] Queries N+1 e agregação em memória (AP-12)
File: routes/task_routes.py:16-57,275-287; routes/user_routes.py:14-22; routes/report_routes.py:19-28,30-43,53-68,161-163
Description: Cada tarefa busca usuário e categoria; cada usuário e categoria conta suas tarefas; status e prioridade usam um `COUNT` por valor.
Impact: `GET /tasks` com 100 tarefas pode disparar 201 queries.
Recommendation: `joinedload` e `GROUP BY` (T-11).

### [MEDIUM] Código duplicado (AP-13)
File: routes/task_routes.py:17-39,71-80,110-114,177-184,283-287; routes/user_routes.py:61,106,162-180; routes/report_routes.py:33-43,132-135; utils/helpers.py:57-108
Description: O cálculo de atraso aparece seis vezes apesar de existir `Task.is_overdue`, e `process_task_data` repete a validação das rotas sem ser chamada.
Impact: Correções ficam pela metade.
Recommendation: Usar o método do model, um serializador e um validador por entidade (T-12).

### [MEDIUM] Validação ausente ou inconsistente (AP-14)
File: routes/task_routes.py:104,113,167,182,261,264; routes/user_routes.py:64,103,115,125; routes/report_routes.py:173-180,196-202
Description: Tipos não são verificados; `priority: "alta"` ou `?priority=abc` geram exceção, e a categoria aceita qualquer valor na atualização.
Impact: Erros 500 por falha do cliente (confirmado em execução).
Recommendation: Validadores que conferem o tipo antes do valor (T-12).

### [MEDIUM] APIs deprecated (AP-16)
File: models/task.py:15-16,52; models/user.py:14; models/category.py:11; routes/task_routes.py:31,42,51,67,72,117,122,158,188,195,215,227,285; routes/user_routes.py:29,94,136,155,172; routes/report_routes.py:35,42,45,71,105,133,192,213; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-67,69-70,74
Description: `datetime.utcnow()`, obsoleto desde o Python 3.12, e `Query.get()` e o restante da interface `Model.query`, legados desde o SQLAlchemy 2.0. Detalhes na seção Deprecated APIs.
Impact: `utcnow()` será removido em versão futura do Python.
Recommendation: `datetime.now(timezone.utc)` centralizado, `db.session.get()` e `select()` (T-13).

### [MEDIUM] Tratamento de erros descentralizado (AP-15)
File: routes/task_routes.py:146-154,217-223,231-238; routes/user_routes.py:80-90,127-132,144-151; routes/report_routes.py:182-188,204-209,217-223
Description: Commit, rollback e resposta de erro repetidos em cada rota de escrita.
Impact: Repetição e risco de esquecer o rollback.
Recommendation: Rollback e resposta no error handler (T-10).

### [MEDIUM] Configuração fixa e CORS aberto (AP-17)
File: app.py:11,15,34
Description: Caminho do banco, porta e CORS para qualquer origem fixos no código; `python-dotenv` está declarado, mas não é usado.
Impact: Mesma configuração em todos os ambientes.
Recommendation: `config/settings.py` (T-02).

### [MEDIUM] Dependências com vulnerabilidades (AP-22)
File: requirements.txt:1,3-6
Description: `pip-audit` aponta 11 alertas: 5 no `flask-cors`, 3 no `requests` e 1 em `flask`, `marshmallow` e `python-dotenv`.
Impact: Falhas públicas e conhecidas, parte delas em pacotes que o projeto nem usa.
Recommendation: Remover o que não é usado e aplicar as versões compatíveis; avaliar o `flask-cors` 6 à parte, por ser versão major (T-13).

### [LOW] Imports e código sem uso (AP-20)
File: services/notification_service.py:4-48; models/task.py:38-48; models/user.py:34-38; app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8; models/task.py:3; utils/helpers.py:3-7,9-116; requirements.txt:4-5
Description: Módulos nunca usados, `NotificationService`, `is_admin`, `validate_status` e `validate_priority` sem nenhum chamador, `utils/helpers.py` importado mas nunca chamado, e `marshmallow` e `requests` declarados sem uso.
Impact: Ruído e superfície de dependências desnecessária. A API aparenta notificar por e-mail, mas não notifica.
Recommendation: Remover o que não tem função e manter o serviço de e-mail com configuração externa, até que se decida integrá-lo (T-14).

### [LOW] Valores mágicos (AP-18)
File: routes/task_routes.py:96,99,110,113; routes/user_routes.py:64,71; routes/report_routes.py:129
Description: Limites, status e perfis literais, embora `utils/helpers.py` já defina constantes para eles.
Impact: Regras divergem quando uma cópia muda.
Recommendation: Constantes junto dos models (T-14).

### [LOW] Nomes e condicionais verbosos (AP-19)
File: routes/report_routes.py:24-28; models/task.py:38-60; models/user.py:34-38; seed.py:16-61
Description: `p1` a `p5`, `u1`, `c1` e cadeias `if/else` que devolvem `True`/`False`.
Impact: Leitura mais lenta.
Recommendation: Nomes pelo significado e retorno direto da expressão (T-14).

### [LOW] `print` como log (AP-21)
File: routes/task_routes.py:149,153,219,234; routes/user_routes.py:83,89,147; services/notification_service.py:21,24; utils/helpers.py:39,41
Description: Eventos e erros vão para a saída padrão, com nome e e-mail de usuários.
Impact: Sem níveis e com dado pessoal no log.
Recommendation: `logging` com identificadores (T-14).

## Deprecated APIs
| File | API | Status | Replacement |
|------|-----|--------|-------------|
| models/task.py:15-16,52; models/user.py:14; models/category.py:11; routes/task_routes.py:31,72,215,285; routes/user_routes.py:172; routes/report_routes.py:35,42,45,71,133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-67,69-70,74 | `datetime.utcnow()` | deprecated desde Python 3.12 | `datetime.now(timezone.utc)` |
| routes/task_routes.py:42,51,67,117,122,158,188,195,227; routes/user_routes.py:29,94,136,155; routes/report_routes.py:105,192,213 | `Model.query.get()` | legacy desde SQLAlchemy 2.0 | `db.session.get(Model, id)` |
| routes/task_routes.py:14,247,275-279,281; routes/user_routes.py:12,35,67,109,140,159,197; routes/report_routes.py:15-17,19-22,24-28,30,46,48,53,56,109,159,163; seed.py:11-13,94-96 | `Model.query` (`filter`, `filter_by`, `all`, `count`, `delete`) | legacy desde SQLAlchemy 2.0 | `select(Model)` com `db.session` |

Verification: aplicação original executada com `python -W default` (Python 3.14), que emitiu `DeprecationWarning` e `LegacyAPIWarning` nesses pontos, mais busca textual.

## Proposed Changes
Target structure: manter `models/`, `routes/` e `services/`; adicionar `config/`, `controllers/`, `views/` e `middlewares/`; separar as rotas de categoria das de relatório; reduzir `utils/`.

Contract changes: usuários sem `password`; `token` do login passa a ser assinado; entradas inválidas que geravam 500 respondem 400; corpo JSON malformado recebe erro em JSON; nome vazio é recusado também na atualização; o servidor escuta em `127.0.0.1` por padrão.

Not applied automatically: exigir o token nas rotas e restringir a criação de administradores (AP-11); `flask-cors` 6 (AP-22).

================================
Total: 18 findings
================================
