import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CatalogoService } from '../../core/services/catalogo.service';
import { Servico, Setor, Subservico } from '../../core/models/servico.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-servicos',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Serviços</h2>
    </div>

    @if (erro) { <div class="alert alert-danger py-2 small">{{ erro }}</div> }
    @if (sucesso) { <div class="alert alert-success py-2 small">{{ sucesso }}</div> }

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <table class="table-focus">
            <thead><tr><th>Serviço</th><th>Setor</th><th>Subserviços</th><th></th></tr></thead>
            <tbody>
              @for (s of servicos; track s.id) {
                <tr>
                  <td>
                    <div class="fw-semibold"><i class="bi {{ s.icone || 'bi-grid' }} me-1"></i>{{ s.nome }}</div>
                    <div class="texto-suave small">{{ s.descricao || '' }}</div>
                  </td>
                  <td class="texto-suave">{{ s.setor_nome || '—' }}</td>
                  <td class="numero-mono">{{ subservicosDe(s.id).length }}</td>
                  <td class="text-end text-nowrap">
                    <button class="btn btn-sm btn-outline-roxo me-1" (click)="selecionarParaSub(s)">Subserviços</button>
                    <button class="btn btn-sm btn-focus-claro" (click)="excluir(s)">Excluir</button>
                  </td>
                </tr>
              } @empty {
                <tr><td colspan="4" class="texto-suave text-center py-4">Nenhum serviço cadastrado.</td></tr>
              }
            </tbody>
          </table>
        </div>
      </div>

      <div class="col-12 col-xl-5">
        <div class="card-focus mb-4">
          <h5 class="mb-3">Novo serviço</h5>
          <form (ngSubmit)="criarServico()">
            <div class="mb-2">
              <label class="form-label" for="campo-6">Nome</label>
              <input name="nome" class="form-control" [(ngModel)]="novoServico.nome" required  id="campo-6" />
            </div>
            <div class="mb-2">
              <label class="form-label" for="campo-7">Descrição</label>
              <input name="descricao" class="form-control" [(ngModel)]="novoServico.descricao"  id="campo-7" />
            </div>
            <div class="row g-2">
              <div class="col-7 mb-2">
                <label class="form-label" for="campo-8">Ícone (Bootstrap Icons)</label>
                <input name="icone" class="form-control" placeholder="bi-printer" [(ngModel)]="novoServico.icone"  id="campo-8" />
              </div>
              <div class="col-5 mb-2">
                <label class="form-label" for="campo-9">Setor</label>
                <select name="setor" class="form-select" [(ngModel)]="novoServico.setor_id" id="campo-9">
                  <option [ngValue]="null">—</option>
                  @for (s of setores; track s.id) { <option [ngValue]="s.id">{{ s.nome }}</option> }
                </select>
              </div>
            </div>
            <button class="btn btn-focus w-100">Cadastrar serviço</button>
          </form>
        </div>

        <div class="card-focus">
          <h5 class="mb-3">Subserviços {{ servicoSelecionado ? '· ' + servicoSelecionado.nome : '' }}</h5>
          @if (!servicoSelecionado) {
            <p class="texto-suave small m-0">Selecione um serviço na lista para gerenciar seus subserviços.</p>
          } @else {
            @for (sub of subservicosDe(servicoSelecionado.id); track sub.id) {
              <div class="d-flex justify-content-between align-items-center py-1 border-bottom">
                <span class="small">{{ sub.nome }}</span>
                <button class="btn btn-sm btn-focus-claro" (click)="excluirSub(sub)">Excluir</button>
              </div>
            }
            <form class="d-flex gap-2 mt-3" (ngSubmit)="criarSub()">
              <input name="subNome" class="form-control form-control-sm" placeholder="Novo subserviço"
                     [(ngModel)]="novoSubNome" />
              <button class="btn btn-sm btn-focus">Adicionar</button>
            </form>
          }
        </div>
      </div>
    </div>
  `,
})
export class AdminServicosComponent implements OnInit {
  private catalogo = inject(CatalogoService);

  servicos: Servico[] = [];
  subservicos: Subservico[] = [];
  setores: Setor[] = [];
  servicoSelecionado: Servico | null = null;
  novoSubNome = '';
  erro = '';
  sucesso = '';

  novoServico = { nome: '', descricao: '', icone: '', setor_id: null as number | null };

  ngOnInit(): void {
    this.carregar();
    this.catalogo.setores().subscribe((s) => (this.setores = s));
  }

  carregar(): void {
    this.catalogo.servicos().subscribe((s) => (this.servicos = s));
    this.catalogo.subservicos().subscribe((s) => (this.subservicos = s));
  }

  subservicosDe(servicoId: number): Subservico[] {
    return this.subservicos.filter((s) => s.servico_id === servicoId);
  }

  selecionarParaSub(s: Servico): void {
    this.servicoSelecionado = s;
  }

  criarServico(): void {
    this.erro = '';
    this.sucesso = '';
    this.catalogo.criarServico(this.novoServico).subscribe({
      next: (s) => {
        this.sucesso = `Serviço ${s.nome} criado.`;
        this.novoServico = { nome: '', descricao: '', icone: '', setor_id: null };
        this.carregar();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar o serviço.'),
    });
  }

  excluir(s: Servico): void {
    if (!confirm(`Excluir o serviço ${s.nome}?`)) return;
    this.catalogo.excluirServico(s.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível excluir.'),
    });
  }

  criarSub(): void {
    if (!this.servicoSelecionado || !this.novoSubNome.trim()) return;
    this.catalogo
      .criarSubservico({ nome: this.novoSubNome.trim(), servico_id: this.servicoSelecionado.id })
      .subscribe({
        next: () => {
          this.novoSubNome = '';
          this.carregar();
        },
        error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível criar o subserviço.'),
      });
  }

  excluirSub(sub: Subservico): void {
    this.catalogo.excluirSubservico(sub.id).subscribe({
      next: () => this.carregar(),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível excluir.'),
    });
  }
}
