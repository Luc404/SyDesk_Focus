import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { AiService } from '../../core/services/ai.service';
import { ChatResponse, HistoricoItem } from '../../core/models/chat.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

interface Msg {
  role: 'user' | 'assistant';
  content: string;
  fontes?: string[];
  sugestoes?: string[];
}

@Component({
  selector: 'app-chat-ia',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule],
  template: `
    <app-botao-voltar />

    <div class="mb-4">
      <div class="rotulo mb-1">Assistente de TI</div>
      <h2 class="m-0">Visse</h2>
      @if (ticketId) {
        <p class="texto-suave small mb-0 mt-1">Conversando no contexto do chamado #{{ ticketId }}.</p>
      }
    </div>

    <div class="row g-4">
      <div class="col-12 col-xl-8">
        <div class="card-focus d-flex flex-column" style="min-height: 60vh">
          <div class="flex-grow-1 d-flex flex-column gap-2 mb-3" style="overflow-y: auto; max-height: 55vh">
            @for (m of mensagens(); track $index) {
              <div class="bolha-chat" [class.user]="m.role === 'user'" [class.assistant]="m.role === 'assistant'">
                <div style="white-space: pre-wrap">{{ m.content }}</div>
                @if (m.fontes?.length) {
                  <div class="texto-suave mt-1" style="font-size: .72rem">Fontes: {{ m.fontes?.join(', ') }}</div>
                }
                @if (m.sugestoes?.length) {
                  <div class="d-flex flex-wrap gap-1 mt-2">
                    @for (s of m.sugestoes; track s) {
                      <button class="btn btn-sm btn-outline-roxo" (click)="usarSugestao(s)">{{ s }}</button>
                    }
                  </div>
                }
              </div>
            } @empty {
              <div class="texto-suave small">
                Olá! Sou a Visse, assistente de TI. Pergunte sobre chamados, senhas, VPN, impressoras…
              </div>
            }
            @if (enviando) {
              <div class="bolha-chat assistant texto-suave">Pensando…</div>
            }
          </div>

          <form class="d-flex gap-2" (ngSubmit)="enviar()">
            <input class="form-control" [(ngModel)]="texto" name="texto"
                   placeholder="Descreva sua dúvida de TI..." />
            <button class="btn btn-focus" [disabled]="enviando || !texto.trim()">Enviar</button>
          </form>
          <button class="btn btn-sm btn-focus-claro mt-2 align-self-start" (click)="limpar()">Limpar conversa</button>
        </div>
      </div>

      <div class="col-12 col-xl-4">
        <div class="card-focus">
          <h5 class="mb-2">Como a Visse funciona</h5>
          <p class="small texto-suave mb-2">
            Ela usa a base de conhecimento do suporte e, quando disponível, um modelo de IA.
            Sem chave de IA configurada, ela responde pelas regras e pela base local.
          </p>
          @if (status) {
            <span class="selo" [class]="status.ia_configurada ? 'selo-verde' : 'selo-ambar'">
              {{ status.ia_configurada ? 'IA generativa ativa' : 'Modo regras' }}
            </span>
            <div class="texto-suave small mt-2">{{ status.modelo }}</div>
          }
        </div>
      </div>
    </div>
  `,
})
export class ChatIaComponent implements OnInit {
  private ai = inject(AiService);
  private route = inject(ActivatedRoute);

  mensagens = signal<Msg[]>([]);
  status: { ia_configurada: boolean; modelo: string } | null = null;
  ticketId: number | null = null;
  texto = '';
  enviando = false;

  ngOnInit(): void {
    const ticket = this.route.snapshot.queryParamMap.get('ticket');
    this.ticketId = ticket ? Number(ticket) : null;
    this.ai.status().subscribe((s) => (this.status = s));
  }

  enviar(): void {
    const pergunta = this.texto.trim();
    if (!pergunta || this.enviando) return;
    this.enviando = true;
    const historico: HistoricoItem[] = this.mensagens()
      .slice(-10)
      .map((m) => ({ role: m.role, content: m.content }));
    this.mensagens.update((ms) => [...ms, { role: 'user', content: pergunta }]);
    this.texto = '';
    this.ai.chat(pergunta, historico, this.ticketId ?? undefined).subscribe({
      next: (r: ChatResponse) => {
        this.enviando = false;
        this.mensagens.update((ms) => [
          ...ms,
          { role: 'assistant', content: r.resposta, fontes: r.fontes, sugestoes: r.sugestoes },
        ]);
      },
      error: () => {
        this.enviando = false;
        this.mensagens.update((ms) => [
          ...ms,
          { role: 'assistant', content: 'Não foi possível responder agora. Tente novamente.' },
        ]);
      },
    });
  }

  usarSugestao(s: string): void {
    this.texto = s;
    this.enviar();
  }

  limpar(): void {
    this.mensagens.set([]);
  }
}
