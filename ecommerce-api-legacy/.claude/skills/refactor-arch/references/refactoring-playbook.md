# Playbook de refatoração (Fase 3)

Cada transformação traz antes/depois em uma linguagem. Os exemplos alternam Python e JavaScript para mostrar a ideia; aplique o equivalente na stack do projeto.

| ID | Transformação | Resolve |
|----|---------------|---------|
| T-01 | Concatenação → query parametrizada | AP-01 |
| T-02 | Literal → configuração por ambiente | AP-02, AP-17 |
| T-03 | God Class → camadas por domínio | AP-03 |
| T-04 | Registro cru → serializador explícito | AP-04 |
| T-05 | Senha fraca → hash com salt | AP-05 |
| T-06 | Rota aberta/token falso → credencial verificável | AP-06, AP-11 |
| T-07 | Handler gordo → controller + model/service | AP-07 |
| T-08 | Estado global → dependência injetada | AP-08 |
| T-09 | Escritas soltas → transação com invariante | AP-09 |
| T-10 | try/catch repetido → middleware de erro | AP-10, AP-15 |
| T-11 | N+1 → JOIN, eager loading ou agregação | AP-12 |
| T-12 | Validação copiada → validador único | AP-13, AP-14 |
| T-13 | API ou dependência obsoleta → versão atual | AP-16, AP-22 |
| T-14 | Limpeza de legibilidade | AP-18 a AP-21 |

---

## T-01 — Query parametrizada

```python
# antes
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")

# depois
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
```

Filtros opcionais: acumule condições fixas e parâmetros separadamente.

```python
condicoes, parametros = [], []
if categoria:
    condicoes.append("categoria = ?")
    parametros.append(categoria)
sql = "SELECT * FROM produtos" + (" WHERE " + " AND ".join(condicoes) if condicoes else "")
```

Nome de coluna ou direção de ordenação não aceita parâmetro: use lista de valores permitidos.

## T-02 — Configuração por ambiente

```javascript
// antes
const config = { paymentGatewayKey: "pk_live_...", port: 3000 };

// depois: config/index.js
module.exports = {
  port: Number(process.env.PORT) || 3000,
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY,
};
```

Crie `.env.example`. Avise o usuário de que um segredo que já esteve no Git precisa ser **trocado**: removê-lo do código não o apaga do histórico.

## T-03 — God Class para camadas

```javascript
// antes
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  initDb() { /* CREATE TABLE ... */ }
  setupRoutes(app) { app.post('/api/checkout', (req, res) => { /* SQL + regra + resposta */ }); }
}

// depois
const db = await createDatabase(config.databasePath);      // database/
const users = new UserModel(db);                           // models/
const checkout = new CheckoutService({ db, users, ... });  // services/
const controller = new CheckoutController(checkout);       // controllers/
app.use('/api', checkoutRoutes(controller));               // routes/
```

Ordem segura: extraia config, depois banco, depois um model por entidade, depois controllers. Rode a aplicação entre os passos.

## T-04 — Serializador explícito

```python
# antes
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}

# depois
def serialize_user(user):
    return {"id": user.id, "email": user.email}
```

Liste os campos permitidos em vez de remover os proibidos: uma coluna nova não vaza por acidente. Nos logs, registre identificadores, nunca cartão, senha ou token.

## T-05 — Hash de senha

```python
# antes
self.password = hashlib.md5(pwd.encode()).hexdigest()

# depois (Werkzeug já vem com o Flask)
self.password = generate_password_hash(pwd)
check_password_hash(self.password, pwd)
```

```javascript
// depois (biblioteca padrão do Node)
const salt = crypto.randomBytes(16);
const key = await promisify(crypto.scrypt)(password, salt, 64);
return `scrypt:${salt.toString('hex')}:${key.toString('hex')}`;
```

**Bancos existentes:** planeje a migração, ou os usuários atuais não entram mais. Texto puro pode ser convertido no boot; hash fraco é trocado no próximo login bem-sucedido. Confira se a coluna comporta o novo tamanho.

## T-06 — Credencial verificável

```python
# antes
@app.route("/admin/reset-db", methods=["POST"])
def reset_database(): ...

# depois
def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        esperado = current_app.config["ADMIN_TOKEN"]
        recebido = request.headers.get("X-Admin-Token", "")
        if not esperado or not hmac.compare_digest(recebido.encode(), esperado.encode()):
            raise ForbiddenError("Acesso negado")
        return view(*args, **kwargs)
    return wrapper
```

Fechado por padrão: sem token configurado, ninguém entra. Token previsível (`"fake-" + id`) vira token assinado com expiração, usando a biblioteca disponível (`itsdangerous`, JWT, sessão do framework).

## T-07 — Controller fino

```python
# antes: rota com consulta, regra e resposta
@bp.route("/tasks/stats")
def stats():
    done = 0
    for t in Task.query.all():
        if t.status == "done": done += 1
    return jsonify({"done": done})

# depois
@bp.get("/tasks/stats")            # routes/
def stats():
    return task_controller.stats()

def stats():                       # controllers/
    return jsonify(report_service.task_stats()), 200

def task_stats():                  # services/
    return {"done": Task.count_by_status().get("done", 0)}
```

## T-08 — Dependência injetada

```python
# antes: uma conexão global para todas as threads
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection

# depois: uma conexão por requisição
def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE_PATH"])
    return g.db

app.teardown_appcontext(close_db)
```

