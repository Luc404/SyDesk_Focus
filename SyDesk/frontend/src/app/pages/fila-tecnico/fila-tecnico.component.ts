import { Component, OnInit, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { TicketsService } from '../../core/services/tickets.service';
import { PESO_PRIORIDADE, STATUS_LABEL, Ticket } from '../../core/models/ticket.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-fila-tecnico',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule, DatePipe, RouterLink],
  template: `
    <app-botao-voltar rota="/" />

    <div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-4">
      <div>
        <div class="rotulo mb-1">Atendimento</div>
        <h2 class="m-0">Fila de atendimento</h2>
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
              <th>#</th><th>Título</th><th>Prioridade</th><th>Nível</th>
              <th>Status</th><th>Cliente</th><th>Técnico</th><th>Criado</th><th></th>
            </tr>
          </thead>
          <tbody>
            @for (t of tickets; track t.id) {
              <tr>
                <td class="numero-mono">{{ t.id }}</td>
                <td class="fw-semibold">{{ t.titulo }}</td>
                <td><span class="selo" [class]="classePrioridade(t.prioridade)">{{ t.prioridade }}</span></td>
                <td class="numero-mono">{{ t.nivel || '—' }}</td>
                <td><span class="selo" [class]="classeStatus(t.status)">{{ rotulo(t.status) }}</span></td>
                <td class="texto-suave">{{ t.cliente_nome || t.cliente_id }}</td>
                <td class="texto-suave">{{ t.tecnico_nome || '—' }}</td>
                <td class="texto-suave">{{ t.data_criacao | date: 'dd/MM HH:mm' }}</td>
                <td class="text-end">
                  <a class="btn btn-sm btn-outline-roxo" [routerLink]="['/chamados', t.id]">Abrir</a>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="9" class="texto-suave text-center py-4">Fila vazia.</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
  `,
})
export class FilaTecnicoComponent implements OnInit {
  private ticketsService = inject(TicketsService);

  readonly classeStatus = classeStatusUtil;
  tickets: Ticket[] = [];
  filtroStatus = '';

  ngOnInit(): void {
    this.carregar();
  }

  carregar(): void {
    this.ticketsService.detalhes(1, 100, this.filtroStatus || undefined).subscribe((resp) => {
      const lista = resp.body ?? [];
      // ALTA primeiro; dentro da mesma prioridade, mais antigos primeiro
      lista.sort(
        (a, b) =>
          PESO_PRIORIDADE[a.prioridade] - PESO_PRIORIDADE[b.prioridade] ||
          a.data_criacao.localeCompare(b.data_criacao),
      );
      this.tickets = lista;
    });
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
