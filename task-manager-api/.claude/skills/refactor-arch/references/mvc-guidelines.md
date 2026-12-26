# Arquitetura alvo: MVC (Fase 3)

## Camadas e responsabilidades

| Camada | Faz | Não faz |
|--------|-----|---------|
| **Config** | Lê variáveis de ambiente, aplica defaults seguros | Conter segredos |
| **Database** | Abre e fecha conexões, cria schema, seed | Regra de negócio |
| **Model** | Representa entidades, consulta e persiste, garante invariantes dos dados | Conhecer request, response ou status HTTP |
| **View / Routes** | Associa método + caminho ao controller e define a forma da resposta (serialização) | Consultar banco, decidir regra |
| **Controller** | Recebe a requisição, valida a entrada, chama model/service, escolhe status e view | SQL, cálculo de negócio |
| **Service** *(opcional)* | Coordena regra que envolve mais de um model ou sistema externo | Conhecer HTTP |
| **Middleware** | Erros, autenticação, log, CORS | Regra de domínio |
| **Entry point** | Composition root: monta config, banco, rotas e middlewares | Lógica |

Em uma API JSON não há templates: a **View** é o roteamento somado à serialização.

## Sentido das dependências

```
entry point → routes/views → controllers → (services) → models → database
                                   config é lida por entry point, database, services e middlewares
```

- Nada aponta para cima: model não importa controller, service não importa rota.
- Dependências externas (conexão, gateway, relógio, e-mail) chegam por parâmetro ou construtor.
- Erros de domínio sobem como exceções; só o middleware de erro as converte em HTTP.

## Estrutura de referência

```
src/ (ou a raiz de pacote já usada pelo projeto)
├── config/            settings
├── database/          connection, schema, seed
├── models/            um arquivo por entidade
├── services/          só quando houver orquestração
├── controllers/       um arquivo por domínio
├── views/ ou routes/  rotas e serializadores
├── middlewares/       error_handler, auth
└── app                create_app / composition root
```

Adapte nomes à convenção da stack (`produto_model.py`, `userModel.js`, `UserController.java`).

## Adaptação ao ponto de partida

- **Monolito:** crie a estrutura completa. Mantenha o comando original de execução funcionando (o arquivo de entrada pode virar uma casca que chama o composition root).
- **Já em camadas:** não renomeie nem mova o que está correto. O usual é adicionar `config`, `controllers` e `middlewares`, e esvaziar rotas que contêm regra.
- **Framework com convenção forte** (Django, Rails, Laravel, Spring): a convenção dele vence. Django MTV, por exemplo: Views ocupam o papel de controllers.
- **Não crie camada vazia.** Um CRUD simples vai de controller a model sem service.

## Regras de configuração

- Segredo **nunca** tem valor padrão no código. Sem a variável: falhe no boot ou gere um valor aleatório e avise, se a aplicação puder rodar assim em desenvolvimento.
- Não-segredos têm default que preserva o comportamento local (porta, caminho do banco).
- Defaults seguros: debug desligado, bind em `127.0.0.1`.
- Todo nome de variável aparece em `.env.example`, sem valores reais.

## Checklist de conclusão

- [ ] Estrutura de diretórios segue MVC
- [ ] Configuração em módulo próprio, sem segredo no código
- [ ] SQL/ORM apenas em models (e database)
- [ ] Rotas sem regra; controllers sem SQL
- [ ] Tratamento de erros centralizado
- [ ] Entry point só compõe a aplicação
- [ ] Sem import circular, código antigo duplicado ou dependência órfã
- [ ] Aplicação sobe com o comando documentado
- [ ] Todas as rotas do inventário respondem como antes, salvo mudanças declaradas
