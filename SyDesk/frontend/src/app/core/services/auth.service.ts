import { Injectable, signal, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, firstValueFrom, catchError, map, of, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LoginResponse, User } from '../models/user.model';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);

  private api = environment.apiUrl;
  private accessToken: string | null = null; // SOMENTE em memória
  usuario = signal<User | null>(null);

  get token(): string | null {
    return this.accessToken;
  }

  receberSessao(resp: LoginResponse): void {
    this.accessToken = resp.access_token;
    this.usuario.set(resp.user);
  }

  login(email: string, senha: string): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.api}/auth/login`, { email, senha }, { withCredentials: true })
      .pipe(tap((resp) => this.receberSessao(resp)));
  }

  loginMasterKey(masterKey: string): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.api}/auth/master-key`, { master_key: masterKey }, { withCredentials: true })
      .pipe(tap((resp) => this.receberSessao(resp)));
  }

  cadastrar(dados: {
    nome: string;
    email: string;
    senha: string;
    data_nascimento?: string | null;
  }): Observable<User> {
    return this.http.post<User>(`${this.api}/auth/register`, dados, { withCredentials: true });
  }

  esqueceuSenha(email: string): Observable<{ mensagem: string }> {
    return this.http.post<{ mensagem: string }>(
      `${this.api}/auth/forgot-password`,
      { email },
      { withCredentials: true },
    );
  }

  validarTokenReset(token: string): Observable<{ valido: boolean; mensagem: string }> {
    return this.http.get<{ valido: boolean; mensagem: string }>(
      `${this.api}/auth/reset-password/validar`,
      { params: { token } },
    );
  }

  redefinirSenha(token: string, senha: string): Observable<{ mensagem: string }> {
    return this.http.post<{ mensagem: string }>(`${this.api}/auth/reset-password`, { token, senha });
  }

  refresh(): Observable<LoginResponse> {
    return this.http
      .post<LoginResponse>(`${this.api}/auth/refresh`, {}, { withCredentials: true })
      .pipe(tap((resp) => this.receberSessao(resp)));
  }

  me(): Observable<User> {
    return this.http.get<User>(`${this.api}/auth/me`, { withCredentials: true });
  }

  // chamado pelo provideAppInitializer antes da primeira navegação
  inicializar(): Promise<void> {
    if (this.usuario()) return Promise.resolve();
    return firstValueFrom(this.refresh().pipe(catchError(() => of(null)), map(() => void 0)));
  }

  logout(): void {
    this.http
      .post(`${this.api}/auth/logout`, {}, { withCredentials: true })
      .subscribe({ next: () => this.limpar(), error: () => this.limpar() });
  }

  limpar(): void {
    this.accessToken = null;
    this.usuario.set(null);
    this.router.navigate(['/login']);
  }

  isAuthenticated(): boolean {
    return this.usuario() !== null;
  }

  role(): string | null {
    return this.usuario()?.role ?? null;
  }

  ehAdmin(): boolean {
    return this.role() === 'ADMIN';
  }

  podeAtender(): boolean {
    return this.role() === 'TECNICO' || this.role() === 'ADMIN';
  }
}
