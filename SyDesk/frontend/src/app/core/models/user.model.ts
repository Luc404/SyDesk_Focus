export type UserRole = 'USUARIO' | 'TECNICO' | 'ADMIN';
export type UserStatus = 'ATIVO' | 'INATIVO';

export interface User {
  id: number;
  nome: string;
  email: string;
  role: UserRole;
  status: UserStatus;
  data_nascimento?: string | null;
  unidade_id?: number | null;
  setor_id?: number | null;
  area_atuacao?: string | null;
  data_criacao?: string;
  servicos_ids?: number[];
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface EquipeUltimaAvaliacao {
  nota: number;
  comentario?: string | null;
  data?: string | null;
  ticket_titulo?: string | null;
}

export interface EquipeMetrica {
  tecnico_id: number;
  tecnico_nome: string;
  total: number;
  concluidos: number;
  pendentes: number;
  media_avaliacao?: number | null;
  distribuicao_notas: Record<number, number>;
  ultimas_avaliacoes: EquipeUltimaAvaliacao[];
}
