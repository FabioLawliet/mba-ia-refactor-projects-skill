# task-manager-api

API de Task Manager em Python/Flask, refatorada para MVC pela skill `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias. Ele apaga os dados existentes.

Para configurar, copie [.env.example](.env.example) para `.env`.

## Estrutura

```
app.py              composition root e entrada
database.py         instância do SQLAlchemy
errors.py           erros de domínio
seed.py             dados de exemplo
config/             variáveis de ambiente
models/             entidades e consultas
services/           relatórios, autenticação e e-mail
controllers/        fluxo HTTP e validação de entrada
routes/             caminhos e métodos, um blueprint por domínio
views/              serializadores
middlewares/        tratamento de erros
utils/              data em UTC e percentual
```
