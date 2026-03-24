# 🏦 API Bancária Assíncrona com FastAPI

API RESTful assíncrona para gerenciamento de operações bancárias (depósitos e saques) com autenticação JWT.

---

## 🚀 Tecnologias

- **[FastAPI](https://fastapi.tiangolo.com/)** — Framework web assíncrono
- **[SQLite](https://www.sqlite.org/)** + **[encode/databases](https://www.encode.io/databases/)** — Banco de dados assíncrono
- **[SQLAlchemy](https://www.sqlalchemy.org/)** — Definição das tabelas
- **[Pydantic](https://docs.pydantic.dev/)** — Validação de dados
- **[PyJWT](https://pyjwt.readthedocs.io/)** — Autenticação JWT (HS256)
- **[Passlib](https://passlib.readthedocs.io/)** — Hash de senhas (bcrypt)
- **[Uvicorn](https://www.uvicorn.org/)** — Servidor ASGI
- **[Poetry](https://python-poetry.org/)** — Gerenciamento de dependências

---

## 📁 Estrutura do Projeto

```
bank_api/
├── main.py            # Aplicação FastAPI (startup/shutdown)
├── database.py        # Tabelas e conexão com banco de dados
├── schemas.py         # Modelos Pydantic (validação)
├── auth_service.py    # Lógica de JWT e autenticação
├── bank_service.py    # Lógica de conta e transações
├── auth.py            # Rotas de autenticação
├── bank.py            # Rotas bancárias
├── test_bank.py       # Testes de integração
└── pyproject.toml     # Dependências do projeto
```

---

## ⚙️ Como Rodar

### Pré-requisitos

- Python 3.11+
- [Poetry](https://python-poetry.org/docs/#installation)

### Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/bank_api.git
cd bank_api

# Instale as dependências
poetry install

# Inicie o servidor
poetry run uvicorn main:app --reload
```

A API estará disponível em: **http://localhost:8000**

A documentação interativa (Swagger): **http://localhost:8000/docs**

---

## 🔐 Autenticação

A API utiliza **JWT (JSON Web Token)** com algoritmo **HS256**.

Para acessar os endpoints protegidos, inclua o token no header:

```
Authorization: Bearer <seu_token>
```

---

## 📌 Endpoints

### Autenticação

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/auth/register` | Cadastrar novo usuário |
| POST | `/auth/login` | Login e obtenção do token JWT |

### Operações Bancárias *(requer autenticação)*

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/bank/account` | Ver dados da conta corrente |
| POST | `/bank/transactions` | Realizar depósito ou saque |
| GET | `/bank/statement` | Extrato completo da conta |

---

## 💡 Exemplos de Uso

### 1. Cadastrar usuário

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "joao", "password": "senha123"}'
```

### 2. Fazer login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "joao", "password": "senha123"}'
```

### 3. Realizar depósito

```bash
curl -X POST http://localhost:8000/bank/transactions \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 500.0, "type": "deposit"}'
```

### 4. Ver extrato

```bash
curl -X GET http://localhost:8000/bank/statement \
  -H "Authorization: Bearer <token>"
```

---

## ✅ Testes

```bash
poetry run pytest test_bank.py -v
```

---

## 🏗️ Arquitetura

O projeto segue o padrão **MVC com 4 camadas**:

- **Router** (`auth.py`, `bank.py`) — Recebe e responde requisições HTTP
- **Service** (`auth_service.py`, `bank_service.py`) — Lógica de negócio
- **Schema** (`schemas.py`) — Validação e serialização de dados
- **Database** (`database.py`) — Acesso e definição das tabelas

---

## 📋 Regras de Negócio

- Valores negativos são rejeitados automaticamente pelo Pydantic
- Saques só são permitidos se houver saldo suficiente
- Cada usuário possui uma conta corrente criada automaticamente no primeiro acesso
- Todas as transações são registradas com data e hora

---

## 📄 Licença

Este projeto foi desenvolvido como parte de um desafio da [Digital Innovation One](https://www.dio.me/).