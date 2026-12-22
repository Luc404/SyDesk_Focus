import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import { Contato, Grupo, MensagemChat, MensagemGrupo } from '../models/chat.model';

@Injectable({ providedIn: 'root' })
export class ChatService {
  private http = inject(HttpClient);

  private api = environment.apiUrl;

  // sala geral
  mensagensGerais(limite = 50) {
    return this.http.get<MensagemChat[]>(`${this.api}/chat/mensagens`, { params: { limite } });
  }

  enviarGeral(conteudo: string) {
    return this.http.post<MensagemChat>(`${this.api}/chat/mensagens`, { conteudo });
  }

  // grupos
  grupos() {
    return this.http.get<Grupo[]>(`${this.api}/chat/grupos`);
  }

  criarGrupo(nome: string, descricao?: string) {
    return this.http.post<Grupo>(`${this.api}/chat/grupos`, { nome, descricao });
  }

  grupo(id: number) {
    return this.http.get<Grupo>(`${this.api}/chat/grupos/${id}`);
  }

  adicionarParticipante(id: number, email: string) {
    return this.http.post<Grupo>(`${this.api}/chat/grupos/${id}/participantes`, { email });
  }

  sairDoGrupo(id: number) {
    return this.http.delete(`${this.api}/chat/grupos/${id}/participantes/me`);
  }

  mensagensGrupo(id: number) {
    return this.http.get<MensagemGrupo[]>(`${this.api}/chat/grupos/${id}/mensagens`);
  }

  enviarGrupo(id: number, conteudo: string) {
    return this.http.post<MensagemGrupo>(`${this.api}/chat/grupos/${id}/mensagens`, { conteudo });
  }

  // contatos
  contatos() {
    return this.http.get<Contato[]>(`${this.api}/contatos`);
  }

  adicionarContato(email: string, apelido?: string) {
    return this.http.post<Contato>(`${this.api}/contatos`, { email, apelido });
  }

  removerContato(id: number) {
    return this.http.delete(`${this.api}/contatos/${id}`);
  }
}
