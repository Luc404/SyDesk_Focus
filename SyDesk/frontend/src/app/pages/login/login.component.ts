import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { LogoFocusComponent } from '../../shared/logo-focus.component';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, RouterLink, LogoFocusComponent],
  template: `
    <div class="tela-auth">
      <aside class="lado-marca halftone-escuro">
        <app-logo-focus variante="claro" />
        <div>
          <div class="rotulo mb-3" style="color: rgba(255,255,255,.55)">SyDesk · Suporte de TI</div>
          <h1 class="display-5" style="color: #fff; max-width: 480px">
            Seu suporte de TI, organizado do início ao fim.
          </h1>
          <p class="mt-3" style="color: rgba(255,255,255,.7); max-width: 420px">
            Abertura de chamados, fila de atendimento, IA que classifica e conversa com você.
          </p>
        </div>
        <div class="small" style="color: rgba(255,255,255,.5)">
          Tecnologia sob medida. Soluções que fazem sentido.
        </div>
      </aside>

      <section class="lado-form">
        <div class="caixa-form">
          <div class="d-lg-none mb-4"><app-logo-focus /></div>
          <div class="rotulo mb-2">Acessar o SyDesk</div>
          <h2 class="mb-4">Bem-vindo de volta.</h2>

          @if (erro) {
            <div class="alert alert-danger py-2 small">{{ erro }}</div>
          }

          <form (ngSubmit)="entrar()">
            <div class="mb-3">
              <label class="form-label" for="email">E-mail</label>
              <input id="email" name="email" type="email" class="form-control"
                     [(ngModel)]="email" required placeholder="voce@empresa.com" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="senha">Senha</label>
              <input id="senha" name="senha" type="password" class="form-control"
                     [(ngModel)]="senha" required placeholder="••••••••" />
            </div>
            <button class="btn btn-focus w-100 py-2" [disabled]="carregando">
              {{ carregando ? 'Entrando…' : 'Entrar' }}
            </button>
          </form>

          <div class="d-flex justify-content-between mt-3 small">
            <a routerLink="/cadastro">Criar conta</a>
            <a routerLink="/esqueceu-senha">Esqueceu sua senha?</a>
          </div>

          <div class="divisor"></div>
          <button class="btn btn-link btn-sm p-0 texto-suave" (click)="mostrarMaster = !mostrarMaster">
            Acesso administrativo de emergência
          </button>
          @if (mostrarMaster) {
            <form class="mt-2 d-flex gap-2" (ngSubmit)="entrarMaster()">
              <input name="masterKey" type="password" class="form-control form-control-sm"
                     placeholder="Chave mestre" [(ngModel)]="masterKey" />
              <button class="btn btn-sm btn-focus-escuro" [disabled]="carregando">Entrar</button>
            </form>
          }
        </div>
      </section>
    </div>
  `,
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);

  email = '';
  senha = '';
  masterKey = '';
  erro = '';
  carregando = false;
  mostrarMaster = false;

  entrar(): void {
    if (!this.email || !this.senha) {
      this.erro = 'Informe e-mail e senha.';
      return;
    }
    this.carregando = true;
    this.erro = '';
    this.auth.login(this.email, this.senha).subscribe({
      next: () => this.router.navigate(['/']),
      error: (err) => {
        this.carregando = false;
        this.erro = err?.error?.detail ?? 'Não foi possível entrar. Tente novamente.';
      },
    });
  }

  entrarMaster(): void {
    this.carregando = true;
    this.erro = '';
    this.auth.loginMasterKey(this.masterKey).subscribe({
      next: () => this.router.navigate(['/']),
      error: (err) => {
        this.carregando = false;
        this.erro = err?.error?.detail ?? 'Chave mestre inválida.';
      },
    });
  }
}
