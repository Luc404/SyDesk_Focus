from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils import utcnow
from app.models.enums import ConvidadoRole

class Convidado(Base):
    __tablename__ = "convidados"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    role: Mapped[ConvidadoRole] = mapped_column(SAEnum(ConvidadoRole, name="convidado_role"), default=ConvidadoRole.USUARIO, nullable=False)
    unidade_id: Mapped[int | None] = mapped_column(ForeignKey("unidades.id", ondelete="SET NULL"),nullable=True)
    setor_id: Mapped[int | None] = mapped_column(ForeignKey("setores.id", ondelete="SET NULL"), nullable=True)
    area_atuacao: Mapped[str | None] = mapped_column(String(120), nullable=True)
    data_criacao: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    unidade = relationship("Unidade")
    setor = relationship("Setor")