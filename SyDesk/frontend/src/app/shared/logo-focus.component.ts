import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-logo-focus',
  standalone: true,
  template: `
    <span class="logo-focus" [class.claro]="variante === 'claro'">
      <svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <circle cx="13.5" cy="13.5" r="8.5" stroke="currentColor" stroke-width="2.6" />
        <path d="M20 20 L28 28" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" />
        <path
          d="M13.5 8.6c.35 2.6 1.75 4 4.4 4.4-2.65.4-4.05 1.8-4.4 4.4-.35-2.6-1.75-4-4.4-4.4 2.65-.4 4.05-1.8 4.4-4.4Z"
          fill="currentColor"
        />
      </svg>
      <span class="wordmark">focus</span>
    </span>
  `,
  styles: [
    `
      .logo-focus {
        display: inline-flex;
        align-items: center;
        gap: 0.55rem;
        color: var(--roxo);
      }
      .logo-focus.claro {
        color: var(--branco);
      }
      .wordmark {
        font-family: var(--fonte-titulo);
        font-size: 1.6rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        line-height: 1;
      }
    `,
  ],
})
export class LogoFocusComponent {
  @Input() variante: 'escuro' | 'claro' = 'escuro';
}
