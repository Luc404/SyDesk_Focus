import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import { Convidado, Servico, Setor, Subservico, Unidade } from '../models/servico.model';

@Injectable({ providedIn: 'root' })
export class CatalogoService {
  private http = inject(HttpClient);

  private api = environment.apiUrl;

  servicos() {
    return this.http.get<Servico[]>(`${this.api}/servicos`);
  }

  criarServico(dados: object) {
    return this.http.post<Servico>(`${this.api}/servicos`, dados);
  }

  atualizarServico(id: number, dados: object) {
    return this.http.put<Servico>(`${this.api}/servicos/${id}`, dados);
  }

  excluirServico(id: number) {
    return this.http.delete(`${this.api}/servicos/${id}`);
  }

  subservicos(servicoId?: number) {
    const opts = servicoId ? { params: { servico_id: servicoId } } : {};
    return this.http.get<Subservico[]>(`${this.api}/subservicos`, opts);
  }

  criarSubservico(dados: object) {
    return this.http.post<Subservico>(`${this.api}/subservicos`, dados);
  }

  excluirSubservico(id: number) {
    return this.http.delete(`${this.api}/subservicos/${id}`);
  }

  unidades() {
    return this.http.get<Unidade[]>(`${this.api}/unidades`);
  }

  criarUnidade(dados: object) {
    return this.http.post<Unidade>(`${this.api}/unidades`, dados);
  }

  atualizarUnidade(id: number, dados: object) {
    return this.http.put<Unidade>(`${this.api}/unidades/${id}`, dados);
  }

  excluirUnidade(id: number) {
    return this.http.delete(`${this.api}/unidades/${id}`);
  }

  setores() {
    return this.http.get<Setor[]>(`${this.api}/setores`);
  }

  criarSetor(dados: object) {
    return this.http.post<Setor>(`${this.api}/setores`, dados);
  }

  atualizarSetor(id: number, dados: object) {
    return this.http.put<Setor>(`${this.api}/setores/${id}`, dados);
  }

  excluirSetor(id: number) {
    return this.http.delete(`${this.api}/setores/${id}`);
  }

  convidados() {
    return this.http.get<Convidado[]>(`${this.api}/convidados`);
  }

  criarConvidado(dados: object) {
    return this.http.post<Convidado>(`${this.api}/convidados`, dados);
  }

  excluirConvidado(id: number) {
    return this.http.delete(`${this.api}/convidados/${id}`);
  }
}
