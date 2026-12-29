import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CatalogoService } from '../../core/services/catalogo.service';
import { UsersService } from '../../core/services/users.service';
import { Setor } from '../../core/models/servico.model';
import { User } from '../../core/models/user.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-setores',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Setores</h2>
    </div>

    @if (erro) { <div class="alert alert-danger py-2 small">{{ erro }}</div> }

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <table class="table-focus">
            <thead><tr><th>Setor</th><th>Gerente</th><th></th></tr></thead>
            <tbody>
              @for (s of setores; track s.id) {
                <tr>
                  <td class="fw-semibold">{{ s.nome }}</td>
                  <td class="texto-suave">{{ s.gerente_nome || '—' }}</td>
                  <td class="text-end">
                    <button class="btn btn-sm btn-focus-claro" (click)="excluir(s)">Excluir</button>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </div>
      <div class="col-12 col-xl-5">
        <div class="card-focus">
          <h5 class="mb-3">Novo setor</h5>
          <form (ngSubmit)="criar()">
            <div class="mb-2">
              <label class="form-label" for="campo-10">Nome</label>
              <input name="nome" class="form-control" [(ngModel)]="novo.nome" required  id="campo-10" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="campo-11">Gerente (opcional)</label>
              <select name="gerente" class="form-select" [(ngModel)]="novo.gerente_id" id="campo-11">
                <option [ngValue]="null">—</option>
                @for (u of usuarios; track u.id) { <option [ngValue]="u.id">{{ u.nome }}</option> }
              </select>
            </div>
            <button class="btn btn-focus w-100">Cadastrar setor</button>
          </form>
        </div>
      </div>
    </div>
  `,
})
export class AdminSetoresComponent implements OnInit {
  private catalogo = inject(CatalogoService);
  private usersService = inject(UsersService);

  setores: Setor[] = [];
  usuarios: User[] = [];
  erro = '';
  novo = { nome: '', gerente_id: null as number | null };

  ngOnInit(): void {
    this.carregar();
    this.usersService.listar().subscribe((u) => (this.usuarios = u));
  }

  carregar(): void {
    this.catalogo.setores().subscribe((s) => (this.setores = s));
  }

  criar(): void {
    this.erro = '';
    this.catalogo.criarSetor(this.novo).subscribe({
      next: () => {
        this.novo = { nome: '', gerente_id: null };
        this.carregar();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar o setor.'),
    });
  }

  excluir(s: Setor): void {
    if (!confirm(`Excluir o setor ${s.nome}?`)) return;
    this.catalogo.excluirSetor(s.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível excluir.'),
    });
  }
}
