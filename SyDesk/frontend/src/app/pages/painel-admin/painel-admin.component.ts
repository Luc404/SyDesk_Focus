import { Component, OnDestroy, OnInit, inject } from '@angular/core';
import { DatePipe, NgClass } from '@angular/common';
import { RouterLink } from '@angular/router';
import { Subscription } from 'rxjs';
import { TicketsService } from '../../core/services/tickets.service';
import { WsService } from '../../core/services/ws.service';
import { Ticket } from '../../core/models/ticket.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-painel-admin',
  standalone: true,
  imports: [BotaoVoltarComponent, DatePipe, NgClass, RouterLink],
  template: `
    <app-botao-voltar rota="/" />

    <div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-4">
      <div>
        <div class="rotulo mb-1">Administração</div>
        <h2 class="m-0">Painel administrativo</h2>
      </div>
      <span class="selo" [class]="aoVivo ? 'selo-verde' : 'selo-cinza'">
        {{ aoVivo ? 'Tempo real' : 'Offline' }}
      </span>
    </div>

    <div class="row g-3 mb-4">
      @for (c of resumoCards(); track c.rotulo) {
        <div class="col-6 col-lg-3">
          <div class="card-focus h-100">
            <div class="rotulo">{{ c.rotulo }}</div>
            <div class="numero-mono" [ngClass]="c.cor" style="font-size: 2rem">{{ c.valor }}</div>
          </div>
        </div>
      }
    </div>

    <div class="row g-3 mb-4">
      @for (atalho of atalhos; track atalho.rota) {
        <div class="col-6 col-lg-3">
          <a class="card-focus d-block text-decoration-none h-100" [routerLink]="atalho.rota">
            <i class="bi {{ atalho.icone }}" style="font-size: 1.3rem; color: var(--roxo)"></i>
            <div class="fw-semibold mt-2 text-dark">{{ atalho.titulo }}</div>
            <div class="texto-suave small">{{ atalho.descricao }}</div>
          </a>
        </div>
      }
    </div>

    <div class="card-focus">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5 class="m-0">Todos os chamados</h5>
        <span class="pill-contagem">{{ tickets.length }}</span>
      </div>
      <div class="table-responsive" style="max-height: 480px; overflow-y: auto">
        <table class="table-focus">
          <thead>
            <tr><th>#</th><th>Título</th><th>Cliente</th><th>Status</th><th>Prioridade</th><th>Nível</th><th>Criado</th></tr>
          </thead>
          <tbody>
            @for (t of tickets; track t.id) {
              <tr>
                <td class="numero-mono">{{ t.id }}</td>
                <td><a [routerLink]="['/chamados', t.id]" class="fw-semibold text-decoration-none">{{ t.titulo }}</a></td>
                <td class="texto-suave">{{ t.cliente_nome }}</td>
                <td><span class="selo" [class]="classeStatus(t.status)">{{ t.status }}</span></td>
                <td><span class="selo" [class]="classePrioridade(t.prioridade)">{{ t.prioridade }}</span></td>
                <td class="numero-mono">{{ t.nivel || '—' }}</td>
                <td class="texto-suave">{{ t.data_criacao | date: 'dd/MM HH:mm' }}</td>
              </tr>
            } @empty {
              <tr><td colspan="7" class="texto-suave text-center py-4">Nenhum chamado.</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
  `,
})
export class PainelAdminComponent implements OnInit, OnDestroy {
  private ticketsService = inject(TicketsService);
  private ws = inject(WsService);

  readonly classeStatus = classeStatusUtil;
  tickets: Ticket[] = [];
  aoVivo = false;
  private assinatura?: Subscription;

  atalhos = [
    { rota: '/admin/usuarios', icone: 'bi-people', titulo: 'Usuários', descricao: 'Equipe e permissões' },
    { rota: '/admin/convites', icone: 'bi-envelope-plus', titulo: 'Convites', descricao: 'Convide novos usuários' },
    { rota: '/admin/servicos', icone: 'bi-grid', titulo: 'Serviços', descricao: 'Catálogo de TI' },
    { rota: '/admin/setores', icone: 'bi-diagram-3', titulo: 'Setores', descricao: 'Áreas e gestores' },
    { rota: '/admin/unidades', icone: 'bi-buildings', titulo: 'Unidades', descricao: 'Locais da empresa' },
    { rota: '/admin/equipe', icone: 'bi-bar-chart', titulo: 'Equipe', descricao: 'Métricas dos técnicos' },
  ];

  resumoCards() {
    return [
      { rotulo: 'Total', valor: this.tickets.length, cor: 'selo-roxo' },
      { rotulo: 'Abertos', valor: this.tickets.filter((t) => t.status === 'ABERTO').length, cor: 'selo-azul' },
      {
        rotulo: 'Aguardando validação',
        valor: this.tickets.filter((t) => t.status === 'EM_ANDAMENTO').length,
        cor: 'selo-ambar',
      },
      { rotulo: 'Concluídos', valor: this.tickets.filter((t) => t.status === 'CONCLUIDO').length, cor: 'selo-verde' },
    ];
  }

  ngOnInit(): void {
    this.ticketsService.detalhes(1, 100).subscribe((r) => (this.tickets = r.body ?? []));
    this.assinatura = this.ws.ticketsAdmin().subscribe({
      next: (msg) => {
        const dados = msg as { tipo?: string; dados?: Ticket[] };
        if (dados?.tipo === 'tickets' && Array.isArray(dados.dados)) {
          this.tickets = dados.dados;
          this.aoVivo = true;
        }
      },
      error: () => (this.aoVivo = false),
    });
  }

  ngOnDestroy(): void {
    this.assinatura?.unsubscribe();
  }

  classePrioridade(p: string): string {
    if (p === 'ALTA') return 'selo-vermelho';
    if (p === 'MEDIA') return 'selo-ambar';
    return 'selo-verde';
  }
}
