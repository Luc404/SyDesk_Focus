import { Component, OnInit, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { CatalogoService } from '../../core/services/catalogo.service';
import { Convidado, Setor, Unidade } from '../../core/models/servico.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-convites',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule, DatePipe],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Convites</h2>
      <p class="texto-suave small mb-0 mt-1">
        O convite define perfil, unidade e setor do usuário no momento do cadastro.
      </p>
    </div>

    @if (erro) { <div class="alert alert-danger py-2 small">{{ erro }}</div> }
    @if (sucesso) { <div class="alert alert-success py-2 small">{{ sucesso }}</div> }

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <table class="table-focus">
            <thead><tr><th>E-mail</th><th>Perfil</th><th>Unidade</th><th>Setor</th><th></th></tr></thead>
            <tbody>
              @for (c of convidados; track c.id) {
                <tr>
                  <td class="fw-semibold">{{ c.email }}</td>
                  <td><span class="selo selo-roxo">{{ c.role }}</span></td>
                  <td class="texto-suave">{{ c.unidade_nome || '—' }}</td>
                  <td class="texto-suave">{{ c.setor_nome || '—' }}</td>
                  <td class="text-end">
                    <button class="btn btn-sm btn-focus-claro" (click)="excluir(c)">Remover</button>
                  </td>
                </tr>
              } @empty {
                <tr><td colspan="5" class="texto-suave text-center py-4">Nenhum convite pendente.</td></tr>
              }
            </tbody>
          </table>
        </div>
      </div>

      <div class="col-12 col-xl-5">
        <div class="card-focus">
          <h5 class="mb-3">Novo convite</h5>
          <form (ngSubmit)="criar()">
            <div class="mb-2">
              <label class="form-label" for="campo-1">E-mail</label>
              <input name="email" type="email" class="form-control" [(ngModel)]="novo.email" required  id="campo-1" />
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-2">Perfil</label>
              <select name="role" class="form-select" [(ngModel)]="novo.role" id="campo-2">
                <option value="USUARIO">Usuário</option>
                <option value="TECNICO">Técnico</option>
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-3">Unidade</label>
              <select name="unidade" class="form-select" [(ngModel)]="novo.unidade_id" required id="campo-3">
                @for (u of unidades; track u.id) { <option [ngValue]="u.id">{{ u.nome }}</option> }
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-4">Setor</label>
              <select name="setor" class="form-select" [(ngModel)]="novo.setor_id" required id="campo-4">
                @for (s of setores; track s.id) { <option [ngValue]="s.id">{{ s.nome }}</option> }
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-5">Área de atuação {{ novo.role === 'TECNICO' ? '(obrigatória)' : '(opcional)' }}</label>
              <input name="area" class="form-control" [(ngModel)]="novo.area_atuacao"  id="campo-5" />
            </div>
            <button class="btn btn-focus w-100">Criar convite</button>
          </form>
        </div>
      </div>
    </div>
  `,
})
export class AdminConvitesComponent implements OnInit {
  private catalogo = inject(CatalogoService);

  convidados: Convidado[] = [];
  unidades: Unidade[] = [];
  setores: Setor[] = [];
  erro = '';
  sucesso = '';

  novo = { email: '', role: 'USUARIO', unidade_id: null as number | null, setor_id: null as number | null, area_atuacao: '' };

  ngOnInit(): void {
    this.carregar();
    this.catalogo.unidades().subscribe((u) => (this.unidades = u));
    this.catalogo.setores().subscribe((s) => (this.setores = s));
  }

  carregar(): void {
    this.catalogo.convidados().subscribe((c) => (this.convidados = c));
  }

  criar(): void {
    this.erro = '';
    this.sucesso = '';
    this.catalogo.criarConvidado(this.novo).subscribe({
      next: (c) => {
        this.sucesso = `Convite enviado para ${c.email}.`;
        this.novo = { email: '', role: 'USUARIO', unidade_id: null, setor_id: null, area_atuacao: '' };
        this.carregar();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar o convite.'),
    });
  }

  excluir(c: Convidado): void {
    this.catalogo.excluirConvidado(c.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível remover.'),
    });
  }
}
