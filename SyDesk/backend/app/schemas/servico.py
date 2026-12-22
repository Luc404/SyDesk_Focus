from pydantic import BaseModel, ConfigDict, Field
from app.schemas.partial import PartialUpdate

class ServicoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    descricao: str | None = None
    icone: str | None = Field(default=None, max_length=60)
    setor_id: int | None = None

class ServicoUpdate(PartialUpdate):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    descricao: str | None = None
    icone: str | None = Field(default=None, max_length=60)
    setor_id: int | None = None
    campos_limpaveis = {"descricao", "icone", "setor_id"}

class ServicoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    descricao: str | None = None
    icone: str | None = None
    setor_id: int | None = None
    setor_nome: str | None = None

class SubservicoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    descricao: str | None = None
    servico_id: int

class SubservicoUpdate(PartialUpdate):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    descricao: str | None = None
    servico_id: int | None = None
    campos_limpaveis = {"descricao"}

class SubservicoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    descricao: str | None = None
    servico_id: int

class UnidadeCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)

class UnidadeUpdate(PartialUpdate):
    nome: str | None = Field(default=None, min_length=2, max_length=120)

class UnidadeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str

class SetorCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    gerente_id: int | None = None

class SetorUpdate(PartialUpdate):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    gerente_id: int | None = None
    campos_limpaveis = {"gerente_id"}

class SetorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    gerente_id: int | None = None
    gerente_nome: str | None = None
