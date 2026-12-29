import { Component, OnInit, signal, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ChatService } from '../../core/services/chat.service';
import { Contato, Grupo, MensagemChat, MensagemGrupo } from '../../core/models/chat.model';
import { BotaoVoltarComponent } from '../../shared/botao-voltar.component';

@Component({
  selector: 'app-conversas',
  standalone: true,
  imports: [BotaoVoltarComponent, FormsModule, DatePipe],
  template: `
    <app-botao-voltar rota="/" />

    <div class="mb-4">
      <div class="rotulo mb-1">Comunicação interna</div>
      <h2 class="m-0">Conversas</h2>
    </div>

    <div class="row g-4">
      <div class="col-12 col-xl-8">
        <div class="card-focus d-flex flex-column" style="min-height: 60vh">
          <ul class="nav nav-pills mb-3 gap-1">
            <li class="nav-item">
              <button class="nav-link" [class.active]="aba === 'geral'" (click)="abrirGeral()"
                      [style.background]="aba === 'geral' ? 'var(--roxo)' : ''"
                      [style.color]="aba === 'geral' ? '#fff' : 'var(--roxo)'">Sala geral</button>
            </li>
            <li class="nav-item">
              <button class="nav-link" [class.active]="aba === 'grupos'" (click)="aba = 'grupos'"
                      [style.background]="aba === 'grupos' ? 'var(--roxo)' : ''"
                      [style.color]="aba === 'grupos' ? '#fff' : 'var(--roxo)'">Grupos</button>
            </li>
          </ul>

          @if (aba === 'geral') {
            <div class="flex-grow-1 mb-3" style="overflow-y: auto; max-height: 52vh">
              @for (m of mensagensGerais(); track m.id) {
                <div class="mb-2">
                  <strong class="small">{{ m.autor_nome }}</strong>
                  <span class="texto-suave" style="font-size: .72rem"> · {{ m.data_envio | date: 'dd/MM HH:mm' }}</span>
                  <div class="small">{{ m.conteudo }}</div>
                </div>
              } @empty {
                <p class="texto-suave small">Nenhuma mensagem na sala geral ainda.</p>
              }
            </div>
            <form class="d-flex gap-2" (ngSubmit)="enviarGeral()">
              <input class="form-control" name="msgGeral" [(ngModel)]="novaGeral" placeholder="Mensagem para a sala geral…" />
              <button class="btn btn-focus" [disabled]="!novaGeral.trim()">Enviar</button>
            </form>
          }

          @if (aba === 'grupos') {
            @if (!grupoAberto) {
              <p class="texto-suave small">Selecione um grupo na lista ao lado ou crie um novo.</p>
            } @else {
              <div class="d-flex justify-content-between align-items-center mb-2">
                <strong>{{ grupoAberto.nome }}</strong>
                <button class="btn btn-sm btn-focus-claro" (click)="sairDoGrupo()">Sair do grupo</button>
              </div>
              <div class="flex-grow-1 mb-3" style="overflow-y: auto; max-height: 46vh">
                @for (m of mensagensGrupo(); track m.id) {
                  <div class="mb-2">
                    <strong class="small">{{ m.autor_nome }}</strong>
                    <span class="texto-suave" style="font-size: .72rem"> · {{ m.data_envio | date: 'dd/MM HH:mm' }}</span>
                    <div class="small">{{ m.conteudo }}</div>
                  </div>
                } @empty {
                  <p class="texto-suave small">Nenhuma mensagem neste grupo.</p>
                }
              </div>
              <form class="d-flex gap-2" (ngSubmit)="enviarGrupo()">
                <input class="form-control" name="msgGrupo" [(ngModel)]="novaGrupo" placeholder="Mensagem para o grupo…" />
                <button class="btn btn-focus" [disabled]="!novaGrupo.trim()">Enviar</button>
              </form>
            }
          }
        </div>
      </div>

      <div class="col-12 col-xl-4">
        <div class="card-focus mb-4">
          <h5 class="mb-3">Meus grupos</h5>
          @for (g of grupos(); track g.id) {
            <button class="btn btn-sm w-100 text-start mb-1"
                    [class.btn-focus]="grupoAberto?.id === g.id"
                    [class.btn-focus-claro]="grupoAberto?.id !== g.id"
                    (click)="abrirGrupo(g)">
              {{ g.nome }} <span class="pill-contagem ms-1">{{ g.participantes_ids.length }}</span>
            </button>
          } @empty {
            <p class="texto-suave small">Você ainda não participa de nenhum grupo.</p>
          }
          <form class="d-flex gap-2 mt-3" (ngSubmit)="criarGrupo()">
            <input class="form-control form-control-sm" name="novoGrupo" [(ngModel)]="nomeNovoGrupo" placeholder="Novo grupo" />
            <button class="btn btn-sm btn-focus">Criar</button>
          </form>
          @if (grupoAberto) {
            <div class="divisor"></div>
            <div class="rotulo mb-1">Adicionar participante</div>
            <form class="d-flex gap-2" (ngSubmit)="adicionarParticipante()">
              <input class="form-control form-control-sm" name="emailParticipante" [(ngModel)]="emailParticipante"
                     placeholder="email@empresa.com" />
              <button class="btn btn-sm btn-focus-escuro">Add</button>
            </form>
          }
        </div>

        <div class="card-focus">
          <h5 class="mb-3">Meus contatos</h5>
          @for (c of contatos(); track c.id) {
            <div class="d-flex justify-content-between align-items-center py-1 border-bottom">
              <div class="small">
                <strong>{{ c.apelido || c.nome }}</strong>
                <div class="texto-suave" style="font-size: .72rem">{{ c.email }}</div>
              </div>
              <button class="btn btn-sm btn-focus-claro" (click)="removerContato(c)">×</button>
            </div>
          } @empty {
            <p class="texto-suave small">Nenhum contato salvo.</p>
          }
          <form class="d-flex gap-2 mt-3" (ngSubmit)="adicionarContato()">
            <input class="form-control form-control-sm" name="emailContato" [(ngModel)]="emailContato"
                   placeholder="email@empresa.com" />
            <button class="btn btn-sm btn-focus">Add</button>
          </form>
          @if (erro) { <div class="text-danger small mt-2">{{ erro }}</div> }
        </div>
      </div>
    </div>
  `,
})
export class ConversasComponent implements OnInit {
  private chat = inject(ChatService);

