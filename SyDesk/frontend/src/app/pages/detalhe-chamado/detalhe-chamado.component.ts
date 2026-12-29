import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DatePipe, DecimalPipe } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { TicketsService } from '../../core/services/tickets.service';
import { AuthService } from '../../core/services/auth.service';
import { CatalogoService } from '../../core/services/catalogo.service';
import { Setor } from '../../core/models/servico.model';
import { MensagemTicket, STATUS_LABEL, Ticket } from '../../core/models/ticket.model';
import { classeStatus as classeStatusUtil } from '../../core/utils/status.util';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-detalhe-chamado',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule, DatePipe, DecimalPipe, RouterLink],
  template: `
    <app-botao-voltar fallback="/meus-chamados" />

    @if (ticket(); as t) {
      <div class="row g-4">
        <div class="col-12 col-xl-8">
          <div class="card-focus mb-4">
            <div class="rotulo mb-1">Chamado #{{ t.id }}</div>
            <h3 class="mb-3">{{ t.titulo }}</h3>
            <div class="d-flex gap-2 flex-wrap mb-3">
              <span class="selo" [class]="classePrioridade(t.prioridade)">{{ t.prioridade }}</span>
              <span class="selo" [class]="classeStatus(t.status)">{{ rotuloStatus(t.status) }}</span>
              <span class="selo selo-roxo">Nível {{ t.nivel || '—' }}</span>
              <span class="selo selo-cinza">Origem: {{ t.prioridade_origem || '—' }}</span>
              <span class="selo selo-cinza">Confiança:
                {{ t.prioridade_confianca ? (t.prioridade_confianca * 100 | number: '1.0-0') + '%' : '—' }}
              </span>
            </div>
            <p class="mb-2" style="white-space: pre-wrap">{{ t.descricao }}</p>
            <p class="mb-1 small texto-suave">Justificativa da IA: {{ t.prioridade_justificativa || '—' }}</p>
            <p class="mb-0 small texto-suave">
              Criado em {{ t.data_criacao | date: 'dd/MM/yyyy HH:mm' }}
              · Solicitante: {{ t.cliente_nome || ('#' + t.cliente_id) }}
              @if (t.tecnico_nome) { · Técnico: {{ t.tecnico_nome }} }
            </p>
            @if (t.resposta_ia) {
              <div class="divisor"></div>
              <div>
                <div class="rotulo mb-2">Resposta inicial da Visse</div>
                <div class="thread-msg ia small" style="white-space: pre-wrap">{{ t.resposta_ia }}</div>
              </div>
            }
          </div>

          <div class="card-focus">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h5 class="m-0">Mensagens</h5>
              <span class="pill-contagem">{{ mensagens().length }}</span>
            </div>
            @for (m of mensagens(); track m.id) {
              <div class="thread-msg mb-2" [class.ia]="m.autor_tipo === 'IA'">
                <div class="d-flex justify-content-between">
                  <strong class="small">{{ m.autor_nome }}
                    <span class="texto-suave fw-normal">({{ m.autor_tipo }})</span>
                  </strong>
                  <span class="texto-suave" style="font-size: .72rem">
                    {{ m.data_envio | date: 'dd/MM HH:mm' }}
                  </span>
                </div>
                <div class="small mt-1" style="white-space: pre-wrap">{{ m.conteudo }}</div>
              </div>
            } @empty {
              <p class="texto-suave small">Ainda não há mensagens neste chamado.</p>
            }

            <form class="d-flex gap-2 mt-3" (ngSubmit)="enviarMensagem()">
              <input class="form-control" [(ngModel)]="novaMensagem" name="msg"
                     placeholder="Escreva uma mensagem..." />
              <button class="btn btn-focus" [disabled]="!novaMensagem.trim()">Enviar</button>
            </form>
          </div>
        </div>

        <div class="col-12 col-xl-4">
          <div class="card-focus mb-4">
            <h5 class="mb-3">Ações</h5>
            <div class="d-flex flex-column gap-2">
              @if (podeAtender() && t.status === 'ABERTO') {
                <button class="btn btn-focus btn-sm" (click)="concluir()">Concluir atendimento</button>
              }
              @if (podeAtender()) {
                <div class="d-flex gap-2 align-items-center">
                  <label class="form-label m-0 small" for="campo-24">Nível:</label>
                  <select class="form-select form-select-sm w-auto" [(ngModel)]="nivelCorrigido" name="nivel" id="campo-24">
                    <option value="N1">N1</option>
                    <option value="N2">N2</option>
                    <option value="N3">N3</option>
                  </select>
                  <button class="btn btn-outline-roxo btn-sm" (click)="corrigirNivel()">Salvar</button>
                </div>
              }
              @if (ehSolicitante() && t.status === 'EM_ANDAMENTO') {
                <button class="btn btn-focus btn-sm" (click)="validar(true)">Validar resolução</button>
                <input class="form-control form-control-sm" [(ngModel)]="feedback" name="feedback"
                       placeholder="Motivo para devolver" />
                <button class="btn btn-focus-claro btn-sm" (click)="validar(false)">Devolver chamado</button>
              }
              @if (ehSolicitante() && t.status === 'CONCLUIDO' && !t.avaliacao_nota) {
                <div class="d-flex gap-2 align-items-center">
                  <label class="form-label m-0 small" for="campo-25">Nota:</label>
                  <select class="form-select form-select-sm w-auto" [(ngModel)]="nota" name="nota" id="campo-25">
                    @for (n of [1, 2, 3, 4, 5]; track n) { <option [ngValue]="n">{{ n }}</option> }
                  </select>
                </div>
                <input class="form-control form-control-sm" [(ngModel)]="comentarioAvaliacao" name="comentario"
                       placeholder="Comentário (opcional)" />
                <button class="btn btn-focus btn-sm" (click)="avaliar()">Avaliar técnico</button>
              }
              @if (t.requer_aprovacao_hardware && !t.aprovacao_hardware && (auth.ehAdmin() || ehGestor())) {
                <div class="divisor my-1"></div>
                <div class="rotulo">Aprovação de hardware</div>
                <input class="form-control form-control-sm" [(ngModel)]="justificativaHardware" name="justHW"
                       placeholder="Justificativa" />
                <div class="d-flex gap-2">
                  <button class="btn btn-focus btn-sm flex-fill" (click)="aprovarHardware('APROVADO')">Aprovar</button>
                  <button class="btn btn-focus-claro btn-sm flex-fill" (click)="aprovarHardware('REPROVADO')">Reprovar</button>
                </div>
              }
              <a class="btn btn-focus-escuro btn-sm mt-1" [routerLink]="['/chat-ia']"
                 [queryParams]="{ ticket: t.id }">Perguntar à IA sobre este chamado</a>
            </div>
          </div>

          <div class="card-focus">
            <h5 class="mb-3">Cópias</h5>
            @for (c of copias(); track c.id) {
              <div class="small py-1 border-bottom">{{ c.user_nome }}</div>
            } @empty {
              <p class="texto-suave small m-0">Ninguém em cópia.</p>
            }
          </div>
        </div>
      </div>
    } @else {
      <div class="card-focus texto-suave">Carregando chamado…</div>
    }
  `,
})
export class DetalheChamadoComponent implements OnInit {
  readonly classeStatus = classeStatusUtil;
  private route = inject(ActivatedRoute);
  private ticketsService = inject(TicketsService);
  private router = inject(Router);
  public auth = inject(AuthService);
  private catalogo = inject(CatalogoService);
  setores = signal<Setor[]>([]);

