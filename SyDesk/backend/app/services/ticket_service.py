from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, aliased
from app.ai import ai_service
from app.models import (MensagemTicket, Servico, Setor, Subservico, Ticket,
                        TicketCopia, Unidade, User)
from app.models.enums import TicketPrioridade, TicketStatus, UserRole
from app.schemas.ticket import TicketCreate, TicketUpdate
from app.websocket_manager import ticket_manager
from app.utils import utcnow

# ─────────────────────────── helpers ───────────────────────────
def obter_ticket(db: Session, ticket_id: int) -> Ticket:
    """Busca o chamado ou responde 404."""
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Chamado não encontrado.")
    return ticket

def _paginar(query, pagina: int, por_pagina: int):
    por_pagina = max(1, min(por_pagina, 100))
    total = query.order_by(None).count()
    itens = query.offset((pagina - 1) * por_pagina).limit(por_pagina).all()
    return itens, total

# ───────────────────── visibilidade ─────────────────────
def query_visiveis(db: Session, user: User):
    q = db.query(Ticket)
    if user.role in (UserRole.TECNICO, UserRole.ADMIN):
        return q
    setores = db.query(Setor.id).filter(Setor.gerente_id == user.id).all()
    ids_setores = [s.id for s in setores]
    if ids_setores:
        Cliente = aliased(User)
        return (q.join(Cliente, Ticket.cliente_id == Cliente.id)
                  .filter((Cliente.setor_id.in_(ids_setores)) | (Ticket.cliente_id == user.id)))
    return q.filter(Ticket.cliente_id == user.id)

def can_access(db: Session, user: User, ticket: Ticket) -> bool:
    return (query_visiveis(db, user).filter(Ticket.id == ticket.id).first() is not None)

def exigir_acesso(db: Session, user: User, ticket: Ticket) -> None:
    if not can_access(db, user, ticket):
        raise HTTPException(403, "Você não tem acesso a este chamado.")

# ───────────────────── atribuição ─────────────────────
def atribuir_tecnico_automaticamente(db: Session, ticket: Ticket) -> None:
    from sqlalchemy import func
    from app.models import TecnicoServico
    from app.models.enums import UserStatus

    cargas = (db.query(Ticket.tecnico_id, func.count(Ticket.id))
                .filter(Ticket.status.in_([TicketStatus.ABERTO, TicketStatus.EM_ANDAMENTO]),
                        Ticket.tecnico_id.isnot(None))
                .group_by(Ticket.tecnico_id).all())
    carga = {tid: total for tid, total in cargas}

    def escolher(query):
        tecnicos = query.all()
        return min(tecnicos, key=lambda t: (carga.get(t.id, 0), t.id)) if tecnicos else None

    habilitados = (db.query(User)
                     .join(TecnicoServico, TecnicoServico.user_id == User.id)
                     .filter(TecnicoServico.servico_id == ticket.servico_id,
                             User.role == UserRole.TECNICO,
                             User.status == UserStatus.ATIVO,
                             User.id != ticket.cliente_id))
    tecnico = escolher(habilitados)
    if tecnico is None:
        tecnico = escolher(db.query(User).filter(
            User.role == UserRole.TECNICO, User.status == UserStatus.ATIVO,
            User.id != ticket.cliente_id))
    ticket.tecnico_id = tecnico.id if tecnico else None

# ───────────────────── criação ─────────────────────
async def criar_ticket(db: Session, user: User, dados: TicketCreate) -> Ticket:
    servico = db.get(Servico, dados.servico_id)
    if servico is None:
        raise HTTPException(400, "Serviço inválido.")
    if dados.subservico_id is not None:
        sub = db.get(Subservico, dados.subservico_id)
        if sub is None or sub.servico_id != servico.id:
            raise HTTPException(400, "O subserviço informado não pertence ao serviço selecionado.")
    unidade_id = dados.unidade_id or user.unidade_id
    unidade = db.get(Unidade, unidade_id) if unidade_id else None
    if unidade_id is not None and unidade is None:
        raise HTTPException(400, "Unidade inválida.")

    classificacao = await ai_service.classificar_prioridade(
        dados.titulo, dados.descricao, dados.tipo_problema,
        servico.nome, unidade.nome if unidade else "")
    agora = utcnow()
    ticket = Ticket(
        titulo=dados.titulo.strip(), descricao=dados.descricao.strip(),
        cliente_id=user.id, servico_id=servico.id, subservico_id=dados.subservico_id,
        unidade_id=unidade_id, tipo_problema=dados.tipo_problema,
        requer_aprovacao_hardware=dados.requer_aprovacao_hardware,
        prioridade=TicketPrioridade(classificacao.prioridade),
        prioridade_ia=classificacao.origem in ("IA", "HIBRIDA"),
        prioridade_confianca=classificacao.confianca,
        prioridade_justificativa=(classificacao.justificativa or "")[:300],
        prioridade_origem=classificacao.origem,
        prioridade_classificada_em=agora,
        nivel=classificacao.nivel,
        nivel_confianca=classificacao.confianca_nivel,
        nivel_justificativa=(classificacao.justificativa_nivel or "")[:300],
        nivel_origem=classificacao.origem_nivel,
        nivel_classificado_em=agora,
    )
    db.add(ticket)
    db.flush()
    atribuir_tecnico_automaticamente(db, ticket)
    await ai_service.aplicar_resolucao_inicial(db, ticket)
    for uid in dict.fromkeys(dados.copias_user_ids):
        if uid != user.id and db.get(User, uid) is not None:
            db.add(TicketCopia(ticket_id=ticket.id, user_id=uid))
    db.commit()
    db.refresh(ticket)
    return ticket

