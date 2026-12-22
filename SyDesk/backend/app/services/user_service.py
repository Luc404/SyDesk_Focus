from sqlalchemy import func
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Convidado, Servico, Setor, TecnicoServico, Ticket, Unidade, User
from app.models.enums import TicketStatus, UserRole
from app.schemas.user import EquipeMetrica, EquipeUltimaAvaliacao, UserCreate, UserUpdate
from app.security import hash_senha
from app.services.auth_service import validar_senha_nova

def _id_por_nome(db: Session, model, nome: str) -> int | None:
    registro = db.query(model).filter(model.nome == nome).first()
    return registro.id if registro else None

def listar_usuarios(db: Session) -> list[User]:
    return db.query(User).order_by(User.nome).all()

def criar_usuario(db: Session, dados: UserCreate) -> User:
    email = dados.email.strip().lower()
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(409, "Já existe um usuário com este e-mail.")
    validar_senha_nova(dados.senha)
    convite = db.query(Convidado).filter(func.lower(Convidado.email) == email).first()
    unidade_id = (dados.unidade_id or (convite.unidade_id if convite else None)
                  or _id_por_nome(db, Unidade, "Matriz"))
    setor_id = dados.setor_id or (convite.setor_id if convite else None)
    if dados.role == UserRole.TECNICO and setor_id is None:
        setor_id = _id_por_nome(db, Setor, "Suporte de TI")
    novo = User(
        nome=dados.nome.strip(), email=email, senha=hash_senha(dados.senha),
        role=dados.role, status=dados.status,
        data_nascimento=dados.data_nascimento,
        unidade_id=unidade_id, setor_id=setor_id,
        area_atuacao=dados.area_atuacao or (convite.area_atuacao if convite else None),
    )
    db.add(novo)
    db.flush()
    if dados.servicos_ids:
        _sincronizar_servicos(db, novo, dados.servicos_ids)
    if convite:
        db.delete(convite)
    db.commit()
    db.refresh(novo)
    return novo

def _sincronizar_servicos(db: Session, tecnico: User, servicos_ids: list[int]) -> None:
    if tecnico.role != UserRole.TECNICO:
        raise HTTPException(400, "Serviços só podem ser atribuídos a técnicos.")
    db.query(TecnicoServico).filter(TecnicoServico.user_id == tecnico.id).delete()
    for sid in dict.fromkeys(servicos_ids):
        if db.get(Servico, sid) is None:
            raise HTTPException(404, f"Serviço {sid} não encontrado.")
        db.add(TecnicoServico(user_id=tecnico.id, servico_id=sid))

def atualizar_usuario(db: Session, ator: User, alvo: User, dados: UserUpdate) -> User:
    valores = dados.dados_para_update()
    eh_admin = ator.role == UserRole.ADMIN
    proprio = ator.id == alvo.id
    if not (proprio or eh_admin or ator.role == UserRole.TECNICO):
        raise HTTPException(403, "Sem permissão para editar este usuário.")
    if ("role" in valores or "status" in valores) and not eh_admin:
        raise HTTPException(403, "Apenas administradores podem alterar papel ou status.")
    if ("email" in valores or "senha" in valores) and not proprio and not eh_admin:
        raise HTTPException(403, "Apenas administradores podem alterar e-mail ou senha de terceiros.")
    if "servicos_ids" in valores:
        servicos = valores.pop("servicos_ids")
        if not (eh_admin or proprio):
            raise HTTPException(403, "Sem permissão para alterar os serviços do técnico.")
        _sincronizar_servicos(db, alvo, servicos)
    if "email" in valores:
        novo_email = valores["email"].strip().lower()
        outro = (db.query(User).filter(func.lower(User.email) == novo_email,
                                       User.id != alvo.id).first())
        if outro:
            raise HTTPException(409, "Já existe um usuário com este e-mail.")
        valores["email"] = novo_email
    if "senha" in valores:
        validar_senha_nova(valores["senha"])
        valores["senha"] = hash_senha(valores["senha"])
        alvo.sessao_version += 1         # revoga sessões antigas
    for campo, valor in valores.items():
        setattr(alvo, campo, valor)
    db.commit()
    db.refresh(alvo)
    return alvo

def excluir_usuario(db: Session, ator: User, alvo: User) -> None:
    if ator.id == alvo.id:
        raise HTTPException(400, "Você não pode excluir a própria conta.")
    if db.query(Ticket).filter(Ticket.cliente_id == alvo.id).first():
        raise HTTPException(409, "Usuário possui chamados vinculados. Desative-o em vez de excluir.")
    db.query(Setor).filter(Setor.gerente_id == alvo.id).update({"gerente_id": None})
    db.query(TecnicoServico).filter(TecnicoServico.user_id == alvo.id).delete()
    db.query(Ticket).filter(Ticket.tecnico_id == alvo.id).update({"tecnico_id": None})
    db.delete(alvo)
    db.commit()

def metricas_equipe(db: Session) -> list[EquipeMetrica]:
    tecnicos = (db.query(User).filter(User.role == UserRole.TECNICO)
                  .order_by(User.nome).all())
    resultado = []
    for tecnico in tecnicos:
        tickets = db.query(Ticket).filter(Ticket.tecnico_id == tecnico.id).all()
        notas = [t.avaliacao_nota for t in tickets if t.avaliacao_nota]
        avaliados = sorted(
            [t for t in tickets if t.avaliacao_nota],
            key=lambda t: t.avaliacao_em or t.data_criacao, reverse=True)[:3]
        resultado.append(EquipeMetrica(
            tecnico_id=tecnico.id, tecnico_nome=tecnico.nome,
            total=len(tickets),
            concluidos=sum(1 for t in tickets if t.status == TicketStatus.CONCLUIDO),
            pendentes=sum(1 for t in tickets
                          if t.status in (TicketStatus.ABERTO, TicketStatus.EM_ANDAMENTO)),
            media_avaliacao=round(sum(notas) / len(notas), 2) if notas else None,
            distribuicao_notas={n: notas.count(n) for n in range(1, 6)},
            ultimas_avaliacoes=[
                EquipeUltimaAvaliacao(nota=t.avaliacao_nota,
                                      comentario=t.avaliacao_comentario,
                                      data=t.avaliacao_em, ticket_titulo=t.titulo)
                for t in avaliados]))
    return resultado
