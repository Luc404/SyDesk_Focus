import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CatalogoService } from '../../core/services/catalogo.service';
import { Unidade } from '../../core/models/servico.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-unidades',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Unidades</h2>
    </div>

    @if (erro) { <div class="alert alert-danger py-2 small">{{ erro }}</div> }

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <table class="table-focus">
            <thead><tr><th>#</th><th>Nome</th><th></th></tr></thead>
            <tbody>
              @for (u of unidades; track u.id) {
                <tr>
                  <td class="numero-mono">{{ u.id }}</td>
                  <td class="fw-semibold">{{ u.nome }}</td>
                  <td class="text-end">
                    <button class="btn btn-sm btn-focus-claro" (click)="excluir(u)">Excluir</button>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </div>
      <div class="col-12 col-xl-5">
        <div class="card-focus">
          <h5 class="mb-3">Nova unidade</h5>
          <form class="d-flex gap-2" (ngSubmit)="criar()">
            <input name="nome" class="form-control" placeholder="Ex.: Filial São Paulo" [(ngModel)]="novoNome" required />
            <button class="btn btn-focus">Adicionar</button>
          </form>
        </div>
      </div>
    </div>
  `,
})
export class AdminUnidadesComponent implements OnInit {
  private catalogo = inject(CatalogoService);

  unidades: Unidade[] = [];
  novoNome = '';
  erro = '';

  ngOnInit(): void {
    this.carregar();
  }

  carregar(): void {
    this.catalogo.unidades().subscribe((u) => (this.unidades = u));
  }

  criar(): void {
    this.erro = '';
    this.catalogo.criarUnidade({ nome: this.novoNome }).subscribe({
      next: () => {
        this.novoNome = '';
        this.carregar();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar a unidade.'),
    });
  }

  excluir(u: Unidade): void {
    if (!confirm(`Excluir a unidade ${u.nome}?`)) return;
    this.catalogo.excluirUnidade(u.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível excluir.'),
    });
  }
}
