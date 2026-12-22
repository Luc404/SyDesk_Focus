import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { LogoFocusComponent } from '../../shared/logo-focus.component';

@Component({
  selector: 'app-esqueceu-senha',
  standalone: true,
  imports: [FormsModule, RouterLink, LogoFocusComponent],
  template: `
    <div class="tela-auth">
      <aside class="lado-marca halftone-escuro">
        <app-logo-focus variante="claro" />
        <div>
          <div class="rotulo mb-3" style="color: rgba(255,255,255,.55)">Recuperação de acesso</div>
          <h1 class="display-5" style="color: #fff; max-width: 480px">
            Sem senha? A gente envia o caminho de volta.
          </h1>
        </div>
        <div class="small" style="color: rgba(255,255,255,.5)">Focus Solutions · SyDesk</div>
      </aside>
      <section class="lado-form">
        <div class="caixa-form">
          <div class="d-lg-none mb-4"><app-logo-focus /></div>
          <div class="rotulo mb-2">Esqueceu a senha</div>
          <h2 class="mb-4">Recuperar acesso.</h2>

          @if (mensagem) {
            <div class="alert alert-info py-2 small">{{ mensagem }}</div>
          }

          <form (ngSubmit)="enviar()">
            <div class="mb-3">
              <label class="form-label" for="campo-26">E-mail cadastrado</label>
              <input name="email" type="email" class="form-control" [(ngModel)]="email" required  id="campo-26" />
            </div>
            <button class="btn btn-focus w-100 py-2" [disabled]="carregando">Enviar instruções</button>
          </form>
          <div class="mt-3 small"><a routerLink="/login">Voltar ao login</a></div>
        </div>
      </section>
    </div>
  `,
})
export class EsqueceuSenhaComponent {
  private auth = inject(AuthService);

  email = '';
  mensagem = '';
  carregando = false;

  enviar(): void {
    this.carregando = true;
    this.auth.esqueceuSenha(this.email).subscribe({
      next: (r) => {
        this.carregando = false;
        this.mensagem = r.mensagem;
      },
      error: () => {
        this.carregando = false;
        this.mensagem = 'Se o e-mail estiver cadastrado, enviaremos as instruções de recuperação.';
      },
    });
  }
}
