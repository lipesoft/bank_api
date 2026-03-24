from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AccountOut(BaseModel):
    id: int
    owner_id: int
    balance: float

    class Config:
        from_attributes = True


class TransactionIn(BaseModel):
    amount: float = Field(..., gt=0, description="Valor da transação (deve ser positivo)")
    type: Literal["deposit", "withdraw"]


class TransactionOut(BaseModel):
    id: int
    account_id: int
    type: str
    amount: float
    created_at: datetime

    class Config:
        from_attributes = True


class StatementOut(BaseModel):
    account_id: int
    balance: float
    transactions: list[TransactionOut]
