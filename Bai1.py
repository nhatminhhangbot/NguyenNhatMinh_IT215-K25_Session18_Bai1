from fastapi import FastAPI
from .database import Base, engine
from . import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Department Employee API"
)

app.include_router(router.router)
