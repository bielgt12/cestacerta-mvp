import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';

import { ApiService } from '../nucleo/api.service';
import { Icone } from '../nucleo/icones';
import { OfflineService } from '../nucleo/offline.service';
import { SessaoService } from '../nucleo/sessao.service';

@Component({
  selector: 'app-login',
  imports: [Icone],
  template: `
    <header class="topo">
      <div class="marca"><app-icone nome="cesta" [tamanho]="30" /> CestaCerta</div>
    </header>
    <main class="conteudo">
      <h1 class="titulo">Entrar</h1>
      <p class="ajuda">Use o e-mail e a senha que a administradora cadastrou para você.</p>

      <form (submit)="entrar($event)" novalidate>
        <label for="email">E-mail</label>
        <input id="email" class="campo" type="email" autocomplete="username" required
               [value]="email()" (input)="email.set($any($event.target).value)" />

        <label for="senha" class="mt">Senha</label>
        <input id="senha" class="campo" type="password" autocomplete="current-password" required
               [value]="senha()" (input)="senha.set($any($event.target).value)" />

        @if (erro()) {
          <p class="mensagem-erro" role="alert">
            <app-icone nome="alerta" [tamanho]="22" /> {{ erro() }}
          </p>
        }

        <button class="btn btn-primario mt" type="submit" [disabled]="enviando()">
          {{ enviando() ? 'Entrando...' : 'Entrar' }}
        </button>
      </form>
    </main>
  `,
})
export class Login {
  private readonly api = inject(ApiService);
  private readonly sessao = inject(SessaoService);
  private readonly offline = inject(OfflineService);
  private readonly router = inject(Router);

  protected readonly email = signal('');
  protected readonly senha = signal('');
  protected readonly erro = signal('');
  protected readonly enviando = signal(false);

  async entrar(evento: Event): Promise<void> {
    evento.preventDefault();
    if (!this.email().trim() || !this.senha()) {
      this.erro.set('Preencha o e-mail e a senha.');
      return;
    }
    this.enviando.set(true);
    this.erro.set('');
    try {
      const sessao = await this.api.login(this.email().trim(), this.senha());
      this.sessao.salvar(sessao);
      this.senha.set('');
      // Baixa a lista do mês para permitir o atendimento sem internet.
      await this.offline.baixarFamilias().catch(() => undefined);
      void this.offline.enviarPendentes();
      await this.router.navigate(['/']);
    } catch (falha) {
      const http = falha as HttpErrorResponse;
      this.erro.set(
        http.status === 0
          ? 'Sem conexão com o servidor. Verifique a internet e tente de novo.'
          : (http.error?.mensagem ?? 'E-mail ou senha inválidos.'),
      );
    } finally {
      this.enviando.set(false);
    }
  }
}
