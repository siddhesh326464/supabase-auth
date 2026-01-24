from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
import re

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    first_name: str = Field(..., min_length=1, strip_whitespace=True)
    last_name: str = Field(..., min_length=1, strip_whitespace=True)
    phone: Optional[str] = None

    @field_validator('password', mode='after')
    def validate_password(cls, v):
        if len(v.strip()) == 0:
             raise ValueError('Password cannot be empty or just whitespace')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)

    @field_validator('password', mode='after')
    def validate_password(cls, v):
        if len(v.strip()) == 0:
             raise ValueError('Password cannot be empty or just whitespace')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v

class UserForgotPassword(BaseModel):
    email: EmailStr

class ChangePasswordSchema(BaseModel):
    access_token: str
    new_password: str

    @field_validator('new_password', mode='after')
    def validate_password(cls, v):
        if len(v.strip()) == 0:
             raise ValueError('Password cannot be empty or just whitespace')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
