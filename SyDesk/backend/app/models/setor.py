from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Setor(Base):
    __tablename__ = "setores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    # FK lógica para users.id (ciclo users ↔ setores resolvido na aplicação).
    # Em PostgreSQL a constraint real é criada pela migração leve em main.py.
    gerente_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    gerente = relationship(
        "User",
        primaryjoin="Setor.gerente_id == User.id",
        foreign_keys="Setor.gerente_id",
        post_update=True,
    )
    usuarios = relationship("User", back_populates="setor", foreign_keys="User.setor_id")
    servicos = relationship("Servico", back_populates="setor")
