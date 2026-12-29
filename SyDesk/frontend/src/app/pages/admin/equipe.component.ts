import { Component, OnInit, inject } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { UsersService } from '../../core/services/users.service';
import { EquipeMetrica } from '../../core/models/user.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-admin-equipe',
  standalone: true,
  imports: [BotaoVoltarComponent, DatePipe, DecimalPipe],
  template: `
    <app-botao-voltar rota="/admin" />

    <div class="mb-4">
      <div class="rotulo mb-1">Administração</div>
      <h2 class="m-0">Equipe</h2>
      <p class="texto-suave small mb-0 mt-1">Métricas de atendimento por técnico.</p>
    </div>

    <div class="row g-4">
      @for (m of metricas; track m.tecnico_id) {
        <div class="col-12 col-lg-6">
          <div class="card-focus h-100">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <div>
                <div class="rotulo">Técnico #{{ m.tecnico_id }}</div>
                <h5 class="m-0">{{ m.tecnico_nome }}</h5>
              </div>
              <span class="selo selo-roxo">
                Média {{ m.media_avaliacao !== null ? (m.media_avaliacao | number: '1.1-2') : '—' }}
              </span>
            </div>
            <div class="row text-center my-3">
              <div class="col-4">
                <div class="numero-mono fs-4" style="color: var(--roxo)">{{ m.total }}</div>
                <div class="rotulo">Total</div>
              </div>
              <div class="col-4">
                <div class="numero-mono fs-4" style="color: #187a4d">{{ m.concluidos }}</div>
                <div class="rotulo">Concluídos</div>
              </div>
              <div class="col-4">
                <div class="numero-mono fs-4" style="color: #9a6100">{{ m.pendentes }}</div>
                <div class="rotulo">Pendentes</div>
              </div>
            </div>
            <div class="mb-2">
              <div class="rotulo mb-1">Distribuição de notas</div>
              <div class="d-flex gap-2">
                @for (n of [1, 2, 3, 4, 5]; track n) {
                  <span class="pill-contagem">{{ n }}★ {{ m.distribuicao_notas[n] || 0 }}</span>
                }
              </div>
            </div>
            <div class="rotulo mb-1">Últimas avaliações</div>
            @for (a of m.ultimas_avaliacoes; track $index) {
              <div class="small border-top py-1">
                <strong>{{ a.nota }}★</strong> {{ a.comentario || 'sem comentário' }}
                <span class="texto-suave">· {{ a.ticket_titulo }} · {{ a.data | date: 'dd/MM/yy' }}</span>
              </div>
            } @empty {
              <p class="texto-suave small m-0">Sem avaliações ainda.</p>
            }
          </div>
        </div>
      } @empty {
        <div class="col-12"><div class="card-focus texto-suave">Nenhum técnico cadastrado.</div></div>
      }
    </div>
  `,
})
export class AdminEquipeComponent implements OnInit {
  private usersService = inject(UsersService);

  metricas: EquipeMetrica[] = [];

  ngOnInit(): void {
    this.usersService.equipe().subscribe((m) => (this.metricas = m));
  }
}
