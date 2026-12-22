from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from app.schemas.user import UserResponse

class RegisterRequest(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    senha: str = Field(min_length=6)      # o service também valida SENHA_MINIMO_CARACTERES
    data_nascimento: datetime | None = None

class LoginRequest(BaseModel):
    email: EmailStr
    senha: str

class MasterKeyRequest(BaseModel):
    master_key: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10)
    senha: str = Field(min_length=6)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ValidarTokenResponse(BaseModel):
    valido: bool
    mensagem: str
