from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from app.models.enums import TicketStatus, TicketPrioridade
from app.schemas.partial import PartialUpdate

class TicketCreate(BaseModel):
    titulo: str = Field(min_length=5, max_length=200)
    descricao: str = Field(min_length=10)
    servico_id: int
    subservico_id: int | None = None
    unidade_id: int | None = None
    tipo_problema: Literal["duvida", "defeito"] = "defeito"
    requer_aprovacao_hardware: bool = False
    copias_user_ids: list[int] = []

class TicketUpdate(PartialUpdate):
    titulo: str | None = Field(default=None, min_length=5, max_length=200)
    descricao: str | None = Field(default=None, min_length=10)
    status: TicketStatus | None = None
    servico_id: int | None = None
    subservico_id: int | None = None
    unidade_id: int | None = None
    tecnico_id: int | None = None
    # observação: "prioridade" NÃO existe aqui de propósito
    campos_limpaveis = {"subservico_id", "tecnico_id", "unidade_id"}

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    descricao: str
    status: TicketStatus
    prioridade: TicketPrioridade
    prioridade_ia: bool = False
    prioridade_confianca: float | None = None
    prioridade_justificativa: str | None = None
    prioridade_origem: str | None = None
    prioridade_classificada_em: datetime | None = None
    nivel: str | None = None
    nivel_confianca: float | None = None
    nivel_justificativa: str | None = None
    nivel_origem: str | None = None
    nivel_classificado_em: datetime | None = None
    resposta_ia: str | None = None
    resolvido_pela_ia: bool = False
    resolucao_validada: bool | None = None
    resolucao_validada_em: datetime | None = None
    validada_por_id: int | None = None
    feedback_resolucao: str | None = None
    requer_aprovacao_hardware: bool = False
    aprovacao_hardware: str | None = None
    aprovacao_hardware_justificativa: str | None = None
    aprovado_por_id: int | None = None
    aprovado_em: datetime | None = None
    avaliacao_nota: int | None = None
    avaliacao_comentario: str | None = None
    avaliacao_em: datetime | None = None
    cliente_id: int
    tecnico_id: int | None = None
    servico_id: int | None = None
    subservico_id: int | None = None
    unidade_id: int | None = None
    tipo_problema: str
    data_criacao: datetime
    data_atualizacao: datetime
    # nomes resolvidos (preenchidos em /tickets/detalhes)
    cliente_nome: str | None = None
    setor_cliente: str | None = None
    gerente_setor: str | None = None
    tecnico_nome: str | None = None
    servico_nome: str | None = None
    subservico_nome: str | None = None
    unidade_nome: str | None = None

class TicketResumoResponse(BaseModel):
    total: int
    abertos: int
    em_andamento: int
    concluidos: int

class MensagemTicketCreate(BaseModel):
    conteudo: str = Field(min_length=1, max_length=4000)

class MensagemTicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    autor_id: int | None = None
    autor_nome: str
    autor_tipo: str
    conteudo: str
    data_envio: datetime

class NivelUpdate(BaseModel):
    nivel: Literal["N1", "N2", "N3"]

class ValidarResolucaoRequest(BaseModel):
    validado: bool
    feedback: str | None = Field(default=None, max_length=2000)

class AvaliarRequest(BaseModel):
    nota: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=2000)

class AprovarHardwareRequest(BaseModel):
    aprovacao: Literal["APROVADO", "REPROVADO"]
    justificativa: str | None = Field(default=None, max_length=2000)

class CopiaCreate(BaseModel):
    user_ids: list[int] = Field(min_length=1)

class CopiaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    user_id: int
    user_nome: str | None = None
