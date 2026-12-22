export interface MensagemChat {
  id: number;
  autor_id: number;
  autor_nome?: string | null;
  conteudo: string;
  data_envio: string;
  grupo_id?: number | null;
}

export interface Grupo {
  id: number;
  nome: string;
  descricao?: string | null;
  criador_id: number;
  participantes_ids: number[];
}

export interface MensagemGrupo {
  id: number;
  grupo_id: number;
  autor_id: number;
  autor_nome?: string | null;
  conteudo: string;
  data_envio: string;
}

export interface ChatResponse {
  resposta: string;
  modelo: string;
  fontes: string[];
  sugestoes: string[];
}

export interface HistoricoItem {
  role: 'user' | 'assistant';
  content: string;
}

export interface Contato {
  id: number;
  contato_id: number;
  nome: string;
  email: string;
  apelido?: string | null;
  data_criacao: string;
}
