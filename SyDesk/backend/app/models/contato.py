from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow

class Contato(Base):
    __tablename__ = "contatos"
    __table_args__ = (UniqueConstraint("user_id", "contato_id", name="uq_contato_user"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    contato_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    apelido: Mapped[str | None] = mapped_column(String(120), nullable=True)
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    usuario = relationship("User", foreign_keys=[user_id])
    contato = relationship("User", foreign_keys=[contato_id])