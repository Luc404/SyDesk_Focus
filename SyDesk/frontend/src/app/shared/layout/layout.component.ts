import { Component, signal, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { ThemeService } from '../../core/services/theme.service';
import { LogoFocusComponent } from '../logo-focus.component';

const CHAVE_SIDEBAR = 'sydesk-sidebar-aberta';

@Component({
  selector: 'app-layout',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive, LogoFocusComponent],
  template: `
    <div class="layout-shell">
      @if (sidebarAberta()) {
        <button type="button" class="sidebar-backdrop d-lg-none" aria-label="Fechar menu" (click)="fecharSidebar()"></button>
      }

      <aside class="sidebar halftone-escuro" [class.aberta]="sidebarAberta()" [class.recolhida]="!sidebarAberta()">
        <a routerLink="/" class="mb-4 text-decoration-none" (click)="fecharEmMobile()">
          <app-logo-focus variante="claro" />
        </a>
        <div class="rotulo mb-2" style="color: rgba(255,255,255,.45)">Navegação</div>
        <a routerLink="/" routerLinkActive="ativo" [routerLinkActiveOptions]="{ exact: true }"
           class="nav-link-focus" (click)="fecharEmMobile()">
          <i class="bi bi-house"></i> Início
        </a>
        <a routerLink="/meus-chamados" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
          <i class="bi bi-ticket-detailed"></i> Meus chamados
        </a>
        @if (auth.podeAtender()) {
          <a routerLink="/tecnico" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
            <i class="bi bi-tools"></i> Fila de atendimento
          </a>
        }
        @if (auth.ehAdmin()) {
          <a routerLink="/admin" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
            <i class="bi bi-gear"></i> Administração
          </a>
        }
        <a routerLink="/gestor" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
          <i class="bi bi-people"></i> Painel do gestor
        </a>
        <a routerLink="/chat-ia" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
          <i class="bi bi-robot"></i> Assistente IA
        </a>
        <a routerLink="/conversas" routerLinkActive="ativo" class="nav-link-focus" (click)="fecharEmMobile()">
          <i class="bi bi-chat-dots"></i> Conversas
        </a>
        <div class="mt-auto pt-4">
          <div class="rotulo mb-1" style="color: rgba(255,255,255,.45)">SyDesk</div>
          <div class="small" style="color: rgba(255,255,255,.65)">Focus Solutions · v1.0</div>
        </div>
      </aside>

      <div class="layout-conteudo" [class.recolhido]="!sidebarAberta()">
        <header class="topbar">
          <button class="btn-icone" (click)="alternarSidebar()"
                  [attr.aria-label]="sidebarAberta() ? 'Fechar menu' : 'Abrir menu'"
                  [attr.aria-expanded]="sidebarAberta()">
            <i class="bi bi-list"></i>
          </button>

          <div class="ms-auto d-flex align-items-center gap-2">
            <button class="btn-icone" (click)="theme.alternar()"
                    [attr.aria-label]="theme.tema() === 'claro' ? 'Ativar tema escuro' : 'Ativar tema claro'"
                    [title]="theme.tema() === 'claro' ? 'Tema escuro' : 'Tema claro'">
              <i class="bi" [class.bi-moon]="theme.tema() === 'claro'" [class.bi-sun]="theme.tema() === 'escuro'"></i>
            </button>
            <span class="avatar">{{ iniciais() }}</span>
            <div class="d-flex flex-column lh-1 d-none d-sm-flex">
              <strong class="small">{{ auth.usuario()?.nome }}</strong>
              <span class="texto-suave" style="font-size: .75rem">{{ auth.usuario()?.role }}</span>
            </div>
            <button class="btn btn-sm btn-outline-roxo ms-2" (click)="auth.logout()">
              <i class="bi bi-box-arrow-right"></i> Sair
            </button>
          </div>
        </header>
        <main class="conteudo flex-grow-1">
          <router-outlet />
        </main>
      </div>
    </div>
  `,
})
export class LayoutComponent {
  auth = inject(AuthService);
  theme = inject(ThemeService);

  sidebarAberta = signal<boolean>(this.estadoInicialSidebar());

  alternarSidebar(): void {
    this.sidebarAberta.update((v) => !v);
    localStorage.setItem(CHAVE_SIDEBAR, String(this.sidebarAberta()));
  }

  fecharSidebar(): void {
    this.sidebarAberta.set(false);
    localStorage.setItem(CHAVE_SIDEBAR, 'false');
  }

  fecharEmMobile(): void {
    if (window.innerWidth < 992) this.fecharSidebar();
  }

  iniciais(): string {
    const nome = this.auth.usuario()?.nome ?? '';
    return nome
      .split(/\s+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((p: string) => p[0]?.toUpperCase() ?? '')
      .join('');
  }

  private estadoInicialSidebar(): boolean {
    const salvo = typeof localStorage !== 'undefined' ? localStorage.getItem(CHAVE_SIDEBAR) : null;
    if (salvo !== null) return salvo === 'true';
    return typeof window !== 'undefined' ? window.innerWidth >= 992 : true;
  }
}
