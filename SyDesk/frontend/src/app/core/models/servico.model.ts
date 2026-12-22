export interface Servico {
  id: number;
  nome: string;
  descricao?: string | null;
  icone?: string | null;
  setor_id?: number | null;
  setor_nome?: string | null;
}

export interface Subservico {
  id: number;
  nome: string;
  descricao?: string | null;
  servico_id: number;
}

export interface Unidade {
  id: number;
  nome: string;
}

export interface Setor {
  id: number;
  nome: string;
  gerente_id?: number | null;
  gerente_nome?: string | null;
}

export type ConvidadoRole = 'USUARIO' | 'TECNICO';

export interface Convidado {
  id: number;
  email: string;
  role: ConvidadoRole;
  unidade_id?: number | null;
  setor_id?: number | null;
  area_atuacao?: string | null;
  data_criacao?: string;
  unidade_nome?: string | null;
  setor_nome?: string | null;
}
