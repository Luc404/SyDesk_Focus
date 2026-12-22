import { Injectable } from '@angular/core';
import { webSocket, WebSocketSubject } from 'rxjs/webSocket';
import { Observable, Subject } from 'rxjs';
import { environment } from '../../../environments/environment';

@Injectable({ providedIn: 'root' })
export class WsService {
  private ticketsSubject = new Subject<unknown>();
  private ticketsSocket?: WebSocketSubject<unknown>;

  private urlTicket(): string {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    return `${proto}://${location.host}${environment.wsUrl}/tickets`;
  }

  ticketsAdmin(): Observable<unknown> {
    this.garantirConexaoTickets();
    return this.ticketsSubject.asObservable();
  }

  private garantirConexaoTickets(): void {
    if (this.ticketsSocket) return;
    this.ticketsSocket = webSocket<unknown>({ url: this.urlTicket() });
    this.ticketsSocket.subscribe({
      next: (msg) => this.ticketsSubject.next(msg),
      error: () => this.reconectarTickets(),
      complete: () => this.reconectarTickets(),
    });
  }

  private reconectarTickets(): void {
    this.ticketsSocket = undefined;
    setTimeout(() => this.garantirConexaoTickets(), 3000);
  }

  chat(grupoId?: number): WebSocketSubject<unknown> {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const query = grupoId ? `?grupo_id=${grupoId}` : '';
    return webSocket<unknown>({
      url: `${proto}://${location.host}${environment.wsUrl}/chat${query}`,
    });
  }
}