# ───────────────────── leitura ─────────────────────
def listar_tickets(db: Session, user: User, pagina: int = 1,
                   por_pagina: int = 20, status: TicketStatus | None = None):
    q = query_visiveis(db, user)
    if status:
        q = q.filter(Ticket.status == status)
    return _paginar(q.order_by(Ticket.data_criacao.desc()), pagina, por_pagina)

def resumo_tickets(db: Session, user: User) -> dict:
    base = query_visiveis(db, user)
    return {
        "total": base.count(),
        "abertos": base.filter(Ticket.status == TicketStatus.ABERTO).count(),
        "em_andamento": base.filter(Ticket.status == TicketStatus.EM_ANDAMENTO).count(),
        "concluidos": base.filter(Ticket.status == TicketStatus.CONCLUIDO).count(),
    }

def _query_detalhes(db: Session, base, status: TicketStatus | None = None):
    Cliente = aliased(User)
    Tecnico = aliased(User)
    Gerente = aliased(User)
    q = (base.join(Cliente, Ticket.cliente_id == Cliente.id)
             .outerjoin(Tecnico, Ticket.tecnico_id == Tecnico.id)
             .outerjoin(Setor, Cliente.setor_id == Setor.id)
             .outerjoin(Gerente, Setor.gerente_id == Gerente.id)
             .outerjoin(Servico, Ticket.servico_id == Servico.id)
             .outerjoin(Subservico, Ticket.subservico_id == Subservico.id)
             .outerjoin(Unidade, Ticket.unidade_id == Unidade.id)
             .add_columns(Cliente.nome.label("cliente_nome"),
                          Setor.nome.label("setor_cliente"),
                          Gerente.nome.label("gerente_setor"),
                          Tecnico.nome.label("tecnico_nome"),
                          Servico.nome.label("servico_nome"),
                          Subservico.nome.label("subservico_nome"),
                          Unidade.nome.label("unidade_nome")))
    if status:
        q = q.filter(Ticket.status == status)
    return q.order_by(Ticket.data_criacao.desc())

def _serializar_detalhes(rows) -> list[dict]:
    from app.schemas.ticket import TicketResponse
    nomes = ("cliente_nome", "setor_cliente", "gerente_setor", "tecnico_nome",
             "servico_nome", "subservico_nome", "unidade_nome")
    saida = []
    for row in rows:
        ticket = row[0]
        item = TicketResponse.model_validate(ticket).model_dump(mode="json")
        for nome in nomes:
            item[nome] = row._mapping[nome]
        saida.append(item)
    return saida

def listar_detalhes(db: Session, user: User, pagina: int = 1,
                    por_pagina: int = 20, status: TicketStatus | None = None):
    rows, total = _paginar(_query_detalhes(db, query_visiveis(db, user), status),
                           pagina, por_pagina)
    return _serializar_detalhes(rows), total

def listar_todos_detalhes(db: Session) -> list[dict]:
    rows = _query_detalhes(db, db.query(Ticket)).limit(1000).all()
    return _serializar_detalhes(rows)

def contexto_para_ia(db: Session, ticket: Ticket) -> dict:
    cliente = db.get(User, ticket.cliente_id)
    return {
        "id": ticket.id, "titulo": ticket.titulo,
        "status": ticket.status.value, "prioridade": ticket.prioridade.value,
        "nivel": ticket.nivel,
        "servico": ticket.servico.nome if ticket.servico else None,
        "tecnico": ticket.tecnico.nome if ticket.tecnico else None,
        "setor_cliente": cliente.setor.nome if cliente and cliente.setor else None,
    }

