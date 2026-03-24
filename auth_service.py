import jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from fastapi import HTTPException, Header
from database import database, users_table

SECRET_KEY = "super-secret-bank-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_token(user_id: int, username: str) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def validate_token(authorization: str = Header(...)) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")
    token = authorization.removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")


async def register_user(username: str, password: str) -> dict:
    existing = await database.fetch_one(
        users_table.select().where(users_table.c.username == username)
    )
    if existing:
        raise HTTPException(status_code=400, detail="Usuário já existe")
    hashed = hash_password(password)
    user_id = await database.execute(
        users_table.insert().values(username=username, hashed_password=hashed)
    )
    return {"id": user_id, "username": username}


async def authenticate_user(username: str, password: str) -> str:
    user = await database.fetch_one(
        users_table.select().where(users_table.c.username == username)
    )
    if not user or not verify_password(password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    return create_token(user["id"], user["username"])
