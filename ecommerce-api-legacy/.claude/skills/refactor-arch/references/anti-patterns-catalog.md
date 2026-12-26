# Catálogo de anti-patterns (Fase 2)

## Escala de severidade

| Nível | Critério |
|-------|----------|
| **CRITICAL** | Falha grave de segurança ou arquitetura: expõe dados sensíveis, permite execução indevida, impede o funcionamento correto ou viola por completo a separação de responsabilidades |
| **HIGH** | Violação forte de MVC/SOLID que dificulta manutenção e teste, ou falha explorável de impacto mais restrito |
| **MEDIUM** | Padronização, duplicação, validação ausente ou gargalo moderado de performance |
| **LOW** | Legibilidade, nomes, números mágicos, código morto |

A severidade abaixo é a padrão. Ajuste um nível quando o contexto pedir e explique no achado. Na dúvida entre dois níveis, pergunte: "o que acontece se isso for a produção hoje?".

**Como ler:** *Sinais* são pistas a buscar; *Confirme* evita falso positivo; *Playbook* indica a transformação.

---

## CRITICAL

### AP-01 — Injeção (SQL, comando, código)
- **Sinais:** SQL montado com `+`, f-string, `format`, `%` ou template literal; `eval`, `exec`, `os.system`, `child_process.exec` recebendo variável; endpoint que executa SQL vindo do corpo.
- **Confirme:** o valor pode vir de fora? Concatenar constante não é injeção. Um inteiro validado pela rota reduz o risco, mas segue fora do padrão.
- **Impacto:** leitura e alteração de todo o banco, bypass de login.
- **Playbook:** T-01

### AP-02 — Credenciais e segredos no código
- **Sinais:** literais em `SECRET_KEY`, `password`, `dbPass`, `api_key`, `token`; prefixos `pk_live_`, `sk_`, `AKIA`; usuário e senha de SMTP.
- **Confirme:** placeholder em `.env.example` ou teste não conta.
- **Impacto:** quem lê o repositório acessa o serviço; trocar o segredo exige novo deploy.
- **Playbook:** T-02

### AP-03 — God Class / God Module
- **Sinais:** um arquivo ou classe com três ou mais entre: conexão com banco, schema, rotas, validação, regra de negócio, serialização; nomes como `Manager`, `utils`, `models` cobrindo vários domínios.
- **Confirme:** tamanho sozinho não basta; o critério são responsabilidades acumuladas.
- **Impacto:** nada é testável em isolamento e toda mudança afeta tudo.
- **Playbook:** T-03

### AP-04 — Dados sensíveis expostos em respostas ou logs
- **Sinais:** `senha`/`password`/hash em serializadores (`to_dict`, `SELECT *` devolvido direto); segredo em `/health`; log de cartão, token ou senha; rota de debug aberta.
- **Impacto:** vazamento sem necessidade de ataque.
- **Playbook:** T-04

### AP-05 — Senhas sem hash adequado
- **Sinais:** senha gravada em texto puro; comparação no `WHERE`; `md5`, `sha1`, base64 ou função caseira; hash sem salt.
- **Impacto:** um vazamento do banco revela as senhas.
- **Playbook:** T-05

### AP-06 — Operação administrativa ou debug sem proteção
- **Sinais:** rota que apaga ou reinicia o banco, executa SQL ou altera qualquer conta sem autenticação; debugger ativo com bind em `0.0.0.0`.
- **Confirme:** procure middleware ou decorator de autenticação antes de relatar.
- **Impacto:** destruição de dados ou execução remota por qualquer cliente.
- **AP-06 ou AP-11?** Alterar ou apagar dados de terceiros e operações administrativas de escrita: AP-06. Apenas leitura aberta, ou identidade fraca: AP-11.
- **Playbook:** T-06

---

## HIGH

### AP-07 — Regra de negócio na rota ou no controller
- **Sinais:** cálculo, agregação, transição de estado ou acesso direto a sessão/driver do banco dentro do handler; handlers com mais de ~30 linhas.
- **Impacto:** regra não reutilizável e só testável via HTTP.
- **Playbook:** T-07

### AP-08 — Estado global mutável e acoplamento forte
- **Sinais:** conexão global compartilhada entre threads; `let cache = {}` em módulo; `global x`; classe que cria as próprias dependências (`new Database()` no construtor).
- **Confirme:** constante ou objeto de framework inicializado no boot não conta.
- **Impacto:** condições de corrida, vazamento de memória, teste sem isolamento.
- **Playbook:** T-08

### AP-09 — Operação composta sem transação ou integridade
- **Sinais:** vários `INSERT`/`UPDATE` relacionados sem `BEGIN`/rollback; exclusão que deixa órfãos; relação sem chave estrangeira; consultar se um valor único existe e só depois inserir; verificar saldo/estoque e só depois baixar, sem condição no `UPDATE`.
- **Impacto:** dados inconsistentes em falha parcial ou concorrência.
- **Playbook:** T-09

### AP-10 — Erros não tratados ou engolidos
- **Sinais:** excluir ou atualizar registro inexistente e responder sucesso; callback que ignora `err`; exceção em callback assíncrono que derruba o processo; `except:` sem tipo; `catch` vazio; responder sucesso sem conferir o resultado.
- **Impacto:** queda do serviço ou falha silenciosa.
- **Playbook:** T-10

### AP-11 — Autenticação ou autorização ausente/falsa
- **Sinais:** token previsível (`"token-" + id`); login que não gera sessão verificável; cliente define o próprio `role`; rotas com dados pessoais ou financeiros abertas.
- **Confirme:** a proteção pode existir em gateway externo; relate o que o código mostra.
- **Impacto:** personificação e acesso a dados de terceiros.
- **Playbook:** T-06 (token) — exigir login em rotas de negócio muda o contrato e vira pendência

