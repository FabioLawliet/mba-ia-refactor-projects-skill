```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js, CommonJS)
Framework:     Express 4.22.1 (declarado ^4.18.2)
Dependencies:  sqlite3 5.1.7
Domain:        LMS com checkout de cursos (usuários, cursos, matrículas, pagamentos),
               apesar do nome "ecommerce"
Architecture:  Monolítica — AppManager.js reúne banco, rotas e regra de negócio
Source files:  3 files analyzed (~180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs
Endpoints:     3 routes
================================
```

================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express 4 + SQLite (em memória)
Files:   3 analyzed | ~180 lines of code
Date:    2026-12-26

## Summary
CRITICAL: 5 | HIGH: 5 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Cartão e chave de pagamento gravados no log (AP-04)
File: src/AppManager.js:45
Description: Cada checkout imprime o número completo do cartão e a chave do gateway.
Impact: Quem acessa os logs obtém cartões de clientes e a credencial de cobrança; viola o PCI DSS.
Recommendation: Remover o log e registrar apenas identificadores internos (T-04).

### [CRITICAL] Credenciais no código (AP-02)
File: src/utils.js:2-5
Description: Usuário e senha de banco "prod", chave `pk_live_…` do gateway e conta SMTP em literais.
Impact: Qualquer leitor do repositório tem credenciais de produção, que continuam no histórico do Git.
Recommendation: Ler do ambiente em `src/config` e trocar as credenciais expostas (T-02).

### [CRITICAL] Algoritmo de senha caseiro (AP-05)
File: src/utils.js:17-23; src/AppManager.js:18,68
Description: `badCrypto` repete os dois primeiros caracteres do base64 da senha, sem salt. O seed grava a senha em texto puro.
Impact: Senhas que começam com o mesmo caractere e outro próximo geram o mesmo hash; o valor revela o início da senha.
Recommendation: `crypto.scrypt` com salt aleatório (T-05).

### [CRITICAL] God Class (AP-03)
File: src/AppManager.js:4-139
Description: Uma classe abre a conexão, cria o schema, faz o seed, declara as rotas e executa checkout, pagamento e relatório.
Impact: Nenhuma regra pode ser testada sem subir servidor e banco.
Recommendation: Separar em database, models, services, controllers e routes (T-03).

### [CRITICAL] Operações administrativas sem autenticação (AP-06)
File: src/AppManager.js:80,131
Description: `GET /api/admin/financial-report` e `DELETE /api/users/:id` não verificam identidade nem permissão.
Impact: Qualquer cliente vê receita e nomes de alunos ou apaga qualquer conta.
Recommendation: Exigir autenticação de administrador (T-06). Exige definir o esquema com os clientes, por isso não é aplicado automaticamente.

### [HIGH] Exceção em callback derruba o servidor e erros são ignorados (AP-10)
File: src/AppManager.js:46,57,92-93,104,106,131-136
Description: `cc.startsWith` roda dentro de um callback do banco: um cartão enviado como número lança exceção não capturada. Vários callbacks ignoram `err`, e excluir um usuário inexistente responde sucesso.
Impact: Uma única requisição encerra o processo Node para todos (confirmado em execução).
Recommendation: `async/await`, validação de tipos e middleware de erro (T-10).

### [HIGH] Checkout e exclusão sem transação (AP-09)
File: src/AppManager.js:50-63,69-72,131-137
Description: Matrícula, pagamento e auditoria são gravados em passos soltos, o usuário é criado antes de o pagamento ser aprovado e a exclusão deixa matrículas e pagamentos órfãos (a própria mensagem de resposta admite isso).
Impact: Matrícula sem pagamento em caso de falha, contas fantasma de compras recusadas e aluno "Unknown" no relatório.
Recommendation: Cobrar antes e gravar tudo em uma transação; excluir dependentes junto (T-09).

### [HIGH] Regra de negócio nas rotas (AP-07)
File: src/AppManager.js:28-78,80-129
Description: Os handlers aninham até seis níveis de callbacks com consulta, cobrança, matrícula e montagem do relatório.
Impact: Fluxo difícil de seguir, alterar e testar.
Recommendation: `CheckoutService` e `ReportService`, com controllers finos (T-07).

### [HIGH] Estado global mutável e dependências fixas (AP-08)
File: src/utils.js:9-10,12-15; src/AppManager.js:7,59
Description: `globalCache` cresce a cada checkout e nunca é lido; a conexão é criada dentro do construtor.
Impact: Vazamento de memória e impossibilidade de trocar o banco em testes.
Recommendation: Remover o cache e injetar as dependências (T-08).

### [HIGH] Compra em nome de outra pessoa (AP-11)
File: src/AppManager.js:40,66-75
Description: Se o e-mail já existe, a matrícula é feita nessa conta sem conferir a senha enviada.
Impact: Qualquer pessoa registra compras na conta de terceiros.
Recommendation: Conferir a senha ou exigir login. Altera o fluxo de compra dos clientes atuais, por isso não é aplicado automaticamente (T-06).

