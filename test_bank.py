import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.db.database import database, create_tables, engine, metadata


@pytest_asyncio.fixture
async def db():
    create_tables()
    await database.connect()
    yield database
    # teardown: limpa todas as tabelas após cada teste
    async with database.transaction():
        for table in reversed(metadata.sorted_tables):
            await database.execute(table.delete())
    await database.disconnect()


@pytest_asyncio.fixture
async def client(db):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def access_token(client):
    await client.post("/auth/register", json={"username": "testuser", "password": "secret123"})
    response = await client.post("/auth/login", json={"username": "testuser", "password": "secret123"})
    return response.json()["access_token"]


# --- Testes de autenticação ---

async def test_register_user(client):
    response = await client.post("/auth/register", json={"username": "alice", "password": "senha123"})
    assert response.status_code == 200
    assert response.json()["message"] == "Usuário criado com sucesso"


async def test_register_duplicate_user(client):
    await client.post("/auth/register", json={"username": "alice", "password": "senha123"})
    response = await client.post("/auth/register", json={"username": "alice", "password": "senha123"})
    assert response.status_code == 400


async def test_login_success(client):
    await client.post("/auth/register", json={"username": "bob", "password": "pass123"})
    response = await client.post("/auth/login", json={"username": "bob", "password": "pass123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_wrong_password(client):
    await client.post("/auth/register", json={"username": "bob", "password": "pass123"})
    response = await client.post("/auth/login", json={"username": "bob", "password": "wrong"})
    assert response.status_code == 401


# --- Testes bancários ---

async def test_get_account(client, access_token):
    response = await client.get("/bank/account", headers={"authorization": f"Bearer {access_token}"})
    assert response.status_code == 200
    assert response.json()["balance"] == 0.0


async def test_deposit(client, access_token):
    response = await client.post(
        "/bank/transactions",
        json={"amount": 500.0, "type": "deposit"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    assert response.json()["type"] == "deposit"
    assert response.json()["amount"] == 500.0


async def test_withdraw_success(client, access_token):
    await client.post(
        "/bank/transactions",
        json={"amount": 300.0, "type": "deposit"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    response = await client.post(
        "/bank/transactions",
        json={"amount": 100.0, "type": "withdraw"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    assert response.json()["type"] == "withdraw"


async def test_withdraw_insufficient_balance(client, access_token):
    response = await client.post(
        "/bank/transactions",
        json={"amount": 999.0, "type": "withdraw"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 400
    assert "Saldo insuficiente" in response.json()["detail"]


async def test_negative_amount_rejected(client, access_token):
    response = await client.post(
        "/bank/transactions",
        json={"amount": -50.0, "type": "deposit"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 422


async def test_statement(client, access_token):
    await client.post(
        "/bank/transactions",
        json={"amount": 200.0, "type": "deposit"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    await client.post(
        "/bank/transactions",
        json={"amount": 50.0, "type": "withdraw"},
        headers={"authorization": f"Bearer {access_token}"},
    )
    response = await client.get("/bank/statement", headers={"authorization": f"Bearer {access_token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 150.0
    assert len(data["transactions"]) == 2


async def test_protected_route_without_token(client):
    response = await client.get("/bank/account")
    assert response.status_code == 422  # Header ausente