  ticket = signal<Ticket | null>(null);
  mensagens = signal<MensagemTicket[]>([]);
  copias = signal<{ id: number; ticket_id: number; user_id: number; user_nome: string }[]>([]);
  novaMensagem = '';
  feedback = '';
  nivelCorrigido = 'N2';
  nota = 5;
  comentarioAvaliacao = '';
  justificativaHardware = '';
  private ticketId = 0;

  ehSolicitante = computed(() => this.ticket()?.cliente_id === this.auth.usuario()?.id);
  ehGestor = computed(() => {
    const eu = this.auth.usuario();
    const setorCliente = this.ticket()?.setor_cliente;
    if (!eu || !setorCliente) return false;
    return this.setores().some((s) => s.nome === setorCliente && s.gerente_id === eu.id);
  });
  podeAtender = computed(() => ['TECNICO', 'ADMIN'].includes(this.auth.role() ?? ''));

  ngOnInit(): void {
    this.ticketId = Number(this.route.snapshot.paramMap.get('id'));
    this.catalogo.setores().subscribe((s) => this.setores.set(s));
    this.carregar();
  }

  carregar(): void {
    this.ticketsService.obter(this.ticketId).subscribe({
      next: (t) => {
        this.ticket.set(t);
        this.nivelCorrigido = t.nivel ?? 'N2';
      },
      error: () => this.router.navigate(['/meus-chamados']),
    });
    this.ticketsService.mensagens(this.ticketId).subscribe((ms) => this.mensagens.set(ms));
    this.ticketsService.copias(this.ticketId).subscribe((c) => this.copias.set(c));
  }

  enviarMensagem(): void {
    if (!this.novaMensagem.trim()) return;
    this.ticketsService.enviarMensagem(this.ticketId, this.novaMensagem).subscribe(() => {
      this.novaMensagem = '';
      this.carregar();
    });
  }

  concluir(): void {
    this.ticketsService.concluir(this.ticketId).subscribe(() => this.carregar());
  }

  corrigirNivel(): void {
    this.ticketsService.corrigirNivel(this.ticketId, this.nivelCorrigido).subscribe(() => this.carregar());
  }

  validar(ok: boolean): void {
    this.ticketsService
      .validarResolucao(this.ticketId, ok, this.feedback || undefined)
      .subscribe(() => {
        this.feedback = '';
        this.carregar();
      });
  }

  avaliar(): void {
    this.ticketsService
      .avaliar(this.ticketId, Number(this.nota), this.comentarioAvaliacao || undefined)
      .subscribe(() => this.carregar());
  }

  aprovarHardware(aprovacao: 'APROVADO' | 'REPROVADO'): void {
    this.ticketsService
      .aprovarHardware(this.ticketId, aprovacao, this.justificativaHardware || undefined)
      .subscribe(() => this.carregar());
  }

  rotuloStatus(status: string): string {
    return STATUS_LABEL[status as keyof typeof STATUS_LABEL] ?? status;
  }

  classePrioridade(p: string): string {
    if (p === 'ALTA') return 'selo-vermelho';
    if (p === 'MEDIA') return 'selo-ambar';
    return 'selo-verde';
  }
}
