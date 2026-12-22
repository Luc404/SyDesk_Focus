import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import { ChatResponse, HistoricoItem } from '../models/chat.model';

export interface AiStatus {
  ia_configurada: boolean;
  chat_disponivel: boolean;
  prioridade_automatica: boolean;
  provedor: string;
  modelo: string;
}

@Injectable({ providedIn: 'root' })
export class AiService {
  private http = inject(HttpClient);

  private api = `${environment.apiUrl}/ai`;

  status() {
    return this.http.get<AiStatus>(`${this.api}/status`);
  }

  chat(mensagem: string, historico: HistoricoItem[] = [], ticketId?: number) {
    return this.http.post<ChatResponse>(`${this.api}/chat`, {
      mensagem,
      historico,
      ticket_id: ticketId ?? null,
    });
  }
}
