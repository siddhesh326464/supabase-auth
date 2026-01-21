from fastapi import FastAPI,APIRouter
from apps.auth.api_routers import auth_router
from utils.config import settings

app = FastAPI()

app.include_router(auth_router)


