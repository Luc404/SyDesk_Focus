from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import User
from app.models.enums import TicketStatus, UserRole
from app.schemas.ticket import (AprovarHardwareRequest, AvaliarRequest, CopiaCreate,
                                MensagemTicketCreate, MensagemTicketResponse,
                                NivelUpdate, TicketCreate, TicketResponse,
                                TicketResumoResponse, TicketUpdate,
                                ValidarResolucaoRequest)
from app.services import ticket_service

router = APIRouter(prefix="/tickets", tags=["Chamados"])

@router.post("", response_model=TicketResponse, status_code=201)
async def criar_ticket(dados: TicketCreate,
                       user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    ticket = await ticket_service.criar_ticket(db, user, dados)
    await ticket_service.notificar_painel(db)
    return ticket

@router.get("", response_model=list[TicketResponse])
def listar_tickets(pagina: int = 1, por_pagina: int = 20,
                   status: TicketStatus | None = None,
                   response: Response = None,
                   user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    itens, total = ticket_service.listar_tickets(db, user, pagina, por_pagina, status)
    response.headers["X-Total-Count"] = str(total)
    return itens

@router.get("/resumo", response_model=TicketResumoResponse)
def resumo(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ticket_service.resumo_tickets(db, user)

@router.get("/detalhes")
def detalhes(pagina: int = 1, por_pagina: int = 20,
             status: TicketStatus | None = None, response: Response = None,
             user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    itens, total = ticket_service.listar_detalhes(db, user, pagina, por_pagina, status)
    response.headers["X-Total-Count"] = str(total)
    return itens

@router.get("/{ticket_id}", response_model=TicketResponse)
def obter_ticket(ticket_id: int, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    ticket_service.exigir_acesso(db, user, ticket)
    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
def atualizar_ticket(ticket_id: int, dados: TicketUpdate,
                     user: User = Depends(require_roles(UserRole.TECNICO, UserRole.ADMIN)),
                     db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.atualizar_ticket(db, user, ticket, dados)

@router.delete("/{ticket_id}", status_code=204)
async def excluir_ticket(ticket_id: int, user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    ticket_service.excluir_ticket(db, user, ticket)
    await ticket_service.notificar_painel(db)

# ── cópias ─────────────────────────────────────────────────
@router.get("/{ticket_id}/copias")
def listar_copias(ticket_id: int, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.listar_copias(db, user, ticket)

@router.post("/{ticket_id}/copias", status_code=201)
def adicionar_copias(ticket_id: int, dados: CopiaCreate,
                     user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.adicionar_copias(db, user, ticket, dados.user_ids)

@router.delete("/{ticket_id}/copias/{copia_id}", status_code=204)
def remover_copia(ticket_id: int, copia_id: int,
                  user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    ticket_service.remover_copia(db, user, ticket, copia_id)

# ── mensagens e fluxo ──────────────────────────────────────
@router.get("/{ticket_id}/mensagens", response_model=list[MensagemTicketResponse])
def listar_mensagens(ticket_id: int, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.listar_mensagens(db, user, ticket)

@router.post("/{ticket_id}/mensagens", response_model=MensagemTicketResponse, status_code=201)
async def enviar_mensagem(ticket_id: int, dados: MensagemTicketCreate,
                          user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return await ticket_service.enviar_mensagem(db, user, ticket, dados.conteudo)

@router.put("/{ticket_id}/nivel", response_model=TicketResponse)
def corrigir_nivel(ticket_id: int, dados: NivelUpdate,
                   user: User = Depends(require_roles(UserRole.TECNICO, UserRole.ADMIN)),
                   db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.corrigir_nivel(db, ticket, dados.nivel, user)

@router.post("/{ticket_id}/concluir", response_model=TicketResponse)
async def concluir(ticket_id: int,
                   user: User = Depends(require_roles(UserRole.TECNICO, UserRole.ADMIN)),
                   db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    resultado = ticket_service.concluir_ticket(db, user, ticket)
    await ticket_service.notificar_painel(db)
    return resultado

@router.post("/{ticket_id}/validar-resolucao", response_model=TicketResponse)
def validar_resolucao(ticket_id: int, dados: ValidarResolucaoRequest,
                      user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.validar_resolucao(db, user, ticket, dados.validado, dados.feedback)

@router.post("/{ticket_id}/avaliar", response_model=TicketResponse)
def avaliar(ticket_id: int, dados: AvaliarRequest,
            user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.avaliar_ticket(db, user, ticket, dados.nota, dados.comentario)

@router.post("/{ticket_id}/aprovar-hardware", response_model=TicketResponse)
def aprovar_hardware(ticket_id: int, dados: AprovarHardwareRequest,
                     user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    ticket = ticket_service.obter_ticket(db, ticket_id)
    return ticket_service.aprovar_hardware(db, user, ticket, dados)
