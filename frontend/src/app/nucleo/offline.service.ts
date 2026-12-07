import { HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import Dexie, { Table } from 'dexie';

import { ApiService } from './api.service';
import { ErroDuplicidade, FamiliaLocal } from './modelos';

export interface EntregaPendente {
  id?: number;
  id_familia: number;
  nome_responsavel: string;
  data_entrega: string;
  inicio_atendimento: string | null;
}

export interface PendenciaRecusada {
  nome: string;
  mensagem: string;
}

class BancoLocal extends Dexie {
  declare familias: Table<FamiliaLocal, number>;
  declare pendentes: Table<EntregaPendente, number>;

  constructor() {
    super('cestacerta');
    this.version(1).stores({ familias: 'id_familia', pendentes: '++id' });
  }
}

export function semAcentos(texto: string): string {
  return texto.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
}

export async function resumoDocumento(documento: string): Promise<string> {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(documento));
  return Array.from(new Uint8Array(bytes))
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('');
}

/**
 * Funcionamento sem internet (RF06): guarda a lista de famílias do mês no IndexedDB
 * e uma fila de entregas que é enviada à API quando a conexão volta.
 * O servidor continua sendo a autoridade final sobre duplicidades.
 */
@Injectable({ providedIn: 'root' })
export class OfflineService {
  private readonly api = inject(ApiService);
  private readonly banco = new BancoLocal();
  private enviando = false;

  readonly pendentes = signal(0);
  readonly recusadas = signal<PendenciaRecusada[]>([]);

  constructor() {
    void this.atualizarContagem();
  }

  async baixarFamilias(): Promise<void> {
    const familias = await this.api.familiasParaUsoOffline();
    await this.banco.transaction('rw', this.banco.familias, async () => {
      await this.banco.familias.clear();
      await this.banco.familias.bulkPut(familias);
    });
  }

  async buscarLocal(termo: string): Promise<FamiliaLocal[]> {
    const digitos = termo.replace(/\D/g, '');
    const todas = await this.banco.familias.toArray();
    if (digitos.length === 11 && !/[a-zà-ú]/i.test(termo)) {
      const resumo = await resumoDocumento(digitos);
      return todas.filter((f) => f.cpf_resumo === resumo || f.nis_resumo === resumo);
    }
    const procurado = semAcentos(termo.trim());
    return todas.filter((f) => semAcentos(f.nome_responsavel).includes(procurado)).slice(0, 20);
  }

  familiaLocal(idFamilia: number): Promise<FamiliaLocal | undefined> {
    return this.banco.familias.get(idFamilia);
  }

  async guardarEntrega(pendente: EntregaPendente): Promise<void> {
    await this.banco.pendentes.add(pendente);
    await this.banco.familias.update(pendente.id_familia, { recebeu_no_mes: true });
    await this.atualizarContagem();
  }

  async marcarRecebida(idFamilia: number): Promise<void> {
    await this.banco.familias.update(idFamilia, { recebeu_no_mes: true });
  }

  /** Envia as entregas feitas sem internet. Cada uma passa pelas mesmas regras da API. */
  async enviarPendentes(): Promise<void> {
    if (this.enviando || !navigator.onLine) return;
    this.enviando = true;
    try {
      for (const pendente of await this.banco.pendentes.toArray()) {
        try {
          await this.api.registrarEntrega({
            id_familia: pendente.id_familia,
            data_entrega: pendente.data_entrega,
            inicio_atendimento: pendente.inicio_atendimento,
            origem_registro: 'offline',
          });
          await this.banco.pendentes.delete(pendente.id!);
        } catch (erro) {
          const http = erro as HttpErrorResponse;
          if (http.status === 0) break; // conexão caiu de novo: tenta depois
          const motivo =
            http.status === 409
              ? `Já havia recebido em ${(http.error as ErroDuplicidade).data_entrega_anterior}.`
              : 'Não foi possível registrar. Confira com a administradora.';
          this.recusadas.update((lista) => [
            ...lista,
            { nome: pendente.nome_responsavel, mensagem: motivo },
          ]);
          await this.banco.pendentes.delete(pendente.id!);
        }
      }
    } finally {
      this.enviando = false;
      await this.atualizarContagem();
    }
  }

  async limparTudo(): Promise<void> {
    await this.banco.familias.clear();
  }

  private async atualizarContagem(): Promise<void> {
    this.pendentes.set(await this.banco.pendentes.count());
  }
}
