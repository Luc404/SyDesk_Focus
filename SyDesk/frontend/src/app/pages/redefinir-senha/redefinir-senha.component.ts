import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { LogoFocusComponent } from '../../shared/logo-focus.component';

@Component({
  selector: 'app-redefinir-senha',
  standalone: true,
  imports: [FormsModule, RouterLink, LogoFocusComponent],
  template: `
    <div class="tela-auth">
      <aside class="lado-marca halftone-escuro">
        <app-logo-focus variante="claro" />
        <div>
          <div class="rotulo mb-3" style="color: rgba(255,255,255,.55)">Redefinição de senha</div>
          <h1 class="display-5" style="color: #fff; max-width: 480px">
            Escolha uma nova senha e volte ao trabalho.
          </h1>
        </div>
        <div class="small" style="color: rgba(255,255,255,.5)">Focus Solutions · SyDesk</div>
      </aside>
      <section class="lado-form">
        <div class="caixa-form">
          <div class="d-lg-none mb-4"><app-logo-focus /></div>
          <div class="rotulo mb-2">Novo acesso</div>
          <h2 class="mb-4">Redefinir senha.</h2>

          @if (validacao) {
            <div class="alert py-2 small" [class.alert-success]="valido" [class.alert-warning]="!valido">
              {{ validacao }}
            </div>
          }
          @if (mensagem) {
            <div class="alert alert-info py-2 small">{{ mensagem }}</div>
          }

          <form (ngSubmit)="redefinir()">
            <div class="mb-3">
              <label class="form-label" for="campo-34">Nova senha</label>
              <input name="senha" type="password" class="form-control" [(ngModel)]="senha" minlength="6" required  id="campo-34" />
            </div>
            <button class="btn btn-focus w-100 py-2" [disabled]="carregando || !valido">
              Redefinir senha
            </button>
          </form>
          <div class="mt-3 small"><a routerLink="/login">Voltar ao login</a></div>
        </div>
      </section>
    </div>
  `,
})
export class RedefinirSenhaComponent implements OnInit {
  private auth = inject(AuthService);
  private route = inject(ActivatedRoute);
  private router = inject(Router);

  token = '';
  senha = '';
  valido = false;
  validacao = '';
  mensagem = '';
  carregando = false;

  ngOnInit(): void {
    this.token = this.route.snapshot.queryParamMap.get('token') ?? '';
    if (!this.token) {
      this.validacao = 'Link inválido. Solicite a recuperação novamente.';
      return;
    }
    this.auth.validarTokenReset(this.token).subscribe({
      next: (r) => {
        this.valido = r.valido;
        this.validacao = r.mensagem;
      },
      error: () => {
        this.valido = false;
        this.validacao = 'Não foi possível validar o link.';
      },
    });
  }

  redefinir(): void {
    this.carregando = true;
    this.auth.redefinirSenha(this.token, this.senha).subscribe({
      next: (r) => {
        this.carregando = false;
        this.mensagem = r.mensagem;
        setTimeout(() => this.router.navigate(['/login']), 1400);
      },
      error: (err) => {
        this.carregando = false;
        this.mensagem = err?.error?.detail ?? 'Não foi possível redefinir a senha.';
      },
    });
  }
}
