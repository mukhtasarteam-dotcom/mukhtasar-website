from pydantic import BaseModel, EmailStr, Field


class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class AdminSession(BaseModel):
    authenticated: bool
    email: EmailStr
    role: str = "admin"