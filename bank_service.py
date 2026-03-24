from fastapi import HTTPException
from database import database, accounts_table, transactions_table


async def get_or_create_account(user_id: int) -> dict:
    account = await database.fetch_one(
        accounts_table.select().where(accounts_table.c.owner_id == user_id)
    )
    if not account:
        account_id = await database.execute(
            accounts_table.insert().values(owner_id=user_id, balance=0.0)
        )
        account = await database.fetch_one(
            accounts_table.select().where(accounts_table.c.id == account_id)
        )
    return dict(account)


async def create_transaction(user_id: int, amount: float, type: str) -> dict:
    account = await get_or_create_account(user_id)

    if type == "withdraw":
        if account["balance"] < amount:
            raise HTTPException(
                status_code=400,
                detail=f"Saldo insuficiente. Saldo atual: R$ {account['balance']:.2f}"
            )
        new_balance = account["balance"] - amount
    else:
        new_balance = account["balance"] + amount

    await database.execute(
        accounts_table.update()
        .where(accounts_table.c.id == account["id"])
        .values(balance=new_balance)
    )

    tx_id = await database.execute(
        transactions_table.insert().values(
            account_id=account["id"],
            type=type,
            amount=amount,
        )
    )

    tx = await database.fetch_one(
        transactions_table.select().where(transactions_table.c.id == tx_id)
    )
    return dict(tx)


async def get_statement(user_id: int) -> dict:
    account = await get_or_create_account(user_id)

    transactions = await database.fetch_all(
        transactions_table.select()
        .where(transactions_table.c.account_id == account["id"])
        .order_by(transactions_table.c.created_at.desc())
    )

    return {
        "account_id": account["id"],
        "balance": account["balance"],
        "transactions": [dict(t) for t in transactions],
    }