# ───────────────────── atualização / remoção ─────────────────────
def atualizar_ticket(db: Session, user: User, ticket: Ticket, dados: TicketUpdate) -> Ticket:
    if user.role not in (UserRole.TECNICO, UserRole.ADMIN):
        raise HTTPException(403, "Apenas técnicos ou administradores podem editar chamados.")
    valores = dados.dados_para_update()
    if "servico_id" in valores or "subservico_id" in valores:
        servico_id = valores.get("servico_id", ticket.servico_id)
        sub_id = valores.get("subservico_id", ticket.subservico_id)
        if sub_id is not None:
            sub = db.get(Subservico, sub_id)
            if sub is None or sub.servico_id != servico_id:
                raise HTTPException(400, "O subserviço informado não pertence ao serviço selecionado.")
    for campo, valor in valores.items():
        if campo == "prioridade":      # prioridade nunca é editável
            continue
        setattr(ticket, campo, valor)
    ticket.data_atualizacao = utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket

def excluir_ticket(db: Session, user: User, ticket: Ticket) -> None:
    if user.role not in (UserRole.TECNICO, UserRole.ADMIN) and ticket.cliente_id != user.id:
        raise HTTPException(403, "Sem permissão para excluir este chamado.")
    db.delete(ticket)       # cascades do ORM apagam cópias e mensagens
    db.commit()

async def notificar_painel(db: Session) -> None:
    await ticket_manager.broadcast_lista(listar_todos_detalhes(db))

# ───────────────────── cópias ─────────────────────
def listar_copias(db: Session, user: User, ticket: Ticket) -> list[dict]:
    exigir_acesso(db, user, ticket)
    Autor = aliased(User)
    rows = (db.query(TicketCopia, Autor.nome)
              .join(Autor, TicketCopia.user_id == Autor.id)
              .filter(TicketCopia.ticket_id == ticket.id).all())
    return [{"id": c.id, "ticket_id": c.ticket_id, "user_id": c.user_id,
             "user_nome": nome} for c, nome in rows]

def adicionar_copias(db: Session, user: User, ticket: Ticket,
                     user_ids: list[int]) -> list[TicketCopia]:
    exigir_acesso(db, user, ticket)
    criadas = []
    for uid in dict.fromkeys(user_ids):
        if db.get(User, uid) is None:
            raise HTTPException(404, f"Usuário {uid} não encontrado.")
        if db.query(TicketCopia).filter_by(ticket_id=ticket.id, user_id=uid).first():
            raise HTTPException(409, "Usuário já está em cópia neste chamado.")
        copia = TicketCopia(ticket_id=ticket.id, user_id=uid)
        db.add(copia)
        criadas.append(copia)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Usuário já está em cópia neste chamado.")
    return criadas

def remover_copia(db: Session, user: User, ticket: Ticket, copia_id: int) -> None:
    exigir_acesso(db, user, ticket)
    copia = db.query(TicketCopia).filter_by(id=copia_id, ticket_id=ticket.id).first()
    if copia is None:
        raise HTTPException(404, "Cópia não encontrada.")
    db.delete(copia)
    db.commit()

# ───────────────────── mensagens e fluxo ─────────────────────
def _gravar_mensagem(db: Session, ticket: Ticket, autor_id: int | None,
                     autor_nome: str, autor_tipo: str, conteudo: str) -> MensagemTicket:
    msg = MensagemTicket(ticket_id=ticket.id, autor_id=autor_id,
                         autor_nome=autor_nome, autor_tipo=autor_tipo,
                         conteudo=conteudo[:4000])
    db.add(msg)
    return msg

def listar_mensagens(db: Session, user: User, ticket: Ticket):
    exigir_acesso(db, user, ticket)
    return (db.query(MensagemTicket)
              .filter(MensagemTicket.ticket_id == ticket.id)
              .order_by(MensagemTicket.data_envio).all())

async def enviar_mensagem(db: Session, user: User, ticket: Ticket, conteudo: str):
    exigir_acesso(db, user, ticket)
    msg = _gravar_mensagem(db, ticket, user.id, user.nome, user.role.value, conteudo)
    db.commit()
    db.refresh(msg)
    if user.role == UserRole.USUARIO and ticket.tipo_problema == "duvida":
        resposta = await ai_service.responder_duvida_ticket(db, user, ticket)
        if resposta:
            _gravar_mensagem(db, ticket, None, "Visse (IA)", "IA", resposta)
            db.commit()
    return msg

