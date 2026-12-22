import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { LogoFocusComponent } from '../../shared/logo-focus.component';

@Component({
  selector: 'app-cadastro',
  standalone: true,
  imports: [FormsModule, RouterLink, LogoFocusComponent],
  template: `
    <div class="tela-auth">
      <aside class="lado-marca halftone-escuro">
        <app-logo-focus variante="claro" />
        <div>
          <div class="rotulo mb-3" style="color: rgba(255,255,255,.55)">SyDesk · Suporte de TI</div>
          <h1 class="display-5" style="color: #fff; max-width: 480px">
            Um chamado bem aberto é meio caminho resolvido.
          </h1>
          <p class="mt-3" style="color: rgba(255,255,255,.7); max-width: 420px">
            Crie sua conta para abrir chamados e acompanhar cada etapa do atendimento.
          </p>
        </div>
        <div class="small" style="color: rgba(255,255,255,.5)">Focus Solutions · SyDesk</div>
      </aside>

      <section class="lado-form">
        <div class="caixa-form">
          <div class="d-lg-none mb-4"><app-logo-focus /></div>
          <div class="rotulo mb-2">Nova conta</div>
          <h2 class="mb-4">Cadastre-se.</h2>

          @if (erro) {
            <div class="alert alert-danger py-2 small">{{ erro }}</div>
          }
          @if (sucesso) {
            <div class="alert alert-success py-2 small">{{ sucesso }}</div>
          }

          <form (ngSubmit)="cadastrar()">
            <div class="mb-3">
              <label class="form-label" for="campo-20">Nome completo</label>
              <input name="nome" class="form-control" [(ngModel)]="nome" required minlength="2"  id="campo-20" />
            </div>
            <div class="mb-3">
              <label class="form-label" for="campo-21">E-mail</label>
              <input name="email" type="email" class="form-control" [(ngModel)]="email" required  id="campo-21" />
            </div>
            <div class="row g-2">
              <div class="col-12 col-sm-6 mb-3">
                <label class="form-label" for="campo-22">Senha</label>
                <input name="senha" type="password" class="form-control" [(ngModel)]="senha" required minlength="6"  id="campo-22" />
              </div>
              <div class="col-12 col-sm-6 mb-3">
                <label class="form-label" for="campo-23">Nascimento (opcional)</label>
                <input name="nascimento" type="date" class="form-control" [(ngModel)]="dataNascimento"  id="campo-23" />
              </div>
            </div>
            <button class="btn btn-focus w-100 py-2" [disabled]="carregando">
              {{ carregando ? 'Criando…' : 'Criar conta' }}
            </button>
          </form>

          <div class="mt-3 small">
            Já tem conta? <a routerLink="/login">Entrar</a>
          </div>
        </div>
      </section>
    </div>
  `,
})
export class CadastroComponent {
  private auth = inject(AuthService);
  private router = inject(Router);

  nome = '';
  email = '';
  senha = '';
  dataNascimento = '';
  erro = '';
  sucesso = '';
  carregando = false;

  cadastrar(): void {
    this.carregando = true;
    this.erro = '';
    this.sucesso = '';
    this.auth
      .cadastrar({
        nome: this.nome,
        email: this.email,
        senha: this.senha,
        data_nascimento: this.dataNascimento ? `${this.dataNascimento}T00:00:00` : null,
      })
      .subscribe({
        next: () => {
          this.carregando = false;
          this.sucesso = 'Conta criada! Redirecionando para o login…';
          setTimeout(() => this.router.navigate(['/login']), 900);
        },
        error: (err) => {
          this.carregando = false;
          this.erro = err?.error?.detail ?? 'Não foi possível criar a conta.';
        },
      });
  }
}
