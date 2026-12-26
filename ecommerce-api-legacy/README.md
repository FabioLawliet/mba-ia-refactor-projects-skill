# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, refatorada para MVC pela skill `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds no boot. As opções estão em [.env.example](.env.example).

Exemplos de requisições estão em `api.http`.

## Estrutura

```
src/
├── app.js          composition root e entrada
├── config/         variáveis de ambiente
├── database/       conexão em Promises com transação, schema e seed
├── models/         SQL, um arquivo por entidade
├── services/       checkout, relatório, exclusão de usuário e gateway simulado
├── controllers/    fluxo HTTP e validação de entrada
├── routes/         caminhos e métodos
├── middlewares/    tratamento de erros
└── utils/          erros de domínio e hash de senha
```
