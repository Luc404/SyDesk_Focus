import { Component, OnInit, inject } from '@angular/core';
import { DatePipe, NgClass } from '@angular/common';
import { RouterLink } from '@angular/router';
import { TicketsService } from '../../core/services/tickets.service';
import { STATUS_LABEL, Ticket } from '../../core/models/ticket.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-painel-gestor',
  standalone: true,
  imports: [BotaoVoltarComponent, DatePipe, NgClass, RouterLink],
  template: `
    <app-botao-voltar rota="/" />

    <div class="mb-4">
      <div class="rotulo mb-1">Gestão de setor</div>
      <h2 class="m-0">Painel do gestor</h2>
      <p class="texto-suave small mb-0 mt-1">
        Chamados dos clientes dos setores que você gerencia, além dos seus.
      </p>
    </div>

    @if (erro) {
      <div class="alert alert-warning py-2 small">{{ erro }}</div>
    }

    <div class="row g-3 mb-4">
      @for (c of cartoes(); track c.rotulo) {
        <div class="col-6 col-lg-3">
          <div class="card-focus">
            <div class="rotulo">{{ c.rotulo }}</div>
            <div class="numero-mono" [ngClass]="c.cor" style="font-size: 2rem">{{ c.valor }}</div>
          </div>
        </div>
      }
    </div>

    @if (pendentesHardware.length) {
      <div class="card-focus mb-4 escuro">
        <h5 class="mb-3">Aprovações de hardware pendentes</h5>
        @for (t of pendentesHardware; track t.id) {
          <div class="d-flex justify-content-between align-items-center py-2 border-bottom"
               style="border-color: rgba(255,255,255,.15) !important">
            <span class="small">#{{ t.id }} · {{ t.titulo }} · {{ t.cliente_nome }}</span>
            <a class="btn btn-sm btn-focus" [routerLink]="['/chamados', t.id]">Analisar</a>
          </div>
        }
      </div>
    }

    <div class="card-focus">
      <div class="table-responsive">
        <table class="table-focus">
          <thead>
            <tr><th>#</th><th>Título</th><th>Cliente</th><th>Setor</th><th>Status</th><th>Prioridade</th><th></th></tr>
          </thead>
          <tbody>
            @for (t of tickets; track t.id) {
              <tr>
                <td class="numero-mono">{{ t.id }}</td>
                <td class="fw-semibold">{{ t.titulo }}</td>
                <td class="texto-suave">{{ t.cliente_nome || t.cliente_id }}</td>
                <td class="texto-suave">{{ t.setor_cliente || '—' }}</td>
                <td><span class="selo" [class]="classeStatus(t.status)">{{ rotulo(t.status) }}</span></td>
                <td><span class="selo" [class]="classePrioridade(t.prioridade)">{{ t.prioridade }}</span></td>
                <td class="text-end">
                  <a class="btn btn-sm btn-outline-roxo" [routerLink]="['/chamados', t.id]">Abrir</a>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="7" class="texto-suave text-center py-4">Nenhum chamado visível.</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
  `,
})
export class PainelGestorComponent implements OnInit {
  private ticketsService = inject(TicketsService);

  readonly classeStatus = classeStatusUtil;
  tickets: Ticket[] = [];
  erro = '';

  ngOnInit(): void {
    this.ticketsService.detalhes(1, 100).subscribe({
      next: (r) => (this.tickets = r.body ?? []),
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível carregar os chamados.'),
    });
  }

  get pendentesHardware(): Ticket[] {
    return this.tickets.filter((t) => t.requer_aprovacao_hardware && !t.aprovacao_hardware);
  }

  cartoes() {
    return [
      { rotulo: 'Chamados visíveis', valor: this.tickets.length, cor: 'selo-roxo' },
      { rotulo: 'Abertos', valor: this.tickets.filter((t) => t.status === 'ABERTO').length, cor: 'selo-azul' },
      { rotulo: 'Aguardando validação', valor: this.tickets.filter((t) => t.status === 'EM_ANDAMENTO').length, cor: 'selo-ambar' },
      { rotulo: 'Concluídos', valor: this.tickets.filter((t) => t.status === 'CONCLUIDO').length, cor: 'selo-verde' },
    ];
  }

  rotulo(status: string): string {
    return STATUS_LABEL[status as keyof typeof STATUS_LABEL] ?? status;
  }

  classePrioridade(p: string): string {
    if (p === 'ALTA') return 'selo-vermelho';
    if (p === 'MEDIA') return 'selo-ambar';
    return 'selo-verde';
  }
}
