from sqlalchemy import String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Servico(Base):
    __tablename__ = "servicos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    icone: Mapped[str | None] = mapped_column(String(60), nullable=True)
    setor_id: Mapped[int | None] = mapped_column(
        ForeignKey("setores.id", ondelete="SET NULL"), nullable=True, index=True)

    setor = relationship("Setor", back_populates="servicos")
    subservicos = relationship("Subservico", back_populates="servico",
                               cascade="all, delete-orphan")
    tecnicos = relationship("TecnicoServico", back_populates="servico",
                            cascade="all, delete-orphan")
    tickets = relationship("Ticket", back_populates="servico")

class Subservico(Base):
    __tablename__ = "subservicos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    servico_id: Mapped[int] = mapped_column(
        ForeignKey("servicos.id", ondelete="CASCADE"), nullable=False, index=True)

    servico = relationship("Servico", back_populates="subservicos")
    tickets = relationship("Ticket", back_populates="subservico")

class TecnicoServico(Base):
    __tablename__ = "tecnico_servicos"
    __table_args__ = (UniqueConstraint("user_id", "servico_id", name="uq_tecnico_servico"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    servico_id: Mapped[int] = mapped_column(
        ForeignKey("servicos.id", ondelete="CASCADE"), nullable=False, index=True)

    tecnico = relationship("User", back_populates="tecnico_servicos")
    servico = relationship("Servico", back_populates="tecnicos")
