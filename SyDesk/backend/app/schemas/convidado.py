from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from app.models.enums import ConvidadoRole
from app.schemas.partial import PartialUpdate

class ConvidadoCreate(BaseModel):
    email: EmailStr
    role: ConvidadoRole = ConvidadoRole.USUARIO   # ADMIN é impossível: não existe no enum
    unidade_id: int
    setor_id: int
    area_atuacao: str | None = Field(default=None, max_length=120)

    @model_validator(mode="after")
    def validar_tecnico(self):
        if self.role == ConvidadoRole.TECNICO and not (self.area_atuacao or "").strip():
            raise ValueError("Informe a área de atuação para convidar um técnico.")
        return self

class ConvidadoUpdate(PartialUpdate):
    role: ConvidadoRole | None = None
    unidade_id: int | None = None
    setor_id: int | None = None
    area_atuacao: str | None = Field(default=None, max_length=120)
    campos_limpaveis = {"area_atuacao"}

class ConvidadoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: ConvidadoRole
    unidade_id: int | None = None
    setor_id: int | None = None
    area_atuacao: str | None = None
    data_criacao: datetime
    unidade_nome: str | None = None
    setor_nome: str | None = None
