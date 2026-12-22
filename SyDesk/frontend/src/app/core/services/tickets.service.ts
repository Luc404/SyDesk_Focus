import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import {
  MensagemTicket,
  Ticket,
  TicketCreatePayload,
  TicketResumo,
} from '../models/ticket.model';

@Injectable({ providedIn: 'root' })
export class TicketsService {
  private http = inject(HttpClient);

  private api = `${environment.apiUrl}/tickets`;

  listar(pagina = 1, porPagina = 20, status?: string) {
    let params = new HttpParams().set('pagina', pagina).set('por_pagina', porPagina);
    if (status) params = params.set('status', status);
    return this.http.get<Ticket[]>(this.api, { params, observe: 'response' });
  }

  detalhes(pagina = 1, porPagina = 50, status?: string) {
    let params = new HttpParams().set('pagina', pagina).set('por_pagina', porPagina);
    if (status) params = params.set('status', status);
    return this.http.get<Ticket[]>(`${this.api}/detalhes`, { params, observe: 'response' });
  }

  resumo() {
    return this.http.get<TicketResumo>(`${this.api}/resumo`);
  }

  obter(id: number) {
    return this.http.get<Ticket>(`${this.api}/${id}`);
  }

  criar(dados: TicketCreatePayload) {
    return this.http.post<Ticket>(this.api, dados);
  }

  atualizar(id: number, dados: object) {
    return this.http.put<Ticket>(`${this.api}/${id}`, dados);
  }

  excluir(id: number) {
    return this.http.delete(`${this.api}/${id}`);
  }

  concluir(id: number) {
    return this.http.post<Ticket>(`${this.api}/${id}/concluir`, {});
  }

  validarResolucao(id: number, validado: boolean, feedback?: string) {
    return this.http.post<Ticket>(`${this.api}/${id}/validar-resolucao`, { validado, feedback });
  }

  avaliar(id: number, nota: number, comentario?: string) {
    return this.http.post<Ticket>(`${this.api}/${id}/avaliar`, { nota, comentario });
  }

  aprovarHardware(id: number, aprovacao: 'APROVADO' | 'REPROVADO', justificativa?: string) {
    return this.http.post<Ticket>(`${this.api}/${id}/aprovar-hardware`, { aprovacao, justificativa });
  }

  mensagens(id: number) {
    return this.http.get<MensagemTicket[]>(`${this.api}/${id}/mensagens`);
  }

  enviarMensagem(id: number, conteudo: string) {
    return this.http.post<MensagemTicket>(`${this.api}/${id}/mensagens`, { conteudo });
  }

  corrigirNivel(id: number, nivel: string) {
    return this.http.put<Ticket>(`${this.api}/${id}/nivel`, { nivel });
  }

  copias(id: number) {
    return this.http.get<{ id: number; ticket_id: number; user_id: number; user_nome: string }[]>(
      `${this.api}/${id}/copias`,
    );
  }

  adicionarCopias(id: number, userIds: number[]) {
    return this.http.post(`${this.api}/${id}/copias`, { user_ids: userIds });
  }
}
