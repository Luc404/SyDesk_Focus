import enum

class UserStatus(str, enum.Enum):
    ATIVO = "ATIVO"
    INATIVO = "INATIVO"

class UserRole(str, enum.Enum):
    USUARIO = "USUARIO"
    GESTOR = "GESTOR"
    TECNICO = "TECNICO"
    ADMIN = "ADMIN"

class TicketStatus(str, enum.Enum):
    ABERTO = "ABERTO"
    EM_ANDAMENTO = "EM_ANDAMENTO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class TicketPrioridade(str, enum.Enum):
    BAIXA = "BAIXA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"

class ConvidadoRole(str, enum.Enum):
    USUARIO = "USUARIO"
    GESTOR = "GESTOR"
    TECNICO = "TECNICO"

STATUS_EXIBICAO = {
    TicketStatus.ABERTO: "Aberto",
    TicketStatus.EM_ANDAMENTO: "Aguardando validação",
    TicketStatus.CONCLUIDO: "Concluído",
    TicketStatus.CANCELADO: "Cancelado"
}