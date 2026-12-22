from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow

class GrupoConversa(Base):
    __tablename__ = "grupos_conversa"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    criador_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=utcnow,
                                                  nullable=False)

    criador = relationship("User")
    participantes = relationship("GrupoParticipante", back_populates="grupo",
                                 cascade="all, delete-orphan")
    mensagens = relationship("GrupoMensagem", back_populates="grupo",
                             cascade="all, delete-orphan")

class GrupoParticipante(Base):
    __tablename__ = "grupo_participantes"
    __table_args__ = (UniqueConstraint("grupo_id", "user_id", name="uq_grupo_participante"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    grupo_id: Mapped[int] = mapped_column(
        ForeignKey("grupos_conversa.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    data_entrada: Mapped[datetime] = mapped_column(DateTime, default=utcnow,
                                                  nullable=False)

    grupo = relationship("GrupoConversa", back_populates="participantes")
    user = relationship("User")

class GrupoMensagem(Base):
    __tablename__ = "grupo_mensagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    grupo_id: Mapped[int] = mapped_column(
        ForeignKey("grupos_conversa.id", ondelete="CASCADE"), nullable=False, index=True)
    autor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    conteudo: Mapped[str] = mapped_column(String(2000), nullable=False)
    data_envio: Mapped[datetime] = mapped_column(DateTime, default=utcnow,
                                                nullable=False)

    grupo = relationship("GrupoConversa", back_populates="mensagens")
    autor = relationship("User")
