from sqlalchemy.ext.asyncio import AsyncSession
from apps.auth.models import Profile
from apps.auth.schema import UserRegister, UserForgotPassword, ChangePasswordSchema
from utils.config import settings
from fastapi import APIRouter, Depends, HTTPException, status
from supabase import create_client, AsyncClient
from sqlalchemy import select

async def create_user_profile(user_schema: UserRegister, db: AsyncSession, supabase: AsyncClient):
    email = user_schema.email.strip()
    first_name = user_schema.first_name.strip()
    last_name = user_schema.last_name.strip()
    phone = user_schema.phone.strip() if user_schema.phone else None

    existing_user_query = await db.execute(
        select(Profile).where(Profile.email == email)
    )
    if existing_user_query.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Email already exists in our records"
        )

    try:
        try:
            auth_response = await supabase.auth.sign_up({
                "email": email,
                "password": user_schema.password
            })
        except Exception as e:
            if "User already registered" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail="Email already exists in Auth"
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="Authentication service error"
            )

        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Registration failed in Supabase"
            )

        user_id = auth_response.user.id
        profile = Profile(
            id=user_id, 
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        
        db.add(profile)
        await db.commit() 
        await db.refresh(profile)
        return profile

    except HTTPException:
        raise
    except Exception as e:
        print(f"Registration Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="An unexpected error occurred"
        )


async def login_user(user_schema: UserRegister, supabase: AsyncClient):
    try:
        auth_response = await supabase.auth.sign_in_with_password({
            "email": user_schema.email.strip(),
            "password": user_schema.password.strip()
        })
        
        if not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid credentials"
            )
            
        return {
            "access_token": auth_response.session.access_token,
            "refresh_token": auth_response.session.refresh_token,
            "token_type": "bearer",
            "user": auth_response.user
        }
        
    except Exception as e:
        error_msg = str(e).lower()
        if "invalid login credentials" in error_msg:
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid email or password"
            )
        print(f"Login Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Login failed: {str(e)}"
        )


async def get_google_login_url(supabase: AsyncClient):
    try:
        res = await supabase.auth.sign_in_with_oauth({
            "provider": "google",
            "options": {
                "redirect_to": settings.CALLBACK_URL,
                "flow_type": "implicit"
            }
        })

        return res.url
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="An unexpected error occurred"
        )


async def handle_google_callback(code: str, db: AsyncSession, supabase: AsyncClient):
    try:
        res = await supabase.auth.exchange_code_for_session({"auth_code": code})
        session = res.session
        user = res.user

        if not session or not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Authentication failed"
            )
            
        query = await db.execute(select(Profile).where(Profile.id == user.id))
        profile = query.scalars().first()

        if not profile:
            full_name = user.user_metadata.get('full_name', '').strip()
            name_parts = full_name.split(' ')
            first_name = name_parts[0] if name_parts else ''
            last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
            
            new_profile = Profile(
                id=user.id,
                email=user.email,
                first_name=first_name,
                last_name=last_name
            )
            db.add(new_profile)
            await db.commit()
            await db.refresh(new_profile)

        return {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "token_type": "bearer",
            "user": user
        }

    except Exception as e:
        print(f"Callback Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Login failed: {str(e)}"
        )


async def forgot_password(user_schema: UserForgotPassword, db: AsyncSession, supabase: AsyncClient):
    email = user_schema.email.strip()
    
    query = await db.execute(select(Profile).where(Profile.email == email))
    user = query.scalars().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email does not exist"
        )

    try:
        await supabase.auth.reset_password_email(email, options={
            "redirect_to": f"{settings.RESET_PASSWORD_URL}" 
        })
        
        return {"message": "Password reset email sent successfully"}

    except Exception as e:
        print(f"Forgot Password Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send password reset email: {str(e)}"
        )


async def reset_password(password_data: ChangePasswordSchema, db: AsyncSession, supabase: AsyncClient):
    try:
        await supabase.auth.set_session(password_data.access_token,"")
        await supabase.auth.update_user({"password":password_data.new_password.strip()})
        return {"message": "Password reset successfully"}
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset password: {str(e)}"
        )