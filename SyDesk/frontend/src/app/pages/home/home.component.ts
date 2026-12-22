import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { DatePipe, NgClass } from '@angular/common';
import { TicketsService } from '../../core/services/tickets.service';
import { CatalogoService } from '../../core/services/catalogo.service';
import { UsersService } from '../../core/services/users.service';
import { AuthService } from '../../core/services/auth.service';
import { Servico, Subservico, Unidade } from '../../core/models/servico.model';
import { STATUS_LABEL, Ticket, TicketResumo, TipoProblema } from '../../core/models/ticket.model';
import { User } from '../../core/models/user.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [FormsModule, RouterLink, DatePipe, NgClass],
  template: `
    <div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-4">
      <div>
        <div class="rotulo mb-1">Painel de início</div>
        <h2 class="m-0">Olá, {{ auth.usuario()?.nome?.split(' ')?.[0] }}.</h2>
      </div>
      @if (auth.podeAtender()) {
        <a routerLink="/tecnico" class="btn btn-focus-escuro btn-sm">
          <i class="bi bi-tools"></i> Ir para a fila
        </a>
      }
    </div>

    <div class="row g-3 mb-4">
      @for (c of cartoes(); track c.rotulo) {
        <div class="col-6 col-lg-3">
          <div class="card-focus h-100">
            <div class="rotulo">{{ c.rotulo }}</div>
            <div class="numero-mono" [ngClass]="c.cor" style="font-size: 2rem">{{ c.valor }}</div>
          </div>
        </div>
      }
    </div>

    <div class="row g-4">
      <div class="col-12 col-xl-7">
        <div class="card-focus">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="m-0">Abrir novo chamado</h5>
            <span class="selo selo-roxo">IA classifica</span>
          </div>

          @if (sucesso) {
            <div class="alert alert-success py-2 small">{{ sucesso }}</div>
          }
          @if (erro) {
            <div class="alert alert-danger py-2 small">{{ erro }}</div>
          }

          <form (ngSubmit)="abrirChamado()">
            <div class="mb-3">
              <label class="form-label" for="campo-27">Título</label>
              <input name="titulo" class="form-control" [(ngModel)]="novo.titulo" required minlength="5"
                     placeholder="Ex.: Impressora do RH não imprime"  id="campo-27" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="campo-28">Descrição</label>
              <textarea name="descricao" class="form-control" rows="4" [(ngModel)]="novo.descricao"
                        required minlength="10" placeholder="Conte o que aconteceu, onde e desde quando." id="campo-28"></textarea>
            </div>
            <div class="row g-2">
              <div class="col-12 col-md-6 mb-3">
                <label class="form-label" for="campo-29">Serviço</label>
                <select name="servico" class="form-select" [(ngModel)]="novo.servico_id"
                        (ngModelChange)="aoTrocarServico()" required id="campo-29">
                  <option [ngValue]="null" disabled>Selecione…</option>
                  @for (s of servicos; track s.id) {
                    <option [ngValue]="s.id">{{ s.nome }}</option>
                  }
                </select>
              </div>
              <div class="col-12 col-md-6 mb-3">
                <label class="form-label" for="campo-30">Subserviço (opcional)</label>
                <select name="subservico" class="form-select" [(ngModel)]="novo.subservico_id" id="campo-30">
                  <option [ngValue]="null">Nenhum</option>
                  @for (s of subservicosFiltrados; track s.id) {
                    <option [ngValue]="s.id">{{ s.nome }}</option>
                  }
                </select>
              </div>
              <div class="col-12 col-md-6 mb-3">
                <label class="form-label" for="campo-31">Unidade</label>
                <select name="unidade" class="form-select" [(ngModel)]="novo.unidade_id" id="campo-31">
                  <option [ngValue]="null">Minha unidade</option>
                  @for (u of unidades; track u.id) {
                    <option [ngValue]="u.id">{{ u.nome }}</option>
                  }
                </select>
              </div>
              <div class="col-12 col-md-6 mb-3">
                <label class="form-label" for="campo-32">Tipo do problema</label>
                <select name="tipo" class="form-select" [(ngModel)]="novo.tipo_problema" id="campo-32">
                  <option value="defeito">Defeito</option>
                  <option value="duvida">Dúvida</option>
                </select>
              </div>
            </div>
            <div class="form-check mb-2">
              <input class="form-check-input" type="checkbox" id="aprov" name="aprov"
                     [(ngModel)]="novo.requer_aprovacao_hardware" />
              <label class="form-check-label small" for="aprov">
                Envolve hardware com possível troca (requer aprovação)
              </label>
            </div>
            <div class="mb-3">
              <label class="form-label" for="campo-33">Colocar em cópia (opcional)</label>
              <select class="form-select" multiple size="3" name="copias" [(ngModel)]="copiasSelecionadas" id="campo-33">
                @for (u of usuarios; track u.id) {
                  <option [ngValue]="u.id">{{ u.nome }} · {{ u.email }}</option>
                }
              </select>
            </div>
            <button class="btn btn-focus" [disabled]="enviando">
              {{ enviando ? 'Abrindo…' : 'Abrir chamado' }}
            </button>
          </form>
        </div>
      </div>

      <div class="col-12 col-xl-5">
        <div class="card-focus">
          <h5 class="mb-3">Meus últimos chamados</h5>
          @if (meus.length === 0) {
            <p class="texto-suave small m-0">Nenhum chamado aberto por você até agora.</p>
          }
          @for (t of meus; track t.id) {
            <a class="d-block text-decoration-none py-2 border-bottom" [routerLink]="['/chamados', t.id]">
              <div class="d-flex justify-content-between align-items-center gap-2">
                <span class="small fw-semibold text-dark">#{{ t.id }} · {{ t.titulo }}</span>
                <span class="selo" [class]="classeStatus(t.status)">{{ rotuloStatus(t.status) }}</span>
              </div>
              <div class="texto-suave" style="font-size: .75rem">{{ t.data_criacao | date: 'dd/MM/yyyy HH:mm' }}</div>
            </a>
          }
        </div>
      </div>
    </div>
  `,
})
export class HomeComponent implements OnInit {
  auth = inject(AuthService);
  private ticketsService = inject(TicketsService);
  private catalogo = inject(CatalogoService);
  private usersService = inject(UsersService);

