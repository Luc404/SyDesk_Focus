from datetime import datetime
from pydantic import BaseModel, EmailStr

class ContatoCreate(BaseModel):
    email: EmailStr
    apelido: str | None = None

class ContatoResponse(BaseModel):
    id: int
    contato_id: int
    nome: str
    email: EmailStr
    apelido: str | None = None
    data_criacao: datetime