---

## MEDIUM

### AP-12 — Queries N+1 e agregação em memória
- **Sinais:** query dentro de `for`/`forEach`/`map`; lazy loading em laço; carregar a tabela para contar; um `COUNT` por status.
- **Impacto:** o número de queries cresce com os dados.
- **Playbook:** T-11

### AP-13 — Código duplicado
- **Sinais:** mesmo mapeamento linha→objeto, validação ou regra copiada em dois ou mais pontos; função utilitária pronta e ignorada.
- **Impacto:** cópias divergem; correções ficam pela metade.
- **Playbook:** T-12

### AP-14 — Validação de entrada ausente ou inconsistente
- **Sinais:** corpo usado sem checar tipo; `int()`/`float()` de query string sem tratamento; criação valida e atualização não; quantidades negativas aceitas.
- **Impacto:** erro 500 por falha do cliente e dados inválidos gravados.
- **Playbook:** T-12

### AP-15 — Tratamento de erros descentralizado
- **Sinais:** o mesmo `try/except` em todo handler; `str(e)` devolvido ao cliente; formatos de erro diferentes entre rotas.
- **Impacto:** vaza detalhe interno e repete código.
- **Playbook:** T-10

### AP-16 — APIs deprecated
- **Sinais:** veja a [seção própria](#detecção-de-apis-deprecated).
- **Impacto:** quebra em atualização futura; correção de segurança que não chega.
- **Playbook:** T-13

### AP-22 — Dependências com vulnerabilidades conhecidas
- **Sinais:** alertas de `npm audit`, `pip-audit`, `composer audit`, `govulncheck`, `dependabot`; versão fixada muito antiga.
- **Confirme:** diga quantos alertas há, de qual dependência direta vêm e se existe correção sem versão major. Suba para HIGH se a falha for explorável pelas rotas do projeto. Sem a ferramenta disponível, registre que não foi verificado.
- **Impacto:** falhas públicas exploráveis e correções que não chegam ao projeto.
- **Playbook:** T-13

### AP-17 — Middleware ou configuração permissiva
- **Sinais:** CORS liberado para qualquer origem; `debug=True` fixo; host, porta ou caminho do banco fixos no código.
- **Impacto:** mesma configuração insegura em todos os ambientes.
- **Playbook:** T-02

---

## LOW

### AP-18 — Números e strings mágicas
- **Sinais:** limites, percentuais, faixas ou listas de status literais no meio da lógica.
- **Playbook:** T-14

### AP-19 — Nomes ruins
- **Sinais:** variáveis de uma letra fora de laço curto (`u`, `e`, `cc`), abreviações, nome que contradiz o conteúdo, sobrescrever nome nativo (`id`, `type`).
- **Playbook:** T-14

### AP-20 — Código morto e imports sem uso
- **Sinais:** funções nunca chamadas, imports não referenciados, dependência declarada e não importada, valor escrito e nunca lido.
- **Confirme:** busque o nome no projeto inteiro antes de afirmar.
- **Playbook:** T-14

### AP-21 — `print`/`console.log` como log
- **Sinais:** saída padrão usada para eventos e erros, sem nível.
- **Playbook:** T-14

---

## Detecção de APIs deprecated

Três fontes, em ordem de confiança:

1. **O runtime.** Rode a aplicação com avisos ligados e exercite as rotas: `python -W default`, `node --trace-deprecation`, `mvn -Dmaven.compiler.showDeprecation=true`, `go vet`/`staticcheck`.
2. **O gerenciador de pacotes.** `npm install`/`npm outdated`, `pip index versions`, avisos `deprecated` do lockfile.
3. **A tabela abaixo**, por busca textual. É um ponto de partida; considere a versão realmente usada pelo projeto.

| Stack | Obsoleto | Substituto moderno |
|-------|----------|--------------------|
| Python ≥ 3.12 | `datetime.utcnow()`, `utcfromtimestamp()` | `datetime.now(timezone.utc)` |
| Python | `asyncio.get_event_loop()` fora de corrotina | `asyncio.run()` |
| SQLAlchemy ≥ 2.0 | `Model.query.get(id)` | `db.session.get(Model, id)` |
| SQLAlchemy ≥ 2.0 | `Model.query.filter(...)` (legado) | `select(Model).where(...)` |
| Flask ≥ 2.3 | `@app.before_first_request`, `FLASK_ENV` | código na factory, `--debug` |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` |
| Node.js | `url.parse()` | `new URL()` |
| Node.js | `crypto.createCipher()` | `crypto.createCipheriv()` |
| Express ≥ 4.16 | `body-parser` separado | `express.json()` |
| Express 5 | `res.send(status, body)`, `app.del()` | `res.status().send()`, `app.delete()` |
| JavaScript | `String.prototype.substr()` | `slice()` |
| Pacotes npm | `request`, `moment` (manutenção) | `fetch`, `Intl`/`date-fns` |
| Java | `new Date(ano, mês, dia)`, `Thread.stop()` | `java.time`, interrupção cooperativa |
| Go | `ioutil.ReadAll` | `io.ReadAll` |
| PHP | `mysql_query` | PDO |

Relate cada uso com arquivo, linha, versão em que ficou obsoleto e substituto. API apenas *legada*, ainda suportada, também entra, mas diga que é legada. Pacote transitivo marcado como deprecated é informativo: cite na seção, sem criar achado. Se houver vulnerabilidade, use AP-22.