  readonly classeStatus = classeStatusUtil;
  resumo: TicketResumo | null = null;
  meus: Ticket[] = [];
  servicos: Servico[] = [];
  subservicos: Subservico[] = [];
  unidades: Unidade[] = [];
  usuarios: User[] = [];
  copiasSelecionadas: number[] = [];
  sucesso = '';
  erro = '';
  enviando = false;

  novo = {
    titulo: '',
    descricao: '',
    servico_id: null as number | null,
    subservico_id: null as number | null,
    unidade_id: null as number | null,
    tipo_problema: 'defeito' as TipoProblema,
    requer_aprovacao_hardware: false,
  };

  ngOnInit(): void {
    this.carregar();
    this.catalogo.servicos().subscribe((s) => (this.servicos = s));
    this.catalogo.subservicos().subscribe((s) => (this.subservicos = s));
    this.catalogo.unidades().subscribe((u) => (this.unidades = u));
    this.usersService.listar().subscribe((u) => (this.usuarios = u));
  }

  carregar(): void {
    this.ticketsService.resumo().subscribe((r) => (this.resumo = r));
    this.ticketsService.listar(1, 8).subscribe((r) => (this.meus = r.body ?? []));
  }

  cartoes() {
    const r = this.resumo;
    return [
      { rotulo: 'Total', valor: r?.total ?? 0, cor: 'selo-roxo' },
      { rotulo: 'Abertos', valor: r?.abertos ?? 0, cor: 'selo-azul' },
      { rotulo: 'Aguardando validação', valor: r?.em_andamento ?? 0, cor: 'selo-ambar' },
      { rotulo: 'Concluídos', valor: r?.concluidos ?? 0, cor: 'selo-verde' },
    ];
  }

  get subservicosFiltrados(): Subservico[] {
    return this.subservicos.filter((s) => s.servico_id === this.novo.servico_id);
  }

  aoTrocarServico(): void {
    this.novo.subservico_id = null;
  }

  abrirChamado(): void {
    if (!this.novo.servico_id) {
      this.erro = 'Selecione um serviço.';
      return;
    }
    this.enviando = true;
    this.erro = '';
    this.sucesso = '';
    this.ticketsService
      .criar({ ...this.novo, servico_id: this.novo.servico_id, copias_user_ids: this.copiasSelecionadas })
      .subscribe({
        next: (t) => {
          this.enviando = false;
          this.sucesso = `Chamado #${t.id} aberto. Prioridade: ${t.prioridade}.`;
          this.novo = {
            titulo: '', descricao: '', servico_id: null, subservico_id: null,
            unidade_id: null, tipo_problema: 'defeito', requer_aprovacao_hardware: false,
          };
          this.copiasSelecionadas = [];
          this.carregar();
        },
        error: (err) => {
          this.enviando = false;
          this.erro = err?.error?.detail ?? 'Não foi possível abrir o chamado.';
        },
      });
  }

  rotuloStatus(status: keyof typeof STATUS_LABEL): string {
    return STATUS_LABEL[status];
  }
}