Em classes, receba a dependência no construtor em vez de criá-la. Cache global que ninguém lê: remova.

## T-09 — Transação com invariante

```python
# antes: verifica, depois baixa; falha no meio deixa pedido parcial
if produto["estoque"] < qtd: return erro
cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?", (qtd, pid))

# depois: a condição faz parte da escrita e tudo é desfeito em caso de erro
with db:
    cur = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?", (qtd, pid, qtd))
    if cur.rowcount == 0:
        raise ValidationError("Estoque insuficiente")
```

**Unicidade:** consultar e depois inserir falha com duas requisições simultâneas. Use uma restrição `UNIQUE` (e converta a violação em 409) ou, se o banco existente já tiver duplicados, uma escrita condicional:

```sql
INSERT INTO usuarios (nome, email) SELECT ?, ? WHERE NOT EXISTS (SELECT 1 FROM usuarios WHERE email = ?)
```

**Leitura na mesma conexão:** se a aplicação usa uma única conexão, relatórios precisam entrar na mesma fila das transações, ou leem dados pela metade.

Exclusão com dependentes: remova-os na mesma transação ou bloqueie a operação; nunca deixe órfãos em silêncio.

## T-10 — Tratamento de erros central

```javascript
// antes, em cada rota
db.get(sql, [id], (err, row) => { if (err) return res.status(500).send("Erro DB"); ... });

// depois
const asyncHandler = (fn) => (req, res, next) => fn(req, res, next).catch(next);

app.use((err, req, res, next) => {
  if (err instanceof AppError) return res.status(err.status).send(err.message);
  if (err.status >= 400 && err.status < 500) return res.status(err.status).send(STATUS_CODES[err.status]);
  console.error(err);
  res.status(500).send('Erro interno');
});
```

**Preserve os erros do próprio framework** (404, 405, JSON malformado): em Flask, não registre um handler para `Exception` sem repassar `HTTPException`; em Express, respeite `err.status`. Caso contrário, 400 e 404 viram 500.

Controllers lançam erros de domínio. O detalhe técnico vai para o log, nunca para o cliente. Preserve o **formato** de erro que os clientes já recebem (texto, `{"erro"}`, `{"error"}`).

## T-11 — Eliminar N+1

```python
# antes: 1 + N queries
for pedido in pedidos:
    itens = db.execute("SELECT * FROM itens_pedido WHERE pedido_id = ?", (pedido["id"],))

# depois: 1 query, agrupada em memória
rows = db.execute("""
    SELECT i.pedido_id, i.quantidade, pr.nome
    FROM itens_pedido i LEFT JOIN produtos pr ON pr.id = i.produto_id
""")
```

Com ORM: `joinedload`/`selectinload`, `include`, `preload`. Contagens: `GROUP BY` no lugar de um `COUNT` por valor. Use `LEFT JOIN` quando o relacionado pode não existir e mantenha a ordenação original.

## T-12 — Validador único

```python
# antes: bloco copiado, e a cópia perdeu uma regra
def criar_produto():
    dados = request.get_json()
    if "preco" not in dados: return jsonify({"erro": "Preço é obrigatório"}), 400
    if dados["preco"] < 0: return jsonify({"erro": "Preço não pode ser negativo"}), 400
    if len(dados["nome"]) < 2: return jsonify({"erro": "Nome muito curto"}), 400

def atualizar_produto(id):
    dados = request.get_json()
    if "preco" not in dados: return jsonify({"erro": "Preço é obrigatório"}), 400
    if dados["preco"] < 0: return jsonify({"erro": "Preço não pode ser negativo"}), 400

# depois
def validar_produto(dados):
    if not dados: raise ValidationError("Dados inválidos")
    for campo, rotulo in (("nome", "Nome"), ("preco", "Preço")):
        if campo not in dados: raise ValidationError(f"{rotulo} é obrigatório")
    if not is_number(dados["preco"]): raise ValidationError("Preço inválido")
    return {...}
```

Cheque o tipo antes do valor e limite inteiros à faixa do banco (64 bits no SQLite), inclusive os que vêm na rota. Converta tipos equivalentes que a versão antiga aceitava (`"2"`, `3.0`) em vez de recusá-los. Mantenha as mensagens originais e a ordem das checagens: fazem parte do contrato.

## T-13 — Substituir API obsoleta

```python
# antes
datetime.utcnow()
Task.query.get(task_id)

# depois
datetime.now(timezone.utc)
db.session.get(Task, task_id)
```

Atenção ao efeito colateral: `now(timezone.utc)` tem fuso e `utcnow()` não. Se o banco guarda datas sem fuso ou a API as devolve como texto, normalize em **uma** função (`.replace(tzinfo=None)`) para não quebrar comparações nem o formato.

Dependência vulnerável: aplique primeiro as correções compatíveis (`npm audit fix`, versão *patch*/*minor*) e repita a validação. Versão major vira pendência.

## T-14 — Limpeza de legibilidade

```javascript
// antes
let u = req.body.usr; let cc = req.body.card;
let status = cc.startsWith("4") ? "PAID" : "DENIED";

// depois
const { usr: name, card: cardNumber } = req.body;   // o contrato externo não muda
const APPROVED_CARD_PREFIX = '4';
const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
```

- Constante nomeada junto do domínio que a usa.
- Renomeie internamente; nunca os campos da API.
- Apague funções e imports sem uso, e as dependências correspondentes.
- Troque `print` por logger com nível, sem dados pessoais.
