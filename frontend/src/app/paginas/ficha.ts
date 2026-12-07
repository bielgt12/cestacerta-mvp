import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, input, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { ApiService } from '../nucleo/api.service';
import { AtendimentoService } from '../nucleo/atendimento.service';
import { Icone } from '../nucleo/icones';
import { ErroDuplicidade, FamiliaFicha, FamiliaResumo } from '../nucleo/modelos';
import { OfflineService } from '../nucleo/offline.service';

const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
  'setembro', 'outubro', 'novembro', 'dezembro'];

export function mesAtual(data = new Date()): string {
  return `${MESES[data.getMonth()]}/${data.getFullYear()}`;
}

function dataHora(data = new Date()) {
  return {
    data: data.toLocaleDateString('pt-BR'),
    hora: data.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }).replace(':', 'h'),
  };
}

/** Tela 2 – Funcionalidade central: ficha da família e registro da entrega (RF04 / RF05 / RF06). */
@Component({
  selector: 'app-ficha',
  imports: [Icone, RouterLink],
  template: `
    <header class="topo">
      <a class="btn-topo" routerLink="/"><app-icone nome="voltar" [tamanho]="20" /> Voltar</a>
      <h1 class="titulo-topo">Ficha da família</h1>
    </header>

    <main class="conteudo">
      @if (carregando()) {
        <p role="status">Carregando...</p>
      } @else if (familia(); as f) {
        <section class="cartao" aria-labelledby="nome-familia">
          <h2 id="nome-familia" class="nome-grande">{{ f.nome_responsavel }}</h2>
          <dl class="dados">
            <div class="linha"><dt>CPF</dt><dd>{{ f.cpf_mascarado ?? 'Não informado' }}</dd></div>
            <div class="linha"><dt>Membros</dt><dd>{{ f.total_membros }}</dd></div>
            @if (endereco()) {
              <div class="linha"><dt>Endereço</dt><dd>{{ endereco() }}</dd></div>
            }
            <div class="linha"><dt>Última entrega</dt><dd>{{ f.data_ultima_entrega ?? 'Nenhuma' }}</dd></div>
          </dl>

          @if (f.situacao === 'inativa') {
            <div class="status status-nao"><app-icone nome="alerta" [tamanho]="30" />
              <div><strong>Cadastro inativo</strong><small>Esta família não pode receber entregas.</small></div></div>
          } @else if (f.recebeu_no_mes) {
            <div class="status status-nao"><app-icone nome="alerta" [tamanho]="30" />
              <div><strong>Já recebeu este mês</strong><small>Entregue em {{ f.data_ultima_entrega }}{{ f.hora_ultima_entrega ? ', às ' + f.hora_ultima_entrega : '' }}{{ f.registrada_por ? ', por ' + f.registrada_por : '' }}. Não entregue outra cesta.</small></div></div>
          } @else {
            <div class="status status-ok"><app-icone nome="ok" [tamanho]="30" />
              <div><strong>Apta a receber em {{ mes }}</strong><small>Nenhuma entrega registrada neste mês.</small></div></div>
          }
          @if (dadosLocais()) {
            <p class="ajuda mt">Dados do celular: sem internet no momento.</p>
          }
        </section>

        @if (f.recebeu_no_mes) {
          <button class="btn btn-primario mt" type="button" disabled>
            <app-icone nome="alerta" /> Entrega já feita este mês
          </button>
        } @else {
          <button class="btn btn-primario mt" type="button" [disabled]="f.situacao === 'inativa'"
                  (click)="confirmando.set(true)">
            <app-icone nome="cesta" /> Registrar entrega
          </button>
        }

        @if (confirmando()) {
          <div class="veu" (click)="confirmando.set(false)"></div>
          <section class="folha" role="dialog" aria-modal="true" aria-labelledby="titulo-confirmacao">
            <h2 id="titulo-confirmacao">Confirmar entrega?</h2>
            <p><strong>{{ f.nome_responsavel }}</strong></p>
            <p>Cesta básica de {{ mes }}</p>
            <p class="ajuda">Confira o nome antes de confirmar.</p>
            <div class="botoes">
              <button class="btn btn-primario" type="button" [disabled]="registrando()" (click)="confirmar(f)">
                <app-icone nome="ok" /> {{ registrando() ? 'Registrando...' : 'Confirmar' }}
              </button>
              <button class="btn btn-secundario" type="button" (click)="confirmando.set(false)">Voltar</button>
            </div>
          </section>
        }
      } @else {
        <p class="mensagem-erro" role="alert"><app-icone nome="alerta" [tamanho]="22" /> {{ erro() }}</p>
        <a class="btn btn-secundario mt" routerLink="/">Voltar para a busca</a>
      }
    </main>
  `,
})
export class Ficha implements OnInit {
  readonly id = input.required<string>();

