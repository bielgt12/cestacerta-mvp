import { Injectable, computed, signal } from '@angular/core';

import { Sessao } from './modelos';

const CHAVE = 'cestacerta.sessao';

/** Guarda a sessão do turno de distribuição (válida por até 8 horas). */
@Injectable({ providedIn: 'root' })
export class SessaoService {
  private readonly atual = signal<Sessao | null>(this.carregar());

  readonly sessao = this.atual.asReadonly();
  readonly logada = computed(() => this.atual() !== null);
  readonly administradora = computed(() => this.atual()?.perfil === 'administradora');

  token(): string | null {
    const sessao = this.atual();
    if (sessao && new Date(sessao.expira_em).getTime() <= Date.now()) {
      this.limpar();
      return null;
    }
    return sessao?.access_token ?? null;
  }

  salvar(sessao: Sessao): void {
    localStorage.setItem(CHAVE, JSON.stringify(sessao));
    this.atual.set(sessao);
  }

  limpar(): void {
    localStorage.removeItem(CHAVE);
    this.atual.set(null);
  }

  private carregar(): Sessao | null {
    try {
      const salva = localStorage.getItem(CHAVE);
      if (!salva) return null;
      const sessao = JSON.parse(salva) as Sessao;
      return new Date(sessao.expira_em).getTime() > Date.now() ? sessao : null;
    } catch {
      return null;
    }
  }
}
