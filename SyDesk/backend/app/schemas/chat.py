from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class HistoricoItem(BaseModel):
    role: Literal["user", "assistant"]     # o cliente NUNCA envia "system"
    content: str = Field(max_length=4000)

class ChatRequest(BaseModel):
    mensagem: str = Field(min_length=1, max_length=2000)
    historico: list[HistoricoItem] = []
    ticket_id: int | None = None

class ChatResponse(BaseModel):
    resposta: str
    modelo: str
    fontes: list[str] = []
    sugestoes: list[str] = []

class MensagemChatCreate(BaseModel):
    conteudo: str = Field(min_length=1, max_length=2000)

class MensagemChatResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    autor_id: int
    autor_nome: str | None = None
    conteudo: str
    data_envio: datetime

class GrupoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    descricao: str | None = None

class GrupoResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None = None
    criador_id: int
    participantes_ids: list[int] = []

class ParticipanteAdd(BaseModel):
    email: EmailStr

class GrupoMensagemCreate(BaseModel):
    conteudo: str = Field(min_length=1, max_length=2000)

class GrupoMensagemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    grupo_id: int
    autor_id: int
    autor_nome: str | None = None
    conteudo: str
    data_envio: datetime
