# Análise de projeto (Fase 1)

Heurísticas para descobrir a stack e a arquitetura. Confirme sempre com duas evidências (ex.: manifesto **e** import no código): dependência declarada pode não ser usada.

## 1. Linguagem e gerenciador de pacotes

| Evidência | Linguagem | Onde estão versão e dependências |
|-----------|-----------|----------------------------------|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `*.py` | Python | o próprio arquivo, `.python-version` |
| `package.json`, `*.js`, `*.ts` | JavaScript/TypeScript | `dependencies`, `engines`, lockfile |
| `pom.xml`, `build.gradle` | Java/Kotlin | seção de dependências |
| `go.mod` | Go | `require`, diretiva `go` |
| `composer.json` | PHP | `require` |
| `Gemfile` | Ruby | o próprio arquivo, `.ruby-version` |
| `*.csproj` | C# | `PackageReference`, `TargetFramework` |

Se houver mais de uma linguagem, a principal é a que contém o entry point do servidor. A versão resolvida no lockfile prevalece sobre a faixa do manifesto.

## 2. Framework web

| Framework | Sinais no código |
|-----------|------------------|
| Flask | `Flask(__name__)`, `@app.route`, `add_url_rule`, `Blueprint` |
| FastAPI | `FastAPI()`, `APIRouter`, `Depends` |
| Django | `manage.py`, `urls.py`, `settings.py` |
| Express | `express()`, `app.get(`, `express.Router()` |
| NestJS | `@Controller`, `@Module` |
| Spring | `@RestController`, `@SpringBootApplication` |
| Gin / Echo / net/http | `gin.Default()`, `echo.New()`, `http.HandleFunc` |
| Laravel / Rails / ASP.NET | `routes/api.php` / `config/routes.rb` / `MapControllers` |

Fora da tabela: procure quem abre a porta e quem associa um caminho a uma função.

## 3. Banco de dados

- **Driver ou ORM:** `sqlite3`, `psycopg`, `pg`, `mysql2`, `SQLAlchemy`, `sequelize`, `prisma`, `mongoose`, `gorm`, `hibernate`.
- **Tabelas:** `CREATE TABLE`, `__tablename__`, `@Entity`, `Schema(`, migrations. Se nada aparecer, extraia de `FROM`/`INSERT INTO`.
- **Ciclo de vida:** onde a conexão é criada, se é global ou por requisição, em arquivo ou memória, e se há seed no boot.

## 4. Domínio

Deduza dos nomes de tabelas, rotas e models, não do nome da pasta (que pode enganar: um projeto chamado "ecommerce" pode ser um LMS). Descreva em uma frase com as entidades entre parênteses.

## 5. Arquitetura atual

Para cada arquivo, marque quais responsabilidades ele contém: roteamento, leitura da requisição, validação, regra de negócio, acesso a dados, serialização, configuração.

| Classificação | Critério |
|---------------|----------|
| **Monolítica** | Um ou poucos arquivos acumulam três ou mais responsabilidades |
| **Separação nominal** | Há arquivos `models`/`controllers`, mas as responsabilidades vazam entre eles |
| **Parcialmente em camadas** | Existem pastas por camada, mas falta uma delas (em geral controllers ou config) ou a regra de negócio está nas rotas |
| **MVC** | Cada responsabilidade em sua camada, com dependências em um só sentido |

## 6. O que contar

- **Entram:** código-fonte da aplicação, scripts de seed, templates.
- **Não entram:** `node_modules`, `venv`, `vendor`, `dist`, `build`, `__pycache__`, lockfiles, arquivos `__init__` vazios (os que têm código contam), `.claude/`.
- **Rotas:** conte pares método + caminho, incluindo as declaradas no entry point.
