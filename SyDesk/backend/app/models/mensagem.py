from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow

class MensagemChat(Base):
    __tablename__ = "mensagens_chat"

    id: Mapped[int] = mapped_column(primary_key=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("users.id",ondelete="CASCADE"), nullable=False, index=True)
    conteudo: Mapped[str] = mapped_column(String(2000), nullable=False)
    data_envio: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False, index=True)

    autor = relationship("User")

class MensagemTicket(Base):
    __tablename__ = "mensagens_tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    autor_nome: Mapped[str] = mapped_column(String(120), nullable=False)
    autor_tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    conteudo: Mapped[str] = mapped_column(String(4000), nullable=False)
    data_envio: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="mensagens")
    autor = relationship("User", foreign_keys=[autor_id])