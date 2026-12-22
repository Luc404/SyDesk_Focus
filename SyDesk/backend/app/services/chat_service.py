from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import GrupoConversa, GrupoMensagem, GrupoParticipante, MensagemChat, User

def listar_mensagens_gerais(db: Session, limite: int = 50) -> list[dict]:
    limite = max(1, min(limite, 200))
    rows = (db.query(MensagemChat)
              .order_by(MensagemChat.data_envio.desc()).limit(limite).all())
    rows.reverse()
    return [{"id": m.id, "autor_id": m.autor_id,
             "autor_nome": m.autor.nome if m.autor else None,
             "conteudo": m.conteudo,
             "data_envio": m.data_envio.isoformat()} for m in rows]

def gravar_mensagem(db: Session, user: User, conteudo: str,
                    grupo_id: int | None = None) -> dict:
    conteudo = (conteudo or "").strip()[:2000]
    if not conteudo:
        raise HTTPException(422, "Mensagem vazia.")
    if grupo_id is None:
        msg = MensagemChat(autor_id=user.id, conteudo=conteudo)
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return {"id": msg.id, "autor_id": user.id, "autor_nome": user.nome,
                "conteudo": msg.conteudo, "data_envio": msg.data_envio.isoformat(),
                "grupo_id": None}
    exigir_participante(db, grupo_id, user.id)
    msg = GrupoMensagem(grupo_id=grupo_id, autor_id=user.id, conteudo=conteudo)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"id": msg.id, "autor_id": user.id, "autor_nome": user.nome,
            "conteudo": msg.conteudo, "data_envio": msg.data_envio.isoformat(),
            "grupo_id": grupo_id}

# ─────────────────────────── grupos ───────────────────────────
def exigir_participante(db: Session, grupo_id: int, user_id: int) -> None:
    existe = db.query(GrupoParticipante).filter_by(
        grupo_id=grupo_id, user_id=user_id).first()
    if not existe:
        raise HTTPException(403, "Você não participa desta conversa.")

def eh_participante(db: Session, grupo_id: int, user_id: int) -> bool:
    return db.query(GrupoParticipante).filter_by(
        grupo_id=grupo_id, user_id=user_id).first() is not None

def _serializar_grupo(grupo: GrupoConversa) -> dict:
    return {"id": grupo.id, "nome": grupo.nome, "descricao": grupo.descricao,
            "criador_id": grupo.criador_id,
            "participantes_ids": [p.user_id for p in grupo.participantes]}

def listar_grupos(db: Session, user: User) -> list[dict]:
    grupos = (db.query(GrupoConversa)
                .join(GrupoParticipante, GrupoParticipante.grupo_id == GrupoConversa.id)
                .filter(GrupoParticipante.user_id == user.id)
                .order_by(GrupoConversa.nome).all())
    return [_serializar_grupo(g) for g in grupos]

def criar_grupo(db: Session, user: User, nome: str, descricao: str | None) -> dict:
    grupo = GrupoConversa(nome=nome.strip(), descricao=descricao, criador_id=user.id)
    db.add(grupo)
    db.flush()
    db.add(GrupoParticipante(grupo_id=grupo.id, user_id=user.id))
    db.commit()
    db.refresh(grupo)
    return _serializar_grupo(grupo)

def obter_grupo(db: Session, user: User, grupo_id: int) -> dict:
    exigir_participante(db, grupo_id, user.id)
    grupo = db.get(GrupoConversa, grupo_id)
    if grupo is None:
        raise HTTPException(404, "Grupo não encontrado.")
    return _serializar_grupo(grupo)

def adicionar_participante(db: Session, user: User, grupo_id: int, email: str) -> dict:
    exigir_participante(db, grupo_id, user.id)
    convidado = (db.query(User)
                   .filter(User.email == email.strip().lower()).first())
    if convidado is None:
        raise HTTPException(404, "Usuário não encontrado.")
    if eh_participante(db, grupo_id, convidado.id):
        raise HTTPException(409, "Usuário já participa do grupo.")
    db.add(GrupoParticipante(grupo_id=grupo_id, user_id=convidado.id))
    db.commit()
    grupo = db.get(GrupoConversa, grupo_id)
    db.refresh(grupo)
    return _serializar_grupo(grupo)

def sair_do_grupo(db: Session, user: User, grupo_id: int) -> None:
    exigir_participante(db, grupo_id, user.id)
    (db.query(GrupoParticipante)
       .filter_by(grupo_id=grupo_id, user_id=user.id).delete())
    db.commit()

def listar_mensagens_grupo(db: Session, user: User, grupo_id: int,
                          limite: int = 100) -> list[dict]:
    exigir_participante(db, grupo_id, user.id)
    limite = max(1, min(limite, 200))
    rows = (db.query(GrupoMensagem)
              .filter(GrupoMensagem.grupo_id == grupo_id)
              .order_by(GrupoMensagem.data_envio.desc()).limit(limite).all())
    rows.reverse()
    return [{"id": m.id, "grupo_id": m.grupo_id, "autor_id": m.autor_id,
             "autor_nome": m.autor.nome if m.autor else None,
             "conteudo": m.conteudo, "data_envio": m.data_envio.isoformat()}
            for m in rows]
