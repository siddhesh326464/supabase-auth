from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from supabase import create_client, Client
from utils.config import settings
from utils.database import get_db
from apps.auth.schema import UserRegister, UserLogin, UserForgotPassword, ChangePasswordSchema
from apps.auth.repository import create_user_profile, login_user, get_google_login_url, handle_google_callback, forgot_password, reset_password
from apps.auth.dependencies import get_supabase_client
from supabase import AsyncClient
from fastapi.responses import RedirectResponse

auth_router = APIRouter(
    prefix=settings.API_PRIFIX,
    tags=["Auth"]
)


@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserRegister, 
    db: AsyncSession = Depends(get_db),
    supabase: AsyncClient = Depends(get_supabase_client)
):
    try:
        new_profile = await create_user_profile(user_data, db, supabase)
        
        return {
            "message": "User registered successfully",
            "profile": new_profile
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@auth_router.post("/login")
async def login(
    user_data: UserLogin,
    supabase: AsyncClient = Depends(get_supabase_client)
):
    try:
        return await login_user(user_data, supabase)
    except Exception as e:
        raise e


@auth_router.post("/forgot-password")
async def forgot_password_endpoint(
    user_data: UserForgotPassword, 
    db: AsyncSession = Depends(get_db),
    supabase: AsyncClient = Depends(get_supabase_client)
):
    try:
        return await forgot_password(user_data, db, supabase)
    except Exception as e:
        raise e        


@auth_router.post("/sso-login")
async def sso_login(supabase: AsyncClient = Depends(get_supabase_client)):
    try:
        url = await get_google_login_url(supabase)
        print(url)
        return {
            "url": url
        }
    except Exception as e:
        raise e


@auth_router.get("/auth/callback")
async def callback(
    request: Request, 
    db: AsyncSession = Depends(get_db),
    supabase: AsyncClient = Depends(get_supabase_client)
):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code is required")
    
    return await handle_google_callback(code, db, supabase)


@auth_router.post("/reset-password")
async def reset_password_endpoint(
    password_data: ChangePasswordSchema,
    db:AsyncSession = Depends(get_db),
    supabase: AsyncClient = Depends(get_supabase_client)
):
    return await reset_password(password_data, db, supabase)
    

