import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { ApiService } from '../nucleo/api.service';
import { AtendimentoService } from '../nucleo/atendimento.service';
import { Icone } from '../nucleo/icones';
import { FamiliaResumo } from '../nucleo/modelos';
import { OfflineService } from '../nucleo/offline.service';
import { SessaoService } from '../nucleo/sessao.service';

/** Tela 1 – Entrada principal: buscar a família no balcão (RF03). */
@Component({
  selector: 'app-busca',
  imports: [Icone, RouterLink],
  template: `
    <header class="topo">
      <div class="marca"><app-icone nome="cesta" [tamanho]="30" /> CestaCerta</div>
      <button class="btn-topo" type="button" (click)="sair()">
        <app-icone nome="sair" [tamanho]="20" /> Sair
      </button>
    </header>

    <div class="barra-usuario">
      <div>
        <strong>Olá, {{ sessao.sessao()?.nome }}</strong><br />
        {{ sessao.administradora() ? 'Administradora' : 'Voluntária' }}
      </div>
      @if (atendimento.online()) {
        <span class="pill pill-on"><app-icone nome="wifi" [tamanho]="16" /> Online</span>
      } @else {
        <span class="pill pill-off"><app-icone nome="semwifi" [tamanho]="16" /> Sem internet</span>
      }
    </div>

    <main class="conteudo">
      @if (offline.pendentes() > 0) {
        <p class="aviso aviso-ambar" role="status">
          <app-icone nome="nuvem" [tamanho]="22" />
          {{ offline.pendentes() }} entrega(s) aguardando envio. Serão enviadas quando a internet voltar.
        </p>
      }
      @for (recusa of offline.recusadas(); track $index) {
        <p class="aviso aviso-vermelho" role="alert">
          <app-icone nome="alerta" [tamanho]="22" />
          Entrega sem internet não registrada para {{ recusa.nome }}: {{ recusa.mensagem }}
        </p>
      }

      <h1 class="titulo">Buscar família</h1>
      <form (submit)="buscar($event)" role="search">
        <label for="busca">CPF, NIS ou nome</label>
        <input id="busca" class="campo" type="search" autocomplete="off" maxlength="100"
               aria-describedby="ajuda-busca"
               [value]="termo()" (input)="termo.set($any($event.target).value)" />
        <p id="ajuda-busca" class="ajuda">Digite o CPF completo ou pelo menos 3 letras do nome.</p>
        <button class="btn btn-primario mt" type="submit" [disabled]="buscando()">
          <app-icone nome="buscar" /> {{ buscando() ? 'Buscando...' : 'Buscar' }}
        </button>
      </form>

      @if (erro()) {
        <p class="mensagem-erro" role="alert"><app-icone nome="alerta" [tamanho]="22" /> {{ erro() }}</p>
      }

      @if (resultados(); as lista) {
        <p class="resultado-titulo" role="status">
          {{ lista.length === 1 ? '1 família encontrada' : lista.length + ' famílias encontradas' }}
          {{ resultadoLocal() ? '(dados do celular, sem internet)' : '' }}
        </p>
        <ul class="lista">
          @for (familia of lista; track familia.id_familia) {
            <li>
              <a class="item" [routerLink]="['/familia', familia.id_familia]">
                <span class="info">
                  <span class="nome">{{ familia.nome_responsavel }}</span>
                  <span class="doc">{{ familia.cpf_mascarado ? 'CPF ' + familia.cpf_mascarado : 'NIS ' + (familia.nis_mascarado ?? '') }}</span>
                  <span class="doc">{{ familia.endereco }}</span>
                  @if (familia.situacao === 'inativa') {
                    <span class="chip chip-nao"><app-icone nome="alerta" [tamanho]="15" /> Cadastro inativo</span>
                  } @else if (familia.recebeu_no_mes) {
                    <span class="chip chip-nao"><app-icone nome="alerta" [tamanho]="15" /> Já recebeu este mês</span>
                  } @else {
                    <span class="chip chip-ok"><app-icone nome="ok" [tamanho]="15" /> Apta a receber</span>
                  }
                </span>
                <app-icone nome="seta" [tamanho]="28" />
              </a>
            </li>
          }
        </ul>
      }
    </main>
  `,
})
export class Busca {
  private readonly api = inject(ApiService);
  private readonly router = inject(Router);
  protected readonly sessao = inject(SessaoService);
  protected readonly offline = inject(OfflineService);
  protected readonly atendimento = inject(AtendimentoService);

  protected readonly termo = signal('');
  protected readonly resultados = signal<FamiliaResumo[] | null>(null);
  protected readonly resultadoLocal = signal(false);
  protected readonly erro = signal('');
  protected readonly buscando = signal(false);

  async buscar(evento: Event): Promise<void> {
    evento.preventDefault();
    const termo = this.termo().trim();
    const digitos = termo.replace(/\D/g, '');
    if (digitos.length !== 11 && termo.replace(/[^a-zA-ZÀ-ú]/g, '').length < 3) {
      this.erro.set('Digite o CPF ou NIS completo, ou pelo menos 3 letras do nome.');
      return;
    }
    this.atendimento.iniciar();
    this.buscando.set(true);
    this.erro.set('');
    try {
      if (!this.atendimento.online()) throw new HttpErrorResponse({ status: 0 });
      this.resultados.set(await this.api.buscarFamilias(termo));
      this.resultadoLocal.set(false);
    } catch (falha) {
      const http = falha as HttpErrorResponse;
      if (http.status === 0) {
        this.resultados.set(await this.offline.buscarLocal(termo));
        this.resultadoLocal.set(true);
      } else {
        this.resultados.set(null);
        this.erro.set(http.error?.mensagem ?? 'Não foi possível buscar. Tente novamente.');
      }
    } finally {
      this.buscando.set(false);
    }
  }

  async sair(): Promise<void> {
    await this.api.logout().catch(() => undefined);
    this.sessao.limpar();
    await this.router.navigate(['/login']);
  }
}