### [MEDIUM] Queries N+1 (AP-12)
File: src/AppManager.js:83,89-128
Description: O relatório faz uma query por curso e duas por matrícula, coordenadas por contadores manuais. A ordem do resultado depende de qual callback termina primeiro.
Impact: 10 cursos com 100 alunos cada geram 2.011 queries; se a de matrículas falhar, o processo cai; se a de usuários ou pagamentos falhar, a resposta é 200 com dados errados. A mesma consulta devolveu 8 ordenações diferentes em 200 repetições.
Recommendation: Um `LEFT JOIN` agrupado em memória (T-11).

### [MEDIUM] Validação insuficiente e senha padrão (AP-14)
File: src/AppManager.js:29-35,68
Description: Só a presença dos campos é checada, sem tipo. Sem `pwd`, a conta é criada com a senha "123456".
Impact: Erros internos por entrada malformada e contas com senha conhecida.
Recommendation: Validar tipos no controller e usar senha aleatória quando ausente (T-12).

### [MEDIUM] Tratamento de erros descentralizado (AP-15)
File: src/AppManager.js:38,41,51,55,70,84; src/app.js:5-10
Description: Cada callback responde seu próprio erro e não há middleware final; JSON malformado devolve o stack trace do Express.
Impact: Expõe caminhos internos do servidor e espalha a política de erros.
Recommendation: Classe `AppError` e middleware único (T-10).

### [MEDIUM] Dependências com vulnerabilidades (AP-22)
File: package.json:10-11
Description: `npm audit` aponta 15 vulnerabilidades (2 críticas, 9 altas), entre elas `body-parser` e `path-to-regexp` via Express, e o restante via `sqlite3` 5.
Impact: Negação de serviço explorável em produção e correções que não chegam à versão fixada.
Recommendation: `npm audit fix` para o que é compatível; avaliar `sqlite3` 6 separadamente, por ser versão major (T-13).

### [MEDIUM] Configuração fixa (AP-17)
File: src/utils.js:6; src/AppManager.js:7
Description: Porta e banco em memória fixos no código.
Impact: Não há como persistir dados nem mudar a porta sem editar o fonte.
Recommendation: Variáveis de ambiente com os valores atuais como padrão (T-02).

### [LOW] Nomes ruins (AP-19)
File: src/AppManager.js:26,29-33,89,102
Description: `u`, `e`, `p`, `cid`, `cc`, `c`, `enr`, e `self` misturado com `this`.
Impact: Leitura lenta; `e` e `err` se confundem.
Recommendation: Nomes completos por dentro, mantendo os campos externos da API (T-14).

### [LOW] Valores mágicos (AP-18)
File: src/AppManager.js:46,48,108; src/utils.js:19,22
Description: Prefixo "4" para aprovar cartão e status "PAID"/"DENIED" soltos.
Impact: A regra simulada do gateway passa despercebida.
Recommendation: Constantes nomeadas (T-14).

### [LOW] Código morto (AP-20)
File: src/utils.js:2-3,5,10; src/AppManager.js:2
Description: `dbUser`, `dbPass`, `smtpUser` e `totalRevenue` nunca são usados.
Impact: Segredos expostos sem sequer ter função.
Recommendation: Remover (T-14).

### [LOW] `console.log` como log (AP-21)
File: src/app.js:13; src/utils.js:13; src/AppManager.js:45
Description: Saída padrão sem nível para todos os eventos.
Impact: Não dá para separar erro de informação.
Recommendation: `console.info`/`console.error` por nível, sem dados sensíveis (T-14).

## Deprecated APIs
Nenhuma API obsoleta é chamada pelo código do projeto. Pacotes, a título informativo:

| File | API | Status | Replacement |
|------|-----|--------|-------------|
| package.json:11 | `sqlite3` 5 (transitivas `tar` 6, `npmlog`, `gauge`, `prebuild-install`) | pacotes marcados como deprecated no npm | `sqlite3` 6 ou `node:sqlite` |

Verification: `npm ci` (avisos de deprecated), `npm audit` e busca textual pela tabela do catálogo.

## Proposed Changes
Target structure: `src/{config,database,models,services,controllers,routes,middlewares,utils}` + `src/app.js` como composition root

Contract changes: excluir usuário remove também matrículas e pagamentos, e a mensagem reflete isso; excluir usuário inexistente responde 404; cartão não textual responde 400; JSON malformado responde 400 sem stack trace; o servidor escuta em `127.0.0.1` por padrão, e não mais em todas as interfaces.

Not applied automatically: autenticação nas rotas administrativas (AP-06), conferência de senha para e-mail existente (AP-11) e atualização major do `sqlite3` (AP-22).

================================
Total: 19 findings
================================
