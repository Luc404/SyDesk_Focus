import { Component, OnInit, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { UsersService } from '../../core/services/users.service';
import { CatalogoService } from '../../core/services/catalogo.service';
import { Setor, Servico, Unidade } from '../../core/models/servico.model';
import { User } from '../../core/models/user.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-usuarios',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule, DatePipe],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Usuários</h2>
    </div>

    @if (erro) { <div class="alert alert-danger py-2 small">{{ erro }}</div> }
    @if (sucesso) { <div class="alert alert-success py-2 small">{{ sucesso }}</div> }

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <div class="table-responsive">
            <table class="table-focus">
              <thead>
                <tr><th>Nome</th><th>E-mail</th><th>Perfil</th><th>Status</th><th>Criado</th><th></th></tr>
              </thead>
              <tbody>
                @for (u of usuarios; track u.id) {
                  <tr>
                    <td class="fw-semibold">{{ u.nome }}</td>
                    <td class="texto-suave">{{ u.email }}</td>
                    <td><span class="selo selo-roxo">{{ u.role }}</span></td>
                    <td><span class="selo" [class]="classeStatus(u.status)">{{ u.status }}</span></td>
                    <td class="texto-suave">{{ u.data_criacao | date: 'dd/MM/yy' }}</td>
                    <td class="text-end text-nowrap">
                      <button class="btn btn-sm btn-outline-roxo me-1" (click)="alternarStatus(u)">
                        {{ u.status === 'ATIVO' ? 'Desativar' : 'Ativar' }}
                      </button>
                      <button class="btn btn-sm btn-focus-claro" (click)="excluir(u)">Excluir</button>
                    </td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="col-12 col-xl-5">
        <div class="card-focus">
          <h5 class="mb-3">Novo usuário</h5>
          <form (ngSubmit)="criar()">
            <div class="mb-2">
              <label class="form-label" for="campo-12">Nome</label>
              <input name="nome" class="form-control" [(ngModel)]="novo.nome" required  id="campo-12" />
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-13">E-mail</label>
              <input name="email" type="email" class="form-control" [(ngModel)]="novo.email" required  id="campo-13" />
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-14">Senha inicial</label>
              <input name="senha" type="password" class="form-control" [(ngModel)]="novo.senha" minlength="6" required  id="campo-14" />
            </div>
            <div class="row g-2">
              <div class="col-6 mb-2">
                <label class="form-label" for="campo-15">Perfil</label>
                <select name="role" class="form-select" [(ngModel)]="novo.role" id="campo-15">
                  <option value="USUARIO">Usuário</option>
                  <option value="TECNICO">Técnico</option>
                  <option value="ADMIN">Admin</option>
                </select>
              </div>
              <div class="col-6 mb-2">
                <label class="form-label" for="campo-16">Unidade</label>
                <select name="unidade" class="form-select" [(ngModel)]="novo.unidade_id" id="campo-16">
                  <option [ngValue]="null">Matriz</option>
                  @for (u of unidades; track u.id) { <option [ngValue]="u.id">{{ u.nome }}</option> }
                </select>
              </div>
              <div class="col-6 mb-2">
                <label class="form-label" for="campo-17">Setor</label>
                <select name="setor" class="form-select" [(ngModel)]="novo.setor_id" id="campo-17">
                  <option [ngValue]="null">—</option>
                  @for (s of setores; track s.id) { <option [ngValue]="s.id">{{ s.nome }}</option> }
                </select>
              </div>
              <div class="col-6 mb-2">
                <label class="form-label" for="campo-18">Área de atuação</label>
                <input name="area" class="form-control" [(ngModel)]="novo.area_atuacao"  id="campo-18" />
              </div>
            </div>
            @if (novo.role === 'TECNICO') {
              <div class="mb-2">
                <label class="form-label" for="campo-19">Serviços que atende</label>
                <select class="form-select" multiple size="4" name="servicos" [(ngModel)]="servicosSelecionados" id="campo-19">
                  @for (s of servicos; track s.id) { <option [ngValue]="s.id">{{ s.nome }}</option> }
                </select>
              </div>
            }
            <button class="btn btn-focus w-100 mt-1">Cadastrar usuário</button>
          </form>
        </div>
      </div>
    </div>
  `,
})
export class AdminUsuariosComponent implements OnInit {
  private usersService = inject(UsersService);
  private catalogo = inject(CatalogoService);

  readonly classeStatus = classeStatusUtil;
  usuarios: User[] = [];
  unidades: Unidade[] = [];
  setores: Setor[] = [];
  servicos: Servico[] = [];
  servicosSelecionados: number[] = [];
  erro = '';
  sucesso = '';

  novo = {
    nome: '', email: '', senha: '', role: 'USUARIO',
    unidade_id: null as number | null, setor_id: null as number | null,
    area_atuacao: null as string | null,
  };

  ngOnInit(): void {
    this.carregar();
    this.catalogo.unidades().subscribe((u) => (this.unidades = u));
    this.catalogo.setores().subscribe((s) => (this.setores = s));
    this.catalogo.servicos().subscribe((s) => (this.servicos = s));
  }

  carregar(): void {
    this.usersService.listar().subscribe((u) => (this.usuarios = u));
  }

  criar(): void {
    this.erro = '';
    this.sucesso = '';
    this.usersService
      .criar({ ...this.novo, servicos_ids: this.servicosSelecionados })
      .subscribe({
        next: (u) => {
          this.sucesso = `Usuário ${u.nome} criado.`;
          this.novo = { nome: '', email: '', senha: '', role: 'USUARIO', unidade_id: null, setor_id: null, area_atuacao: null };
          this.servicosSelecionados = [];
          this.carregar();
        },
        error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar o usuário.'),
      });
  }

  alternarStatus(u: User): void {
    const status = u.status === 'ATIVO' ? 'INATIVO' : 'ATIVO';
    this.usersService.atualizar(u.id, { status }).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível alterar o status.'),
    });
  }

  excluir(u: User): void {
    if (!confirm(`Excluir o usuário ${u.nome}?`)) return;
    this.usersService.excluir(u.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível excluir.'),
    });
  }
}
