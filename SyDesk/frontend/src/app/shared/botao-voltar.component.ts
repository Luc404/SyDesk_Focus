import { Component, inject, input } from '@angular/core';
import { Location } from '@angular/common';
import { Router } from '@angular/router';

@Component({
  selector: 'app-botao-voltar',
  standalone: true,
  host: { class: 'd-inline-block mb-3' },
  template: `
    <button type="button" class="btn btn-sm btn-focus-claro" (click)="voltar()">
      <i class="bi bi-arrow-left"></i> Voltar
    </button>
  `,
})
export class BotaoVoltarComponent {
  /** Rota fixa de destino. Se vazia, volta para a página anterior do histórico. */
  rota = input<string | undefined>(undefined);
  /** Destino usado quando não há histórico (ex.: link aberto direto). */
  fallback = input<string>('/');

  private location = inject(Location);
  private router = inject(Router);

  voltar(): void {
    const rota = this.rota();
    if (rota) {
      this.router.navigateByUrl(rota);
      return;
    }
    if (window.history.length > 1) {
      this.location.back();
    } else {
      this.router.navigateByUrl(this.fallback());
    }
  }
}
