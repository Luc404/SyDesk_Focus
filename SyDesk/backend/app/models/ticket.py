from datetime import datetime
from sqlalchemy import (String, Text, Integer, Float, Boolean, DateTime,
                        ForeignKey, Enum as SAEnum)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow
from app.models.enums import TicketStatus, TicketPrioridade

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        SAEnum(TicketStatus, name="ticket_status"), default=TicketStatus.ABERTO,
        nullable=False, index=True)
    prioridade: Mapped[TicketPrioridade] = mapped_column(
        SAEnum(TicketPrioridade, name="ticket_prioridade"),
        default=TicketPrioridade.BAIXA, nullable=False, index=True)

    # ── Auditoria da prioridade (IA / regras) ──────────────────────
    prioridade_ia: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    prioridade_confianca: Mapped[float | None] = mapped_column(Float, nullable=True)
    prioridade_justificativa: Mapped[str | None] = mapped_column(Text, nullable=True)
    prioridade_origem: Mapped[str | None] = mapped_column(String(20), nullable=True)
    prioridade_classificada_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # ── Nível de atendimento ───────────────────────────────────────
    nivel: Mapped[str | None] = mapped_column(String(2), nullable=True)
    nivel_confianca: Mapped[float | None] = mapped_column(Float, nullable=True)
    nivel_justificativa: Mapped[str | None] = mapped_column(Text, nullable=True)
    nivel_origem: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nivel_classificado_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # ── Fluxo / validação ──────────────────────────────────────────
    resposta_ia: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolvido_pela_ia: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    resolucao_validada: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    resolucao_validada_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    validada_por_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    feedback_resolucao: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ── Aprovação de hardware ──────────────────────────────────────
    requer_aprovacao_hardware: Mapped[bool] = mapped_column(Boolean, default=False,
                                                           nullable=False)
    aprovacao_hardware: Mapped[str | None] = mapped_column(String(20), nullable=True)
    aprovacao_hardware_justificativa: Mapped[str | None] = mapped_column(Text, nullable=True)
    aprovado_por_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    aprovado_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # ── Avaliação ─────────────────────────────────────────────────
    avaliacao_nota: Mapped[int | None] = mapped_column(Integer, nullable=True)
    avaliacao_comentario: Mapped[str | None] = mapped_column(Text, nullable=True)
    avaliacao_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # ── Datas e vínculos ──────────────────────────────────────────
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=utcnow,
                                                  nullable=False, index=True)
    data_atualizacao: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow, nullable=False)
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True)
    tecnico_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    servico_id: Mapped[int | None] = mapped_column(
        ForeignKey("servicos.id", ondelete="SET NULL"), nullable=True)
    subservico_id: Mapped[int | None] = mapped_column(
        ForeignKey("subservicos.id", ondelete="SET NULL"), nullable=True)
    unidade_id: Mapped[int | None] = mapped_column(
        ForeignKey("unidades.id", ondelete="SET NULL"), nullable=True)
    tipo_problema: Mapped[str] = mapped_column(String(20), default="defeito",
                                              nullable=False)

    # atenção: 4 FKs para users → todas as relationships precisam de foreign_keys
    cliente = relationship("User", foreign_keys=[cliente_id])
    tecnico = relationship("User", foreign_keys=[tecnico_id])
    validada_por = relationship("User", foreign_keys=[validada_por_id])
    aprovado_por = relationship("User", foreign_keys=[aprovado_por_id])
    servico = relationship("Servico", back_populates="tickets")
    subservico = relationship("Subservico", back_populates="tickets")
    unidade = relationship("Unidade", back_populates="tickets")
    copias = relationship("TicketCopia", back_populates="ticket",
                          cascade="all, delete-orphan")
    mensagens = relationship("MensagemTicket", back_populates="ticket",
                             cascade="all, delete-orphan",
                             order_by="MensagemTicket.data_envio")
