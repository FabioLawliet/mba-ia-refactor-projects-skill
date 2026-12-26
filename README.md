# Skill `refactor-arch`: refatoração arquitetural automatizada

Skill para Claude Code que analisa, audita e refatora projetos backend para MVC, validada em três projetos legados (dois em Python/Flask e um em Node.js/Express).

Desafio do MBA em Engenharia de Software com IA da Full Cycle. Enunciado e código original: [devfullcycle/mba-ia-refactor-projects-skill](https://github.com/devfullcycle/mba-ia-refactor-projects-skill).

| Projeto | Achados | Respostas idênticas após refatorar | Mudanças intencionais | Diferenças não declaradas |
|---------|---------|------------------------------------|-----------------------|---------------------------|
| 1. `code-smells-project` | 22 | 54 de 79 | 25 | 0 |
| 2. `ecommerce-api-legacy` | 19 | 13 de 20 | 7 | 0 |
| 3. `task-manager-api` | 18 | 58 de 72 | 14 | 0 |

```
├── <projeto>/.claude/skills/refactor-arch/   a skill (cópia idêntica nos 3 projetos)
├── reports/audit-project-{1,2,3}.md          relatórios da Fase 2
└── validation/                               cenários HTTP, respostas antes/depois e comparações
```

---

## A) Análise Manual

Linhas referentes ao código original (commit `6d1ce62`). Aqui estão os problemas de maior impacto; a lista completa está em [reports/](reports/).

### Projeto 1 — code-smells-project (e-commerce, Flask)

| Severidade | Problema | Onde | Por que importa |
|------------|----------|------|-----------------|
| CRITICAL | SQL montado por concatenação | `models.py:28,47-50,109-111` e outras | O e-mail `admin@loja.com' --` faz login sem senha |
| CRITICAL | Rotas que executam SQL livre e apagam o banco sem autenticação | `app.py:47-57,59-78` | Qualquer cliente controla ou destrói os dados |
| CRITICAL | Senhas em texto puro e devolvidas na API | `models.py:83,99,105-111` | Um GET em `/usuarios` entrega todas as senhas |
| CRITICAL | `SECRET_KEY` no código e exposta no `/health` | `app.py:7`, `controllers.py:289` | O segredo deixa de ser segredo |
| HIGH | Conexão global única entre threads | `database.py:4-10` | Uma requisição interfere na transação de outra |
| HIGH | Pedido sem transação; o estoque pode ficar negativo | `models.py:133-169` | Vende o que não existe |
| MEDIUM | Queries N+1 na listagem de pedidos | `models.py:187-199,219-231` | O custo cresce com pedidos e itens |
| MEDIUM | Validação copiada, já divergente entre criar e atualizar | `controllers.py:28-50,72-90` | A atualização aceita categoria inválida |
| LOW | Faixas de desconto e limites como números mágicos | `models.py:257-262`, `controllers.py:47-52` | A regra comercial fica escondida |
| LOW | `print` no lugar de log, inclusive com e-mails | `controllers.py:161,179,182` | Sem níveis e com dado pessoal na saída |

### Projeto 2 — ecommerce-api-legacy (LMS com checkout, Express)

| Severidade | Problema | Onde | Por que importa |
|------------|----------|------|-----------------|
| CRITICAL | Número do cartão e chave do gateway no log | `src/AppManager.js:45` | Vazamento de dado de pagamento; viola o PCI DSS |
| CRITICAL | Credenciais de produção no código | `src/utils.js:2-5` | Ficam no histórico do Git mesmo se removidas |
| CRITICAL | God Class com banco, rotas e regras | `src/AppManager.js:4-139` | Nada é testável em isolamento |
| CRITICAL | "Criptografia" caseira de senha | `src/utils.js:17-23` | O valor gravado revela o início da senha |
| HIGH | Exceção em callback derruba o servidor | `src/AppManager.js:46` | Um cartão enviado como número tira a API do ar |
| HIGH | Checkout sem transação; exclusão deixa órfãos | `src/AppManager.js:50-63,131-137` | Matrícula sem pagamento e relatório incorreto |
| MEDIUM | N+1 no relatório, com contadores manuais | `src/AppManager.js:83-128` | Lento, e a ordem do resultado varia a cada chamada |
| MEDIUM | Só a presença dos campos é validada; senha padrão "123456" | `src/AppManager.js:35,68` | Conta criada com senha conhecida |
| LOW | Variáveis `u`, `e`, `p`, `cid`, `cc` | `src/AppManager.js:29-33` | Leitura difícil; `e` se confunde com erro |
| LOW | Configurações e `totalRevenue` nunca usados | `src/utils.js:2-3,5,10` | Segredos expostos sem sequer ter função |

### Projeto 3 — task-manager-api (tarefas, Flask em camadas)

| Severidade | Problema | Onde | Por que importa |
|------------|----------|------|-----------------|
| CRITICAL | Hash da senha devolvido pela API | `models/user.py:21` | Exposto em busca, criação, atualização e login |
| CRITICAL | Senhas com MD5 sem salt | `models/user.py:29,32` | Somado ao item acima, a senha sai em segundos |
| CRITICAL | `SECRET_KEY` e senha de SMTP no código | `app.py:13`, `services/notification_service.py:7-10` | Permite forjar sessões e enviar e-mails |
| HIGH | Regra de negócio nas rotas, sem controllers | `routes/report_routes.py:13-101` | As pastas sugerem camadas que não existem de fato |
| HIGH | Token `fake-jwt-token-<id>` | `routes/user_routes.py:210` | Dá para adivinhar o token de qualquer pessoa |
| MEDIUM | N+1 em tarefas, usuários e categorias | `routes/task_routes.py:41-57` | Até 201 queries para 100 tarefas |
| MEDIUM | `datetime.utcnow()` e `Query.get()` obsoletos | `models/task.py:15-16,52` e outras | `utcnow()` será removido do Python |
| MEDIUM | Cálculo de atraso repetido seis vezes | `routes/task_routes.py:30-39,71-80` e outras | `Task.is_overdue()` já existia e era ignorado |
| LOW | Imports e utilitários sem uso | `routes/task_routes.py:7`, `utils/helpers.py:3-7` | Ruído que esconde o que importa |
| LOW | Status e limites literais, apesar das constantes prontas | `routes/task_routes.py:96-113` | Cópias divergem com o tempo |

---

## B) Construção da Skill

### Estrutura

```
refactor-arch/
├── SKILL.md                          processo: fases, regras, pausa e formatos de saída
├── references/
│   ├── project-analysis.md           Fase 1: detecção de stack, banco, domínio e arquitetura
│   ├── anti-patterns-catalog.md      Fase 2: 22 anti-patterns, APIs deprecated e dependências
│   ├── report-template.md            Fase 2: formato do relatório
│   ├── mvc-guidelines.md             Fase 3: camadas, dependências e checklist
│   └── refactoring-playbook.md       Fase 3: 14 transformações com antes/depois
└── scripts/http_snapshot.py          Fase 3: grava e compara respostas HTTP
```

### Decisões de design

- **Processo separado de conhecimento.** O `SKILL.md` diz o que fazer e quando ler cada referência. Assim, cada fase carrega só o que precisa.
- **Pausa explícita.** A Fase 2 manda encerrar o turno após a pergunta `[y/n]` e lista o que não vale como confirmação.
- **Validação por comparação.** "Os endpoints funcionam" é vago. A skill grava as respostas originais antes de editar e repete as mesmas requisições depois. Toda diferença precisa estar declarada com motivo, status e corpo esperados, ou é regressão. O cenário inclui bordas (inteiros gigantes, tipos trocados) e requisições simultâneas.
- **Regra para mudanças de contrato.** Corrigir segurança às vezes muda a resposta. Uma tabela define o que a skill corrige sozinha (senha exposta, SQL livre) e o que só relata (exigir login em rotas de negócio, que quebraria clientes).
- **Ligação entre problema e solução.** Cada anti-pattern (`AP-XX`) aponta a transformação (`T-XX`) que o resolve.

### Anti-patterns do catálogo

São 22: 6 CRITICAL, 5 HIGH, 7 MEDIUM e 4 LOW. Escolhi os que apareceram na análise manual e os generalizei para outras stacks. Cada item traz sinais buscáveis ("query dentro de `for`") e, onde há risco de falso positivo, uma linha *Confirme*. Para APIs deprecated, a fonte principal é o próprio runtime com avisos ligados, porque uma tabela fixa envelhece. Dependências vulneráveis têm item próprio, apoiado em `npm audit`, `pip-audit` e equivalentes.

### Como ficou agnóstica de tecnologia

- As detecções descrevem conceitos, com sinais de várias linguagens; as tabelas cobrem Python, Node, Java, Go, PHP, Ruby e C#.
- Os exemplos do playbook alternam Python e JavaScript, com a instrução de traduzir para a stack do projeto.
- A estrutura alvo se adapta ao ponto de partida: monolitos ganham todas as camadas, projetos organizados mantêm as pastas corretas e frameworks com convenção própria a preservam.
- O validador conversa por HTTP, então serve para qualquer linguagem.

Ela foi testada em Flask e Express. Nas demais stacks citadas, ainda não.

### Desafios

| Desafio | Solução |
|---------|---------|
| O relatório do projeto 2 veio em ordem diferente após refatorar | Repeti a requisição 200 vezes no original e obtive 8 ordens distintas: ele já era instável. A skill ganhou a opção `unordered`, que só pode ser usada com essa prova |
| Trocar o hash impediria o login de quem já tem conta | Projeto 1 converte as senhas no boot; projeto 3 troca o MD5 no primeiro login válido |
| Substituir `utcnow()` pela versão com fuso mudaria o texto das datas | Uma única função normaliza o valor e mantém o formato |
| A refatoração introduziu uma API obsoleta (`Result.tuples()`) | Detectada porque a validação também roda com avisos ligados; corrigida |
| A primeira validação não testava valores extremos, e `/produtos/<número gigante>` passou de 404 para 500 | Erro corrigido; a skill passou a exigir bordas no cenário |
| Checar o e-mail antes de inserir não impedia duplicados em cadastros simultâneos | A checagem passou para dentro da escrita; a skill ganhou o passo `concurrent` |
| O comparador conferia só o status das mudanças intencionais | Agora confere também o corpo esperado |
| Dependências vulneráveis não se encaixavam em nenhum anti-pattern | Criado o AP-22, apoiado em `npm audit` e `pip-audit` |

A skill passou por duas iterações: depois da primeira, foi ajustada e reaplicada aos três projetos.

---

## C) Resultados

### Achados por severidade

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Resolvidos |
|---------|----------|------|--------|-----|-------|------------|
| [1](reports/audit-project-1.md) | 6 | 5 | 7 | 4 | 22 | 16 + 4 parciais |
| [2](reports/audit-project-2.md) | 5 | 5 | 5 | 4 | 19 | 16 + 1 parcial |
| [3](reports/audit-project-3.md) | 4 | 3 | 7 | 4 | 18 | 15 + 3 parciais |

**Achados não resolvidos ou parciais.** A skill não aplica sozinha o que quebraria clientes, exige versão major ou depende de regra de negócio:

| Projeto | O que permanece |
|---------|-----------------|
| 1 | Rotas de negócio sem autenticação (AP-11); cancelamento não devolve estoque e produto vendido pode ser excluído (AP-09); `preco_max=0` ignorado (AP-14); contas de exemplo com senha conhecida no seed, que `SEED_DATABASE=false` desliga (AP-02) |
| 2 | Rotas administrativas abertas (AP-06); checkout com e-mail existente não confere a senha (AP-11); 7 dos 15 alertas do `npm audit`, que dependem do `sqlite3` 6 (AP-22) |
| 3 | Token assinado, mas não exigido nas rotas, e cadastro livre como `admin` (AP-11) |
| 1 e 3 | CORS configurável, mas aberto por padrão (AP-17); 3 alertas que dependem do `flask-cors` 6 (AP-22) |

As respostas que mudaram de propósito, com o motivo de cada uma, estão em `validation/project-N/compare.txt`. Além delas, os servidores passaram a escutar em `127.0.0.1` por padrão, configurável por `HOST`.

### Estrutura antes e depois

**Projeto 1**
```
antes                      depois
app.py                     app.py                  entrada
controllers.py             src/app.py              composition root
models.py                  src/config/             settings
database.py                src/database/           connection, schema, seed
                           src/models/             produto, usuario, pedido, sistema
                           src/services/           pedido, relatorio, notificacao
                           src/controllers/        produto, usuario, pedido, sistema, validators
                           src/views/              routes, serializers
                           src/middlewares/        auth, error_handler
```

**Projeto 2**
```
antes                      depois
src/app.js                 src/app.js              composition root e entrada
src/AppManager.js          src/config/             index
src/utils.js               src/database/           connection, schema, seed
                           src/models/             user, course, enrollment, payment, auditLog
                           src/services/           checkout, report, user, paymentGateway
                           src/controllers/        checkout, report, user
                           src/routes/             index
                           src/middlewares/        asyncHandler, errorHandler
                           src/utils/              errors, password
```

**Projeto 3**
```
antes                      depois
app.py, database.py        app.py, database.py     composition root; errors.py
models/                    models/                 + consultas e base CRUD
routes/  (com regras)      routes/                 só caminhos; + category, system
services/ (notification)   services/               + report, auth
utils/                     utils/                  só o que é usado
                           config/                 settings
                           controllers/            task, user, category, report, system, validators
                           views/                  serializers
                           middlewares/            error_handler
```

### Checklist de validação

| Item | P1 | P2 | P3 |
|------|----|----|----|
| **Fase 1** | | | |
| Linguagem detectada | ✅ Python | ✅ JavaScript | ✅ Python |
| Framework detectado | ✅ Flask 3.1.1 | ✅ Express 4 | ✅ Flask 3.0.0 |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS com checkout | ✅ Task Manager |
| Número de arquivos confere | ✅ 4 | ✅ 3 | ✅ 12 |
| **Fase 2** | | | |
| Relatório segue o template | ✅ | ✅ | ✅ |
| Arquivo e linhas exatos em cada achado | ✅ | ✅ | ✅ |
| Ordenados de CRITICAL a LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 achados | ✅ 22 | ✅ 19 | ✅ 18 |
| APIs deprecated verificadas | ✅ nenhuma | ✅ pacotes npm | ✅ 2 APIs |
| Pausa antes da Fase 3 | ⚠️ parcial¹ | ⚠️ parcial¹ | ⚠️ parcial¹ |
| **Fase 3** | | | |
| Estrutura MVC | ✅ | ✅ | ✅ |
| Configuração extraída, sem segredos | ✅ | ✅ | ✅ |
| Models abstraem os dados | ✅ | ✅ | ✅ |
| Views/Routes separadas | ✅ | ✅ | ✅ |
| Controllers concentram o fluxo | ✅ | ✅ | ✅ |
| Erros centralizados | ✅ | ✅ | ✅ |
| Entry point claro | ✅ | ✅ | ✅ |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ | ✅ | ✅ |

¹ Em um teste sobre o código original, o agente seguiu a skill e parou antes da Fase 3 nos três projetos. A resposta interativa ao `[y/n]` não foi testada. As execuções foram feitas no aplicativo desktop do Claude Code, seguindo o `SKILL.md`, e não pelo comando `claude "/refactor-arch"`.

### Evidências de execução

Boot das três aplicações refatoradas durante a validação, em portas alternativas para rodarem juntas:

```
# Projeto 1
 * Serving Flask app 'src.app'
 * Debug mode: off
 * Running on http://127.0.0.1:5002
# Projeto 2
LMS API rodando em http://127.0.0.1:3002
# Projeto 3
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5003
```

Trechos de [validation/](validation/) (completos em `project-N/compare.txt`):

```
# Projeto 1
INTENCIONAL  POST   /login  [login SQL Injection]  200 -> 401  (bypass de autenticação por SQL Injection corrigido)
IGUAL        POST   /pedidos  [criar pedido]  201
Iguais: 54 | Mudanças intencionais: 25 | Diferenças não declaradas: 0

# Projeto 2
IGUAL        POST   /api/checkout  [checkout sucesso (api.http)]  200
INTENCIONAL  POST   /api/checkout  [checkout com cartao numerico]  None -> 400  (antes uma exceção em callback derrubava o processo Node)
Iguais: 13 | Mudanças intencionais: 7 | Diferenças não declaradas: 0

# Projeto 3
IGUAL        GET    /reports/summary  [relatorio geral]  200
Iguais: 58 | Mudanças intencionais: 14 | Diferenças não declaradas: 0
```

Verificações adicionais, fora do cenário HTTP:

| Verificação | Resultado |
|-------------|-----------|
| P1: 20 compras simultâneas de um produto com estoque 8 | 8 aprovadas, 12 recusadas, estoque final 0 |
| P1: banco criado pela versão antiga | senhas convertidas para scrypt e login funcionando |
| P1 e P3: 20 cadastros simultâneos com o mesmo e-mail | 1 criado, 19 recusados com 409 |
| P2: 100 checkouts e 400 relatórios, 50 por vez, 3 rodadas | nenhum relatório com matrícula sem pagamento |
| P2: 20 checkouts simultâneos com 10 e-mails | 20 matrículas únicas, 10 usuários, receita correta |
| P3: conta antiga com MD5 | login funciona e o hash é trocado |
| P3: edição sem valor novo | `updated_at` muda |
| P3: queries em `/tasks`, `/users` e `/categories` | 1 em cada |

### Comportamento em stacks diferentes

- **Monolitos (P1 e P2)** pediram a estrutura completa. No P1, os nomes `models.py` e `controllers.py` enganavam: a separação era só nominal.
- **Projeto em camadas (P3)** pediu o contrário: manter as pastas, criar controllers e config e esvaziar as rotas. Os achados mais graves eram de segurança, não de estrutura.
- **Node.js** trouxe problemas que não apareceram no Flask: exceção em callback que derruba o processo e concorrência em uma conexão única, resolvida com uma fila de transações.
- **APIs deprecated** só apareceram no código do P3. No P2, o problema estava nas dependências.

---

## D) Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado
- Python 3.10+ e Node.js 18+

### Rodar a skill nos projetos originais

Os projetos deste branch já estão refatorados. Para ver a skill em ação, recupere o código original em outra pasta e copie a skill (comandos para Bash ou Git Bash):

```bash
git worktree add ../projetos-originais 6d1ce62
for p in code-smells-project ecommerce-api-legacy task-manager-api; do
  mkdir -p ../projetos-originais/$p/.claude/skills
  cp -r code-smells-project/.claude/skills/refactor-arch ../projetos-originais/$p/.claude/skills/
done
```

Em cada projeto, invoque a skill e responda à pergunta da Fase 2:

```bash
cd ../projetos-originais/code-smells-project    # ou ecommerce-api-legacy, task-manager-api
claude "/refactor-arch"
```

Para usar em outro projeto, copie a pasta `refactor-arch` para `.claude/skills/` dele.

### Rodar as aplicações refatoradas

```bash
cd code-smells-project && pip install -r requirements.txt && python app.py                        # porta 5000
cd ecommerce-api-legacy && npm install && npm start                                               # porta 3000
cd task-manager-api && pip install -r requirements.txt && python seed.py && python app.py         # porta 5000
```

Use um ambiente virtual por projeto Python, pois as versões das bibliotecas diferem. As variáveis estão no `.env.example` de cada projeto.

### Validar a refatoração

Com as dependências instaladas e a porta livre, a partir da raiz do repositório (exemplo com o projeto 1, que precisa de um `loja.db` novo):

```bash
export ADMIN_TOKEN=token-de-teste
SNAP=code-smells-project/.claude/skills/refactor-arch/scripts/http_snapshot.py
python $SNAP capture --scenario validation/project-1/scenario.json --out depois.json \
  --base-url http://127.0.0.1:5000 --start "python app.py" --cwd code-smells-project
python $SNAP compare --scenario validation/project-1/scenario.json validation/project-1/before.json depois.json
```

O comando `compare` termina com código 0 quando não há diferença não declarada. No projeto 3, rode `python seed.py` antes da captura; no projeto 2, use a porta 3000 e `--start "npm start"`.

Para conferir contagens, ordem e linhas de um relatório, use outra cópia limpa do original, já que a skill altera a primeira:

```bash
git worktree add ../originais-limpos 6d1ce62
python validation/check_report.py reports/audit-project-1.md ../originais-limpos/code-smells-project
```
