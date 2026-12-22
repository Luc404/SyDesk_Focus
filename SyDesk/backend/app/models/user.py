from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow
from app.models.enums import UserRole, UserStatus

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    data_nascimento: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    senha: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[UserStatus] = mapped_column(
        SAEnum(UserStatus, name="user_status"), default=UserStatus.ATIVO,
        nullable=False, index=True)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role"), default=UserRole.USUARIO,
        nullable=False, index=True)
    # incrementado em logout/troca de senha: revoga tokens antigos (claim "ver")
    sessao_version: Mapped[int] = mapped_column(Integer, default=0, nullable=False,
                                               server_default="0")
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=utcnow,
                                                  nullable=False)
    unidade_id: Mapped[int | None] = mapped_column(
        ForeignKey("unidades.id", ondelete="SET NULL"), nullable=True, index=True)
    setor_id: Mapped[int | None] = mapped_column(
        ForeignKey("setores.id", ondelete="SET NULL"), nullable=True, index=True)
    area_atuacao: Mapped[str | None] = mapped_column(String(120), nullable=True)

    unidade = relationship("Unidade", back_populates="usuarios")
    setor = relationship("Setor", back_populates="usuarios", foreign_keys=[setor_id])
    tecnico_servicos = relationship(
        "TecnicoServico", back_populates="tecnico", cascade="all, delete-orphan")

    @property
    def servicos_ids(self) -> list[int]:
        """Preenchida automaticamente nos schemas de resposta."""
        return [ts.servico_id for ts in self.tecnico_servicos]