def corrigir_nivel(db: Session, ticket: Ticket, nivel: str, user: User) -> Ticket:
    ticket.nivel = nivel
    ticket.nivel_origem = "MANUAL"
    ticket.nivel_confianca = 1.0
    ticket.nivel_justificativa = f"Nível ajustado manualmente por {user.nome}."
    ticket.nivel_classificado_em = utcnow()
    ticket.data_atualizacao = utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket

def concluir_ticket(db: Session, user: User, ticket: Ticket) -> Ticket:
    if user.role not in (UserRole.TECNICO, UserRole.ADMIN):
        raise HTTPException(403, "Apenas técnicos podem concluir chamados.")
    if ticket.status in (TicketStatus.CANCELADO, TicketStatus.CONCLUIDO):
        raise HTTPException(400, "Este chamado não pode ser concluído.")
    if ticket.status == TicketStatus.EM_ANDAMENTO:
        raise HTTPException(400, "O chamado já está aguardando validação.")
    ticket.status = TicketStatus.EM_ANDAMENTO
    ticket.resolucao_validada = None
    ticket.resolucao_validada_em = None
    ticket.validada_por_id = None
    ticket.feedback_resolucao = None
    if ticket.tecnico_id is None:
        ticket.tecnico_id = user.id
    ticket.data_atualizacao = utcnow()
    _gravar_mensagem(db, ticket, None, "Sistema", "SISTEMA",
                     "Atendimento concluído pelo técnico. Aguardando validação do solicitante.")
    db.commit()
    db.refresh(ticket)
    return ticket

def validar_resolucao(db: Session, user: User, ticket: Ticket,
                      validado: bool, feedback: str | None) -> Ticket:
    if ticket.cliente_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(403, "Apenas o solicitante pode validar a resolução.")
    if ticket.status != TicketStatus.EM_ANDAMENTO:
        raise HTTPException(400, "O chamado não está aguardando validação.")
    if not validado and not (feedback or "").strip():
        raise HTTPException(400, "Informe o motivo para devolver o chamado.")
    ticket.resolucao_validada = validado
    ticket.resolucao_validada_em = utcnow()
    ticket.validada_por_id = user.id
    ticket.feedback_resolucao = feedback
    ticket.status = TicketStatus.CONCLUIDO if validado else TicketStatus.ABERTO
    ticket.data_atualizacao = utcnow()
    _gravar_mensagem(db, ticket, None, "Sistema", "SISTEMA",
                     "Resolução validada pelo solicitante." if validado
                     else f"Resolução devolvida pelo solicitante: {feedback}")
    db.commit()
    db.refresh(ticket)
    return ticket

def avaliar_ticket(db: Session, user: User, ticket: Ticket,
                   nota: int, comentario: str | None) -> Ticket:
    if ticket.cliente_id != user.id:
        raise HTTPException(403, "Apenas o solicitante pode avaliar o atendimento.")
    if ticket.status != TicketStatus.CONCLUIDO:
        raise HTTPException(400, "Só é possível avaliar chamados concluídos.")
    if ticket.tecnico_id is None:
        raise HTTPException(400, "O chamado não possui técnico responsável para avaliar.")
    if ticket.avaliacao_nota is not None:
        raise HTTPException(409, "Este chamado já foi avaliado.")
    ticket.avaliacao_nota = nota
    ticket.avaliacao_comentario = comentario
    ticket.avaliacao_em = utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket

def aprovar_hardware(db: Session, user: User, ticket: Ticket, dados) -> Ticket:
    if not ticket.requer_aprovacao_hardware:
        raise HTTPException(400, "Este chamado não requer aprovação de hardware.")
    autorizado = user.role == UserRole.ADMIN
    if not autorizado:
        cliente = db.get(User, ticket.cliente_id)
        autorizado = bool(
            cliente and cliente.setor_id and
            db.query(Setor).filter(Setor.id == cliente.setor_id,
                                   Setor.gerente_id == user.id).first())
    if not autorizado:
        raise HTTPException(403, "Apenas o administrador ou o gestor do setor do cliente podem aprovar.")
    ticket.aprovacao_hardware = dados.aprovacao
    ticket.aprovacao_hardware_justificativa = dados.justificativa
    ticket.aprovado_por_id = user.id
    ticket.aprovado_em = utcnow()
    ticket.data_atualizacao = utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket
