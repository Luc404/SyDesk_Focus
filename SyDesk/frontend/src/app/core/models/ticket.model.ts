export type TicketStatus = 'ABERTO' | 'EM_ANDAMENTO' | 'CONCLUIDO' | 'CANCELADO';
export type Prioridade = 'BAIXA' | 'MEDIA' | 'ALTA';
export type TipoProblema = 'duvida' | 'defeito';

export interface Ticket {
  id: number;
  titulo: string;
  descricao: string;
  status: TicketStatus;
  prioridade: Prioridade;
  nivel?: string | null;
  prioridade_ia?: boolean;
  prioridade_origem?: string | null;
  prioridade_confianca?: number | null;
  prioridade_justificativa?: string | null;
  prioridade_classificada_em?: string | null;
  nivel_origem?: string | null;
  nivel_confianca?: number | null;
  nivel_justificativa?: string | null;
  nivel_classificado_em?: string | null;
  resposta_ia?: string | null;
  resolvido_pela_ia?: boolean;
  resolucao_validada?: boolean | null;
  feedback_resolucao?: string | null;
  cliente_id: number;
  cliente_nome?: string;
  tecnico_id?: number | null;
  tecnico_nome?: string;
  servico_id?: number | null;
  servico_nome?: string;
  subservico_id?: number | null;
  subservico_nome?: string;
  unidade_id?: number | null;
  unidade_nome?: string;
  setor_cliente?: string;
  gerente_setor?: string;
  tipo_problema: TipoProblema;
  requer_aprovacao_hardware?: boolean;
  aprovacao_hardware?: string | null;
  aprovacao_hardware_justificativa?: string | null;
  avaliacao_nota?: number | null;
  avaliacao_comentario?: string | null;
  avaliacao_em?: string | null;
  data_criacao: string;
  data_atualizacao?: string;
}

export interface TicketResumo {
  total: number;
  abertos: number;
  em_andamento: number;
  concluidos: number;
}

export interface MensagemTicket {
  id: number;
  ticket_id: number;
  autor_id?: number | null;
  autor_nome: string;
  autor_tipo: string;
  conteudo: string;
  data_envio: string;
}

export interface TicketCreatePayload {
  titulo: string;
  descricao: string;
  servico_id: number;
  subservico_id?: number | null;
  unidade_id?: number | null;
  tipo_problema: TipoProblema;
  requer_aprovacao_hardware?: boolean;
  copias_user_ids?: number[];
}

export const STATUS_LABEL: Record<TicketStatus, string> = {
  ABERTO: 'Aberto',
  EM_ANDAMENTO: 'Aguardando validação',
  CONCLUIDO: 'Concluído',
  CANCELADO: 'Cancelado',
};

export const PESO_PRIORIDADE: Record<Prioridade, number> = { ALTA: 0, MEDIA: 1, BAIXA: 2 };
