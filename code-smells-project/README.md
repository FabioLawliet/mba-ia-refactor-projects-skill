# code-smells-project

API de E-commerce em Python/Flask, refatorada para MVC pela skill `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado no primeiro boot, já com produtos e usuários de exemplo.

As opções estão em [.env.example](.env.example) e são lidas das variáveis de ambiente do processo. As rotas `/admin/*` só funcionam com `ADMIN_TOKEN` definido e o mesmo valor no cabeçalho `X-Admin-Token`.

## Estrutura

```
app.py                 entrada
src/
├── app.py             composition root (create_app)
├── errors.py          erros de domínio
├── config/            variáveis de ambiente
├── database/          conexão por requisição, schema e seed
├── models/            SQL, um arquivo por entidade
├── services/          pedido, relatório e notificações
├── controllers/       fluxo HTTP e validação de entrada
├── views/             rotas e serializadores
└── middlewares/       tratamento de erros e acesso admin
```