  private readonly api = inject(ApiService);
  private readonly offline = inject(OfflineService);
  private readonly atendimento = inject(AtendimentoService);
  private readonly router = inject(Router);

  protected readonly mes = mesAtual();
  protected readonly familia = signal<FamiliaResumo | null>(null);
  protected readonly ficha = signal<FamiliaFicha | null>(null);
  protected readonly endereco = computed(() => this.ficha()?.endereco ?? null);
  protected readonly dadosLocais = signal(false);
  protected readonly carregando = signal(true);
  protected readonly confirmando = signal(false);
  protected readonly registrando = signal(false);
  protected readonly erro = signal('Família não encontrada.');

  async ngOnInit(): Promise<void> {
    const idFamilia = Number(this.id());
    try {
      if (!this.atendimento.online()) throw new HttpErrorResponse({ status: 0 });
      const ficha = await this.api.fichaDaFamilia(idFamilia);
      this.ficha.set(ficha);
      this.familia.set(ficha);
    } catch (falha) {
      if ((falha as HttpErrorResponse).status === 0) {
        const local = await this.offline.familiaLocal(idFamilia);
        this.familia.set(local ?? null);
        this.dadosLocais.set(true);
        if (!local) this.erro.set('Sem internet e família não encontrada no celular.');
      }
    } finally {
      this.carregando.set(false);
    }
  }

  async confirmar(familia: FamiliaResumo): Promise<void> {
    this.registrando.set(true);
    const base = { idFamilia: familia.id_familia, nome: familia.nome_responsavel };
    const inicio = this.atendimento.inicioDoAtendimento();
    try {
      if (!this.atendimento.online()) throw new HttpErrorResponse({ status: 0 });
      const entrega = await this.api.registrarEntrega({
        id_familia: familia.id_familia,
        inicio_atendimento: inicio,
      });
      await this.offline.marcarRecebida(familia.id_familia);
      this.atendimento.concluir({
        tipo: 'sucesso', ...base, mes: this.mes,
        data: entrega.data_entrega, hora: entrega.hora_entrega, por: entrega.registrada_por,
      });
    } catch (falha) {
      const http = falha as HttpErrorResponse;
      if (http.status === 409) {
        const erro = http.error as ErroDuplicidade;
        const agora = dataHora();
        this.atendimento.concluir({
          tipo: 'duplicidade', ...base, mes: this.mes,
          dataAnterior: erro.data_entrega_anterior, horaAnterior: erro.hora_entrega_anterior,
          por: erro.registrada_por, tentativa: `${agora.data}, ${agora.hora}`,
        });
      } else if (http.status === 0) {
        const agora = new Date();
        await this.offline.guardarEntrega({
          id_familia: familia.id_familia,
          nome_responsavel: familia.nome_responsavel,
          data_entrega: agora.toISOString(),
          inicio_atendimento: inicio,
        });
        this.atendimento.concluir({ tipo: 'offline', ...base, ...dataHora(agora) });
      } else {
        this.atendimento.concluir({
          tipo: 'erro', ...base,
          mensagem: http.error?.mensagem ?? 'Não foi possível registrar a entrega. Tente novamente.',
        });
      }
    } finally {
      this.registrando.set(false);
      this.confirmando.set(false);
    }
    await this.router.navigate(['/resultado']);
  }
}
