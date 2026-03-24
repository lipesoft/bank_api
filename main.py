from fastapi import FastAPI
from database import database, create_tables
from auth import router as auth_router
from bank import router as bank_router

app = FastAPI(
    title="API Bancária",
    description="API RESTful assíncrona para operações bancárias com autenticação JWT.",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(bank_router)


@app.on_event("startup")
async def startup():
    create_tables()
    await database.connect()


@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "API Bancária funcionando!"}
