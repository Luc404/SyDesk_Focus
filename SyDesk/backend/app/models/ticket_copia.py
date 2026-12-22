from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class TicketCopia(Base):
    __tablename__ = "ticket_copias"
    __table_args__ = (UniqueConstraint("ticket_id", "user_id", name="uq_ticket_copia"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    ticket = relationship("Ticket", back_populates="copias")
    user = relationship("User")