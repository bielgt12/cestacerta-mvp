import { Component, OnInit, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { AtendimentoService } from '../nucleo/atendimento.service';
import { Icone } from '../nucleo/icones';

/** Tela 3 – Resultado: sucesso, duplicidade ou entrega salva sem internet (RNF04: texto + ícone + cor). */
@Component({
  selector: 'app-resultado',
  imports: [Icone, RouterLink],
  template: `
    <header class="topo"><h1 class="titulo-topo">Resultado da entrega</h1></header>

    <main class="conteudo">
      @if (atendimento.resultado(); as r) {
        @switch (r.tipo) {
          @case ('sucesso') {
            <section class="alerta alerta-ok" role="alert">
              <app-icone nome="ok" [tamanho]="64" />
              <h2>Entrega registrada</h2>
              <p><strong>{{ r.nome }}</strong> – {{ r.mes }}.</p>
              <p>Pode entregar a cesta.</p>
            </section>
            <div class="detalhes">
              <div class="linha"><span>Registrada por</span><span>{{ r.por }}, às {{ r.hora }}</span></div>
              <div class="linha"><span>Data</span><span>{{ r.data }}</span></div>
            </div>
          }
          @case ('duplicidade') {
            <section class="alerta alerta-erro" role="alert">
              <app-icone nome="alerta" [tamanho]="64" />
              <h2>Entrega não registrada</h2>
              <p><strong>{{ r.nome }}</strong> já recebeu a cesta em <strong>{{ r.dataAnterior }}</strong>.</p>
              <p>Não entregue outra cesta para esta família neste mês.</p>
            </section>
            <div class="detalhes">
              <div class="linha"><span>Mês</span><span>{{ r.mes }}</span></div>
              <div class="linha"><span>Registrada por</span><span>{{ r.por }}, às {{ r.horaAnterior }}</span></div>
              <div class="linha"><span>Tentativa</span><span>{{ r.tentativa }}</span></div>
            </div>
          }
          @case ('offline') {
            <section class="alerta alerta-ambar" role="alert">
              <app-icone nome="nuvem" [tamanho]="64" />
              <h2>Entrega salva sem internet</h2>
              <p><strong>{{ r.nome }}</strong> – salva em {{ r.data }} às {{ r.hora }}.</p>
              <p>A entrega será enviada automaticamente quando a conexão voltar.</p>
            </section>
          }
          @case ('erro') {
            <section class="alerta alerta-erro" role="alert">
              <app-icone nome="alerta" [tamanho]="64" />
              <h2>Não foi possível registrar</h2>
              <p>{{ r.mensagem }}</p>
            </section>
          }
        }

        <div class="botoes mt">
          <a class="btn btn-secundario" [routerLink]="['/familia', r.idFamilia]">Ver ficha da família</a>
          <a class="btn btn-primario" routerLink="/"><app-icone nome="avancar" /> Próxima família</a>
        </div>
      }
    </main>
  `,
})
export class Resultado implements OnInit {
  protected readonly atendimento = inject(AtendimentoService);
  private readonly router = inject(Router);

  ngOnInit(): void {
    if (!this.atendimento.resultado()) void this.router.navigate(['/']);
  }
}
