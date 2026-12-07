import { DestroyRef, Injectable, inject, signal } from '@angular/core';

import { OfflineService } from './offline.service';
import { Resultado } from './modelos';

/** Estado do atendimento no balcão: conexão, início da busca e resultado da entrega. */
@Injectable({ providedIn: 'root' })
export class AtendimentoService {
  private readonly offline = inject(OfflineService);

  readonly online = signal(navigator.onLine);
  readonly resultado = signal<Resultado | null>(null);
  private inicio: string | null = null;

  constructor() {
    const aoConectar = () => {
      this.online.set(true);
      void this.offline.enviarPendentes();
    };
    const aoDesconectar = () => this.online.set(false);
    window.addEventListener('online', aoConectar);
    window.addEventListener('offline', aoDesconectar);
    inject(DestroyRef).onDestroy(() => {
      window.removeEventListener('online', aoConectar);
      window.removeEventListener('offline', aoDesconectar);
    });
  }

  /** Marca o início do atendimento (usado no indicador de tempo médio). */
  iniciar(): void {
    this.inicio = new Date().toISOString();
  }

  inicioDoAtendimento(): string | null {
    return this.inicio;
  }

  concluir(resultado: Resultado): void {
    this.resultado.set(resultado);
    this.inicio = null;
  }
}
