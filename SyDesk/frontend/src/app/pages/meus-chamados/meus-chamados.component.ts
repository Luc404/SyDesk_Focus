import { Component, OnInit, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { TicketsService } from '../../core/services/tickets.service';
import { STATUS_LABEL, Ticket } from '../../core/models/ticket.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-meus-chamados',
  standalone: true,
  imports: [BotaoVoltarComponent, DatePipe, FormsModule, RouterLink],
  template: `
    <app-botao-voltar rota="/" />

    <div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-4">
      <div>
        <div class="rotulo mb-1">Acompanhamento</div>
        <h2 class="m-0">Meus chamados</h2>
      </div>
      <select class="form-select w-auto" [(ngModel)]="filtroStatus" (ngModelChange)="carregar()">
        <option value="">Todos os status</option>
        <option value="ABERTO">Aberto</option>
        <option value="EM_ANDAMENTO">Aguardando validação</option>
        <option value="CONCLUIDO">Concluído</option>
        <option value="CANCELADO">Cancelado</option>
      </select>
    </div>

    <div class="card-focus">
      <div class="table-responsive">
        <table class="table-focus">
          <thead>
            <tr>
              <th>#</th><th>Título</th><th>Status</th><th>Prioridade</th>
              <th>Nível</th><th>Técnico</th><th>Criado em</th><th></th>
            </tr>
          </thead>
          <tbody>
            @for (t of tickets; track t.id) {
              <tr>
                <td class="numero-mono">{{ t.id }}</td>
                <td class="fw-semibold">{{ t.titulo }}</td>
                <td><span class="selo" [class]="classeStatus(t.status)">{{ rotulo(t.status) }}</span></td>
                <td><span class="selo" [class]="classePrioridade(t.prioridade)">{{ t.prioridade }}</span></td>
                <td class="numero-mono">{{ t.nivel || '—' }}</td>
                <td class="texto-suave">{{ tecnicoDe(t) }}</td>
                <td class="texto-suave">{{ t.data_criacao | date: 'dd/MM/yy HH:mm' }}</td>
                <td class="text-end">
                  <a class="btn btn-sm btn-outline-roxo" [routerLink]="['/chamados', t.id]">Abrir</a>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="8" class="texto-suave text-center py-4">Nenhum chamado encontrado.</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
  `,
})
export class MeusChamadosComponent implements OnInit {
  private ticketsService = inject(TicketsService);

  readonly classeStatus = classeStatusUtil;
  tickets: Ticket[] = [];
  filtroStatus = '';

  ngOnInit(): void {
    this.carregar();
  }

  carregar(): void {
    this.ticketsService.detalhes(1, 100, this.filtroStatus || undefined).subscribe((r) => {
      this.tickets = (r.body ?? []).sort((a, b) =>
        (b.data_criacao ?? '').localeCompare(a.data_criacao ?? ''),
      );
    });
  }

  tecnicoDe(t: Ticket): string {
    return t.tecnico_nome ?? '—';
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
