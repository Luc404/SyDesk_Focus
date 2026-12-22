import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';
import { EquipeMetrica, User } from '../models/user.model';

export interface UserCreatePayload {
  nome: string;
  email: string;
  senha: string;
  role: string;
  status?: string;
  unidade_id?: number | null;
  setor_id?: number | null;
  area_atuacao?: string | null;
  servicos_ids?: number[];
}

@Injectable({ providedIn: 'root' })
export class UsersService {
  private http = inject(HttpClient);

  private api = `${environment.apiUrl}/users`;

  listar() {
    return this.http.get<User[]>(this.api);
  }

  obter(id: number) {
    return this.http.get<User>(`${this.api}/${id}`);
  }

  criar(dados: UserCreatePayload) {
    return this.http.post<User>(this.api, dados);
  }

  atualizar(id: number, dados: object) {
    return this.http.put<User>(`${this.api}/${id}`, dados);
  }

  excluir(id: number) {
    return this.http.delete(`${this.api}/${id}`);
  }

  equipe() {
    return this.http.get<EquipeMetrica[]>(`${this.api}/equipe`);
  }
}
