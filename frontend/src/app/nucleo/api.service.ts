import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';

import { environment } from '../../environments/environment';
import {
  EntregaRegistrada,
  FamiliaFicha,
  FamiliaLocal,
  FamiliaResumo,
  NovaEntrega,
  Sessao,
} from './modelos';

/** Única porta de comunicação da PWA com a API (HTTP/JSON). */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);
  private readonly url = environment.apiUrl;

  login(email: string, senha: string): Promise<Sessao> {
    return firstValueFrom(this.http.post<Sessao>(`${this.url}/auth/login`, { email, senha }));
  }

  logout(): Promise<void> {
    return firstValueFrom(this.http.post<void>(`${this.url}/auth/logout`, {}));
  }

  buscarFamilias(termo: string): Promise<FamiliaResumo[]> {
    const params = new HttpParams().set('q', termo);
    return firstValueFrom(this.http.get<FamiliaResumo[]>(`${this.url}/familias`, { params }));
  }

  fichaDaFamilia(idFamilia: number): Promise<FamiliaFicha> {
    return firstValueFrom(this.http.get<FamiliaFicha>(`${this.url}/familias/${idFamilia}`));
  }

  familiasParaUsoOffline(): Promise<FamiliaLocal[]> {
    return firstValueFrom(this.http.get<FamiliaLocal[]>(`${this.url}/familias/sincronizacao`));
  }

  registrarEntrega(entrega: NovaEntrega): Promise<EntregaRegistrada> {
    return firstValueFrom(this.http.post<EntregaRegistrada>(`${this.url}/entregas`, entrega));
  }

  acordarServidor(): Promise<unknown> {
    return firstValueFrom(this.http.get(`${this.url}/saude`));
  }
}
