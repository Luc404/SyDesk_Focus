import secrets
from sqlalchemy.orm import Session
from app.config import settings
from app.models import Setor, Unidade, User
from app.models.enums import UserRole, UserStatus
from app.security import hash_senha

def executar_seed(db: Session) -> None:
    try:
        matriz = db.query(Unidade).filter(Unidade.nome == "Matriz").first()
        if not matriz:
            matriz = Unidade(nome="Matriz")
            db.add(matriz)
            db.flush()
        for nome in ("Suporte de TI", "RH", "Contabilidade", "Logística"):
            if not db.query(Setor).filter(Setor.nome == nome).first():
                db.add(Setor(nome=nome))
        db.flush()
        suporte = db.query(Setor).filter(Setor.nome == "Suporte de TI").first()
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL.lower()).first()
        if not admin:
            senha = (settings.ADMIN_PASSWORD or settings.MASTER_KEY
                     or secrets.token_urlsafe(12))
            admin = User(
                nome="Administrador", email=settings.ADMIN_EMAIL.lower(),
                senha=hash_senha(senha), role=UserRole.ADMIN,
                status=UserStatus.ATIVO, unidade_id=matriz.id, setor_id=suporte.id)
            db.add(admin)
            if not settings.ADMIN_PASSWORD and not settings.MASTER_KEY:
                print(f"[seed] Senha inicial do admin: {senha}")
        # técnicos sem setor → Suporte de TI
        for tecnico in db.query(User).filter(User.role == UserRole.TECNICO,
                                             User.setor_id.is_(None)):
            tecnico.setor_id = suporte.id
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"[seed] Aviso: falha no seed (a API continua): {exc}")
