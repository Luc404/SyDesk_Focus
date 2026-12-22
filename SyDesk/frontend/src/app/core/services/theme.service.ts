import { Injectable, signal } from '@angular/core';

export type Tema = 'claro' | 'escuro';

const CHAVE = 'sydesk-tema';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  tema = signal<Tema>(this.temaSalvo());

  constructor() {
    this.aplicar();
  }

  alternar(): void {
    this.tema.update((t) => (t === 'claro' ? 'escuro' : 'claro'));
    localStorage.setItem(CHAVE, this.tema());
    this.aplicar();
  }

  aplicar(): void {
    document.documentElement.setAttribute('data-tema', this.tema());
  }

  private temaSalvo(): Tema {
    const salvo = (typeof localStorage !== 'undefined' && localStorage.getItem(CHAVE)) || '';
    if (salvo === 'claro' || salvo === 'escuro') return salvo;
    const prefereEscuro =
      typeof window !== 'undefined' && window.matchMedia?.('(prefers-color-scheme: dark)').matches;
    return prefereEscuro ? 'escuro' : 'claro';
  }
}
