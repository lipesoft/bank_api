from fastapi import APIRouter, Depends
from schemas import TransactionIn, TransactionOut, StatementOut, AccountOut
from auth_service import validate_token
from bank_service import create_transaction, get_statement, get_or_create_account

router = APIRouter(prefix="/bank", tags=["Operações Bancárias"])


@router.get("/account", response_model=AccountOut, summary="Ver dados da conta corrente")
async def get_account(token: dict = Depends(validate_token)):
    """Retorna os dados da conta corrente do usuário autenticado."""
    user_id = int(token["sub"])
    return await get_or_create_account(user_id)


@router.post("/transactions", response_model=TransactionOut, summary="Realizar depósito ou saque")
async def transaction(body: TransactionIn, token: dict = Depends(validate_token)):
    """
    Realiza uma transação bancária:
    - **deposit**: Depósito na conta
    - **withdraw**: Saque da conta (valida saldo disponível)

    O valor deve ser positivo.
    """
    user_id = int(token["sub"])
    return await create_transaction(user_id, body.amount, body.type)


@router.get("/statement", response_model=StatementOut, summary="Extrato da conta")
async def statement(token: dict = Depends(validate_token)):
    """Retorna o extrato completo com todas as transações da conta."""
    user_id = int(token["sub"])
    return await get_statement(user_id)
