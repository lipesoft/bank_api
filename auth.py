from fastapi import APIRouter
from schemas import UserCreate, LoginIn, TokenOut
from auth_service import register_user, authenticate_user

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/register", summary="Cadastrar novo usuário")
async def register(body: UserCreate):
    """Cria um novo usuário no sistema."""
    user = await register_user(body.username, body.password)
    return {"message": "Usuário criado com sucesso", "user": user}


@router.post("/login", response_model=TokenOut, summary="Login e geração de token JWT")
async def login(body: LoginIn):
    """Autentica o usuário e retorna um token JWT."""
    token = await authenticate_user(body.username, body.password)
    return {"access_token": token}