  aba: 'geral' | 'grupos' = 'geral';
  mensagensGerais = signal<MensagemChat[]>([]);
  grupos = signal<Grupo[]>([]);
  grupoAberto: Grupo | null = null;
  mensagensGrupo = signal<MensagemGrupo[]>([]);
  contatos = signal<Contato[]>([]);

  novaGeral = '';
  novaGrupo = '';
  nomeNovoGrupo = '';
  emailParticipante = '';
  emailContato = '';
  erro = '';

  ngOnInit(): void {
    this.abrirGeral();
    this.carregarGrupos();
    this.carregarContatos();
  }

  abrirGeral(): void {
    this.aba = 'geral';
    this.chat.mensagensGerais().subscribe((m) => this.mensagensGerais.set(m));
  }

  enviarGeral(): void {
    if (!this.novaGeral.trim()) return;
    this.chat.enviarGeral(this.novaGeral.trim()).subscribe(() => {
      this.novaGeral = '';
      this.abrirGeral();
    });
  }

  carregarGrupos(): void {
    this.chat.grupos().subscribe((g) => this.grupos.set(g));
  }

  criarGrupo(): void {
    if (!this.nomeNovoGrupo.trim()) return;
    this.chat.criarGrupo(this.nomeNovoGrupo.trim()).subscribe(() => {
      this.nomeNovoGrupo = '';
      this.carregarGrupos();
    });
  }

  abrirGrupo(g: Grupo): void {
    this.aba = 'grupos';
    this.grupoAberto = g;
    this.carregarMensagensGrupo();
  }

  carregarMensagensGrupo(): void {
    if (!this.grupoAberto) return;
    this.chat.mensagensGrupo(this.grupoAberto.id).subscribe((m) => this.mensagensGrupo.set(m));
  }

  enviarGrupo(): void {
    if (!this.grupoAberto || !this.novaGrupo.trim()) return;
    this.chat.enviarGrupo(this.grupoAberto.id, this.novaGrupo.trim()).subscribe(() => {
      this.novaGrupo = '';
      this.carregarMensagensGrupo();
    });
  }

  adicionarParticipante(): void {
    if (!this.grupoAberto || !this.emailParticipante.trim()) return;
    this.erro = '';
    this.chat.adicionarParticipante(this.grupoAberto.id, this.emailParticipante.trim()).subscribe({
      next: (g) => {
        this.emailParticipante = '';
        this.grupoAberto = g;
        this.carregarGrupos();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível adicionar.'),
    });
  }

  sairDoGrupo(): void {
    if (!this.grupoAberto) return;
    this.chat.sairDoGrupo(this.grupoAberto.id).subscribe(() => {
      this.grupoAberto = null;
      this.mensagensGrupo.set([]);
      this.carregarGrupos();
    });
  }

  carregarContatos(): void {
    this.chat.contatos().subscribe((c) => this.contatos.set(c));
  }

  adicionarContato(): void {
    if (!this.emailContato.trim()) return;
    this.erro = '';
    this.chat.adicionarContato(this.emailContato.trim()).subscribe({
      next: () => {
        this.emailContato = '';
        this.carregarContatos();
      },
      error: (err) => (this.erro = err?.error?.detail ?? 'Não foi possível adicionar o contato.'),
    });
  }

  removerContato(c: Contato): void {
    this.chat.removerContato(c.id).subscribe(() => this.carregarContatos());
  }
}
