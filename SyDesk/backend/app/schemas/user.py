from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.models.enums import UserRole, UserStatus
from app.schemas.partial import PartialUpdate

class UserCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    senha: str = Field(min_length=6)
    role: UserRole = UserRole.USUARIO
    status: UserStatus = UserStatus.ATIVO
    data_nascimento: datetime | None = None
    unidade_id: int | None = None
    setor_id: int | None = None
    area_atuacao: str | None = Field(default=None, max_length=120)
    servicos_ids: list[int] = []

class UserUpdate(PartialUpdate):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    senha: str | None = Field(default=None, min_length=6)
    role: UserRole | None = None
    status: UserStatus | None = None
    data_nascimento: datetime | None = None
    unidade_id: int | None = None
    setor_id: int | None = None
    area_atuacao: str | None = Field(default=None, max_length=120)
    servicos_ids: list[int] | None = None
    campos_limpaveis = {"data_nascimento", "area_atuacao", "unidade_id", "setor_id"}

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: EmailStr
    role: UserRole
    status: UserStatus
    data_nascimento: datetime | None = None
    unidade_id: int | None = None
    setor_id: int | None = None
    area_atuacao: str | None = None
    data_criacao: datetime
    servicos_ids: list[int] = []

class EquipeUltimaAvaliacao(BaseModel):
    nota: int
    comentario: str | None = None
    data: datetime | None = None
    ticket_titulo: str | None = None

class EquipeMetrica(BaseModel):
    tecnico_id: int
    tecnico_nome: str
    total: int
    concluidos: int
    pendentes: int
    media_avaliacao: float | None = None
    distribuicao_notas: dict[int, int] = {}
    ultimas_avaliacoes: list[EquipeUltimaAvaliacao] = []
